# chartingcom.trading: async Python SDK of the Charting trading API

An asynchronous Python client of the Charting trading API: its REST
operations and its WebSocket streams. It is the `chartingcom.trading` module of
the `chartingcom` package.

- Python 3.12 or newer; built on httpx, websockets, pydantic (v2) and
  cryptography.
- The data models are generated from the API's contracts. The client, signing,
  retries and streams are hand-written.

## API key

1. Open [Account settings](https://charting.com/settings/account), then
   **Login & Security** and **Personal API Tokens**.
2. Click **Generate New Token**, name it, and tick the scope
   **TRADING:ACCESS:WRITE**.
3. Choose **Expires in** (7, 30 or 60 days) and click **Generate Token**.
4. Copy the token (`tpk_...`) and save the private key, for example as
   `trading-key.pem`. Both are shown once.
5. Export them for the SDK:

   ```bash
   export CHARTING_API_KEY=tpk_...
   export CHARTING_PRIVATE_KEY="$(cat trading-key.pem)"
   ```

Details:
- The Ed25519 key pair is generated in your browser. Charting keeps only the
  public key. A lost private key cannot be recovered: generate a new token.
- A trading key cannot carry other scopes. Market data needs a key of its
  own.
- A trading key always expires. Revoke it with **Revoke** next to the token.
  Its open streams then end within 5 minutes.
- All keys of an account share one credit quota.

Full guide:
[Authentication](https://charting.com/docs/platform-api/authentication) and
[Trading keys and signing](https://charting.com/docs/platform-api/trading/api-keys).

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

## Supported exchanges

You trade on the exchange accounts you connected to Charting. Each account
trades through one or more connectors; a request names both.

| Exchange | `connector_code` | `instrument.exchange` | Markets |
|---|---|---|---|
| Binance | `binance_spot` | `CXBNCE` | spot |
| Binance | `binance_usdm` | `CXBNF8` | USDⓈ-M linear perpetuals |
| Bybit | `bybit` | `CXBPOT` (spot), `CXBYBT` (perpetuals) | spot, spot margin, linear and inverse perpetuals |
| Exness | `exness` | `FXEXTS`, or the code of the account's type | CFDs |
| Lighter | `lighter` | `CXLGHT` | spot, linear perpetuals |

- A Binance account has both Binance connectors.
- `list_accounts()` returns each account's `connector_codes` and `exchanges`.
  Use those values, not this table, in your requests.
- Symbols are Charting's, not the exchange's: `BTC/USDT` is spot,
  `BTC/USDT.P` is a linear perpetual, `BTC/USD.IP` is an inverse perpetual,
  and `EUR/USD` is an Exness CFD. To find one from the exchange's own ticker,
  see [Finding an instrument](#finding-an-instrument).

## Finding an instrument

An `Instrument` names a security by Charting's exchange code and symbol
(`CXBPOT`, `BTC/USDT`), not by the exchange's ticker (`BTCUSDT`). Take the
exchange code from the account, and look the symbol up by the exchange's
ticker with `chartingcom.marketdata`, whose securities carry both:

```python
from chartingcom.marketdata import AsyncMarketdataClient
from chartingcom.trading.models import Instrument

accounts = await client.list_accounts()
exchange = accounts.accounts[0].exchanges[0]  # for example CXBPOT, Bybit spot

async with AsyncMarketdataClient(api_key=os.environ["CHARTING_MARKETDATA_API_KEY"]) as marketdata:
    securities = await marketdata.list_exchange_securities(exchange)
    security = next(s for s in securities.securities if s.source_symbol == "BTCUSDT")

instrument = Instrument(exchange=exchange, symbol=security.symbol)  # BTC/USDT
```

- The marketdata API takes a key with the marketdata read scope
  (`marketdata:all:read`), sent unsigned; see
  [the marketdata docs](marketdata.md#api-key).
- An exchange's spot and perpetual markets can have different codes (Bybit:
  `CXBPOT`, `CXBYBT`): pick the one of the market you trade from `exchanges`.

## Quick start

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
        # Charting's exchange code and symbol, not the exchange's ticker: see "Finding an instrument".
        instrument = Instrument(exchange="CXBPOT", symbol="BTC/USDT")

        async with client.events(account_id, connector_code="bybit") as stream:
            placed = await client.place_order(
                PlaceOrderRequest(
                    account_id=account_id,
                    connector_code="bybit",
                    instrument=instrument,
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

- `private_key` is the Ed25519 private key registered with the API key: its
  unencrypted PKCS#8 PEM text (the contents of `private_key.pem`) as a `str` or
  `bytes`, or a `cryptography` `Ed25519PrivateKey`. Keep it out of your code:
  read it from the environment or a file (`Path("key.pem").read_text()`).
- `base_url` defaults to `https://public-api.charting.com`. Pass another for
  dev or stage.
- Models take snake_case fields and send the contract's camelCase names.
- Decimals are strings (`"0.001"`), never floats.
- Enums are `StrEnum`s: `Side.BUY == "buy"`.

## Examples

Runnable scripts in `examples/` at the root of this repository. Each reads
`CHARTING_API_KEY` and `CHARTING_PRIVATE_KEY` and uses the key's first
account and its first connector:

| Script | What it does |
|---|---|
| `trading_list_accounts.py` | lists the key's accounts and their connectors |
| `trading_events_stream.py` | prints orders, fills, positions and balances as they change |
| `trading_order_data_stream.py` | prints an instrument's trading rules and the account's buying power |
| `trading_place_and_cancel_order.py` | places a limit order, waits until it is on the book, then cancels it |
| `trading_market_order.py` | buys at the market price with a slippage tolerance and prints how it filled |
| `trading_limit_order.py` | rounds the price and quantity to the instrument's steps, then places a limit order |
| `trading_track_partial_fills.py` | follows a market order's fills one by one: deduplicates them and adds up quantity and fees |
| `trading_concurrent_orders.py` | places a grid of limit orders concurrently, within the account's limit of 50 requests in flight, then cancels the grid by its label |
| `trading_recover_after_disconnect.py` | keeps open orders and positions up to date across reconnects and `warning` frames |
| `trading_recover_unknown_command.py` | retries an order whose outcome is unknown with the same idempotency key, so it is placed once |
| `trading_order_history.py` | prints the account's closed orders and executions of the last 7 days, page by page: the orders by `next_cursor` by hand, the executions with the iterator |
| `trading_account_settings.py` | sets an instrument's margin mode and leverage, changing only what differs from the account's settings |

Every script except the first three and `trading_order_history.py` places
real orders or changes settings, at prices far below
the market where it can. `trading_market_order.py` and
`trading_track_partial_fills.py` buy at the market.

## Trading models

All models are in `chartingcom.trading.models`. These are the ones you trade
with.

### What you trade: `PlaceOrderRequest`

```python
PlaceOrderRequest(
    account_id=account_id,                 # AccountInfo.account_id from list_accounts()
    connector_code="bybit",                # one of AccountInfo.connector_codes
    instrument=Instrument(exchange="CXBPOT", symbol="BTC/USDT"),
    label="grid-btc-1",                    # optional: tag a strategy's orders, cancel them together
    order=Order(...),
)
```

### The order: `Order`

Set `side` and `quantity`, exactly one of `market` and `limit`, and add the
rest as needed:

| Field | Meaning |
|---|---|
| `market=MarketOrder(slippage_tolerance=...)` | fill at the market price. `slippage_tolerance` limits the fill distance from the best quote, in `price_steps` or `percent` |
| `limit=LimitOrder(price, time_in_force)` | rest on the book at `price` or better; `TimeInForce.GTC`, `IOC` or `FOK` |
| `stop=Stop(trigger_price, trigger_direction)` | wait off the book until the price `RISES_TO` or `FALLS_TO` `trigger_price`; `trigger_by` picks last, mark or index price |
| `trailing_stop=TrailingStop(distance=...)` | trigger once the price retraces by `distance` (`price` or `percent`) from its best; `activation` delays the start |
| `take_profit`, `stop_loss` | `TpSl(trigger_price, limit_price=None)`: placed with the order. When one triggers, the other is cancelled. With no `limit_price` it closes at market |
| `reduce_only` | derivatives: only reduce the position |
| `is_leverage` | spot: trade on margin, where the account has spot margin |
| `position_mode` | the account's `ONE_WAY` or `HEDGE` mode, from `AccountSettings` |

```python
# Stop-limit: buy at 61000 once the price rises to 60500.
Order(side=Side.BUY, quantity="0.01",
      limit=LimitOrder(price="61000"),
      stop=Stop(trigger_price="60500", trigger_direction=TriggerDirection.RISES_TO))

# Market order with take-profit and stop-loss.
Order(side=Side.BUY, quantity="0.01", market=MarketOrder(),
      take_profit=TpSl(trigger_price="65000"), stop_loss=TpSl(trigger_price="58000"))
```

**`quantity` units** differ by market: the base asset (BTC of BTC/USDT), lots
(Exness: 1 lot of EUR/USD is 100000 EUR) or the quote asset (Bybit inverse
perpetuals are sized in USD). `InstrumentInfo.quantity_unit` gives the unit.

**Exchange differences:**

| Exchange | What to know |
|---|---|
| Bybit | `take_profit`/`stop_loss` are attached to the order. On perpetuals, once the order fills, they become separate orders on the position (`OrderState.parent_order_id`, `tp_sl_leg.pair_id`) |
| Binance spot | `take_profit`/`stop_loss` make an OTO/OTOCO order list. They need `limit`, and no `stop`, `trailing_stop` or `reduce_only`. Cancelling any leg cancels the whole list. A trailing stop `activation` needs a `direction`. An amend cancels and replaces the order |
| Binance USD-M | `take_profit`/`stop_loss` are not accepted on the order. Place the order, then call `add_position_tp_sl`. Leave `activation.direction` unset |
| Exness | take-profit and stop-loss are price levels on the order and its position, not separate orders. Quantities are in lots |
| Spot markets | `market.market_unit` chooses base or quote quantity |

`get_connector_capabilities(connector_code)` lists what each connector
accepts on each market: order types, trailing-stop kinds, TP/SL and amend
rules. An absent object means unsupported. The same, as tables:
[Connector capabilities](trading-capabilities.md).

### Before you send: the order-data stream

`client.order_data(account_id, connector_code, exchange, symbol)` streams an
instrument's rules and your buying power. The exchange rejects a price off
its step and a quantity below the minimum: check them here first.

| Model | Fields to use |
|---|---|
| `InstrumentInfo` (in the snapshot, then `InstrumentInfoFrame`) | `price` and `quantity` (`min`, `max`, `step`), `cost`, `quantity_unit`, `contract_size`, `leverage`, `fees`, `funding_rate_hourly` (perpetuals), `slippage` and `trailing_stop` bounds |
| `AccountSettings` | `position_mode`, `margin_mode`, `leverage_buy`, `leverage_sell` |
| `BuyingPowerFrame` | `buy` and `sell`: `margin` (with leverage or borrowing) and `available` (own funds, spot) |
| `RiskLimits`, `SpotMarginBorrow` | margin rates and position limit (derivatives); borrowing rates and limits (spot margin) |

Exness only: `InstrumentInfo.exness_commissions` (in place of `fees`) and
`swap` (overnight swap per lot), and the higher-margin window
`AccountSettings.exchange_specific.exness.hmr_leverage_period`.

### What happens: the events stream

`client.events(account_id, connector_code)` starts with a `SnapshotFrame`
(`totals`, `balances`, `open_orders`, `positions`), then sends a frame for
every change.

**`OrderState`** (`OrderFrame.order`):
- `order_id`: the id from `place_order`. Use it to cancel or amend.
- `status`: `ACCEPTED` (taken by Charting, not on the exchange yet; it cannot
  be cancelled yet), then `PLACED`, `PENDING`, `PARTIALLY_FILLED`. It ends
  with `FILLED`, `PARTIALLY_FILLED_CLOSED`, `REJECTED`, `CANCELED` or
  `CLOSED`.
- `kind`: `MARKET`, `LIMIT`, `STOP_LOSS_MARKET`, `TRAILING_STOP_LIMIT`, and
  so on.
- `cum_exec_quantity`, `avg_price`: filled so far.
- `replaces_order_id`: where an exchange amends by cancel and replace, the
  new order points to the old one.

**`Execution`** (`ExecutionFrame.execution`) is one fill:
- deduplicate by `exec_id`;
- `exec_type` `TRADE` is a fill; `FUNDING` and others are fees and
  settlements;
- `exec_price`, `exec_quantity`, `exec_fee`, `fee_currency`, `is_maker`,
  `exec_pnl` (realized).

**`Position`** (`PositionFrame.position`):
- `position_id` names it in `close_position` and `add_position_tp_sl`;
- `side`, `size` (`"0"` means closed), `avg_price`, `mark_price`,
  `liq_price`, `unrealized_pnl`, `leverage`.

**`Balance`, `Totals`** (`BalanceFrame`):
- `Balance`: per asset `equity`, `wallet_balance`, `available_balance`;
- `Totals`: account-wide `equity`, `available_balance`.

A `CommandErrorFrame` with your `command_id` means the command failed.
`exchange_error` carries the exchange's own code and message.

### Exchange-specific fields

Fields only one exchange reports are in `exchange_specific.<exchange>`. At
most one is set:

| Model | Bybit (`bybit`) | Binance (`binance_spot`, `binance_usdm`) | Exness (`exness`) | Lighter (`lighter`) |
|---|---|---|---|---|
| `OrderState` | `cum_exec_fee`, `tpsl_mode`, `tp_trigger_by`, `sl_trigger_by` | spot: `order_list_id`, `waits_for_working_order` (an OTO leg waiting for its order to fill) | `exness_order_type`, `reason` | |
| `Execution` | `mark_price`, `closed_size`, `stop_order_type` | `order_type` | `deal_type`, `position_id`, `profit_currency` (currency of `exec_pnl`), `open_spread`, `close_spread` | `order_type` |
| `Position` | `take_profit`, `stop_loss`, `trailing_stop`, `cum_realised_pnl`, `adl_rank_indicator` | | `swap`, `commission`, `margin_rate`, `hmr_leverage_period` | |
| `Balance` | `borrowed`, `accrued_interest` (spot margin) | | | |
| `Totals` | | | `currency`, `leverage` | |

## Account settings

`set_leverage`, `set_position_mode` and `set_margin_mode` (on the client, with
a request model) answer once the exchange applied
the setting: the answer is a 200 with `request_id`, not a command. Without an
instrument, a mode applies to the whole account.

The exchange refuses a value the account already has (`InvalidRequestError`).
Read `AccountSettings` from the order-data stream first and change only what
differs.

## History

`get_order_history` and `get_execution_history` read one page of closed
orders and of executions; `iter_order_history` and `iter_execution_history`
walk every page.

- A first page names the account and the filters: instrument, time range
  (timezone-aware `datetime`s), and for orders status and side.
- `next_cursor` names the next page and carries the first page's filters: pass
  it alone, with `limit` if you like.
- A page holds `limit` (`page_size`) rows: 1 to 500, 50 when omitted. Any
  other value raises `ValueError` before a request is sent.
- A page can be empty and still have a `next_cursor`: keep reading until a
  page has none. `trading_order_history.py` reads pages by hand.
- `available_history` and `max_history_seconds` say how far back the
  exchange keeps history.

## Commands are asynchronous

A trading command's answer (`place_order`, `cancel_order`, ...) is the
contract's 202. It means the gateway accepted the command, not that the
exchange ran it:
- `place_order` returns `order_id`, `request_id` and `command_id`.
- The outcome arrives on the events stream: `order`, `execution` and
  `position` frames, or a `commandError` frame carrying the command's
  `command_id`.

The SDK never waits for an outcome on its own.

## Retries

| Operation | Automatic retry |
|---|---|
| `list_accounts`, `get_connector_capabilities`, `get_order_history`, `get_execution_history` | yes |
| `place_order` | yes, with the same `idempotency_key` and the same bytes: a repeat never places a second order |
| `cancel_order` | yes: the contract says a repeated cancel never touches another order |
| `amend_order`, `cancel_all_orders`, `close_position`, `close_all_positions`, `add_position_tp_sl` | never |
| `set_leverage`, `set_position_mode`, `set_margin_mode` | never: a repeat of an applied setting is refused with 400 |

- **What is retried:** 429 (after `Retry-After`), 5xx, and lost connections.
  The policy is `RetryPolicy(max_attempts=3)`: exponential backoff with full
  jitter, and at least `Retry-After`. Pass `retry=` to the client to change it,
  or `retry=NO_RETRY` to disable it.
- **What is never retried:** 400, 401, 403 and 404 fail again the same way.
- **Signing:** every attempt is signed anew.
- **Bulk operations:** the contract calls cancel-all and close-all safe to
  repeat. The SDK still never repeats them, because a repeat can catch orders
  or positions created in between.

## Errors

Every exception is a `ChartingError`:

| Exception | When |
|---|---|
| `InvalidRequestError` | 400 `invalid_argument` |
| `AuthenticationError` | 401: the key, signature or timestamp |
| `PermissionDeniedError` | 403 |
| `NotFoundError` | 404 |
| `RateLimitError` | 429; `retry_after` and `rate_limit` say when to try again |
| `ServerError` | 5xx on a read |
| `ApiError` | the base of the above: `status_code`, `code`, `message`, `rate_limit` |
| `TransportError` | the request got no answer |
| `CommandOutcomeUnknownError` | a trading command got no answer, or a 5xx, after it was sent. It may or may not have run: follow the events stream, and repeat `place_order` only with its `idempotency_key` |
| `ResponseValidationError` | a successful answer did not match the SDK's model (a newer gateway). A command that got it was accepted |
| `StreamError` | a stream could not be opened: refused (`status_code`, `code`), or no HTTP answer at all, such as an unreachable gateway or a handshake timeout (`status_code` is `None`); or it lost its connection, or skipped a `seq` |

- `client.rate_limit` holds the quota window of the latest response.
- Errors carry no credentials or signature headers.
- Error answers carry no request id; successful command answers carry
  `request_id`.

## Streams

```python
from chartingcom.trading import ReconnectPolicy, Reconnected, UnknownFrame

async with client.events(account_id, "bybit", reconnect=ReconnectPolicy()) as stream:
    async for frame in stream:
        match frame:
            case Reconnected():
                ...  # frames were missed; the next frame is a snapshot that replaces your state
            case UnknownFrame(data=data, error=error):
                ...  # newer than the SDK, or malformed: never dropped silently
```

**Opening a stream:**
- `client.events(account_id, connector_code, labels)` and
  `client.order_data(account_id, connector_code, exchange, symbol, throttling_delay_ms)`
  open a stream with a signed handshake. `connector_code` is required, as in
  the REST trading commands.
- A refused handshake raises `StreamError` with the HTTP `status_code` and the
  contract's `code`.

**Frames:**
- Each frame is decoded by its `type` into its model: `SnapshotFrame`,
  `OrderFrame`, `ExecutionFrame`, `PositionFrame`, `BalanceFrame`,
  `CommandErrorFrame`, `WarningFrame`, `ErrorFrame`; and
  for order data, `OrderDataSnapshotFrame`, `BuyingPowerFrame` and the rest.
- A frame the SDK cannot decode comes as an `UnknownFrame` holding the raw
  JSON. That happens when a frame type, field or enum value is newer than the
  SDK, or the frame is malformed.
- `seq` is checked to be 1, 2, 3, ... within a connection. A gap raises
  `StreamError` (`code` `sequence_gap`).
- `commandError` and `warning` frames are ordinary frames; they don't end the
  stream.

**Ending and reconnecting:**
- An `error` frame is the last frame of its connection.
- Without `reconnect`, iteration ends after an `error` frame. A connection lost
  without one raises `StreamError`.
- With `reconnect`, a stream that ended with a transient error (one whose
  `error` frame carries `retryAfter`) or lost its connection is reopened, with
  backoff and at least `retryAfter`.
- A `Reconnected` frame marks the gap. Frames sent while the connection was
  down (fills, command outcomes) are not recovered. The new connection's
  snapshot replaces the account state, and `seq` restarts at 1.
- Errors that are not transient (`permission_denied`, `not_found`,
  `exchange_access_lost`) end the stream.
- A reconnect whose handshake fails is tried again, within `max_attempts`,
  after no answer, a 429 or a 5xx, as REST requests are. A 400, 401, 403 or
  404 ends the stream with `StreamError` at once.

**Other behaviour:**
- `await stream.wait_for(predicate, timeout_s)` reads until a frame matches.
- Pings are answered by the websockets library.

## Signing

`Signer`, `SigningAuth` (an `httpx.Auth`) and `sign_headers` implement the
contract's "Signing requests":
- the message is timestamp + API key + receive window + payload;
- the payload is the raw query of a GET or a stream handshake, or the raw body
  of a POST, exactly as sent;
- the timestamp is in Unix milliseconds, and the receive window defaults to
  5000 ms (`recv_window_ms=`).

Use `sign_headers` to sign a request built by hand.

## Limitations

- **Async only.** There is no synchronous client.
- **A gateway newer than the SDK:**
  - a new enum value fails a REST response with `ResponseValidationError`;
  - on a stream, it gives an `UnknownFrame`.
- **The signature covers neither the method nor the path.** This is a property
  of the contract.
