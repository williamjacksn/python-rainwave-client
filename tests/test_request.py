from src import rainwaveclient
from tests.support import RainwaveTestCase


class TestRainwaveRequest(RainwaveTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.rq = self.rw.channels[4].requests[0]

    def test_repr(self) -> None:
        self.urlopen.reset_mock()
        self.assertTrue(repr(self.rq).startswith("<RainwaveRequest "))
        self.urlopen.assert_not_called()

    def test_requester(self) -> None:
        self.assertIsInstance(self.rq.requester.name, str)


class TestRainwaveUserRequest(RainwaveTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.chan = self.rw.channels[4]

    def test_repr(self) -> None:
        urq = self.chan.user_requests
        self.urlopen.reset_mock()
        self.assertTrue(repr(urq[0]).startswith("<RainwaveUserRequest"))
        self.urlopen.assert_not_called()

    def test_urq_len(self) -> None:
        urq = self.chan.user_requests
        self.assertEqual(len(urq), 2)

    def test_urq_reorder(self) -> None:
        urq = self.chan.user_requests
        self.assertRaises(rainwaveclient.RainwaveException, urq.reorder, [99])
        self.assertRaises(rainwaveclient.RainwaveException, urq.reorder, [98, 99])
        self.api.register(
            "order_requests",
            {
                "order_requests_result": {"success": True},
                "requests": [
                    {"id": 8151, "albums": [{"id": 3324}]},
                    {"id": 68, "albums": [{"id": 12}]},
                ],
            },
            sid=5,
            order="8151,68",
        )
        urq.reorder([1, 0])
        self.assertEqual([song.id for song in self.chan.user_requests], [8151, 68])
