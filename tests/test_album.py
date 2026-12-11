import datetime as dt

from tests.support import RainwaveTestCase


class TestRainwaveAlbum(RainwaveTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.alb = self.rw.channels[4].albums[0]

    def test_added_on(self) -> None:
        self.assertIsInstance(self.alb.added_on, dt.datetime)

    def test_art(self) -> None:
        art = f"https://rainwave.cc/album_art/5_{self.alb.id}_320.jpg"
        self.assertEqual(self.alb.art, art)

    def test_categories(self) -> None:
        self.assertTrue(len(self.alb.categories) > 0)

    def test_categories_retry_after_album_lookup_fails(self) -> None:
        self.urlopen.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            _ = self.alb.categories
        self.urlopen.side_effect = self.api.urlopen
        self.assertEqual([category.name for category in self.alb.categories], ["Game"])

    def test_channel(self) -> None:
        self.assertEqual(self.alb.channel.id, 5)

    def test_cool(self) -> None:
        self.assertIsInstance(self.alb.cool, bool)

    def test_cool_lowest(self) -> None:
        self.assertIsInstance(self.alb.cool_lowest, dt.datetime)

    def test_fave(self) -> None:
        self.assertFalse(self.alb.fave)

    def test_fave_count(self) -> None:
        self.assertTrue(self.alb.fave_count > 0)

    def test_fave_set(self) -> None:
        for value in ("true", "false"):
            self.api.register(
                "fave_album",
                {"fave_album_result": {"success": True}},
                sid=5,
                album_id=12,
                fave=value,
            )
        self.urlopen.reset_mock()
        self.alb.fave = True
        self.assertTrue(self.alb.fave)
        self.alb.fave = False
        self.assertFalse(self.alb.fave)
        self.assertEqual(self.urlopen.call_count, 2)

    def test_fave_set_same(self) -> None:
        self.urlopen.reset_mock()
        self.alb.fave = False
        self.assertFalse(self.alb.fave)
        self.urlopen.assert_not_called()

    def test_get_song_by_id(self) -> None:
        self.assertRaises(IndexError, self.alb.get_song_by_id, 100)
        song = self.alb.songs[0]
        self.assertIsInstance(song.title, str)

    def test_id(self) -> None:
        self.assertIsInstance(self.alb.id, int)

    def test_name(self) -> None:
        self.assertIsInstance(self.alb.name, str)

    def test_played_last(self) -> None:
        self.assertIsInstance(self.alb.played_last, dt.datetime)

    def test_rating(self) -> None:
        self.assertEqual(self.alb.rating, 3.5)

    def test_rating_avg(self) -> None:
        self.assertTrue(self.alb.rating_avg > 0)

    def test_rating_complete(self) -> None:
        self.assertIsInstance(self.alb.rating_complete, bool)

    def test_rating_count(self) -> None:
        self.assertTrue(self.alb.rating_count > 0)

    def test_rating_histogram(self) -> None:
        self.assertIsInstance(self.alb.rating_histogram, dict)

    def test_rating_rank(self) -> None:
        self.assertTrue(self.alb.rating_rank > 0)

    def test_rating_user(self) -> None:
        self.assertEqual(self.alb.rating_user, self.alb.rating)

    def test_repr(self) -> None:
        self.assertIsInstance(repr(self.alb), str)

    def test_request_count(self) -> None:
        self.assertTrue(self.alb.request_count > 0)

    def test_request_rank(self) -> None:
        self.assertTrue(self.alb.request_rank > 0)

    def test_songs(self) -> None:
        self.urlopen.reset_mock()
        songs = self.alb.songs
        self.assertEqual([song.title for song in songs], ["Sipping Juice"])
        self.assertIs(songs[0].album, self.alb)
        self.assertIs(self.alb.songs, songs)
        urls = [call.args[0].full_url for call in self.urlopen.call_args_list]
        self.assertEqual(urls, [self.rw.base_url + "album", self.rw.base_url + "song"])

    def test_songs_retry_after_second_lookup_fails(self) -> None:
        self.alb["songs"] = [{"id": 68}, {"id": 69}]
        self.api.register("song", {"song": {"id": 69, "albums": []}}, sid=5, id=69)
        with self.assertRaises(IndexError):
            _ = self.alb.songs

        self.api.register(
            "song", {"song": {"id": 69, "albums": [{"id": 12}]}}, sid=5, id=69
        )
        self.assertEqual([song.id for song in self.alb.songs], [68, 69])
        self.assertTrue(all(song.album is self.alb for song in self.alb.songs))

    def test_empty_song_list_is_cached(self) -> None:
        self.api.register("album", {"album": {"id": 12, "songs": []}}, sid=5, id=12)
        self.urlopen.reset_mock()
        songs = self.alb.songs
        self.assertEqual(songs, [])
        self.assertIs(self.alb.songs, songs)
        self.urlopen.assert_called_once()

    def test_str(self) -> None:
        self.assertIsInstance(str(self.alb), str)

    def test_vote_count(self) -> None:
        self.assertTrue(self.alb.vote_count > 0)
