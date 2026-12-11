import threading
from unittest.mock import patch

from src import rainwaveclient
from src.rainwaveclient.channel import post_sync
from tests.support import RainwaveTestCase


class TestRainwaveChannel(RainwaveTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.chan = self.rw.channels[4]

    def test_repr(self) -> None:
        self.assertEqual(repr(self.chan), "<RainwaveChannel [All]>")

    def test_str(self) -> None:
        _str = (
            "All: Video game music online radio, including remixes and "
            "original soundtracks!  Vote for the songs you want to hear!"
        )
        self.assertEqual(str(self.chan), _str)

    def test_albums(self) -> None:
        self.assertTrue(len(self.chan.albums) > 1)

    def test_artists(self) -> None:
        self.assertTrue(len(self.chan.artists) > 1)

    def test_catalog_retries_after_missing_list(self) -> None:
        for collection in ("albums", "artists"):
            with self.subTest(collection=collection):
                endpoint = f"all_{collection}"
                self.api.register(endpoint, {}, sid=5)
                with self.assertRaisesRegex(rainwaveclient.RainwaveException, endpoint):
                    getattr(self.chan, collection)

                self.api.register(endpoint, {endpoint: [{"id": 7}]}, sid=5)
                items = getattr(self.chan, collection)
                self.assertEqual([item.id for item in items], [7])

    def test_client(self) -> None:
        self.assertEqual(self.chan.client, self.rw)

    def test_delete_request(self) -> None:
        self.api.register(
            "delete_request",
            {"delete_request_result": {"success": False, "text": "Unknown request"}},
            sid=5,
            song_id=1,
        )
        self.assertRaises(rainwaveclient.RainwaveException, self.chan.delete_request, 1)

    def test_description(self) -> None:
        desc = (
            "Video game music online radio, including remixes and original "
            "soundtracks!  Vote for the songs you want to hear!"
        )
        self.assertEqual(self.chan.description, desc)

    def test_get_album_by_id(self) -> None:
        self.assertRaises(IndexError, self.chan.get_album_by_id, 999999)
        alb = self.chan.get_album_by_id(3324)
        self.assertEqual(alb.name, "2")

    def test_get_album_by_name(self) -> None:
        self.assertRaises(IndexError, self.chan.get_album_by_name, "Mega Ran")
        alb = self.chan.get_album_by_name("2")
        self.assertEqual(alb.id, 3324)

    def test_get_artist_by_id(self) -> None:
        self.assertRaises(IndexError, self.chan.get_artist_by_id, 1)
        artist = self.chan.get_artist_by_id(22844)
        self.assertEqual(artist.name, "Shigeru Miyamoto")

    def test_get_listener_by_id(self) -> None:
        self.assertRaises(IndexError, self.chan.get_listener_by_id, 9999999)
        listener = self.chan.get_listener_by_id(2)
        self.assertEqual(listener.id, 2)

    def test_get_listener_by_name(self) -> None:
        first_listener = self.chan.listeners[0]
        got = self.chan.get_listener_by_name(first_listener.name)
        self.assertEqual(got.id, first_listener.id)
        self.assertRaises(IndexError, self.chan.get_listener_by_name, "______")

    def test_get_song_by_id(self) -> None:
        self.assertRaises(IndexError, self.chan.get_song_by_id, 9999999)
        song = self.chan.get_song_by_id(8151)
        self.assertEqual(song.title, "This Treasure")

    def test_id(self) -> None:
        self.assertEqual(self.chan.id, 5)

    def test_listeners(self) -> None:
        self.assertTrue(len(self.chan.listeners) > 1)

    def test_name(self) -> None:
        self.assertEqual(self.chan.name, "All")

    def test_ogg_stream(self) -> None:
        stream = f"http://allrelays.rainwave.cc/all.ogg?{self.user_id}"
        self.assertTrue(self.chan.ogg_stream.startswith(stream))

    def test_reorder_requests(self) -> None:
        self.api.register(
            "order_requests",
            {"order_requests_result": {"success": False, "text": "Empty order"}},
            sid=5,
            order="[]",
        )
        self.assertRaises(
            rainwaveclient.RainwaveException, self.chan.reorder_requests, []
        )

    def test_request_song(self) -> None:
        self.api.register(
            "request",
            {"request_result": {"success": False, "text": "Unknown song"}},
            sid=5,
            song_id=999999,
        )
        self.assertRaises(
            rainwaveclient.RainwaveException, self.chan.request_song, 999999
        )

    def test_requests(self) -> None:
        self.assertTrue(len(self.chan.requests) > 0)

    def test_requests_retry_after_incomplete_timeline(self) -> None:
        timeline = self.rw.call("info", {"sid": 5}, method="GET")
        incomplete = timeline.copy()
        del incomplete["requests"]
        self.api.register("info", incomplete, method="GET", sid=5)
        with self.assertRaises(KeyError):
            _ = self.chan.user_requests
        self.api.register("info", timeline, method="GET", sid=5)
        self.assertEqual([song.id for song in self.chan.user_requests], [68, 8151])

    def test_schedule_current(self) -> None:
        title = self.chan.schedule_current.songs[0].title
        self.assertIsInstance(title, str)

    def test_unknown_schedule_type(self) -> None:
        timeline = self.rw.call("info", {"sid": 5}, method="GET")
        timeline["sched_current"]["type"] = "UnknownEvent"
        self.api.register("info", timeline, method="GET", sid=5)
        with self.assertRaisesRegex(rainwaveclient.RainwaveException, "UnknownEvent"):
            _ = self.chan.schedule_current

    def test_schedule_history(self) -> None:
        title = self.chan.schedule_history[0].songs[0].title
        self.assertIsInstance(title, str)

    def test_schedule_next(self) -> None:
        title = self.chan.schedule_next[0].songs[0].title
        self.assertIsInstance(title, str)

    def test_stream(self) -> None:
        stream = f"http://allrelays.rainwave.cc/all.mp3?{self.user_id}"
        self.assertTrue(self.chan.mp3_stream.startswith(stream))

    def test_sync(self) -> None:
        synced = threading.Event()
        with patch.object(post_sync, "send", side_effect=lambda *a, **kw: synced.set()):
            self.chan.start_sync()
            worker = self.chan._sync_thread
            if worker is None:
                self.fail("start_sync() did not create a worker")
            try:
                self.assertTrue(synced.wait(timeout=2), "No sync response received")
            finally:
                self.chan.stop_sync()
            self.assertFalse(worker.is_alive())
