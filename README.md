# chartingcom-python

[![test](https://img.shields.io/github/actions/workflow/status/chartingcom/chartingcom-python/ci.yml?branch=master&label=test&logo=github)](https://github.com/chartingcom/chartingcom-python/actions/workflows/ci.yml)
[![python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)](pyproject.toml)
[![pypi](https://img.shields.io/badge/dynamic/toml?url=https%3A%2F%2Fraw.githubusercontent.com%2Fchartingcom%2Fchartingcom-python%2Fmaster%2Fpyproject.toml&query=%24.project.version&prefix=v&label=pypi&color=orange)](pyproject.toml)
[![license](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![code style: ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Official Python SDKs of the Charting APIs, in one package: `chartingcom`.

| Module | API | Docs |
|---|---|---|
| `chartingcom.trading` | the trading API: REST operations and WebSocket streams (async) | [docs/trading.md](docs/trading.md) |

Python 3.12 or newer.

Runnable examples are in [examples/](examples/); each module's docs list its
own.

## Documentation

The APIs themselves (authentication, API keys, limits, the REST and WebSocket
contracts) are documented in the official documentation:
[charting.com/platform-api](https://charting.com/platform-api).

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

## Usage

Every client signs its requests with your API key and the Ed25519 private key
registered with it (its PEM text). List your trading accounts:

```python
import asyncio
import os

from chartingcom.trading import AsyncTradingClient


async def main() -> None:
    async with AsyncTradingClient(
        api_key=os.environ["CHARTING_API_KEY"],
        private_key=os.environ["CHARTING_PRIVATE_KEY"],
    ) as client:
        listing = await client.list_accounts()
        for account in listing.accounts:
            print(account.account_id, account.title, account.connector_codes)


asyncio.run(main())
```

Follow the orders of your first account as they change, reconnecting when the
connection drops:

```python
from chartingcom.trading import ReconnectPolicy
from chartingcom.trading.models import OrderFrame, SnapshotFrame

accounts = await client.list_accounts()
account = accounts.accounts[0]
connector_code = account.connector_codes[0]

async with client.events(account.account_id, connector_code, reconnect=ReconnectPolicy()) as stream:
    async for frame in stream:
        match frame:
            case SnapshotFrame():
                print("open orders:", len(frame.open_orders))
            case OrderFrame(order=order):
                print(order.order_id, order.status)
```

More in [examples/](examples/). Placing orders, errors, retries and the rest:
[docs/trading.md](docs/trading.md).

## License

[Apache License 2.0](LICENSE).
