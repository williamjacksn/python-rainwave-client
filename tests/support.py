import unittest
from unittest.mock import patch

from src import rainwaveclient
from tests.api_fixtures import FixtureAPI, register_read_responses


class RainwaveTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.api = FixtureAPI()
        register_read_responses(self.api)
        opener = patch(
            "src.rainwaveclient.client.urlopen", side_effect=self.api.urlopen
        )
        self.urlopen = opener.start()
        self.addCleanup(opener.stop)
        self.user_id = self.api.user_id
        self.key = self.api.key
        self.rw = rainwaveclient.RainwaveClient(self.user_id, self.key)
