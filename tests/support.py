import os
import unittest

from src import rainwaveclient


class RainwaveTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.user_id = int(os.environ["RW_USER_ID"])
        cls.key = os.environ["RW_KEY"]
        cls.rw = rainwaveclient.RainwaveClient(cls.user_id, cls.key)
