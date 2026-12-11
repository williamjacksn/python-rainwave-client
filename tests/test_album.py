import datetime as dt
import secrets
import unittest

from tests.support import RainwaveTestCase


class TestRainwaveAlbum(RainwaveTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        album_index = secrets.randbelow(100)
        cls.alb = cls.rw.channels[4].albums[album_index]

    def test_added_on(self) -> None:
        self.assertIsInstance(self.alb.added_on, dt.datetime)

    def test_art(self) -> None:
        art = f"https://rainwave.cc/album_art/5_{self.alb.id}_320.jpg"
        self.assertEqual(self.alb.art, art)

    def test_categories(self) -> None:
        self.assertTrue(len(self.alb.categories) > 0)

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
        self.alb.fave = True
        self.assertTrue(self.alb.fave)
        self.alb.fave = False
        self.assertFalse(self.alb.fave)

    def test_fave_set_same(self) -> None:
        self.alb.fave = False
        self.assertFalse(self.alb.fave)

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

    @unittest.skip("Still not sure why this is not working.")
    def test_rating(self) -> None:
        self.assertTrue(self.alb.rating > 0)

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
        self.assertTrue(len(self.alb.songs) > 0)

    def test_str(self) -> None:
        self.assertIsInstance(str(self.alb), str)

    def test_vote_count(self) -> None:
        self.assertTrue(self.alb.vote_count > 0)
