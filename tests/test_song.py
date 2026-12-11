from src import rainwaveclient
from tests.support import RainwaveTestCase


class TestRainwaveSong(RainwaveTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.song = self.rw.channels[4].get_song_by_id(68)

    def test_album(self) -> None:
        self.assertEqual(self.song.album.name, "Puzzlejuice")

    def test_artist_string(self) -> None:
        self.assertEqual(self.song.artist_string, "Big Giant Circles")

    def test_artists(self) -> None:
        self.assertEqual(len(self.song.artists), 1)

    def test_artists_retry_after_lookup_fails(self) -> None:
        del self.song["artists"]
        self.api.register("artist", {"artist": {"text": "Unavailable"}}, sid=5, id=289)
        with self.assertRaises(IndexError):
            _ = self.song.artists
        self.api.register(
            "artist",
            {"artist": {"id": 289, "name": "Big Giant Circles"}},
            sid=5,
            id=289,
        )
        self.assertEqual(self.song.artist_string, "Big Giant Circles")

    def test_available(self) -> None:
        self.assertIsInstance(self.song.available, bool)

    def test_avail_is_not_cool(self) -> None:
        self.assertTrue(self.song.available != self.song.cool)

    def test_categories(self) -> None:
        self.assertTrue(len(self.song.categories) > 0)

    def test_categories_retry_after_incomplete_group(self) -> None:
        self.song["groups"].append({"id": 2})
        with self.assertRaises(KeyError):
            _ = self.song.categories
        self.song["groups"][1]["name"] = "Remix"
        self.assertEqual(
            [category.name for category in self.song.categories], ["Game", "Remix"]
        )

    def test_channel_id(self) -> None:
        self.assertEqual(self.song.channel_id, 5)

    def test_cool(self) -> None:
        self.assertIsInstance(self.song.cool, bool)

    def test_fave(self) -> None:
        self.assertFalse(self.song.fave)

    def test_fave_set(self) -> None:
        for value in ("true", "false"):
            self.api.register(
                "fave_song",
                {"fave_song_result": {"success": True}},
                song_id=68,
                fave=value,
            )
        self.urlopen.reset_mock()
        self.song.fave = True
        self.assertTrue(self.song.fave)
        self.song.fave = False
        self.assertFalse(self.song.fave)
        self.assertEqual(self.urlopen.call_count, 2)

    def test_fave_set_same(self) -> None:
        self.urlopen.reset_mock()
        self.song.fave = False
        self.urlopen.assert_not_called()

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
        self.api.register(
            "rate", {"rate_result": {"success": True}}, sid=5, song_id=68, rating=5
        )
        self.urlopen.reset_mock()
        self.song.rating = 5
        self.assertEqual(self.song.rating, 5)
        self.urlopen.assert_called_once()

    def test_rating_set_invalid(self) -> None:
        self.api.register(
            "rate",
            {"rate_result": {"success": False, "text": "Invalid rating"}},
            sid=5,
            song_id=68,
            rating=6,
        )

        def bad_rate() -> None:
            self.song.rating = 6

        self.assertRaises(rainwaveclient.RainwaveException, bad_rate)

    def test_rating_set_same(self) -> None:
        self.urlopen.reset_mock()
        self.song.rating = 3
        self.urlopen.assert_not_called()

    def test_rating_delete(self) -> None:
        self.api.register(
            "clear_rating", {"rate_result": {"success": True}}, sid=5, song_id=68
        )
        self.urlopen.reset_mock()
        del self.song.rating
        self.assertIsNone(self.song.rating)
        self.urlopen.assert_called_once()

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
        self.urlopen.reset_mock()
        self.assertEqual(
            repr(self.song), "<RainwaveSong [All // Puzzlejuice // Sipping Juice]>"
        )
        self.urlopen.assert_not_called()

        self.assertEqual(self.song.artist_string, "Big Giant Circles")
        self.urlopen.reset_mock()
        _repr = (
            "<RainwaveSong [All // Puzzlejuice // Sipping Juice // Big Giant Circles]>"
        )
        self.assertEqual(repr(self.song), _repr)
        self.urlopen.assert_not_called()

    def test_repr_uses_artist_names_from_payload(self) -> None:
        self.song["artists"][0]["name"] = "Big Giant Circles"
        self.urlopen.reset_mock()
        self.assertIn(" // Big Giant Circles]>", repr(self.song))
        self.urlopen.assert_not_called()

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
    def setUp(self) -> None:
        super().setUp()
        event = self.rw.channels[4].schedule_next[0]
        if not isinstance(event, rainwaveclient.RainwaveElection):
            self.fail("Expected an election in the candidate fixture")
        self.cand = event.candidates[0]

    def test_repr(self) -> None:
        self.urlopen.reset_mock()
        self.assertTrue(repr(self.cand).startswith("<RainwaveCandidate "))
        self.urlopen.assert_not_called()

    def test_entry_id(self) -> None:
        self.assertTrue(self.cand.entry_id > 0)

    def test_is_request(self) -> None:
        self.assertIsInstance(self.cand.is_request, bool)

    def test_requested_by(self) -> None:
        requester = self.cand.requested_by
        if self.cand.is_request:
            if requester is None:
                self.fail("Requested candidate has no requester")
            self.assertIsInstance(requester.name, str)
        else:
            self.assertIsNone(requester)

    def test_vote(self) -> None:
        self.api.register(
            "vote", {"vote_result": {"success": True}}, sid=5, entry_id=91
        )
        self.urlopen.reset_mock()
        self.cand.vote()
        self.urlopen.assert_called_once()

    def test_vote_when_not_tuned_in(self) -> None:
        self.api.register(
            "vote",
            {"vote_result": {"success": False, "text": "You must be tuned in."}},
            sid=5,
            entry_id=91,
        )
        with self.assertRaisesRegex(rainwaveclient.RainwaveException, "tuned in"):
            self.cand.vote()
