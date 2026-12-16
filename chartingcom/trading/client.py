"""AsyncTradingClient: the trading API's REST operations and streams.

Trading commands are asynchronous: their 202 answer means the gateway accepted the command, not
that the exchange ran it. Follow the outcome on the events stream (`order`, `execution`,
`commandError` frames; `commandError.commandId` is the command's `command_id`). Settings (leverage,
position mode, margin mode) are the exception: their 200 means the exchange applied them.
"""

from collections.abc import AsyncIterator, Callable
from datetime import UTC, datetime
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
    Execution,
    ExecutionHistoryResponse,
    OrderDataStreamFrame,
    OrderHistoryResponse,
    OrderState,
    OrderStatus,
    PlaceOrderRequest,
    PlaceOrderResponse,
    SetLeverageRequest,
    SetMarginModeRequest,
    SetPositionModeRequest,
    SettingAppliedResponse,
    Side,
)
from .auth import DEFAULT_RECV_WINDOW_MS, PrivateKey, Signer, now_ms
from .exceptions import RateLimit
from .retry import NO_RETRY, RetryPolicy
from .streams import ReconnectPolicy, TradingStream

DEFAULT_BASE_URL = "https://public-api.charting.com"
DEFAULT_TIMEOUT_S = 15.0
# Rows per history page (`limit`, `page_size`); the gateway serves 50 when none is given.
MIN_HISTORY_PAGE_SIZE = 1
MAX_HISTORY_PAGE_SIZE = 500


class AsyncTradingClient:
    """A client of the trading API, signing every request with the API key's Ed25519 private key:
    an Ed25519PrivateKey, or its unencrypted PKCS#8 PEM text (a private_key.pem file's contents) as a
    str or bytes.

    `retry` applies to the operations that are safe to repeat: the reads (accounts, capabilities,
    history), `place_order` (with the same idempotency key and body) and `cancel_order`. The other
    trading commands and the settings are never retried: their outcome on a lost connection or a 5xx
    is CommandOutcomeUnknownError.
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

    async def set_leverage(self, request: SetLeverageRequest) -> SettingAppliedResponse:
        """Not retried: the exchange refuses a leverage the instrument already has (400), so a retry
        after a lost answer can fail although the first request succeeded."""
        return await self._transport.request(
            "POST",
            "/api/v1/trading/position/set-leverage",
            SettingAppliedResponse,
            body=request,
            retry=NO_RETRY,
            command=True,
        )

    async def set_position_mode(self, request: SetPositionModeRequest) -> SettingAppliedResponse:
        """Not retried, as `set_leverage`: the exchange refuses the mode the account already has."""
        return await self._transport.request(
            "POST",
            "/api/v1/trading/position/switch-mode",
            SettingAppliedResponse,
            body=request,
            retry=NO_RETRY,
            command=True,
        )

    async def set_margin_mode(self, request: SetMarginModeRequest) -> SettingAppliedResponse:
        """Not retried, as `set_leverage`: the exchange refuses the mode the account already has."""
        return await self._transport.request(
            "POST",
            "/api/v1/trading/account/set-margin-mode",
            SettingAppliedResponse,
            body=request,
            retry=NO_RETRY,
            command=True,
        )

    async def get_order_history(
        self,
        account_id: str | None = None,
        connector_code: str | None = None,
        *,
        exchange: str | None = None,
        symbol: str | None = None,
        status: list[OrderStatus] | None = None,
        side: Side | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> OrderHistoryResponse:
        """One page of closed orders, the most recently updated first. The first page names the
        account and the filters; a next page passes only the previous page's `next_cursor` as
        `cursor` (and `limit`). `limit` is 1 to 500 rows (ValueError otherwise), 50 when omitted.
        `iter_order_history` walks every page."""
        query = _history_query(account_id, connector_code, exchange, symbol, start_time, end_time, limit, cursor)
        if status:
            query["status"] = ",".join(value.value for value in status)
        if side is not None:
            query["side"] = side.value
        return await self._transport.request(
            "GET",
            "/api/v1/trading/order/history",
            OrderHistoryResponse,
            params=query,
            retry=self._retry,
            command=False,
        )

    async def get_execution_history(
        self,
        account_id: str | None = None,
        connector_code: str | None = None,
        *,
        exchange: str | None = None,
        symbol: str | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> ExecutionHistoryResponse:
        """One page of executions, the most recent first; paged as `get_order_history`.
        `iter_execution_history` walks every page."""
        return await self._transport.request(
            "GET",
            "/api/v1/trading/execution/history",
            ExecutionHistoryResponse,
            params=_history_query(account_id, connector_code, exchange, symbol, start_time, end_time, limit, cursor),
            retry=self._retry,
            command=False,
        )

    async def iter_order_history(
        self,
        account_id: str,
        connector_code: str,
        *,
        exchange: str | None = None,
        symbol: str | None = None,
        status: list[OrderStatus] | None = None,
        side: Side | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int | None = None,
    ) -> AsyncIterator[OrderState]:
        """Every closed order matching the filters, page after page, until the last page."""
        page = await self.get_order_history(
            account_id,
            connector_code,
            exchange=exchange,
            symbol=symbol,
            status=status,
            side=side,
            start_time=start_time,
            end_time=end_time,
            limit=limit,
        )
        while True:
            for order in page.orders:
                yield order
            if not page.next_cursor:
                return
            page = await self.get_order_history(cursor=page.next_cursor, limit=limit)

    async def iter_execution_history(
        self,
        account_id: str,
        connector_code: str,
        *,
        exchange: str | None = None,
        symbol: str | None = None,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
        limit: int | None = None,
    ) -> AsyncIterator[Execution]:
        """Every execution matching the filters, page after page, until the last page."""
        page = await self.get_execution_history(
            account_id,
            connector_code,
            exchange=exchange,
            symbol=symbol,
            start_time=start_time,
            end_time=end_time,
            limit=limit,
        )
        while True:
            for execution in page.executions:
                yield execution
            if not page.next_cursor:
                return
            page = await self.get_execution_history(cursor=page.next_cursor, limit=limit)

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


def _history_query(
    account_id: str | None,
    connector_code: str | None,
    exchange: str | None,
    symbol: str | None,
    start_time: datetime | None,
    end_time: datetime | None,
    limit: int | None,
    cursor: str | None,
) -> dict[str, str]:
    values = {
        "accountId": account_id,
        "connectorCode": connector_code,
        "exchange": exchange,
        "symbol": symbol,
        "startTime": None if start_time is None else _query_time(start_time),
        "endTime": None if end_time is None else _query_time(end_time),
        "limit": None if limit is None else _page_size(limit),
        "cursor": cursor,
    }
    return {name: value for name, value in values.items() if value is not None}


def _page_size(limit: int) -> str:
    """The contract's bounds of `limit`, checked before a request is sent."""
    if not MIN_HISTORY_PAGE_SIZE <= limit <= MAX_HISTORY_PAGE_SIZE:
        raise ValueError(
            f"a history page holds {MIN_HISTORY_PAGE_SIZE} to {MAX_HISTORY_PAGE_SIZE} rows, got {limit}"
        )
    return str(limit)


def _query_time(moment: datetime) -> str:
    """RFC 3339 in UTC. A naive datetime names no instant, so it is refused rather than guessed."""
    if moment.tzinfo is None:
        raise ValueError("history times must be timezone-aware datetimes")
    return moment.astimezone(UTC).isoformat().replace("+00:00", "Z")
