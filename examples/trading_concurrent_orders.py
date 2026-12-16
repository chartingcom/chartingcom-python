"""Places a grid of limit orders on your first account concurrently, waits until the exchange has
them all, then cancels the grid by its label.

An account has at most 50 requests in flight at once, whichever of its API keys sends them; the 51st
is rejected with 429. A semaphore keeps the grid under that limit. The orders share a `label`, so
that cancelling the grid leaves orders placed by hand or by other scripts alone.

This places real orders: PRICES are far below the market, so that they do not fill.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_concurrent_orders.py
"""

import asyncio
import os
import uuid

from chartingcom.trading import AsyncTradingClient
from chartingcom.trading.models import (
    CancelAllOrdersRequest,
    CommandErrorFrame,
    Instrument,
    LimitOrder,
    Order,
    OrderFrame,
    OrderStatus,
    PlaceOrderRequest,
    PlaceOrderResponse,
    Side,
)

INSTRUMENT = Instrument(exchange="CXBPOT", symbol="BTC/USDT")
QUANTITY = "0.001"
PRICES = ["10000", "9900", "9800", "9700", "9600", "9500"]
LABEL = "grid-example"
MAX_IN_FLIGHT = 50


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        account = accounts.accounts[0]
        connector_code = account.connector_codes[0]
        in_flight = asyncio.Semaphore(MAX_IN_FLIGHT)

        async def place(price: str) -> PlaceOrderResponse:
            async with in_flight:
                return await client.place_order(
                    PlaceOrderRequest(
                        account_id=account.account_id,
                        connector_code=connector_code,
                        instrument=INSTRUMENT,
                        label=LABEL,
                        order=Order(side=Side.BUY, quantity=QUANTITY, limit=LimitOrder(price=price)),
                    ),
                    idempotency_key=str(uuid.uuid4()),
                )

        async with client.events(account.account_id, connector_code) as stream:
            placed = await asyncio.gather(*(place(price) for price in PRICES))
            print(f"{len(placed)} orders sent")

            pending = {order.order_id for order in placed}
            orders_by_command = {order.command_id: order.order_id for order in placed}
            rejected: set[str] = set()
            async with asyncio.timeout(30):
                async for frame in stream:
                    match frame:
                        case OrderFrame(order=order) if order.status == OrderStatus.REJECTED:
                            print(f"order {order.order_id} rejected")
                            rejected.add(order.order_id)
                            pending.discard(order.order_id)
                        case OrderFrame(order=order) if order.status != OrderStatus.ACCEPTED:
                            pending.discard(order.order_id)
                        case CommandErrorFrame() if frame.command_id in orders_by_command:
                            print(f"order {orders_by_command[frame.command_id]} rejected: {frame.message}")
                            rejected.add(orders_by_command[frame.command_id])
                            pending.discard(orders_by_command[frame.command_id])
                    if not pending:
                        break
            print("the exchange has every order")

            await client.cancel_all_orders(
                CancelAllOrdersRequest(
                    account_id=account.account_id,
                    connector_code=connector_code,
                    instrument=INSTRUMENT,
                    label=LABEL,
                )
            )
            working = {order.order_id for order in placed} - rejected
            async with asyncio.timeout(30):
                while working:
                    frame = await anext(stream)
                    match frame:
                        case OrderFrame(order=order) if order.status == OrderStatus.CANCELED:
                            working.discard(order.order_id)
            print(f"grid {LABEL} canceled")


if __name__ == "__main__":
    asyncio.run(main())
