import random
import sys
import unittest

from src import rainwaveclient
from tests.support import RainwaveTestCase


@unittest.skip("These tests are unstable")
class TestRainwaveRequest(RainwaveTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.rq = cls.rw.channels[4].requests[0]

    def test_repr(self) -> None:
        self.assertTrue(repr(self.rq).startswith("<RainwaveRequest "))

    def test_requester(self) -> None:
        self.assertIsInstance(self.rq.requester.name, str)


@unittest.skip("These tests are unstable")
class TestRainwaveUserRequest(RainwaveTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.chan = cls.rw.channels[4]
        album = cls.chan.albums[sys.version_info.minor]
        cls.song = album.songs[0]
        in_urq = False
        for ur in cls.chan.user_requests:
            if ur.id == cls.song.id:
                in_urq = True
        if not in_urq:
            cls.song.request()

    @classmethod
    def tearDownClass(cls) -> None:
        for ur in cls.chan.user_requests:
            if ur.id == cls.song.id:
                ur.delete()

    def test_repr(self) -> None:
        urq = self.chan.user_requests
        self.assertTrue(repr(urq[0]).startswith("<RainwaveUserRequest"))

    def test_urq_len(self) -> None:
        urq = self.chan.user_requests
        self.assertTrue(len(urq) > 0)

    def test_urq_reorder(self) -> None:
        urq = self.chan.user_requests
        if len(urq) < 1:
            self.skipTest("Nothing in the user request queue")
        self.assertRaises(rainwaveclient.RainwaveException, urq.reorder, [99])
        self.assertRaises(rainwaveclient.RainwaveException, urq.reorder, [98, 99])
        indices = list(range(len(urq)))
        random.shuffle(indices)
        urq.reorder(indices)
