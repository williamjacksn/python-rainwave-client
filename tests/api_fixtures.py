import json
import time
from io import BytesIO
from urllib.parse import parse_qsl
from urllib.request import Request


class FixtureAPI:
    """Return JSON for explicitly registered Rainwave requests."""

    user_id = 42
    key = "offline-test-key"
    base_url = "https://rainwave.cc/api4/"

    def __init__(self) -> None:
        self.responses = {}

    def register(
        self, endpoint: str, response: dict, *, method: str = "POST", **params: object
    ) -> None:
        fields = {"user_id": str(self.user_id), "key": self.key}
        fields.update({key: str(value) for key, value in params.items()})
        route = (method, self.base_url + endpoint, tuple(sorted(fields.items())))
        self.responses[route] = response

    def urlopen(self, request: Request, *, timeout: float | None = None) -> BytesIO:
        data = request.data if request.data is not None else b""
        if not isinstance(data, bytes):
            raise TypeError("Expected a URL-encoded request body in bytes")
        fields = parse_qsl(data.decode(), keep_blank_values=True)
        route = (request.get_method(), request.full_url, tuple(sorted(fields)))
        if route not in self.responses:
            params = [(k, v) for k, v in fields if k not in {"user_id", "key"}]
            raise AssertionError(f"Unexpected {route[0]} {route[1]} with {params!r}")
        return BytesIO(json.dumps(self.responses[route]).encode())


def register_read_responses(api: FixtureAPI) -> None:
    stations = [
        {"id": i, "name": name}
        for i, name in enumerate(
            ("Game", "OCR", "Covers", "Chiptune", "All", "Test"), 1
        )
    ]
    stations[4].update(
        key="all",
        description="Video game music online radio, including remixes and "
        "original soundtracks!  Vote for the songs you want to hear!",
        stream=f"http://allrelays.rainwave.cc/all.mp3?{api.user_id}",
    )
    api.register("stations", {"stations": stations})

    album = {
        "id": 12,
        "name": "Puzzlejuice",
        "cool": False,
        "cool_lowest": 1600000000,
        "rating": 4.5,
        "rating_user": 3.5,
        "rating_complete": True,
    }
    second_album = {"id": 3324, "name": "2"}
    api.register("all_albums", {"all_albums": [album, second_album]}, sid=5)
    album_details = {
        **album,
        "art": "/album_art/5_12",
        "added_on": 1500000000,
        "played_last": 1600000000,
        "genres": [{"id": 1, "name": "Game"}],
        "songs": [{"id": 68}],
        "fave_count": 2,
        "rating_count": 2,
        "rating_histogram": {"4.0": 1, "5.0": 1},
        "rating_rank": 8,
        "request_count": 4,
        "request_rank": 9,
        "vote_count": 10,
    }
    api.register("album", {"album": album_details}, sid=5, id=12)
    api.register("album", {"album": second_album}, sid=5, id=3324)
    api.register("album", {"album_error": {"text": "Unknown album"}}, sid=5, id=999999)

    artists = [
        {
            "id": 288,
            "name": "Stephane Bellanger",
            "all_songs": {"1": {"2": [{"id": 8151}]}},
        },
        {"id": 289, "name": "Big Giant Circles"},
        {"id": 22844, "name": "Shigeru Miyamoto"},
    ]
    api.register("all_artists", {"all_artists": artists}, sid=5)
    for artist in artists:
        api.register("artist", {"artist": artist}, sid=5, id=artist["id"])
    api.register("artist", {"artist": {"text": "Unknown artist"}}, sid=5, id=1)

    song = {
        "id": 68,
        "title": "Sipping Juice",
        "albums": [{"id": 12}],
        "artists": [{"id": 289}],
        "groups": [{"id": 1, "name": "Game"}],
        "sid": 5,
        "origin_sid": 1,
        "length": 203,
        "cool": False,
        "fave": False,
        "url": "https://biggiantcircles.bandcamp.com/album/puzzlejuice-soundtrack",
        "link_text": "Get @ Bandcamp",
        "rating": 4.5,
        "rating_user": 3,
        "rating_count": 2,
        "rating_histogram": {"4.0": 1, "5.0": 1},
        "rating_allowed": True,
        "rating_rank": 7,
        "request_count": 3,
    }
    second_song = {
        "id": 8151,
        "title": "This Treasure",
        "albums": [{"id": 3324}],
        "artists": [{"id": 288}],
    }
    api.register("song", {"song": song}, sid=5, id=68)
    api.register("song", {"song": second_song}, sid=5, id=8151)
    api.register("song", {"song": {"text": "Unknown song"}}, sid=5, id=9999999)

    listeners = [
        {"user_id": 2, "name": "Rob"},
        {
            "user_id": 3,
            "name": "William",
            "rank": "Mister Three",
            "colour": "FF0000",
            "avatar": "https://example.org/avatar.png",
            "losing_requests": 0,
            "losing_votes": 0,
            "mind_changes": 0,
            "total_ratings": 0,
            "total_requests": 0,
            "total_votes": 0,
            "winning_requests": 0,
            "winning_votes": 0,
        },
    ]
    api.register("current_listeners", {"current_listeners": listeners}, sid=5)
    for listener in listeners:
        api.register("listener", {"listener": listener}, sid=5, id=listener["user_id"])
    api.register(
        "listener", {"listener_error": {"text": "Unknown listener"}}, sid=5, id=9999999
    )

    now = int(time.time())
    event = {
        "type": "Election",
        "length": 203,
        "songs": [{**song, "entry_id": 91, "elec_request_user_id": 3}],
    }
    timeline = {
        "sched_current": {
            **event,
            "id": 2,
            "start": now - 30,
            "start_actual": now - 30,
            "end": now + 173,
        },
        "sched_history": [
            {
                **event,
                "id": 1,
                "start": now - 233,
                "start_actual": now - 233,
                "end": now - 30,
            }
        ],
        "sched_next": [
            {
                **event,
                "id": 3,
                "start": now + 173,
                "start_actual": None,
                "end": now + 376,
            }
        ],
        "request_line": [{"song_id": 68, "user_id": 3}],
        "requests": [song, second_song],
    }
    api.register("info", timeline, method="GET", sid=5)
    api.register("sync", timeline, sid=5, resync="true")
    api.register("sync", timeline, sid=5)
