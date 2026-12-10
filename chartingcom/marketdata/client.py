"""AsyncMarketdataClient: the marketdata API's REST operations and streams.

Every REST operation is a read, so every one is retried under the client's RetryPolicy. Requests
carry the API key in the `x-api-key` header, unsigned.
"""

from collections.abc import Sequence
from datetime import datetime
from typing import Any
from urllib.parse import quote

import httpx
from chartingcom.common.auth import ApiKeyAuth
from chartingcom.common.exceptions import RateLimit
from chartingcom.common.retry import RetryPolicy
from chartingcom.common.transport import QueryValue, Transport
from pydantic import BaseModel

from ._generated.models import (
    CandlesResponse,
    CandlesStreamFrame,
    ExchangesResponse,
    SecuritiesResponse,
    SecurityDetailsResponse,
    SessionType,
    TimeframesResponse,
)
from .streams import MarketdataStream, ReconnectPolicy

DEFAULT_BASE_URL = "https://public-api.charting.com"
DEFAULT_TIMEOUT_S = 15.0

# A point in time of a range: an aware datetime, or Unix seconds.
Timestamp = datetime | int

_PREFIX = "/api/v1/marketdata"


class AsyncMarketdataClient:
    """A client of the marketdata API, authenticated with an API key.

    `retry` applies to every REST operation: they are all reads.
    """

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout_s: float = DEFAULT_TIMEOUT_S,
        retry: RetryPolicy = RetryPolicy(),
        http_transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._auth = ApiKeyAuth(api_key)
        self._timeout_s = timeout_s
        self._retry = retry
        self._transport = Transport(self._base_url, self._auth, timeout_s, http_transport)

    @property
    def rate_limit(self) -> RateLimit | None:
        """The quota window of the latest REST response that reported one."""
        return self._transport.rate_limit

    async def aclose(self) -> None:
        await self._transport.aclose()

    async def __aenter__(self) -> "AsyncMarketdataClient":
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def list_exchanges(self) -> ExchangesResponse:
        """The exchanges whose securities the API serves, with the `code` the other operations take."""
        return await self._get("/exchanges", ExchangesResponse)

    async def list_exchange_securities(self, exchange: str) -> SecuritiesResponse:
        """The securities of one exchange, with the `symbol` the other operations take."""
        return await self._get(f"/exchanges/{_segment(exchange)}/securities", SecuritiesResponse)

    async def get_exchange_security(self, exchange: str, symbol: str) -> SecurityDetailsResponse:
        """One security's details: identifiers, type, assets, and its price precision and tick size."""
        path = f"/exchanges/{_segment(exchange)}/securities/{_segment(symbol)}"
        return await self._get(path, SecurityDetailsResponse)

    async def list_timeframes(self) -> TimeframesResponse:
        """The timeframes candles are served in, and the rules of the others the API accepts."""
        return await self._get("/timeframes", TimeframesResponse)

    async def list_candles(
        self,
        exchange: str,
        symbol: str,
        timeframe: str,
        *,
        from_: Timestamp | None = None,
        to: Timestamp | None = None,
        period_s: int | None = None,
        limit: int | None = None,
        session_types: Sequence[SessionType] | None = None,
    ) -> CandlesResponse:
        """The candles of one security in one timeframe. With nothing but these, the last 1000.

        With `from_` the window runs forward from it, to `to`, over `period_s` seconds or `limit`
        candles; without it, it runs backwards from `to` (now by default). `period_s` and `limit`
        exclude each other, and neither goes with both `from_` and `to`."""
        params: dict[str, QueryValue] = {"exchange": exchange, "symbol": symbol, "timeframe": timeframe}
        if from_ is not None:
            params["from"] = _timestamp(from_, "from_")
        if to is not None:
            params["to"] = _timestamp(to, "to")
        if period_s is not None:
            params["period"] = str(period_s)
        if limit is not None:
            params["limit"] = str(limit)
        if session_types:
            params["sessionType"] = [str(session_type) for session_type in session_types]
        return await self._get("/candles", CandlesResponse, params)

    def candles(
        self,
        exchange: str,
        symbol: str,
        timeframe: str,
        *,
        session_types: Sequence[SessionType] | None = None,
        properties: Sequence[str] | None = None,
        throttling_delay_ms: int | None = None,
        reconnect: ReconnectPolicy | None = None,
    ) -> MarketdataStream:
        """The live candles of one security in one timeframe (`async with client.candles(...) as
        stream`): the latest candle, then every update of the forming one.

        `properties` keeps only some of the candle's fields (OPEN, HIGH, LOW, CLOSE, VOLUME,
        SESSION_TYPE); the timestamp is always there. With `reconnect`, a lost stream is reopened
        and a `Reconnected` frame marks the gap."""
        query = {"exchange": exchange, "symbol": symbol, "timeframe": timeframe}
        if session_types:
            query["sessionType"] = ",".join(str(session_type) for session_type in session_types)
        if properties:
            query["properties"] = ",".join(properties)
        if throttling_delay_ms is not None:
            query["throttlingDelay"] = str(throttling_delay_ms)
        return self._stream("/candles/stream", query, CandlesStreamFrame, reconnect)

    async def _get[T: BaseModel](
        self, path: str, response_model: type[T], params: dict[str, QueryValue] | None = None
    ) -> T:
        return await self._transport.request(
            "GET", _PREFIX + path, response_model, params=params, retry=self._retry, command=False
        )

    def _stream(
        self, path: str, query: dict[str, str], frames: Any, reconnect: ReconnectPolicy | None
    ) -> MarketdataStream:
        url = self._base_url.replace("http", "ws", 1) + _PREFIX + path
        return MarketdataStream(url, query, self._auth, frames, reconnect, self._timeout_s)


def _segment(value: str) -> str:
    """`value` as one path segment: a slash in a symbol (BTC/USDT) is percent-encoded."""
    return quote(value, safe="")


def _timestamp(value: Timestamp, name: str) -> str:
    if isinstance(value, datetime):
        if value.tzinfo is None:
            raise ValueError(f"{name}: expected an aware datetime (with tzinfo) or Unix seconds")
        return value.isoformat()
    return str(value)
