"""Buys with a market order on your first account and prints how it filled.

This places a real order that fills at once: QUANTITY BTC at the market price, at most
SLIPPAGE_PERCENT away from the best ask.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_market_order.py
"""

import asyncio
import os
import uuid

from chartingcom.trading import AsyncTradingClient
from chartingcom.trading.models import (
    CommandErrorFrame,
    Instrument,
    MarketOrder,
    Order,
    OrderFrame,
    OrderStatus,
    PlaceOrderRequest,
    Side,
    SlippageTolerance,
)

INSTRUMENT = Instrument(exchange="CXBPOT", symbol="BTC/USDT")
QUANTITY = "0.0001"
SLIPPAGE_PERCENT = "0.5"
FINAL_STATUSES = {
    OrderStatus.FILLED,
    OrderStatus.PARTIALLY_FILLED_CLOSED,
    OrderStatus.REJECTED,
    OrderStatus.CANCELED,
    OrderStatus.CLOSED,
}


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        account = accounts.accounts[0]
        connector_code = account.connector_codes[0]

        async with client.events(account.account_id, connector_code) as stream:
            placed = await client.place_order(
                PlaceOrderRequest(
                    account_id=account.account_id,
                    connector_code=connector_code,
                    instrument=INSTRUMENT,
                    order=Order(
                        side=Side.BUY,
                        quantity=QUANTITY,
                        market=MarketOrder(slippage_tolerance=SlippageTolerance(percent=SLIPPAGE_PERCENT)),
                    ),
                ),
                idempotency_key=str(uuid.uuid4()),
            )
            print(f"order {placed.order_id} sent")

            frame = await stream.wait_for(
                lambda frame: (
                    isinstance(frame, OrderFrame)
                    and frame.order.order_id == placed.order_id
                    and frame.order.status in FINAL_STATUSES
                )
                or (isinstance(frame, CommandErrorFrame) and frame.command_id == placed.command_id),
                timeout_s=30,
            )
            if isinstance(frame, CommandErrorFrame):
                print(f"order rejected: {frame.message}")
                return
            order = frame.order
            print(f"order {order.order_id}: {order.status}, {order.cum_exec_quantity} at {order.avg_price}")


if __name__ == "__main__":
    asyncio.run(main())
