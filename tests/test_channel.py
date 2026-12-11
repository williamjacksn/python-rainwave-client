from src import rainwaveclient
from tests.support import RainwaveTestCase


class TestRainwaveChannel(RainwaveTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.chan = cls.rw.channels[4]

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

    def test_client(self) -> None:
        self.assertEqual(self.chan.client, self.rw)

    def test_delete_request(self) -> None:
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
        self.assertEqual(listener.name, "rmcauley")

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
        self.assertRaises(
            rainwaveclient.RainwaveException, self.chan.reorder_requests, []
        )

    def test_request_song(self) -> None:
        self.assertRaises(
            rainwaveclient.RainwaveException, self.chan.request_song, 999999
        )

    def test_requests(self) -> None:
        self.assertTrue(len(self.chan.requests) > 0)

    def test_schedule_current(self) -> None:
        title = self.chan.schedule_current.songs[0].title
        self.assertIsInstance(title, str)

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
        self.chan.start_sync()
        self.chan.stop_sync()
