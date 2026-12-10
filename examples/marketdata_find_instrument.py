"""Finds an instrument in an exchange's securities and prints the details needed to read its prices.

    export CHARTING_API_KEY=...
    python marketdata_find_instrument.py
"""

import asyncio
import os

from chartingcom.marketdata import AsyncMarketdataClient

EXCHANGE = "CXBNCE"
SOURCE_SYMBOL = "BTCUSDT"


async def main() -> None:
    async with AsyncMarketdataClient(api_key=os.environ["CHARTING_API_KEY"]) as client:
        securities = await client.list_exchange_securities(EXCHANGE)
        print(f"{securities.exchange.code}: {len(securities.securities)} securities")

        # The API names a security by its `symbol`; `source_symbol` is the exchange's own ticker.
        security = next(s for s in securities.securities if s.source_symbol == SOURCE_SYMBOL)
        details = await client.get_exchange_security(EXCHANGE, security.symbol)
        info = details.security
        print(f"{info.symbol} ({info.name}): {info.type}, status {info.status}")
        print(f"tick size {info.tick_size}, price precision {info.price_precision}")


if __name__ == "__main__":
    asyncio.run(main())
