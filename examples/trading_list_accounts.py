"""Lists the trading accounts of your API key and their connectors.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_list_accounts.py
"""

import asyncio
import os

from chartingcom.trading import AsyncTradingClient


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        for account in accounts.accounts:
            print(f"{account.account_id} {account.title!r}: connectors {', '.join(account.connector_codes)}")


if __name__ == "__main__":
    asyncio.run(main())
