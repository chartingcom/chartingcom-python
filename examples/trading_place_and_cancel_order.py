"""Places a limit order with your first account, waits until it is on the book, then cancels it.

This places a real order: PRICE is far below the market, so that it does not fill.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_place_and_cancel_order.py
"""

import asyncio
import os
import uuid

from chartingcom.trading import AsyncTradingClient
from chartingcom.trading.models import (
    CancelOrderRequest,
    CommandErrorFrame,
    Instrument,
    LimitOrder,
    Order,
    OrderFrame,
    OrderStatus,
    PlaceOrderRequest,
    Side,
)

INSTRUMENT = Instrument(exchange="CXBPOT", symbol="BTC/USDT")
QUANTITY = "0.001"
PRICE = "10000"


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        account = accounts.accounts[0]
        connector_code = account.connector_codes[0]

        # Order outcomes arrive on the events stream: open it before placing the order.
        async with client.events(account.account_id, connector_code) as stream:
            placed = await client.place_order(
                PlaceOrderRequest(
                    account_id=account.account_id,
                    connector_code=connector_code,
                    instrument=INSTRUMENT,
                    order=Order(side=Side.BUY, quantity=QUANTITY, limit=LimitOrder(price=PRICE)),
                ),
                idempotency_key=str(uuid.uuid4()),
            )
            print(f"order {placed.order_id} sent")

            frame = await stream.wait_for(
                lambda frame: (isinstance(frame, OrderFrame) and frame.order.order_id == placed.order_id)
                or (isinstance(frame, CommandErrorFrame) and frame.command_id == placed.command_id),
                timeout_s=30,
            )
            if isinstance(frame, CommandErrorFrame):
                print(f"order rejected: {frame.message}")
                return
            print(f"order {placed.order_id}: {frame.order.status}")

            await client.cancel_order(
                CancelOrderRequest(
                    account_id=account.account_id,
                    connector_code=connector_code,
                    order_id=placed.order_id,
                )
            )
            await stream.wait_for(
                lambda frame: isinstance(frame, OrderFrame)
                and frame.order.order_id == placed.order_id
                and frame.order.status == OrderStatus.CANCELED,
                timeout_s=30,
            )
            print(f"order {placed.order_id}: canceled")


if __name__ == "__main__":
    asyncio.run(main())
