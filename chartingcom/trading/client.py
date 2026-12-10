"""AsyncTradingClient: the trading API's REST operations and streams.

Trading commands are asynchronous: their 202 answer means the gateway accepted the command, not
that the exchange ran it. Follow the outcome on the events stream (`order`, `execution`,
`commandError` frames; `commandError.commandId` is the command's `command_id`).
"""

from collections.abc import Callable
from typing import Any

import httpx
from chartingcom.common.transport import Transport

from ._generated.models import (
    AcceptedResponse,
    AccountListResponse,
    AddPositionTpSlRequest,
    AddPositionTpSlResponse,
    AmendOrderRequest,
    CancelAllOrdersRequest,
    CancelOrderRequest,
    CloseAllPositionsRequest,
    ClosePositionRequest,
    ConnectorCapabilitiesResponse,
    EventsStreamFrame,
    OrderDataStreamFrame,
    PlaceOrderRequest,
    PlaceOrderResponse,
)
from .auth import DEFAULT_RECV_WINDOW_MS, PrivateKey, Signer, now_ms
from .exceptions import RateLimit
from .retry import NO_RETRY, RetryPolicy
from .streams import ReconnectPolicy, TradingStream

DEFAULT_BASE_URL = "https://public-api.charting.com"
DEFAULT_TIMEOUT_S = 15.0


class AsyncTradingClient:
    """A client of the trading API, signing every request with the API key's Ed25519 private key:
    an Ed25519PrivateKey, or its PEM text ("-----BEGIN PRIVATE KEY-----") as a str or bytes.

    `retry` applies to the operations that are safe to repeat: the two reads, `place_order` (with
    the same idempotency key and body) and `cancel_order`. The other trading commands are never
    retried: their outcome on a lost connection or a 5xx is CommandOutcomeUnknownError.
    """

    def __init__(
        self,
        *,
        api_key: str,
        private_key: PrivateKey,
        base_url: str = DEFAULT_BASE_URL,
        timeout_s: float = DEFAULT_TIMEOUT_S,
        recv_window_ms: int = DEFAULT_RECV_WINDOW_MS,
        retry: RetryPolicy = RetryPolicy(),
        http_transport: httpx.AsyncBaseTransport | None = None,
        clock: Callable[[], int] = now_ms,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._signer = Signer(api_key, private_key, recv_window_ms, clock)
        self._timeout_s = timeout_s
        self._retry = retry
        self._transport = Transport(self._base_url, self._signer, timeout_s, http_transport)

    @property
    def rate_limit(self) -> RateLimit | None:
        """The quota window of the latest REST response that reported one."""
        return self._transport.rate_limit

    async def aclose(self) -> None:
        await self._transport.aclose()

    async def __aenter__(self) -> "AsyncTradingClient":
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def list_accounts(self) -> AccountListResponse:
        return await self._transport.request(
            "GET", "/api/v1/trading/account/list", AccountListResponse, retry=self._retry, command=False
        )

    async def get_connector_capabilities(self, connector_code: str) -> ConnectorCapabilitiesResponse:
        return await self._transport.request(
            "GET",
            "/api/v1/trading/connector/capabilities",
            ConnectorCapabilitiesResponse,
            params={"connectorCode": connector_code},
            retry=self._retry,
            command=False,
        )

    async def place_order(self, request: PlaceOrderRequest, *, idempotency_key: str) -> PlaceOrderResponse:
        """Retried with the same idempotency key and body: a repeat never places a second order."""
        return await self._transport.request(
            "POST",
            "/api/v1/trading/order/create",
            PlaceOrderResponse,
            body=request,
            headers={"Idempotency-Key": idempotency_key},
            retry=self._retry,
            command=True,
        )

    async def amend_order(self, request: AmendOrderRequest) -> AcceptedResponse:
        return await self._transport.request(
            "POST", "/api/v1/trading/order/amend", AcceptedResponse, body=request, retry=NO_RETRY, command=True
        )

    async def cancel_order(self, request: CancelOrderRequest) -> AcceptedResponse:
        """Retried: the API guarantees that a repeated cancel never touches another order."""
        return await self._transport.request(
            "POST", "/api/v1/trading/order/cancel", AcceptedResponse, body=request, retry=self._retry, command=True
        )

    async def cancel_all_orders(self, request: CancelAllOrdersRequest) -> AcceptedResponse:
        return await self._transport.request(
            "POST", "/api/v1/trading/order/cancel-all", AcceptedResponse, body=request, retry=NO_RETRY, command=True
        )

    async def close_position(self, request: ClosePositionRequest) -> AcceptedResponse:
        return await self._transport.request(
            "POST", "/api/v1/trading/position/close", AcceptedResponse, body=request, retry=NO_RETRY, command=True
        )

    async def close_all_positions(self, request: CloseAllPositionsRequest) -> AcceptedResponse:
        return await self._transport.request(
            "POST", "/api/v1/trading/position/close-all", AcceptedResponse, body=request, retry=NO_RETRY, command=True
        )

    async def add_position_tp_sl(self, request: AddPositionTpSlRequest) -> AddPositionTpSlResponse:
        return await self._transport.request(
            "POST",
            "/api/v1/trading/position/add-tpsl",
            AddPositionTpSlResponse,
            body=request,
            retry=NO_RETRY,
            command=True,
        )

    def events(
        self,
        account_id: str,
        connector_code: str,
        labels: list[str] | None = None,
        reconnect: ReconnectPolicy | None = None,
    ) -> TradingStream:
        """The events stream of one connector of the account (`async with client.events(...) as
        stream`). With `reconnect`, a lost stream is reopened and a `Reconnected` frame marks the gap."""
        query = {"accountId": account_id, "connectorCode": connector_code}
        if labels:
            query["label"] = ",".join(labels)
        return self._stream("/api/v1/trading/events/stream", query, EventsStreamFrame, reconnect)

    def order_data(
        self,
        account_id: str,
        connector_code: str,
        exchange: str,
        symbol: str,
        throttling_delay_ms: int | None = None,
        reconnect: ReconnectPolicy | None = None,
    ) -> TradingStream:
        """The order-data stream of one instrument on one connector of the account
        (`async with client.order_data(...) as stream`)."""
        query = {"accountId": account_id, "connectorCode": connector_code, "exchange": exchange, "symbol": symbol}
        if throttling_delay_ms is not None:
            query["throttlingDelay"] = str(throttling_delay_ms)
        return self._stream("/api/v1/trading/order/data/stream", query, OrderDataStreamFrame, reconnect)

    def _stream(
        self, path: str, query: dict[str, str], frames: Any, reconnect: ReconnectPolicy | None
    ) -> TradingStream:
        url = self._base_url.replace("http", "ws", 1) + path
        return TradingStream(url, query, self._signer, frames, reconnect, self._timeout_s)
