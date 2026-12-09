"""Keeps the open orders and positions of your first account up to date across disconnects.

Frames sent while the connection is down are lost, so state is never patched across a gap:
- the stream reconnects on its own (`reconnect=`) and marks the gap with `Reconnected`;
- each connection starts with a `snapshot`, which replaces the whole state;
- a `warning` frame says account data may have been missed while the connection stays up: reopen
  the stream to get a fresh snapshot.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_recover_after_disconnect.py
"""

import asyncio
import os
from decimal import Decimal

from chartingcom.trading import AsyncTradingClient, ReconnectPolicy, Reconnected, TradingStream
from chartingcom.trading.models import (
    ErrorFrame,
    OrderFrame,
    OrderState,
    OrderStatus,
    Position,
    PositionFrame,
    SnapshotFrame,
    WarningFrame,
)

FINAL_STATUSES = {
    OrderStatus.FILLED,
    OrderStatus.PARTIALLY_FILLED_CLOSED,
    OrderStatus.REJECTED,
    OrderStatus.CANCELED,
    OrderStatus.CLOSED,
}


class AccountState:
    def __init__(self) -> None:
        self.open_orders: dict[str, OrderState] = {}
        self.positions: dict[tuple[str, str, str | None], Position] = {}

    def reset(self, snapshot: SnapshotFrame) -> None:
        self.open_orders = {order.order_id: order for order in snapshot.open_orders}
        self.positions = {}
        for position in snapshot.positions:
            self.apply_position(position)

    def apply_order(self, order: OrderState) -> None:
        if order.status in FINAL_STATUSES:
            self.open_orders.pop(order.order_id, None)
        else:
            self.open_orders[order.order_id] = order

    def apply_position(self, position: Position) -> None:
        key = (position.instrument.exchange, position.instrument.symbol, position.side)
        if Decimal(position.size) == 0:
            self.positions.pop(key, None)
        else:
            self.positions[key] = position

    def summary(self) -> str:
        return f"{len(self.open_orders)} open orders, {len(self.positions)} positions"


async def follow(stream: TradingStream, state: AccountState) -> bool:
    """Applies the stream's frames to `state`. True when the stream must be reopened."""
    async for frame in stream:
        match frame:
            case SnapshotFrame():
                state.reset(frame)
                print(f"snapshot: {state.summary()}")
            case Reconnected():
                print("reconnected: the next snapshot replaces the state")
            case OrderFrame(order=order):
                state.apply_order(order)
                print(f"order {order.order_id}: {order.status}; {state.summary()}")
            case PositionFrame(position=position):
                state.apply_position(position)
                print(f"position {position.instrument.symbol}: {position.size}; {state.summary()}")
            case WarningFrame():
                print(f"warning: {frame.message}; reopening the stream")
                return True
            case ErrorFrame(error=error):
                print(f"stream error: {error.code} {error.message}")
    return False


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        account = accounts.accounts[0]
        connector_code = account.connector_codes[0]

        state = AccountState()
        reopen = True
        while reopen:
            async with client.events(account.account_id, connector_code, reconnect=ReconnectPolicy()) as stream:
                reopen = await follow(stream, state)


if __name__ == "__main__":
    asyncio.run(main())
