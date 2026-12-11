from tests.support import RainwaveTestCase


class TestRainwaveClient(RainwaveTestCase):
    def test_str(self) -> None:
        _str = f"RainwaveClient(user_id={self.user_id}, key={self.key!r})"
        self.assertEqual(str(self.rw), _str)

    def test_repr(self) -> None:
        _repr = f"RainwaveClient(user_id={self.user_id}, key={self.key!r})"
        self.assertEqual(repr(self.rw), _repr)

    def test_base_url(self) -> None:
        self.assertEqual(self.rw.base_url, "https://rainwave.cc/api4/")

    def test_art_fmt(self) -> None:
        self.assertEqual(self.rw.art_fmt, "https://rainwave.cc{0}_320.jpg")

    def test_user_id(self) -> None:
        self.assertEqual(self.rw.user_id, self.user_id)

    def test_user_id_set(self) -> None:
        self.rw.user_id = self.user_id

    def test_key(self) -> None:
        self.assertEqual(self.rw.key, self.key)

    def test_key_set(self) -> None:
        self.rw.key = self.key

    def test_channel_count(self) -> None:
        self.assertEqual(len(self.rw.channels), 6)
