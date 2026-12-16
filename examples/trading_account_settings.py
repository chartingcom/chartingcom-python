"""Sets isolated margin and a leverage of 5 on one instrument of your first account, changing only
what differs from the account's current settings.

Settings are applied synchronously: when the call returns, the exchange has applied them. They are
not safe to retry blindly: the exchange refuses a value the account already has (400,
InvalidRequestError), so read the current settings from the order-data stream first. A connector
that sets the margin mode for the whole account rather than per instrument refuses the instrument
with 400 as well: see its capabilities.

    export CHARTING_API_KEY=...
    export CHARTING_PRIVATE_KEY="$(cat private_key.pem)"
    python trading_account_settings.py
"""

import asyncio
import os
from decimal import Decimal

from chartingcom.trading import AsyncTradingClient, InvalidRequestError
from chartingcom.trading.models import (
    Instrument,
    Leverage,
    MarginMode,
    OrderDataSnapshotFrame,
    SetLeverageRequest,
    SetMarginModeRequest,
)

INSTRUMENT = Instrument(exchange="CXBNF8", symbol="BTC/USDT.P")
MARGIN_MODE = MarginMode.ISOLATED
LEVERAGE = Decimal("5")


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        accounts = await client.list_accounts()
        account_id = accounts.accounts[0].account_id
        connector_code = accounts.accounts[0].connector_codes[0]

        async with client.order_data(account_id, connector_code, INSTRUMENT.exchange, INSTRUMENT.symbol) as order_data:
            snapshot = await order_data.wait_for(lambda frame: isinstance(frame, OrderDataSnapshotFrame), timeout_s=30)
        settings = snapshot.account_settings

        try:
            if settings.margin_mode != MARGIN_MODE:
                await client.set_margin_mode(
                    SetMarginModeRequest(
                        account_id=account_id,
                        connector_code=connector_code,
                        margin_mode=MARGIN_MODE,
                        instrument=INSTRUMENT,
                    )
                )
                print(f"margin mode set to {MARGIN_MODE}")
            else:
                print(f"margin mode already {MARGIN_MODE}")
            if settings.leverage_buy is None or Decimal(settings.leverage_buy) != LEVERAGE:
                await client.set_leverage(
                    SetLeverageRequest(
                        account_id=account_id,
                        connector_code=connector_code,
                        instrument=INSTRUMENT,
                        leverage=Leverage(one_way=str(LEVERAGE)),
                    )
                )
                print(f"leverage set to {LEVERAGE}")
            else:
                print(f"leverage already {LEVERAGE}")
        except InvalidRequestError as refused:
            print(f"refused: {refused.message}")


if __name__ == "__main__":
    asyncio.run(main())
