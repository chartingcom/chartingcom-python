"""Lists the exchanges the marketdata API serves, with the code the other operations take.

    export CHARTING_API_KEY=...
    python marketdata_list_exchanges.py
"""

import asyncio
import os

from chartingcom.marketdata import AsyncMarketdataClient


async def main() -> None:
    async with AsyncMarketdataClient(api_key=os.environ["CHARTING_API_KEY"]) as client:
        exchanges = await client.list_exchanges()
        for exchange in exchanges.exchanges:
            print(f"{exchange.code} {exchange.name!r}, time zone {exchange.timezone}")


if __name__ == "__main__":
    asyncio.run(main())
