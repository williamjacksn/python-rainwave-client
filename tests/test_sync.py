import threading
from io import BytesIO
from unittest.mock import patch
from urllib.error import URLError
from urllib.request import Request

from src.rainwaveclient.channel import post_sync, pre_sync
from tests.support import RainwaveTestCase


class TestSyncLifecycle(RainwaveTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.channel = self.rw.channels[4]
        self.addCleanup(self.channel.stop_sync)
        self.urlopen.reset_mock()

    def test_stop_before_worker_enters_poll_loop(self) -> None:
        entered = threading.Event()
        poll = self.channel._do_sync_thread

        def delayed_worker(stop: threading.Event) -> None:
            entered.set()
            stop.wait(timeout=2)
            poll(stop)

        with patch.object(self.channel, "_do_sync_thread", delayed_worker):
            self.channel.start_sync()
            worker = self.channel._sync_thread
            if worker is None:
                self.fail("Worker did not start")
            self.assertTrue(entered.wait(timeout=2))
            self.channel.stop_sync()
            self.assertFalse(worker.is_alive())
        self.urlopen.assert_not_called()

    def test_pre_sync_callback_can_stop_before_request(self) -> None:
        stopped = threading.Event()

        def stop_from_worker(*args: object) -> None:
            self.channel.stop_sync()
            stopped.set()

        with patch.object(pre_sync, "send", side_effect=stop_from_worker):
            self.channel.start_sync()
            self.assertTrue(stopped.wait(timeout=2))
            self.channel.stop_sync()
        self.urlopen.assert_not_called()

    def test_restart_waits_for_in_flight_request_and_discards_its_result(self) -> None:
        in_flight = threading.Event()
        release = threading.Event()
        published = threading.Event()
        publishers = []

        def long_poll(request: Request, *, timeout: float) -> BytesIO:
            if not in_flight.is_set():
                in_flight.set()
                release.wait(timeout=5)
            return self.api.urlopen(request)

        def on_publish(*args: object, **kwargs: object) -> None:
            publishers.append(threading.current_thread())
            self.channel.stop_sync()
            published.set()

        self.urlopen.side_effect = long_poll
        with patch.object(post_sync, "send", side_effect=on_publish):
            self.channel.start_sync()
            original = self.channel._sync_thread
            cancel = self.channel._sync_stop
            self.assertTrue(in_flight.wait(timeout=2))
            restart = threading.Thread(target=self.channel.start_sync, daemon=True)
            restart.start()
            try:
                self.assertTrue(cancel.wait(timeout=2))
                self.assertIs(self.channel._sync_thread, original)
                self.assertTrue(restart.is_alive())
                self.urlopen.assert_called_once()
            finally:
                release.set()
                restart.join(timeout=2)
            self.assertFalse(restart.is_alive())
            self.assertTrue(published.wait(timeout=2))
            replacement = self.channel._sync_thread
            self.channel.stop_sync()

        self.assertIsNot(replacement, original)
        self.assertEqual(publishers, [replacement])
        self.assertEqual(self.urlopen.call_count, 2)
        for call in self.urlopen.call_args_list:
            self.assertIn(b"resync=true", call.args[0].data)

    def test_idle_poll_timeouts_retry_until_stopped(self) -> None:
        published = threading.Event()
        self.urlopen.side_effect = [
            TimeoutError(),
            URLError(TimeoutError()),
            BytesIO(
                b'{"sched_current": {}, "sched_next": [], "sched_history": [],'
                b'"request_line": [], "requests": []}'
            ),
        ]

        def stop_after_response(*args: object, **kwargs: object) -> None:
            self.channel.stop_sync()
            published.set()

        with patch.object(post_sync, "send", side_effect=stop_after_response):
            self.channel.start_sync()
            self.assertTrue(published.wait(timeout=2))
            self.channel.stop_sync()
        self.assertEqual(self.urlopen.call_count, 3)
        for call in self.urlopen.call_args_list:
            self.assertGreater(call.kwargs["timeout"], 0)
