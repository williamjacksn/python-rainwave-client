import datetime as dt

from src import rainwaveclient
from tests.support import RainwaveTestCase


class TestRainwaveSong(RainwaveTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.song = cls.rw.channels[4].get_song_by_id(68)

    def test_album(self) -> None:
        self.assertEqual(self.song.album.name, "Puzzlejuice")

    def test_artist_string(self) -> None:
        self.assertEqual(self.song.artist_string, "Big Giant Circles")

    def test_artists(self) -> None:
        self.assertEqual(len(self.song.artists), 1)

    def test_available(self) -> None:
        self.assertIsInstance(self.song.available, bool)

    def test_avail_is_not_cool(self) -> None:
        self.assertTrue(self.song.available != self.song.cool)

    def test_categories(self) -> None:
        self.assertTrue(len(self.song.categories) > 0)

    def test_channel_id(self) -> None:
        self.assertEqual(self.song.channel_id, 5)

    def test_cool(self) -> None:
        self.assertIsInstance(self.song.cool, bool)

    def test_fave(self) -> None:
        self.assertFalse(self.song.fave)

    def test_fave_set(self) -> None:
        self.song.fave = True
        self.assertTrue(self.song.fave)
        self.song.fave = False
        self.assertFalse(self.song.fave)

    def test_fave_set_same(self) -> None:
        self.song.fave = False

    def test_id(self) -> None:
        self.assertEqual(self.song.id, 68)

    def test_len(self) -> None:
        self.assertEqual(len(self.song), 203)

    def test_length(self) -> None:
        self.assertEqual(self.song.length, 203)

    def test_link_text(self) -> None:
        self.assertEqual(self.song.link_text, "Get @ Bandcamp")

    def test_origin_channel_id(self) -> None:
        self.assertEqual(self.song.origin_channel_id, 1)

    def test_origin_sid(self) -> None:
        self.assertEqual(self.song.origin_sid, 1)

    def test_rating(self) -> None:
        self.assertTrue(self.song.rating > 0)

    def test_rating_set(self) -> None:
        self.song.rating = 5
        self.assertEqual(self.song.rating, 5)
        self.song.rating = 3

    def test_rating_set_invalid(self) -> None:
        def bad_rate() -> None:
            self.song.rating = 6

        self.assertRaises(rainwaveclient.RainwaveException, bad_rate)

    def test_rating_set_same(self) -> None:
        self.song.rating = 3

    def test_rating_delete(self) -> None:
        del self.song.rating
        self.assertTrue(self.song.rating is None)
        self.song.rating = 3

    def test_rating_allowed(self) -> None:
        self.assertIsInstance(self.song.rating_allowed, bool)

    def test_rating_avg(self) -> None:
        self.assertTrue(self.song.rating_avg > 0)

    def test_rating_count(self) -> None:
        self.assertTrue(self.song.rating_count > 0)

    def test_rating_histogram(self) -> None:
        self.assertIsInstance(self.song.rating_histogram, dict)

    def test_rating_rank(self) -> None:
        self.assertTrue(self.song.rating_rank > 0)

    def test_rating_user(self) -> None:
        self.assertEqual(self.song.rating_user, self.song.rating)

    def test_repr(self) -> None:
        _repr = (
            "<RainwaveSong [All // Puzzlejuice // Sipping Juice // Big Giant Circles]>"
        )
        self.assertEqual(repr(self.song), _repr)

    def test_request_count(self) -> None:
        self.assertTrue(self.song.request_count > 0)

    def test_request_rank(self) -> None:
        self.assertTrue(self.song.request_rank > 0)

    def test_sid(self) -> None:
        self.assertEqual(self.song.sid, 5)

    def test_str(self) -> None:
        _str = "All // Puzzlejuice // Sipping Juice // Big Giant Circles"
        self.assertEqual(str(self.song), _str)

    def test_title(self) -> None:
        self.assertEqual(self.song.title, "Sipping Juice")

    def test_url(self) -> None:
        self.assertEqual(
            self.song.url,
            "https://biggiantcircles.bandcamp.com/album/puzzlejuice-soundtrack",
        )


class TestRainwaveCandidate(RainwaveTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.sched_next = cls.rw.channels[4].schedule_next[0]

    def setUp(self) -> None:
        if self.sched_next.type == "OneUp":
            self.skipTest("Next event is not an election")
        self.cand = self.sched_next.candidates[0]

    def test_repr(self) -> None:
        self.assertTrue(repr(self.cand).startswith("<RainwaveCandidate "))

    def test_entry_id(self) -> None:
        self.assertTrue(self.cand.entry_id > 0)

    def test_is_request(self) -> None:
        self.assertIsInstance(self.cand.is_request, bool)

    def test_requested_by(self) -> None:
        if self.cand.is_request:
            name = self.cand.requested_by.name
            self.assertIsInstance(name, str)
        else:
            self.assertTrue(self.cand.requested_by is None)

    def test_vote(self) -> None:
        current = self.rw.channels[4].schedule_current
        self.cand: rainwaveclient.RainwaveCandidate = (
            self.rw.channels[4].schedule_next[0].candidates[0]
        )
        now = dt.datetime.now(dt.timezone.utc)
        time_left: dt.timedelta = current.end - now
        if int(time_left.total_seconds()) < 10:
            self.skipTest(f"{int(time_left.total_seconds())} left, skipping vote test")
        try:
            self.cand.vote()
        except rainwaveclient.RainwaveException as e:
            if "You must be tuned in." in str(e):
                self.skipTest("Test user is not tuned in")
