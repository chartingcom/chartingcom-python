"""The trading API's WebSocket streams: signed handshakes, frames decoded into the generated models,
sequence checks, and optional reconnects that make the gap visible.

The stream delivers what the gateway sends and nothing more: a reconnect opens a new subscription
whose snapshot replaces the account state, and frames sent while the connection was down (fills,
command outcomes) are not recovered. After a `Reconnected`, the next frame is the new connection's
`snapshot` and `seq` restarts at 1.
"""

from typing import Any

from chartingcom.common.streams import ReconnectPolicy, Reconnected, Stream, Termination, UnknownFrame

from ._generated.models import ErrorFrame

__all__ = ["ReconnectPolicy", "Reconnected", "TradingStream", "UnknownFrame"]


class TradingStream(Stream):
    """One stream subscription: an async iterator of frames, used as an async context manager.

    A terminal `error` frame is reopened only when it carries `retryAfter`; data frames are numbered
    1, 2, 3... within a connection, and a gap is a StreamError."""

    _last_seq = 0

    def terminal(self, frame: Any) -> Termination | None:
        if not isinstance(frame, ErrorFrame):
            return None
        retry_after = frame.error.retry_after
        return Termination(f"{frame.error.code}: {frame.error.message}", retry_after is not None, retry_after)

    def check(self, frame: Any) -> None:
        if isinstance(frame, UnknownFrame):
            seq = frame.data.get("seq") if isinstance(frame.data, dict) else None
        else:
            seq = getattr(frame, "seq", None)
        if not isinstance(seq, int):
            return
        if seq != self._last_seq + 1:
            raise self._fail(f"frame seq {seq} after {self._last_seq}: frames were lost", "sequence_gap")
        self._last_seq = seq

    def reconnected(self) -> None:
        self._last_seq = 0
