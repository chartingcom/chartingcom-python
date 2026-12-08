"""Prints an instrument's trading rules and how much your first account can buy or sell.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_order_data_stream.py
"""

import asyncio
import os

from chartingcom.trading import AsyncTradingClient
from chartingcom.trading.models import BuyingPowerFrame, ErrorFrame, OrderDataSnapshotFrame

EXCHANGE = "CXBPOT"
SYMBOL = "BTC/USDT"


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        account = accounts.accounts[0]
        connector_code = account.connector_codes[0]

        async with client.order_data(account.account_id, connector_code, EXCHANGE, SYMBOL) as stream:
            async for frame in stream:
                match frame:
                    case OrderDataSnapshotFrame(instrument_info=info):
                        print(f"price step {info.price.step}, quantity step {info.quantity.step}")
                    case BuyingPowerFrame(buy=buy, sell=sell):
                        print(f"can buy with {buy and buy.available}, can sell {sell and sell.available}")
                    case ErrorFrame(error=error):
                        print(f"stream error: {error.code} {error.message}")


if __name__ == "__main__":
    asyncio.run(main())
