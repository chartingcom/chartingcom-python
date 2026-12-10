"""The base of the SDKs' WebSocket streams: authenticated handshakes, frames decoded into the
generated models, and optional reconnects that make the gap visible.

A stream delivers what the gateway sends and nothing more: frames sent while the connection was
down are not recovered. Each API states which frames end a stream and whether one may be reopened
(Stream.terminal), and what a frame must satisfy (Stream.check).
"""

import asyncio
import json
import random
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Self
from urllib.parse import urlencode

from pydantic import RootModel
from pydantic import ValidationError as PydanticValidationError
from websockets.asyncio.client import ClientConnection, connect
from websockets.exceptions import ConnectionClosed, InvalidHandshake, InvalidStatus

from .auth import RequestAuth
from .exceptions import StreamError


def _retryable(status_code: int | None) -> bool:
    """Whether another handshake may get past this failure: no HTTP answer at all (None), a rate
    limit or a 5xx, as for REST requests. 400, 401, 403 and 404 fail the same way again."""
    return status_code is None or status_code == 429 or status_code >= 500


@dataclass(frozen=True)
class ReconnectPolicy:
    """Reopen a lost stream up to `max_attempts` times in a row, waiting an exponential backoff
    with full jitter, and at least the `retryAfter` of the terminal frame."""

    max_attempts: int = 10
    base_delay_s: float = 0.5
    max_delay_s: float = 30.0

    def delay_s(self, attempt: int, retry_after_s: int | None) -> float:
        backoff = random.uniform(0, min(self.max_delay_s, self.base_delay_s * 2 ** (attempt - 1)))
        return max(backoff, float(retry_after_s or 0))


@dataclass(frozen=True)
class UnknownFrame:
    """A frame the SDK could not decode: a frame type, a field or an enum value newer than the SDK,
    or a malformed frame. `data` is the frame as received (the parsed JSON when it parses)."""

    data: Any
    error: str


@dataclass(frozen=True)
class Reconnected:
    """The connection was lost and a new one opened. Frames sent in between were not received; what
    the new connection sends first is the API's to say (each stream's documentation)."""

    attempt: int
    reason: str


@dataclass(frozen=True)
class Termination:
    """How a terminal frame ends the connection: `reconnect` when another connection may succeed,
    after at least `retry_after_s`."""

    reason: str
    reconnect: bool
    retry_after_s: int | None = None


@dataclass(frozen=True)
class _Loss:
    reason: str
    retry_after_s: int | None
    reconnect: bool
    after_terminal_frame: bool


class Stream:
    """One stream subscription: an async iterator of frames, used as an async context manager."""

    def __init__(
        self,
        url: str,
        query: dict[str, str],
        auth: RequestAuth,
        frames: type[RootModel[Any]],
        reconnect: ReconnectPolicy | None,
        open_timeout_s: float,
    ) -> None:
        self._url = url
        self._raw_query = urlencode(query)
        self._auth = auth
        self._frames = frames
        self._reconnect = reconnect
        self._open_timeout_s = open_timeout_s
        self._connection: ClientConnection | None = None
        self._loss: _Loss | None = None
        self._closed = False

    def terminal(self, frame: Any) -> Termination | None:
        """How `frame` ends the connection, or None when it does not."""
        return None

    def check(self, frame: Any) -> None:
        """Raises StreamError when `frame` breaks the contract; the stream is closed by then."""

    def reconnected(self) -> None:
        """Resets what check() tracks for a connection, once a new connection is open."""

    async def __aenter__(self) -> Self:
        if self._connection is not None or self._closed:
            raise RuntimeError(f"a {type(self).__name__} is opened once: open another one from the client")
        self._connection = await self._open()
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    def __aiter__(self) -> Self:
        return self

    async def __anext__(self) -> Any:
        while True:
            if self._closed:
                raise StopAsyncIteration
            if self._connection is None:
                return await self._recover()
            try:
                raw = await self._connection.recv()
            except ConnectionClosed as closed:
                await self._lose(_Loss(f"connection closed: {closed}", None, True, False))
                continue
            frame = self._decode(raw)
            self.check(frame)
            termination = None if isinstance(frame, UnknownFrame) else self.terminal(frame)
            if termination is not None:
                loss = _Loss(termination.reason, termination.retry_after_s, termination.reconnect, True)
                await self._lose(loss)
            return frame

    async def wait_for(self, matches: Callable[[Any], bool], timeout_s: float | None = None) -> Any:
        """Reads frames until one matches."""
        async with asyncio.timeout(timeout_s):
            async for frame in self:
                if matches(frame):
                    return frame
        raise StreamError("the stream ended before a matching frame")

    async def aclose(self) -> None:
        self._closed = True
        if self._connection is not None:
            await self._connection.close()
            self._connection = None

    def _fail(self, message: str, code: str | None = None) -> StreamError:
        """Closes the stream for a broken contract; the error to raise."""
        self._closed = True
        return StreamError(message, code)

    async def _open(self) -> ClientConnection:
        url = f"{self._url}?{self._raw_query}"
        headers = self._auth.headers(self._raw_query.encode())
        try:
            return await connect(url, additional_headers=headers, open_timeout=self._open_timeout_s, close_timeout=1)
        except InvalidStatus as refused:
            status = refused.response.status_code
            body = refused.response.body or b""
            try:
                error = json.loads(body)["error"]
                code, message = str(error["code"]), str(error["message"])
            except (ValueError, KeyError, TypeError):
                code, message = "unknown", body.decode(errors="replace")
            raise StreamError(f"handshake refused with {status} {code}: {message}", code, status) from refused
        except (OSError, TimeoutError, InvalidHandshake) as failed:
            # No answer the contract describes: the gateway is unreachable, the handshake timed out
            # or broke. status_code stays None.
            raise StreamError(f"the stream could not be opened: {failed!r}") from failed

    async def _lose(self, loss: _Loss) -> None:
        self._loss = loss
        connection, self._connection = self._connection, None
        if connection is not None:
            await connection.close()

    async def _recover(self) -> Reconnected:
        """Reopens a lost stream, or ends it: quietly after a terminal frame, which said why, or
        with StreamError when the connection was lost without one."""
        loss = self._loss
        assert loss is not None
        if not loss.reconnect or self._reconnect is None:
            self._closed = True
            if loss.after_terminal_frame:
                raise StopAsyncIteration
            raise StreamError(f"the stream was lost: {loss.reason}")
        retry_after_s = loss.retry_after_s
        for attempt in range(1, self._reconnect.max_attempts + 1):
            await asyncio.sleep(self._reconnect.delay_s(attempt, retry_after_s))
            retry_after_s = None
            try:
                self._connection = await self._open()
            except StreamError as failed:
                if not _retryable(failed.status_code):
                    self._closed = True
                    raise
            else:
                self.reconnected()
                self._loss = None
                return Reconnected(attempt, loss.reason)
        self._closed = True
        raise StreamError(f"the stream was lost ({loss.reason}) and could not be reopened")

    def _decode(self, raw: str | bytes) -> Any:
        try:
            return self._frames.model_validate_json(raw).root
        except PydanticValidationError as error:
            try:
                data: Any = json.loads(raw)
            except ValueError:
                data = raw
            return UnknownFrame(data, str(error))
