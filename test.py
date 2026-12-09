import asyncio
import os
import uuid

from chartingcom.trading import AsyncTradingClient
from chartingcom.trading.models import (
    CommandErrorFrame, Instrument, LimitOrder, Order, OrderFrame, PlaceOrderRequest, Side, TimeInForce,
)


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],  # the PEM text: -----BEGIN PRIVATE KEY----- ...
        # base_url="https://new-public-api.dev.tpinf.in",
    ) as client:
        accounts = await client.list_accounts()
        print(f'accounts {accounts}')
        account_id = accounts.accounts[0].account_id


        async with client.events(account_id, connector_code="bybit") as stream:
            placed = await client.place_order(
                PlaceOrderRequest(
                    account_id=account_id,
                    connector_code="bybit",
                    instrument=Instrument(exchange="CXBPOT", symbol="BTC/USDT"),
                    order=Order(side=Side.BUY, quantity="0.001",
                                limit=LimitOrder(price="50000", time_in_force=TimeInForce.GTC)),
                ),
                idempotency_key=str(uuid.uuid4()),
            )
            async for frame in stream:
                match frame:
                    case OrderFrame(order=order) if order.order_id == placed.order_id:
                        print("order:", order.status)
                        break
                    case CommandErrorFrame(command_id=placed.command_id):
                        print("rejected:", frame.code, frame.exchange_error)
                        break


if __name__ == "__main__":
    asyncio.run(main())
