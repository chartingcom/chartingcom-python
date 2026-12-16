# chartingcom-python

[![test](https://img.shields.io/github/actions/workflow/status/chartingcom/chartingcom-python/ci.yml?branch=master&label=test&logo=github)](https://github.com/chartingcom/chartingcom-python/actions/workflows/ci.yml)
[![python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)](pyproject.toml)
[![pypi](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchartingcom%2Fchartingcom-python%2Fmaster%2Fpyproject.toml&query=%24.project.version&prefix=v&label=pypi&color=orange)](pyproject.toml)
[![license](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![code style: ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Official Python SDKs of the Charting APIs, in one package: `chartingcom`.

Trade on your exchange accounts connected to Charting: **Binance** (spot and
USDⓈ-M perpetuals), **Bybit** (spot, spot margin, linear and inverse
perpetuals), **Exness** (CFDs) and **Lighter** (spot and perpetuals). Read
market data: exchanges and instruments, historical and live candles.

| Module | API | Docs |
|---|---|---|
| `chartingcom.trading` | the trading API: REST operations and WebSocket streams (async) | [docs/trading.md](docs/trading.md) |
| `chartingcom.marketdata` | the marketdata API: exchanges, instruments, historical and live candles (async) | [docs/marketdata.md](docs/marketdata.md) |

Python 3.12 or newer.

Runnable examples are in [examples/](examples/); each module's docs list its
own.

## Documentation

The APIs themselves (authentication, API keys, limits, the REST and WebSocket
contracts) are documented in the official documentation:
[charting.com/docs](https://charting.com/docs).

## Installation

Install into a virtual environment: many systems refuse `pip install` into
their own Python (`externally-managed-environment`). From the root of a
checkout of this repository:

```bash
python3 -m venv .venv
.venv/bin/pip install .
```

For a production install, `requirements.txt` pins every dependency with
hashes, for every platform from Python 3.12 on:

```bash
python3 -m venv .venv
.venv/bin/pip install --require-hashes -r requirements.txt
.venv/bin/pip install --no-deps .
```

Run your code with `.venv/bin/python`, or after `source .venv/bin/activate`.

## API key

1. Open [Account settings](https://charting.com/settings/account), then
   **Login & Security** and **Personal API Tokens**.
2. Click **Generate New Token**, name it, and tick the scope
   **TRADING:ACCESS:WRITE**.
3. Choose **Expires in** (7, 30 or 60 days) and click **Generate Token**.
4. Copy the token (`tpk_...`) and save the private key, for example as
   `trading-key.pem`. Both are shown once.
5. Export them:

   ```bash
   export CHARTING_API_KEY=tpk_...
   export CHARTING_PRIVATE_KEY="$(cat trading-key.pem)"
   ```

More: [API key](docs/trading.md#api-key) and
[Authentication](https://charting.com/docs/platform-api/authentication).

The marketdata API takes a key with the marketdata read scope instead, sent
unsigned: see [docs/marketdata.md](docs/marketdata.md#api-key).

## Usage

Buy 0.001 BTC with a limit order on Bybit spot and wait for the outcome. This
places a real order:

```python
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
        private_key=os.environ["CHARTING_PRIVATE_KEY"],  # the PEM text of private_key.pem
    ) as client:
        accounts = await client.list_accounts()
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
```

Step by step:

1. **Create the client.** `AsyncTradingClient` signs every request with your
   API key and private key. `async with` closes its connections at the end.
2. **Find the account.** `list_accounts()` returns the exchange accounts you
   connected to Charting. The example takes the first; it must be a Bybit
   account. Each account lists its `connector_codes` and `exchanges`.
3. **Open the events stream first.** `client.events(...)` streams the
   account's orders, fills, positions and balances. Opening it before you
   place the order means you see every update about it.
4. **Place the order.** `place_order` sends a `PlaceOrderRequest`: the
   account, the connector (`bybit`), the instrument (`CXBPOT` is Bybit spot)
   and the `Order`, a GTC limit buy. Quantities and prices are strings, never
   floats. The `idempotency_key` makes a retry safe: the same key never places
   a second order.
5. **Wait for the outcome.** `place_order` returns once Charting has accepted
   the command, before the exchange has run it. The result arrives on the
   stream as one of:
   - an `OrderFrame` with your `order_id`: the order's new `status`;
   - a `CommandErrorFrame` with your `command_id`: the order was rejected.
     `exchange_error` holds the exchange's reason.

Next steps:
- Other exchanges: change `connector_code` and `instrument`
  ([supported exchanges](docs/trading.md#supported-exchanges)); find an
  instrument by the exchange's own ticker
  ([finding an instrument](docs/trading.md#finding-an-instrument)).
- Market, stop, trailing-stop and take-profit/stop-loss orders, and the
  fields of orders, fills and positions:
  [trading models](docs/trading.md#trading-models).
- An account's settings (leverage, position and margin mode) and its order
  and execution history: [account settings](docs/trading.md#account-settings),
  [history](docs/trading.md#history).
- What each connector accepts:
  [connector capabilities](docs/trading-capabilities.md).
- Errors, retries and reconnecting streams: [docs/trading.md](docs/trading.md).
- Runnable scripts: [examples/](examples/).

## License

[Apache License 2.0](LICENSE).
