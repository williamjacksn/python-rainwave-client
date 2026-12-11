"""Read-only smoke tests invoked explicitly with python -m unittest tests.live_api."""

import os
import unittest

from src import rainwaveclient


class TestLiveAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not os.environ.get("RW_USER_ID") or not os.environ.get("RW_KEY"):
            raise RuntimeError("Set RW_USER_ID and RW_KEY to run the live API tests")
        cls.client = rainwaveclient.RainwaveClient(
            int(os.environ["RW_USER_ID"]), os.environ["RW_KEY"]
        )

    def test_stations(self) -> None:
        channels = self.client.channels
        self.assertGreater(len(channels), 0)
        for channel in channels:
            with self.subTest(station=channel.id):
                self.assertIsInstance(channel.id, int)
                self.assertTrue(channel.name)

    def test_current_schedule(self) -> None:
        event = self.client.channels[0].schedule_current
        self.assertIsInstance(event.id, int)
        self.assertTrue(event.songs[0].title)
