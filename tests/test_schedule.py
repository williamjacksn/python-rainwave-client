import datetime as dt

from tests.support import RainwaveTestCase


class TestRainwaveSchedule(RainwaveTestCase):
    def test_id(self) -> None:
        event = self.rw.channels[4].schedule_current
        self.assertIsInstance(event.id, int)

    def test_repr(self) -> None:
        event = self.rw.channels[4].schedule_current
        self.assertTrue(repr(event).startswith("<Rainwave"))

    def test_start(self) -> None:
        event = self.rw.channels[4].schedule_current
        self.assertIsInstance(event.start, dt.datetime)

    def test_start_actual_current(self) -> None:
        event = self.rw.channels[4].schedule_current
        start_actual = event.start_actual
        if start_actual is None:
            self.fail("Current event has no actual start time")
        self.assertIsInstance(start_actual, dt.datetime)
        self.assertGreater(dt.datetime.now(dt.timezone.utc), start_actual)

    def test_start_actual_history(self) -> None:
        event = self.rw.channels[4].schedule_history[0]
        self.assertIsInstance(event.start_actual, dt.datetime)

    def test_start_actual_next(self) -> None:
        event = self.rw.channels[4].schedule_next[0]
        self.assertIsNone(event.start_actual)
