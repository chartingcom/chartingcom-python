"""Places a limit order on your first account exactly once, even when the gateway cannot say whether
a request placed it.

A request that times out, loses its connection or gets a 5xx may or may not have placed the order.
The client already retries `place_order` with the same idempotency key; once its retries run out it
raises `CommandOutcomeUnknownError`. Repeat with the same key and the same request: within 24 hours
the gateway answers with the first order instead of placing a second one. Never retry with a new
key: that can place the order twice.

This places a real order: PRICE is far below the market, so that it does not fill. The order stays
on the book; cancel it in Charting, or see trading_place_and_cancel_order.py.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_recover_unknown_command.py
"""

import asyncio
import os
import uuid

from chartingcom.trading import AsyncTradingClient, CommandOutcomeUnknownError
from chartingcom.trading.models import Instrument, LimitOrder, Order, PlaceOrderRequest, Side

INSTRUMENT = Instrument(exchange="CXBPOT", symbol="BTC/USDT")
QUANTITY = "0.001"
PRICE = "10000"
ATTEMPTS = 5
RETRY_DELAY_S = 5.0


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        account = accounts.accounts[0]
        connector_code = account.connector_codes[0]

        request = PlaceOrderRequest(
            account_id=account.account_id,
            connector_code=connector_code,
            instrument=INSTRUMENT,
            order=Order(side=Side.BUY, quantity=QUANTITY, limit=LimitOrder(price=PRICE)),
        )
        idempotency_key = str(uuid.uuid4())
        for attempt in range(1, ATTEMPTS + 1):
            try:
                placed = await client.place_order(request, idempotency_key=idempotency_key)
            except CommandOutcomeUnknownError:
                print(f"attempt {attempt}: the outcome is unknown, retrying with the same key")
                await asyncio.sleep(RETRY_DELAY_S)
            else:
                print(f"order {placed.order_id} sent")
                return
        print("gave up: follow the events stream to see whether the order was placed")


if __name__ == "__main__":
    asyncio.run(main())
