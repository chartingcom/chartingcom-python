# Connector capabilities

What each connector accepts, by market. The API answers the same at run time,
and its answer is authoritative:

```python
caps = await client.get_connector_capabilities("bybit")
spot = caps.markets.spot                 # None: the connector does not trade spot
limit = spot and spot.place_order and spot.place_order.limit
if limit and limit.tp_sl:
    ...                                  # take_profit/stop_loss can be attached to a spot limit order
```

An absent object means the operation is not supported. A request the
connector does not support is rejected.

## Order types

| Connector, market | `market` | `limit` time in force | `stop` (`trigger_by`) | `trailing_stop` |
|---|---|---|---|---|
| `bybit` spot | yes | GTC, IOC, FOK | last, mark, index | no |
| `bybit` perpetuals | yes | GTC, IOC, FOK | last, mark, index | no |
| `binance_spot` | yes | GTC, IOC, FOK | last | market and limit; `percent` distance |
| `binance_usdm` | yes | GTC, IOC, FOK | last, mark | market only; `percent` distance, `trigger_by` last or mark |
| `exness` CFDs | yes | not set | last; stop-market only | no |
| `lighter` spot | yes | GTC, IOC | no | no |
| `lighter` perpetuals | yes | GTC, IOC | mark | no |
| `aster_spot` | yes | GTC, IOC | last | no |
| `aster` perpetuals | yes | GTC, IOC | last, mark | market only; `percent` distance, `trigger_by` last or mark |

## Order options

| Connector, market | `quantity` unit | `market_unit` | `slippage_tolerance` | `take_profit`/`stop_loss` on the order | `reduce_only` | `is_leverage` |
|---|---|---|---|---|---|---|
| `bybit` spot | base asset | base, quote | price steps, percent | limit orders, without `stop` | no | yes |
| `bybit` perpetuals | base asset (linear), USD (inverse) | base | price steps, percent | market and limit orders, also with `stop` | yes | no |
| `binance_spot` | base asset | base, quote (base with `stop` or `trailing_stop`) | no | limit orders, without `stop` (OTO/OTOCO list) | no | no |
| `binance_usdm` | base asset | base | no | no: use `add_position_tp_sl` | yes | no |
| `exness` CFDs | lots | base | no | market and limit orders, without `stop` | no | no |
| `lighter` spot | base asset | base | percent | no | no | no |
| `lighter` perpetuals | base asset | base | percent | market and limit orders, without `stop` | yes | no |
| `aster_spot` | base asset | base, quote (quote: a buy only, and not with `stop`) | no | no | no | no |
| `aster` perpetuals | base asset | base | no | market and limit orders, without `stop` | yes | no |

## Amending orders

| Connector, market | Limit orders | Conditional orders | Quantity change |
|---|---|---|---|
| `bybit` | in place | in place | yes |
| `binance_spot` | replaced | replaced | yes |
| `binance_usdm` | in place | replaced | yes |
| `exness` | in place | in place | no |
| `lighter` spot | in place | no | yes |
| `lighter` perpetuals | in place | in place | yes |
| `aster_spot` | replaced | replaced | yes |
| `aster` perpetuals | in place | replaced | yes |

- **Replaced:** the exchange cannot amend in place. The amend cancels the
  order and places a new one with a new `order_id`. The new order's
  `replaces_order_id` points to the old one.
- **Trailing-stop orders** cannot be amended on any connector. Cancel the
  order and place a new one.

## Positions

Derivatives and CFDs only.

| Connector | `add_position_tp_sl` | `close_position` slippage tolerance |
|---|---|---|
| `bybit` perpetuals | any `size`; limit or market | price steps, percent |
| `binance_usdm` | any `size`; market only (`limit_price` rejected) | no |
| `exness` | the whole position only; market only | no |
| `lighter` perpetuals | any `size`; limit or market | percent |
| `aster` perpetuals | the whole position only; market only | no |

