from unittest.mock import patch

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

    def test_invalid_order_leaves_queue_and_cache_intact(self) -> None:
        urq = self.chan.user_requests
        self.urlopen.reset_mock()
        for order in ([99], [98, 99], [0, 0, 1]):
            with (
                self.subTest(order=order),
                self.assertRaises(rainwaveclient.RainwaveException),
            ):
                urq.reorder(order)
        self.urlopen.assert_not_called()
        self.assertEqual([song.id for song in urq], [68, 8151])
        self.assertEqual(self.chan.user_requests, urq)

    def test_clear_updates_queue_and_cache(self) -> None:
        urq = self.chan.user_requests
        self.api.register("clear_requests", {"requests": []}, sid=5)
        urq.clear()
        self.assertEqual(urq, [])
        self.assertEqual(self.chan.user_requests, [])

    def test_clear_error_preserves_queue_and_cache(self) -> None:
        urq = self.chan.user_requests
        before = list(urq)
        self.api.register(
            "clear_requests", {"error": {"text": "Login required"}}, sid=5
        )
        with self.assertRaisesRegex(rainwaveclient.RainwaveException, "Login required"):
            urq.clear()
        self.assertEqual(urq, before)
        self.assertEqual(self.chan.user_requests, before)

    def test_reorder_updates_queue_and_cache(self) -> None:
        urq = self.chan.user_requests
        original = list(urq)
        for order, expected in (("8151,68", original[::-1]), ("68,8151", original)):
            self.api.register(
                "order_requests",
                {"order_requests_result": {"success": True}, "requests": expected},
                sid=5,
                order=order,
            )
            self.urlopen.reset_mock()
            urq.reorder([1, 0])
            self.urlopen.assert_called_once()
            self.assertEqual(urq, expected)
            self.assertEqual(self.chan.user_requests, expected)

    def test_reorder_uses_server_queue_if_membership_changed(self) -> None:
        urq = self.chan.user_requests
        replacement = {**urq[0], "id": 93, "title": "New request"}
        self.api.register(
            "order_requests",
            {
                "order_requests_result": {"success": True},
                "requests": [replacement, urq[1]],
            },
            sid=5,
            order="8151,68",
        )
        urq.reorder([1, 0])
        self.assertEqual([song.id for song in urq], [93, 8151])
        self.assertEqual(self.chan.user_requests, urq)

    def test_reorder_error_preserves_queue_and_cache(self) -> None:
        urq = self.chan.user_requests
        before = list(urq)
        self.api.register(
            "order_requests",
            {"order_requests_result": {"success": False, "text": "Invalid order"}},
            sid=5,
            order="8151,68",
        )
        with self.assertRaisesRegex(rainwaveclient.RainwaveException, "Invalid order"):
            urq.reorder([1, 0])
        self.assertEqual(urq, before)
        self.assertEqual(self.chan.user_requests, before)

    def test_transport_error_preserves_queue_and_cache(self) -> None:
        urq = self.chan.user_requests
        before = list(urq)
        for operation in (urq.clear, lambda: urq.reorder([1, 0])):
            with self.subTest(operation=operation):
                with (
                    patch.object(self.rw, "call", side_effect=TimeoutError),
                    self.assertRaises(TimeoutError),
                ):
                    operation()
                self.assertEqual(urq, before)
                self.assertEqual(self.chan.user_requests, before)

    def test_album_lookup_error_preserves_queue_and_cache(self) -> None:
        urq = self.chan.user_requests
        before = list(urq)
        self.api.register(
            "order_requests",
            {
                "order_requests_result": {"success": True},
                "requests": [urq[1], {"id": 93, "albums": [{"id": 999999}]}],
            },
            sid=5,
            order="8151,68",
        )
        with self.assertRaisesRegex(IndexError, "Unknown album"):
            urq.reorder([1, 0])
        self.assertEqual(urq, before)
        self.assertEqual(self.chan.user_requests, before)
