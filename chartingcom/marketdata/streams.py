"""The marketdata API's WebSocket streams: handshakes with the API key, frames decoded into the
generated models, and optional reconnects that make the gap visible.

A stream delivers what the gateway sends and nothing more: updates sent while the connection was
down are not recovered. After a `Reconnected`, the new connection starts over as a new
subscription does (the candle stream replays the latest candle first).
"""

from typing import Any

from chartingcom.common.streams import ReconnectPolicy, Reconnected, Stream, Termination, UnknownFrame

from ._generated.models import CandleErrorFrame, Code, FootprintErrorFrame, OrderBookErrorFrame

__all__ = ["MarketdataStream", "ReconnectPolicy", "Reconnected", "UnknownFrame"]

# Terminal error codes another connection may get past: the gateway or an upstream was unavailable,
# slow or failed. The others (not_found, permission_denied, rate_limited, ...) would end the new
# connection the same way.
TRANSIENT_ERROR_CODES = frozenset({Code.CANCELED, Code.DEADLINE_EXCEEDED, Code.UNAVAILABLE, Code.UPSTREAM_ERROR})

_ERROR_FRAMES = (CandleErrorFrame, FootprintErrorFrame, OrderBookErrorFrame)


class MarketdataStream(Stream):
    """One stream subscription: an async iterator of frames, used as an async context manager.

    A terminal `error` frame ends the connection; with a ReconnectPolicy, the stream is reopened
    after a transient one (TRANSIENT_ERROR_CODES) and after a connection closed without one."""

    def terminal(self, frame: Any) -> Termination | None:
        if not isinstance(frame, _ERROR_FRAMES):
            return None
        code = frame.error.code
        return Termination(f"{code}: {frame.error.message}", code in TRANSIENT_ERROR_CODES)
