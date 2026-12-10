"""Streams the live 1-minute candles of BTC/USDT on Binance, reconnecting when the stream is lost.

    export CHARTING_API_KEY=...
    python marketdata_candles_stream.py
"""

import asyncio
import os

from chartingcom.marketdata import AsyncMarketdataClient, ReconnectPolicy, Reconnected
from chartingcom.marketdata.models import CandleErrorFrame, CandleFrame

EXCHANGE = "CXBNCE"
SYMBOL = "BTC/USDT"
TIMEFRAME = "1m"
UPDATES = 20


async def main() -> None:
    async with AsyncMarketdataClient(api_key=os.environ["CHARTING_API_KEY"]) as client:
        stream = client.candles(EXCHANGE, SYMBOL, TIMEFRAME, reconnect=ReconnectPolicy())
        async with stream:
            updates = 0
            async for frame in stream:
                match frame:
                    case CandleFrame(candle=candle):
                        print(f"{candle.timestamp:%H:%M} close {candle.close} volume {candle.volume}")
                        updates += 1
                        if updates == UPDATES:
                            break
                    case Reconnected(attempt=attempt, reason=reason):
                        # Updates sent while the connection was down are lost; the stream starts
                        # over with the latest candle.
                        print(f"reconnected after {reason} (attempt {attempt})")
                    case CandleErrorFrame(error=error):
                        # Transient errors are reconnected; any other ends the stream.
                        print(f"stream error: {error.code} {error.message}")


if __name__ == "__main__":
    asyncio.run(main())
