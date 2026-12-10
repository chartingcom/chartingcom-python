# chartingcom.marketdata: async Python SDK of the Charting marketdata API

An asynchronous Python client of the Charting marketdata API: its REST
operations and its WebSocket streams. It is the `chartingcom.marketdata`
module of the `chartingcom` package.

- Python 3.12 or newer; built on httpx, websockets and pydantic (v2).
- The data models are generated from the API's contracts. The client, retries
  and streams are hand-written.

What it covers:

| What | Client method |
|---|---|
| Exchanges | `list_exchanges()` |
| The securities of an exchange | `list_exchange_securities(exchange)` |
| One security's details | `get_exchange_security(exchange, symbol)` |
| Timeframes | `list_timeframes()` |
| Historical candles | `list_candles(exchange, symbol, timeframe, ...)` |
| Live candles (stream) | `candles(exchange, symbol, timeframe, ...)` |

Volume footprint, TPO profiles, instrument search and the order book stream
are coming next.

## API key

The marketdata API takes an API key with the marketdata read scope
(`marketdata:all:read`). Create one in
[Account settings](https://charting.com/settings/account), under
**Login & Security** and **Personal API Tokens**, and export it:

```bash
export CHARTING_API_KEY=...
```

- The key is sent as it is, in the `x-api-key` header. Nothing is signed: the
  client needs no private key.
- A key without the scope is refused with `PermissionDeniedError` (403).
- All keys of an account share its credit quota.

Full guide: [Authentication](https://charting.com/docs/platform-api/authentication).

## Installation

From the root of a checkout of the `chartingcom-python` repository, into a
virtual environment:

```bash
python3 -m venv .venv
.venv/bin/pip install .
```

The repository's README has the pinned install (`requirements.txt`).

## Quick start

The last 24 hourly candles of BTC/USDT on Binance:

```python
import asyncio
import os

from chartingcom.marketdata import AsyncMarketdataClient


async def main() -> None:
    async with AsyncMarketdataClient(api_key=os.environ["CHARTING_API_KEY"]) as client:
        answer = await client.list_candles("CXBNCE", "BTC/USDT", "1h", limit=24)
        for candle in answer.candles:
            print(candle.timestamp, candle.open, candle.high, candle.low, candle.close, candle.volume)


asyncio.run(main())
```

- `async with` closes the client's connections at the end.
- Prices and volumes are decimal strings, never floats: use
  `Decimal(candle.close)`.
- `candle.timestamp` is an aware `datetime`.

## Examples

Runnable scripts in [examples/](../examples/):

| Example | What it shows |
|---|---|
| `marketdata_list_exchanges.py` | the exchanges and their codes |
| `marketdata_find_instrument.py` | an exchange's securities, and one security's tick size and precision |
| `marketdata_historical_candles.py` | timeframes, a window of candles, the quota left |
| `marketdata_candles_stream.py` | live candles with reconnects |

## Instruments

A security is named by two codes the catalog returns: the exchange `code`
(`CXBNCE`) and the security's `symbol` (`BTC/USDT`). Every other operation
takes them.

```python
exchanges = await client.list_exchanges()                     # code, name, timezone
securities = await client.list_exchange_securities("CXBNCE")  # symbol, source_symbol, name
details = await client.get_exchange_security("CXBNCE", "BTC/USDT")
print(details.security.tick_size, details.security.price_precision)
```

- `symbol` is Charting's; `source_symbol` is the exchange's own ticker
  (`BTCUSDT`). Requests take `symbol`.
- A symbol may contain a slash; the client encodes it.
- Which exchanges you see may depend on your account: some broker venues are
  listed only to owners of a matching trading account. Don't rely on a fixed
  list.
- An exchange whose data is licensed for the Charting app only is refused with
  `PermissionDeniedError`, code `data_license_restricted`. No other symbol and
  no retry helps.

## Historical candles

`list_candles(exchange, symbol, timeframe, ...)` returns `CandlesResponse`:
`meta` (what was asked) and `candles`.

The window is an anchor and a size:

| Arguments | Window |
|---|---|
| none | the last 1000 candles |
| `limit=n` | the last `n` candles |
| `to=t` | the 1000 candles up to `t` |
| `from_=t` | 1000 candles from `t` on |
| `from_=t, limit=n` or `from_=t, period_s=s` | from `t`, `n` candles or `s` seconds forward |
| `to=t, limit=n` or `to=t, period_s=s` | up to `t`, `n` candles or `s` seconds back |
| `from_=t1, to=t2` | from `t1` to `t2` |

- `from_` and `to` take an aware `datetime` or Unix seconds (`int`). A naive
  `datetime` is refused (`ValueError`).
- `period_s` and `limit` exclude each other, and neither goes with both
  `from_` and `to`. Tick timeframes take `from_` and `limit` only.
- A request is limited to 10000 estimated candles. A wider one is refused with
  `InvalidRequestError`, code `too_much_data`: narrow the window.
- `session_types` filters by session (`SessionType.MAINSESSION`,
  `PRE_MARKET`, `POST_MARKET`, `OVERNIGHT`).
- Cost: 1 credit per candle, at least 1000 per request.

**Timeframes.** `list_timeframes()` returns the timeframes candles are served
in (`1m`, `1h`, ...) and `count_rules`, the multiples the API also accepts
(for example `3m` or `2h`). Pass the `id`.

## Live candles

`candles(exchange, symbol, timeframe, ...)` opens the candle stream: the
latest candle, then every update of the forming one.

```python
from chartingcom.marketdata import ReconnectPolicy, Reconnected
from chartingcom.marketdata.models import CandleErrorFrame, CandleFrame

async with client.candles("CXBNCE", "BTC/USDT", "1m", reconnect=ReconnectPolicy()) as stream:
    async for frame in stream:
        match frame:
            case CandleFrame(candle=candle):
                print(candle.timestamp, candle.close)
            case Reconnected():
                print("reconnected: updates in between were lost")
            case CandleErrorFrame(error=error):
                print("stream error:", error.code, error.message)
```

- A `CandleFrame` holds a `StreamCandle`: the candle's fields, each `None`
  unless the subscription asked for it. By default it asks for all.
- `properties=["CLOSE", "VOLUME"]` keeps only some fields (`OPEN`, `HIGH`,
  `LOW`, `CLOSE`, `VOLUME`, `SESSION_TYPE`). The timestamp is always there.
- `is_last` echoes the upstream's replay flag. A stream that joins one already
  running may never see `True`: don't use it to find the end of the replay.
- `throttling_delay_ms` (up to 60000) coalesces updates into at most one
  frame per delay. 0 or none: every update.
- Cost: 10 credits per subscription, charged again in every quota window it
  stays open in. A renewal the quota cannot cover ends the stream with a
  `rate_limited` error frame.

## Streams

- **Use `async with`.** A stream is opened once; open another from the client
  for a new subscription.
- **Frames are models.** Each frame is decoded into the model of its `type`.
  A frame the SDK cannot decode (a newer frame type, field or enum value) is
  delivered as `UnknownFrame` (`data`, `error`), and the stream goes on.
- **A terminal `error` frame ends the connection.** Its `error.code` says why.
- **Without `reconnect`,** the stream ends after a terminal frame, and a
  connection lost without one raises `StreamError`.
- **With `reconnect=ReconnectPolicy()`,** the stream is reopened after a lost
  connection and after a transient error frame (`unavailable`,
  `deadline_exceeded`, `upstream_error`, `canceled`), with exponential backoff
  and jitter. A `Reconnected` frame (`attempt`, `reason`) marks the gap:
  updates sent meanwhile are lost, and the new connection starts over with the
  latest candle. Any other error frame (`not_found`, `permission_denied`,
  `rate_limited`, ...) ends the stream. A refused reopen that would be refused
  again (400, 401, 403, 404) raises `StreamError`.
- **`wait_for(matches, timeout_s)`** reads frames until one matches.
- The client sends nothing on a stream; the subscription is in the handshake.

## Retries

Every REST operation is a read, so each is retried under the client's
`RetryPolicy` (default: 3 attempts, exponential backoff with full jitter, at
least the `Retry-After` the gateway sent). Retried: 429, 5xx and lost
connections. A refused request (400, 401, 403, 404) is not.

```python
from chartingcom.marketdata import NO_RETRY, RetryPolicy

AsyncMarketdataClient(api_key=key, retry=RetryPolicy(max_attempts=5))
AsyncMarketdataClient(api_key=key, retry=NO_RETRY)
```

## Errors

Every exception is a `ChartingError`:

| Exception | When |
|---|---|
| `InvalidRequestError` | 400: `invalid_argument`, or `too_much_data` (narrow the window) |
| `AuthenticationError` | 401: the key was not accepted |
| `PermissionDeniedError` | 403: `permission_denied` (the key lacks the scope), or `data_license_restricted` |
| `NotFoundError` | 404: the exchange or the symbol is not served |
| `RateLimitError` | 429: the quota window is spent; `retry_after` and `rate_limit` say when to try again |
| `ServerError` | 5xx, after the retries |
| `ApiError` | the base of the above: `status_code`, `code`, `message`, `rate_limit` |
| `TransportError` | the request got no answer |
| `ResponseValidationError` | a successful answer did not match the SDK's model (a newer gateway) |
| `StreamError` | a stream could not be opened: refused (`status_code`, `code`), or no HTTP answer at all (`status_code` is `None`); or it lost its connection |

- `client.rate_limit` holds the quota window of the latest response: `limit`,
  `remaining` and `reset_at` (epoch seconds).
- Errors carry no API key.

## Credits and quota

Requests are metered in credits against the account's quota window, shared by
all its API keys: 100000 credits per 60 seconds for REST, and a separate
window for streams (1000 credits per 300 seconds). Each operation's price is
above and in the API reference. Full guide:
[Credits and limits](https://charting.com/docs/platform-api/limits).

## Limitations

- Async only.
- History is REST only: the candle stream replays the latest candle, not a
  range.
- Not yet in the SDK: volume footprint, TPO profiles, instrument search, the
  footprint and order book streams.
