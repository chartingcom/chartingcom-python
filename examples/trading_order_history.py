"""Prints the closed orders and the fills of the last 7 days on your first account, page by page.

The history is read over REST, a page per request, PAGE_SIZE rows a page (1 to 500). The orders are
read by hand: the first page names the account and the filters, and each next page is asked for by
the previous page's `next_cursor` alone, until a page has none. The fills are read with
`execution_history`, which walks the pages the same way for you. Working orders are not history:
they are in the events stream.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_order_history.py
"""

import asyncio
import os
from datetime import UTC, datetime, timedelta

from chartingcom.trading import AsyncTradingClient

DAYS = 7
PAGE_SIZE = 100


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        first = accounts.accounts[0]
        since = datetime.now(UTC) - timedelta(days=DAYS)

        page = await client.get_order_history(
            first.account_id, first.connector_codes[0], start_time=since, limit=PAGE_SIZE
        )
        number = 1
        while True:
            print(f"orders, page {number}: {len(page.orders)}")
            for order in page.orders:
                print(
                    f"order {order.order_id}: {order.side} {order.quantity} {order.instrument.symbol}, "
                    f"{order.status}, filled {order.cum_exec_quantity}"
                )
            if not page.next_cursor:
                break
            page = await client.get_order_history(cursor=page.next_cursor, limit=PAGE_SIZE)
            number += 1

        async for execution in client.iter_execution_history(
            first.account_id, first.connector_codes[0], start_time=since, limit=PAGE_SIZE
        ):
            print(
                f"fill {execution.exec_id} of order {execution.order_id}: "
                f"{execution.exec_quantity} at {execution.exec_price}"
            )


if __name__ == "__main__":
    asyncio.run(main())
