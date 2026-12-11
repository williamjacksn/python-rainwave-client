from email.message import Message
from io import BytesIO
from urllib.error import HTTPError
from urllib.parse import parse_qsl

from src.rainwaveclient import RainwaveClient, RainwaveException
from tests.support import RainwaveTestCase


class TestRainwaveClient(RainwaveTestCase):
    def test_str(self) -> None:
        self.assertEqual(str(self.rw), repr(self.rw))

    def test_repr(self) -> None:
        self.assertEqual(
            repr(self.rw), f"RainwaveClient(user_id={self.user_id}, key='<redacted>')"
        )

    def test_default_credentials(self) -> None:
        client = RainwaveClient()
        self.assertIsNone(client.user_id)
        self.assertIsNone(client.key)
        self.assertEqual(repr(client), "RainwaveClient(user_id=None, key=None)")

    def test_base_url(self) -> None:
        self.assertEqual(self.rw.base_url, "https://rainwave.cc/api4/")

    def test_art_fmt(self) -> None:
        self.assertEqual(self.rw.art_fmt, "https://rainwave.cc{0}_320.jpg")

    def test_user_id(self) -> None:
        self.assertEqual(self.rw.user_id, self.user_id)

    def test_user_id_set(self) -> None:
        self.rw.user_id = 27
        self.assertEqual(self.rw.user_id, 27)
        self.rw.user_id = None
        self.assertIsNone(self.rw.user_id)

    def test_key(self) -> None:
        self.assertEqual(self.rw.key, self.key)

    def test_key_set(self) -> None:
        self.rw.key = "another-test-key"
        self.assertEqual(self.rw.key, "another-test-key")
        self.rw.key = None
        self.assertIsNone(self.rw.key)

    def test_channel_count(self) -> None:
        self.assertEqual(len(self.rw.channels), 6)

    def test_rainwave_exception_caught_by_except_exception(self) -> None:
        self.api.register("stations", {"stations": None})
        try:
            _ = self.rw.channels
        except Exception as exc:  # noqa: BLE001 - exercise the caller's generic handler
            self.assertIsInstance(exc, RainwaveException)
        else:
            self.fail("Expected RainwaveException for an invalid stations response")

    def test_channels_retry_after_invalid_station(self) -> None:
        self.api.register("stations", {"stations": [{"id": 1}, "invalid"]})
        with self.assertRaises(RainwaveException):
            _ = self.rw.channels
        self.api.register("stations", {"stations": [{"id": 1}, {"id": 2}]})
        self.assertEqual([channel.id for channel in self.rw.channels], [1, 2])

    def test_call_with_optional_credentials(self) -> None:
        for client, expected in (
            (RainwaveClient(), {}),
            (RainwaveClient(user_id=7), {"user_id": "7"}),
            (RainwaveClient(key=self.key), {"key": self.key}),
        ):
            with self.subTest(credential_fields=tuple(expected)):
                self.urlopen.side_effect = [BytesIO(b"{}")]
                client.call("stations")
                request = self.urlopen.call_args.args[0]
                self.assertEqual(
                    dict(parse_qsl(request.data.decode(), keep_blank_values=True)),
                    expected,
                )

    def test_call_reuses_arguments_across_clients(self) -> None:
        args = {"sid": 5}
        self.api.register("info", {"account": 1}, sid=5)
        other = RainwaveClient(7, "second-test-key")
        self.api.register(
            "info", {"account": 2}, sid=5, user_id=7, key="second-test-key"
        )

        self.assertEqual(self.rw.call("info", args), {"account": 1})
        self.assertEqual(other.call("info", args), {"account": 2})
        self.assertEqual(args, {"sid": 5})

    def test_call_preserves_explicit_credentials(self) -> None:
        self.api.register("info", {}, sid=5, user_id=0)
        self.api.register("info", {}, sid=5, key="")
        for override in ({"user_id": 0}, {"key": ""}):
            with self.subTest(override=override):
                args = {"sid": 5, **override}
                self.rw.call("info", args)
                self.assertEqual(args, {"sid": 5, **override})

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
