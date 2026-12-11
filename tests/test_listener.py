from tests.support import RainwaveTestCase


class TestRainwaveListener(RainwaveTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.listener = cls.rw.channels[4].get_listener_by_id(3)

    def test_avatar(self) -> None:
        _avatar = "https://cdn.discordapp.com/avatars/137745037898416129/8ce1eddfcb8cf8ba0e5e22b920d3d8af.png?size=320"
        self.assertEqual(self.listener.avatar, _avatar)

    def test_color(self) -> None:
        self.assertEqual(self.listener.color, "FF0000")

    def test_colour(self) -> None:
        self.assertEqual(self.listener.colour, "FF0000")

    def test_id(self) -> None:
        self.assertEqual(self.listener.id, 3)

    def test_losing_requests(self) -> None:
        self.assertEqual(self.listener.losing_requests, 0)

    def test_losing_votes(self) -> None:
        self.assertEqual(self.listener.losing_votes, 0)

    def test_mind_changes(self) -> None:
        self.assertEqual(self.listener.mind_changes, 0)

    def test_name(self) -> None:
        self.assertEqual(self.listener.name, "William")

    def test_rank(self) -> None:
        self.assertEqual(self.listener.rank, "Mister Three")

    def test_repr(self) -> None:
        self.assertEqual(repr(self.listener), "<RainwaveListener [William]>")

    def test_str(self) -> None:
        self.assertEqual(str(self.listener), "William")

    def test_total_ratings(self) -> None:
        self.assertEqual(self.listener.total_ratings, 0)

    def test_total_requests(self) -> None:
        self.assertEqual(self.listener.total_requests, 0)

    def test_total_votes(self) -> None:
        self.assertEqual(self.listener.total_votes, 0)

    def test_user_id(self) -> None:
        self.assertEqual(self.listener.user_id, 3)

    def test_winning_requests(self) -> None:
        self.assertEqual(self.listener.winning_requests, 0)

    def test_winning_votes(self) -> None:
        self.assertEqual(self.listener.winning_votes, 0)
