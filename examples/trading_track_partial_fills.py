"""Buys with a market order on your first account and follows its fills one by one, until the
order is done.

A market order can fill against several resting orders: each fill comes as its own `execution`
frame. Count each fill once, by `exec_id`, and stop when the order has a final status and every
fill it reports has arrived: the final `order` frame can come before the last `execution` frames.

This places a real order that fills at once: QUANTITY BTC at the market price.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_track_partial_fills.py
"""

import asyncio
import os
import uuid
from decimal import Decimal

from chartingcom.trading import AsyncTradingClient
from chartingcom.trading.models import (
    CommandErrorFrame,
    Execution,
    ExecutionFrame,
    Instrument,
    MarketOrder,
    Order,
    OrderFrame,
    OrderState,
    OrderStatus,
    PlaceOrderRequest,
    Side,
)

INSTRUMENT = Instrument(exchange="CXBPOT", symbol="BTC/USDT")
QUANTITY = "0.0005"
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
                    order=Order(side=Side.BUY, quantity=QUANTITY, market=MarketOrder()),
                ),
                idempotency_key=str(uuid.uuid4()),
            )
            print(f"order {placed.order_id} sent")

            fills: dict[str, Execution] = {}
            filled = Decimal(0)
            final: OrderState | None = None
            async with asyncio.timeout(60):
                async for frame in stream:
                    match frame:
                        case ExecutionFrame(execution=fill) if fill.order_id == placed.order_id:
                            if fill.exec_id in fills:
                                continue
                            fills[fill.exec_id] = fill
                            filled += Decimal(fill.exec_quantity)
                            print(f"fill {fill.exec_id}: {fill.exec_quantity} at {fill.exec_price}")
                        case OrderFrame(order=order) if order.order_id == placed.order_id:
                            print(f"order {order.order_id}: {order.status}, filled {order.cum_exec_quantity}")
                            if order.status in FINAL_STATUSES:
                                final = order
                        case CommandErrorFrame() if frame.command_id == placed.command_id:
                            print(f"order rejected: {frame.message}")
                            return
                    if final is not None and filled >= Decimal(final.cum_exec_quantity):
                        break

            fees: dict[str, Decimal] = {}
            for fill in fills.values():
                if fill.exec_fee is not None and fill.fee_currency is not None:
                    fees[fill.fee_currency] = fees.get(fill.fee_currency, Decimal(0)) + Decimal(fill.exec_fee)
            paid = ", ".join(f"{amount} {currency}" for currency, amount in fees.items()) or "none reported"
            print(f"{len(fills)} fills, {filled} filled, fees: {paid}")


if __name__ == "__main__":
    asyncio.run(main())
