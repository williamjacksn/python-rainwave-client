from tests.support import RainwaveTestCase


class TestRainwaveArtist(RainwaveTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.a = cls.rw.channels[4].get_artist_by_id(288)

    def test_channel(self) -> None:
        self.assertEqual(self.a.channel, self.rw.channels[4])

    def test_id(self) -> None:
        self.assertEqual(self.a.id, 288)

    def test_name(self) -> None:
        self.assertEqual(self.a.name, "Stephane Bellanger")

    def test_repr(self) -> None:
        self.assertEqual(repr(self.a), "<RainwaveArtist [Stephane Bellanger]>")

    def test_song_count(self) -> None:
        self.assertEqual(self.a.song_count, 12)

    def test_songs(self) -> None:
        self.assertIsInstance(self.a.songs, list)
        self.assertTrue(len(self.a.songs) > 0)

    def test_str(self) -> None:
        self.assertEqual(str(self.a), "Stephane Bellanger")
