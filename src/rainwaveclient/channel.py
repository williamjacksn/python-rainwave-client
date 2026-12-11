import datetime as dt
import logging
import threading
import typing
from urllib.error import URLError

from .album import RainwaveAlbum
from .artist import RainwaveArtist
from .dispatch import Signal
from .exceptions import RainwaveException
from .listener import RainwaveListener
from .request import RainwaveRequest, RainwaveUserRequest, RainwaveUserRequestQueue
from .schedule import RainwaveElection, RainwaveOneTimePlay
from .song import RainwaveSong

if typing.TYPE_CHECKING:
    from . import RainwaveClient


pre_sync = Signal()
post_sync = Signal()

log = logging.getLogger(__name__)

_SYNC_TIMEOUT = 90.0


class RainwaveChannel(dict):
    """A :class:`RainwaveChannel` object represents one channel on the Rainwave
    network.

    .. note::

        You should not instantiate an object of this class directly, but rather
        obtain one from :attr:`RainwaveClient.channels`.
    """

    def __init__(self, client: "RainwaveClient", raw_info: dict) -> None:
        self._client = client
        try:
            super().__init__(raw_info)
        except ValueError:
            raise RainwaveException(f"Cannot create channel from raw_info {raw_info!r}")
        self._sync_lock = threading.Lock()
        self._sync_stop = threading.Event()
        self._sync_thread: threading.Thread | None = None

        self._albums: list[RainwaveAlbum] | None = None
        self._artists: list[RainwaveArtist] | None = None

        self._sched_current = {}
        self._sched_next = []
        self._sched_history = []
        self._sched_lock = threading.Lock()

        self._raw_requests = []
        self._raw_user_requests = []
        self._requests_lock = threading.Lock()

    def __repr__(self) -> str:
        return f"<RainwaveChannel [{self.name}]>"

    def __str__(self) -> str:
        return f"{self.name}: {self.description}"

    def _do_async_get(self) -> None:
        if not self._stale():
            return
        d = self.client.call("info", {"sid": self.id}, method="GET")
        self._update_timeline(d)
        post_sync.send(self)

    def _update_timeline(self, response: dict) -> None:
        current = response["sched_current"]
        upcoming = response["sched_next"]
        history = response["sched_history"]
        requests = response["request_line"]
        user_requests = response["requests"]
        with self._sched_lock:
            self._sched_current = current
            self._sched_next = upcoming
            self._sched_history = history
        with self._requests_lock:
            self._raw_requests = requests
            self._raw_user_requests = user_requests

    def _do_sync_thread(self, stop: threading.Event) -> None:
        while not stop.is_set():
            pre_sync.send(self)
            if stop.is_set():
                return
            args = {"sid": self.id}
            if not self._sched_current:
                args["resync"] = "true"
            try:
                d = self.client.call("sync", args, timeout=_SYNC_TIMEOUT)
            except TimeoutError:
                continue
            except URLError as exc:
                if isinstance(exc.reason, TimeoutError):
                    continue
                raise
            if stop.is_set():
                return
            missing_data = False
            for key in ["sched_current", "sched_next", "sched_history"]:
                if key not in d:
                    missing_data = True
                    log.error(f"Missing {key} data in API response")
            if missing_data:
                continue
            self._update_timeline(d)
            post_sync.send(self, channel=self)

    def _get_listener_raw_info(self, listener_id: int) -> dict:
        args = {"id": listener_id, "sid": self.id}
        d = self.client.call("listener", args)
        if "listener" in d:
            return d["listener"]
        err = f"There is no listener with id: {listener_id}"
        raise IndexError(err)

    def _new_schedule(
        self, raw_schedule: dict
    ) -> RainwaveElection | RainwaveOneTimePlay:
        event_type = raw_schedule.get("type")
        if event_type == "Election":
            return RainwaveElection(self, raw_schedule)
        if event_type == "OneUp":
            return RainwaveOneTimePlay(self, raw_schedule)
        raise RainwaveException(f"Unknown schedule type {event_type!r}")

    def _stale(self) -> bool:
        """Return True if timeline information (:attr:`schedule_current`,
        :attr:`schedule_next`, and :attr:`schedule_history`) is missing or out
        of date."""

        if len(self._sched_next) < 1:
            return True
        now = dt.datetime.now(dt.timezone.utc)
        ts = self._sched_current["end"]
        ts = dt.datetime.fromtimestamp(ts, dt.timezone.utc)
        return now > ts

    @property
    def albums(self) -> list["RainwaveAlbum"]:
        """A list of :class:`RainwaveAlbum` objects in the playlist of the
        channel."""

        if self._albums is None:
            response = self.client.call("all_albums", {"sid": self.id})
            raw_albums = response.get("all_albums")
            if not isinstance(raw_albums, list):
                raise RainwaveException("Expected a list of albums from all_albums")
            self._albums = [RainwaveAlbum(self, album) for album in raw_albums]
        return self._albums

    @property
    def artists(self) -> list["RainwaveArtist"]:
        """A list of :class:`RainwaveArtist` objects in the playlist of the
        channel."""

        if self._artists is None:
            response = self.client.call("all_artists", {"sid": self.id})
            raw_artists = response.get("all_artists")
            if not isinstance(raw_artists, list):
                raise RainwaveException("Expected a list of artists from all_artists")
            self._artists = [RainwaveArtist(self, artist) for artist in raw_artists]
        return self._artists

    def clear_rating(self, song_id: int) -> dict:
        args = {"sid": self.id, "song_id": song_id}
        return self.client.call("clear_rating", args)

    @property
    def client(self) -> "RainwaveClient":
        """The :class:`RainwaveClient` object that the channel belongs to."""
        return self._client

    def delete_request(self, song_id: int) -> dict:
        args = {"song_id": song_id, "sid": self.id}
        d = self.client.call("delete_request", args)
        if d["delete_request_result"]["success"]:
            with self._requests_lock:
                self._raw_user_requests = d["requests"]
            return d
        else:
            raise RainwaveException(d["delete_request_result"]["text"])

    @property
    def description(self) -> str:
        """A description of the channel."""
        return self["description"]

    def fave_album(self, album_id: int, fave: bool) -> dict:
        args = {"album_id": album_id, "fave": str(fave).lower(), "sid": self.id}
        return self.client.call("fave_album", args)

    def fave_song(self, song_id: int, fave: bool) -> dict:
        args = {"song_id": song_id, "fave": str(fave).lower()}
        return self.client.call("fave_song", args)

    def get_album_by_id(self, album_id: int) -> "RainwaveAlbum":
        """Return a :class:`RainwaveAlbum` for the given album ID. Raise an
        :exc:`IndexError` if there is no album with the given ID in the
        playlist of the channel.

        :param album_id: the ID of the desired album.
        :type album_id: int
        """

        args = {"sid": self.id, "id": album_id}
        d = self.client.call("album", args)
        if "album_error" in d:
            raise IndexError(d["album_error"]["text"])
        album_data = d["album"]
        if "text" in album_data:
            raise IndexError(album_data["text"])
        return RainwaveAlbum(self, album_data)

    def get_album_by_name(self, name: str) -> "RainwaveAlbum":
        """Return a :class:`RainwaveAlbum` for the given album name. Raise an
        :exc:`IndexError` if there is no album with the given name in the
        playlist of the channel.

        :param name: the name of the desired album.
        :type name: str
        """

        for alb in self.albums:
            if alb.name == name:
                return alb
        error = f"Channel does not contain album with name: {name}"
        raise IndexError(error)

    def get_artist_by_id(self, artist_id: int) -> "RainwaveArtist":
        """Return a :class:`RainwaveArtist` for the given artist ID. Raise an
        :exc:`IndexError` if there is no artist with the given ID in the
        playlist of the channel.

        :param artist_id: the ID of the desired artist.
        :type artist_id: int
        """

        args = {"sid": self.id, "id": artist_id}
        d = self.client.call("artist", args)
        if "id" in d["artist"]:
            return RainwaveArtist(self, d["artist"])
        err = f"Channel does not contain artist with id: {artist_id}"
        raise IndexError(err)

    def get_listener_by_id(self, listener_id: int) -> "RainwaveListener":
        """Return a :class:`RainwaveListener` for the given listener ID. Raise
        an :exc:`IndexError` if there is no listener with the given ID.

        :param listener_id: the ID of the desired listener.
        :type listener_id: int
        """

        raw_listener = self._get_listener_raw_info(listener_id)
        return RainwaveListener(self, raw_listener)

    def get_listener_by_name(self, name: str) -> "RainwaveListener":
        """Return a :class:`RainwaveListener` for the given listener name. Raise
        an :exc:`IndexError` if there is no listener with the given name
        currently listening to the channel.

        :param name: the name of the desired listener.
        :type name: str
        """

        for _listener in self.listeners:
            if _listener.name == name:
                return _listener
        err = f"No current listener named {name}"
        raise IndexError(err)

    def get_song_by_id(self, song_id: int) -> "RainwaveSong":
        """Return a :class:`RainwaveSong` for the given song ID. Raise an
        :exc:`IndexError` if there is no song with the given ID in the playlist
        of the channel.

        :param song_id: the ID of the desired song.
        :type song_id: int
        """

        song = self._get_song_data(song_id)
        album = self.get_album_by_id(song["albums"][0]["id"])
        return RainwaveSong(album, song)

    def _get_song_data(self, song_id: int) -> dict:
        song = self.client.call("song", {"sid": self.id, "id": song_id})["song"]
        if song.get("albums"):
            return song
        err = f"Channel does not contain song with id: {song_id}"
        raise IndexError(err)

    @property
    def id(self) -> int:
        """The ID of the channel."""
        return self["id"]

    @property
    def key(self) -> str:
        """The channel key, a short string that identifies the channel."""
        return self["key"]

    @property
    def listeners(self) -> list["RainwaveListener"]:
        """A list of :class:`RainwaveListener` objects listening to the channel."""
        d = self.client.call("current_listeners", {"sid": self.id})
        return [RainwaveListener(self, x) for x in d["current_listeners"]]

    @property
    def name(self) -> str:
        """The name of the channel."""
        return self["name"]

    @property
    def ogg_stream(self) -> str:
        """The URL of the OGG stream for the channel. See also
        :attr:`mp3_stream`."""
        return self.mp3_stream.replace(".mp3", ".ogg")

    def rate(self, song_id: int, rating: float) -> dict:
        args = {"sid": self.id, "song_id": song_id, "rating": rating}
        return self.client.call("rate", args)

    def reorder_requests(
        self, order: list[int] | str, *, _queue: RainwaveUserRequestQueue | None = None
    ) -> dict:
        args = {"sid": self.id, "order": order}
        return self._change_user_requests("order_requests", args, _queue)

    def request_song(self, song_id: int) -> dict:
        args = {"song_id": song_id, "sid": self.id}
        d = self.client.call("request", args)
        if d["request_result"]["success"]:
            with self._requests_lock:
                self._raw_user_requests = d["requests"]
            return d
        else:
            raise RainwaveException(d["request_result"]["text"])

    def clear_requests(self, *, _queue: RainwaveUserRequestQueue | None = None) -> dict:
        return self._change_user_requests("clear_requests", {"sid": self.id}, _queue)

    def _change_user_requests(
        self, endpoint: str, args: dict, queue: RainwaveUserRequestQueue | None
    ) -> dict:
        response = self.client.call(endpoint, args)
        if "error" in response:
            raise RainwaveException(response["error"]["text"])
        result_key = f"{endpoint}_result"
        if endpoint == "order_requests" or result_key in response:
            result = response[result_key]
            if not result["success"]:
                raise RainwaveException(result["text"])
        raw_requests = response.get("requests")
        if not isinstance(raw_requests, list):
            raise RainwaveException(f"Expected a list of requests from {endpoint}")

        updated = []
        if queue is not None:
            albums = {request.album.id: request.album for request in queue}
            updated = self._user_request_objects(raw_requests, albums)
        with self._requests_lock:
            if queue is not None:
                queue[:] = updated
            self._raw_user_requests = raw_requests
        return response

    @property
    def requests(self) -> list["RainwaveRequest"]:
        """A list of :class:`RainwaveRequest` objects in the request line of
        the channel."""
        if self._stale():
            self._do_async_get()
        rqs = []
        with self._requests_lock:
            for raw_request in self._raw_requests:
                if raw_request.get("song_id") is None:
                    continue
                _song = self.get_song_by_id(raw_request["song_id"])
                _requester = self.get_listener_by_id(raw_request["user_id"])
                rq = RainwaveRequest.request_from_song(_song, _requester)
                rqs.append(rq)
        return rqs

    @property
    def schedule_current(self) -> RainwaveElection | RainwaveOneTimePlay:
        """The current :class:`RainwaveSchedule` for the channel."""
        if self._stale():
            self._do_async_get()
        with self._sched_lock:
            sched_current = self._new_schedule(self._sched_current)
        return sched_current

    @property
    def schedule_history(self) -> list[RainwaveElection | RainwaveOneTimePlay]:
        """A list of the past :class:`RainwaveSchedule` objects for the channel. The
        events are sorted reverse-chronologically: the first event in the list was the
        most recent event."""
        if self._stale():
            self._do_async_get()
        sched_history = []
        with self._sched_lock:
            sched_history.extend([self._new_schedule(x) for x in self._sched_history])
        return sched_history

    @property
    def schedule_next(self) -> list[RainwaveElection | RainwaveOneTimePlay]:
        """A list of the next :class:`RainwaveSchedule` objects for the channel. The
        events are sorted chronologically: the first event in the list will happen
        soonest."""
        if self._stale():
            self._do_async_get()
        sched_next = []
        with self._sched_lock:
            sched_next.extend([self._new_schedule(x) for x in self._sched_next])
        return sched_next

    def start_sync(self) -> None:
        """Start syncing, waiting for any previous worker to exit first.

        A call from this channel's own sync callback is a no-op.
        """
        while True:
            with self._sync_lock:
                worker = self._sync_thread
                if worker is None or not worker.is_alive():
                    stop = threading.Event()
                    worker = threading.Thread(
                        target=self._do_sync_thread, args=(stop,), daemon=True
                    )
                    worker.start()
                    self._sync_thread = worker
                    self._sync_stop = stop
                    return
                if worker is threading.current_thread():
                    return
                self._sync_stop.set()
            worker.join()

    def stop_sync(self) -> None:
        """Stop syncing and wait for the worker's current request or callback.

        Sync requests use a 90-second socket timeout. A callback on the worker
        itself can request a stop and return normally.
        """
        with self._sync_lock:
            worker = self._sync_thread
            if worker is None:
                return
            self._sync_stop.set()
        if worker is not threading.current_thread():
            worker.join()
            with self._sync_lock:
                if self._sync_thread is worker:
                    self._sync_thread = None

    @property
    def mp3_stream(self) -> str:
        """The URL of the MP3 stream for the channel. See also
        :attr:`ogg_stream`."""
        return self["stream"]

    @property
    def url(self) -> str:
        """The URL of the web interface for the channel."""
        return f"https://rainwave.cc/{self.key}/"

    @property
    def user_requests(self) -> "RainwaveUserRequestQueue":
        """A :class:`RainwaveUserRequestQueue` of :class:`RainwaveUserRequest`
        objects in the listener's personal request queue."""
        if self._stale():
            self._do_async_get()
        rqs = RainwaveUserRequestQueue(self)
        with self._requests_lock:
            raw_requests = self._raw_user_requests
        rqs.extend(self._user_request_objects(raw_requests, {}))
        return rqs

    def _user_request_objects(
        self, raw_requests: list[dict], albums: dict[int, RainwaveAlbum]
    ) -> list[RainwaveUserRequest]:
        requests = []
        for raw_request in raw_requests:
            album_id = raw_request["albums"][0]["id"]
            if album_id not in albums:
                albums[album_id] = self.get_album_by_id(album_id)
            requests.append(RainwaveUserRequest(albums[album_id], raw_request))
        return requests

    def vote(self, entry_id: int) -> dict:
        args = {"entry_id": entry_id, "sid": self.id}
        return self.client.call("vote", args)
