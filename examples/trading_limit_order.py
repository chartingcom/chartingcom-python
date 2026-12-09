"""Places a limit order on your first account with its price and quantity rounded to the
instrument's steps, and waits until it is on the book.

The exchange rejects a price off the price step and a quantity off the quantity step or below the
minimum: the order-data stream says what they are.

This places a real order: PRICE is far below the market, so that it does not fill. The order stays
on the book; cancel it in Charting, or see trading_place_and_cancel_order.py.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_limit_order.py
"""

import asyncio
import os
import uuid
from decimal import Decimal

from chartingcom.trading import AsyncTradingClient
from chartingcom.trading.models import (
    CommandErrorFrame,
    Instrument,
    LimitOrder,
    Order,
    OrderDataSnapshotFrame,
    OrderFrame,
    OrderStatus,
    PlaceOrderRequest,
    Side,
    TimeInForce,
)

INSTRUMENT = Instrument(exchange="CXBPOT", symbol="BTC/USDT")
PRICE = Decimal("10000.123456")
QUANTITY = Decimal("0.00123456")


def to_step(value: Decimal, step: str | None) -> Decimal:
    """`value` rounded down to a multiple of `step`; an instrument without a step takes any value."""
    if step is None:
        return value
    return value // Decimal(step) * Decimal(step)


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        account = accounts.accounts[0]
        connector_code = account.connector_codes[0]

        async with client.order_data(
            account.account_id, connector_code, INSTRUMENT.exchange, INSTRUMENT.symbol
        ) as order_data:
            snapshot = await order_data.wait_for(lambda frame: isinstance(frame, OrderDataSnapshotFrame), timeout_s=30)
        info = snapshot.instrument_info
        price = to_step(PRICE, info.price.step)
        quantity = to_step(QUANTITY, info.quantity.step)
        print(f"price {price}, quantity {quantity}")
        if info.quantity.min is not None and quantity < Decimal(info.quantity.min):
            print(f"quantity below the minimum {info.quantity.min}")
            return

        async with client.events(account.account_id, connector_code) as stream:
            placed = await client.place_order(
                PlaceOrderRequest(
                    account_id=account.account_id,
                    connector_code=connector_code,
                    instrument=INSTRUMENT,
                    order=Order(
                        side=Side.BUY,
                        quantity=str(quantity),
                        limit=LimitOrder(price=str(price), time_in_force=TimeInForce.GTC),
                    ),
                ),
                idempotency_key=str(uuid.uuid4()),
            )
            print(f"order {placed.order_id} sent")

            frame = await stream.wait_for(
                lambda frame: (
                    isinstance(frame, OrderFrame)
                    and frame.order.order_id == placed.order_id
                    and frame.order.status != OrderStatus.ACCEPTED
                )
                or (isinstance(frame, CommandErrorFrame) and frame.command_id == placed.command_id),
                timeout_s=30,
            )
            if isinstance(frame, CommandErrorFrame):
                print(f"order rejected: {frame.message}")
                return
            print(f"order {placed.order_id}: {frame.order.status}")


if __name__ == "__main__":
    asyncio.run(main())
