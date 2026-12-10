"""Prints the hourly candles of BTC/USDT on Binance over the last day.

    export CHARTING_API_KEY=...
    python marketdata_historical_candles.py
"""

import asyncio
import os
from datetime import UTC, datetime, timedelta

from chartingcom.marketdata import AsyncMarketdataClient

EXCHANGE = "CXBNCE"
SYMBOL = "BTC/USDT"
TIMEFRAME = "1h"


async def main() -> None:
    async with AsyncMarketdataClient(api_key=os.environ["CHARTING_API_KEY"]) as client:
        timeframes = await client.list_timeframes()
        print("timeframes:", ", ".join(timeframe.id for timeframe in timeframes.timeframes))

        # A window starting at from_ and running forward 24 candles. Without from_, the window ends
        # at `to` (now by default) and runs backwards.
        start = datetime.now(UTC) - timedelta(days=1)
        answer = await client.list_candles(EXCHANGE, SYMBOL, TIMEFRAME, from_=start, limit=24)
        for candle in answer.candles:
            print(f"{candle.timestamp:%Y-%m-%d %H:%M} open {candle.open} close {candle.close} volume {candle.volume}")

        # Every request reports the quota window it was charged to.
        if client.rate_limit is not None:
            print(f"credits left: {client.rate_limit.remaining} of {client.rate_limit.limit}")


if __name__ == "__main__":
    asyncio.run(main())
