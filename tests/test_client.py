from email.message import Message
from io import BytesIO
from urllib.error import HTTPError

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

    def test_call_closes_response(self) -> None:
        response = BytesIO(b'{"stations": []}')
        self.urlopen.side_effect = [response]

        self.assertEqual(self.rw.call("stations"), {"stations": []})
        self.assertTrue(response.closed)

    def test_call_closes_http_error_response(self) -> None:
        body = BytesIO(b'{"error": "Unknown album"}')
        error = HTTPError(
            self.rw.base_url + "album", 400, "Bad Request", Message(), body
        )
        self.addCleanup(error.close)
        self.urlopen.side_effect = error

        self.assertEqual(self.rw.call("album"), {"error": "Unknown album"})
        self.assertTrue(body.closed)

    def test_call_closes_response_on_decode_error(self) -> None:
        response = BytesIO(b"\xff")
        self.urlopen.side_effect = [response]

        with self.assertRaises(UnicodeDecodeError):
            self.rw.call("stations")
        self.assertTrue(response.closed)
