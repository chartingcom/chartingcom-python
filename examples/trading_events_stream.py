"""Prints the orders, fills, positions and balances of your first account as they change.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_events_stream.py
"""

import asyncio
import os

from chartingcom.trading import AsyncTradingClient, ReconnectPolicy, Reconnected
from chartingcom.trading.models import (
    BalanceFrame,
    ErrorFrame,
    ExecutionFrame,
    OrderFrame,
    PositionFrame,
    SnapshotFrame,
)


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        account = accounts.accounts[0]
        connector_code = account.connector_codes[0]

        async with client.events(account.account_id, connector_code, reconnect=ReconnectPolicy()) as stream:
            async for frame in stream:
                match frame:
                    case SnapshotFrame():
                        print(f"snapshot: {len(frame.open_orders)} open orders, {len(frame.positions)} positions")
                    case OrderFrame(order=order):
                        print(f"order {order.order_id}: {order.status}")
                    case ExecutionFrame(execution=fill):
                        print(f"fill {fill.order_id}: {fill.exec_quantity} at {fill.exec_price}")
                    case PositionFrame(position=position):
                        print(f"position {position.instrument.symbol}: {position.size}")
                    case BalanceFrame():
                        for balance in frame.balances:
                            print(f"balance {balance.asset}: {balance.equity}")
                    case Reconnected():
                        print("reconnected: a new snapshot follows")
                    case ErrorFrame(error=error):
                        print(f"stream error: {error.code} {error.message}")


if __name__ == "__main__":
    asyncio.run(main())
