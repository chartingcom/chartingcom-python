# Generated from the Charting marketdata API's contracts: https://charting.com/docs
# Do not edit by hand.

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, RootModel


class FootprintRow(RootModel[list[Any]]):
    """
    One price row as the positional array [price, volumeBuy, volumeSell, tradesCountBuy, tradesCountSell]. price is the lower bound of the half-open interval [price, price + rowSize); price and volumes are decimal strings, trade counts are integers. Future fields extend the array, so clients must ignore extra trailing elements.
    """

    root: Annotated[
        list[Any],
        Field(examples=[["84500", "349.05247", "260.16653", 34101, 27199]], min_length=5),
    ]
    """
    One price row as the positional array [price, volumeBuy, volumeSell, tradesCountBuy, tradesCountSell]. price is the lower bound of the half-open interval [price, price + rowSize); price and volumes are decimal strings, trade counts are integers. Future fields extend the array, so clients must ignore extra trailing elements.
    """


class TpoBlockSize(StrEnum):
    """
    Duration of each TPO time block.
    """

    FIELD_30M = "30m"
    FIELD_1H = "1h"
    FIELD_2H = "2h"
    FIELD_4H = "4h"


class TpoMergeSessions(StrEnum):
    """
    MERGE_ALL merges all sessions into one profile per period. GROUP_BY_TYPE builds one profile per session type per period.
    """

    MERGE_ALL = "MERGE_ALL"
    GROUP_BY_TYPE = "GROUP_BY_TYPE"


class TpoRow(RootModel[list[Any]]):
    """
    One price row as the positional array [price, blockIndexes, volumeBuy, volumeSell]. price is the lower bound of the half-open interval [price, price + rowSize); blockIndexes are indexes into TpoProfile.blocks (0 = block A, 1 = B, ...); price and volumes are decimal strings. Future fields extend the array, so clients must ignore extra trailing elements.
    """

    root: Annotated[
        list[Any],
        Field(
            examples=[
                [
                    "84500",
                    [4, 5, 6, 7, 8, 12, 13, 14, 20, 21, 22, 30, 31],
                    "349.05247",
                    "260.16653",
                ]
            ],
            min_length=4,
        ),
    ]
    """
    One price row as the positional array [price, blockIndexes, volumeBuy, volumeSell]. price is the lower bound of the half-open interval [price, price + rowSize); blockIndexes are indexes into TpoProfile.blocks (0 = block A, 1 = B, ...); price and volumes are decimal strings. Future fields extend the array, so clients must ignore extra trailing elements.
    """


class CountRange(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    from_: Annotated[int, Field(alias="from", ge=1)]
    to: Annotated[int, Field(ge=1)]
    step: Annotated[int, Field(ge=1)]


class Error(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    code: str
    """
    Stable public error code.
    """
    message: str
    """
    Human-readable public error message.
    """


class ErrorResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    error: Error


class PositiveSeconds(RootModel[int]):
    root: Annotated[int, Field(ge=1)]


class SecurityAsset(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    code: Annotated[str, Field(examples=["BTC"])]
    name: Annotated[str | None, Field(examples=["Bitcoin"])] = None


class SecurityPricePrecision(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    price_from: Annotated[str | None, Field(alias="priceFrom")] = None
    """
    Range start as a decimal string; omitted means from zero.
    """
    price_to: Annotated[str | None, Field(alias="priceTo")] = None
    """
    Range end as a decimal string; omitted means no upper bound.
    """
    precision: int


class SecurityExchange(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    code: Annotated[str, Field(examples=["CXBNCE"])]
    """
    charting.com exchange code as returned by /api/v1/marketdata/exchanges.
    """
    name: str | None = None
    timezone: Annotated[str | None, Field(examples=["America/New_York"])] = None
    """
    IANA timezone of the marketdata (candle boundaries), not the exchange location.
    """


class SessionType(StrEnum):
    MAINSESSION = "MAINSESSION"
    PRE_MARKET = "PRE_MARKET"
    POST_MARKET = "POST_MARKET"
    OVERNIGHT = "OVERNIGHT"


class TimestampQuery(RootModel[str]):
    root: str
    """
    Unix seconds (for example 1790000000) or RFC3339 timestamp.
    """


class TimeframeCountRule(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    unit: str
    suffix: str
    ranges: list[CountRange]


class FootprintTimeframeId(RootModel[str]):
    root: Annotated[str, Field(examples=["1h"])]
    """
    Public timeframe id restricted to minute (1m-59m), hour (1h-24h), day (1d-31d), week (1w-4w), or month (1M) frames.
    """


class SessionTypeQuery(RootModel[str]):
    root: Annotated[str, Field(examples=["MAINSESSION"])]
    """
    Optional session filter; MAINSESSION, PRE_MARKET, POST_MARKET, OVERNIGHT. Repeat the parameter or pass comma-separated values. Defaults to MAINSESSION.
    """


class FootprintSessionTypeQuery(RootModel[str]):
    root: Annotated[str, Field(examples=["MAINSESSION"])]
    """
    Optional session filter; MAINSESSION, PRE_MARKET, POST_MARKET, OVERNIGHT. Repeat the parameter or pass comma-separated values. When omitted, profiles of every session type are delivered.
    """


class ThrottlingDelay(RootModel[int]):
    root: Annotated[int, Field(ge=0, le=60000)] = 0
    """
    Throttling delay in milliseconds; a positive delay coalesces updates into at most one frame per delay, 0 or omitted applies no gateway-side throttling.
    """


class StreamMeta(BaseModel):
    """
    Echo of the normalized subscription parameters.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    exchange: Annotated[str, Field(examples=["CXBNCE"])]
    """
    charting.com exchange code as returned by /api/v1/marketdata/exchanges.
    """
    symbol: Annotated[str, Field(examples=["BTC/USDT"])]
    """
    charting.com security symbol as returned by /api/v1/marketdata/exchanges/{exchange}/securities. In a path segment a slash must be percent-encoded (BTC/USDT is requested as BTC%2FUSDT).
    """
    timeframe: Annotated[str, Field(examples=["1h"])]
    """
    Timeframe id returned by /api/v1/marketdata/timeframes. Canonical suffixes include M for months and Q for quarters.
    """


class OrderBookMeta(BaseModel):
    """
    Echo of the normalized subscription parameters; depth is the effective value after the default is applied.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    exchange: Annotated[str, Field(examples=["CXBNCE"])]
    """
    charting.com exchange code as returned by /api/v1/marketdata/exchanges.
    """
    symbol: Annotated[str, Field(examples=["BTC/USDT"])]
    """
    charting.com security symbol as returned by /api/v1/marketdata/exchanges/{exchange}/securities. In a path segment a slash must be percent-encoded (BTC/USDT is requested as BTC%2FUSDT).
    """
    depth: int
    """
    Levels per side; 0 means the full book.
    """


class StreamCandle(BaseModel):
    """
    Candle properties filtered by the properties query parameter; the timestamp is always present. Prices and volume are decimal strings.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    timestamp: AwareDatetime
    open: str | None = None
    high: str | None = None
    low: str | None = None
    close: str | None = None
    volume: str | None = None
    session_type: Annotated[SessionType | None, Field(alias="sessionType")] = None


class OrderBookLevel(RootModel[list[str]]):
    """
    One price level as the positional array [price, size] of decimal strings. In updates size "0" removes the level. Levels are keyed by numeric price value, so "1.5" and "1.50" are the same level.
    """

    root: Annotated[list[str], Field(examples=[["109250.5", "0.42"]], max_length=2, min_length=2)]
    """
    One price level as the positional array [price, size] of decimal strings. In updates size "0" removes the level. Levels are keyed by numeric price value, so "1.5" and "1.50" are the same level.
    """


class OrderBookFrame(BaseModel):
    """
    Levels listed best price first: bids descending, asks ascending. The timestamp is the exchange timestamp of the underlying upstream batch.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    timestamp: AwareDatetime
    bids: list[OrderBookLevel]
    asks: list[OrderBookLevel]


class Code(StrEnum):
    """
    Stable public error code.
    """

    CANCELED = "canceled"
    INVALID_ARGUMENT = "invalid_argument"
    UNAUTHENTICATED = "unauthenticated"
    PERMISSION_DENIED = "permission_denied"
    NOT_FOUND = "not_found"
    CONFLICT = "conflict"
    RATE_LIMITED = "rate_limited"
    TOO_MUCH_DATA = "too_much_data"
    DEADLINE_EXCEEDED = "deadline_exceeded"
    UNIMPLEMENTED = "unimplemented"
    UNAVAILABLE = "unavailable"
    UPSTREAM_ERROR = "upstream_error"


class ErrorBody(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    code: Code
    """
    Stable public error code.
    """
    message: str
    """
    Human-readable public error message.
    """


class CandleFrame(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )
    type: Literal["candle"]
    meta: StreamMeta
    tag: int | None = None
    """
    Subscription tag echoed from the upstream stream item when present; informational.
    """
    is_last: Annotated[bool, Field(alias="isLast")]
    """
    Echo of the upstream replay boundary flag. A subscriber joining an already-running shared stream receives the latest cached frame with its original flag and may never see true, so do not rely on isLast to detect the end of the replay.
    """
    candle: StreamCandle


class CandleErrorFrame(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )
    type: Literal["error"]
    meta: StreamMeta
    tag: int | None = None
    """
    Subscription tag echoed from the upstream stream item when present; informational.
    """
    error: ErrorBody


class FootprintRowSizeFrame(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )
    type: Literal["rowSize"]
    meta: StreamMeta
    row_size: Annotated[str, Field(alias="rowSize")]
    """
    Price increment per row, in quote currency units.
    """


class FootprintRangeTruncatedFrame(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )
    type: Literal["rangeTruncated"]
    meta: StreamMeta
    first_bound_time: Annotated[int, Field(alias="firstBoundTime")]
    """
    The bound the answer actually starts at, in Unix seconds.
    """


class FootprintErrorFrame(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )
    type: Literal["error"]
    meta: StreamMeta
    error: ErrorBody


class OrderBookSnapshotFrame(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )
    type: Literal["orderbook"]
    meta: OrderBookMeta
    snapshot: OrderBookFrame


class OrderBookUpdateFrame(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )
    type: Literal["orderbook"]
    meta: OrderBookMeta
    update: OrderBookFrame


class OrderBookErrorFrame(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )
    type: Literal["error"]
    meta: OrderBookMeta
    error: ErrorBody


class CandlesStreamFrame(RootModel[CandleFrame | CandleErrorFrame]):
    root: Annotated[CandleFrame | CandleErrorFrame, Field(discriminator="type")]
    """
    A frame of the `candles` channel, by its `type`.
    """


class OrderbookStreamFrame(RootModel[OrderBookSnapshotFrame | OrderBookUpdateFrame | OrderBookErrorFrame]):
    root: OrderBookSnapshotFrame | OrderBookUpdateFrame | OrderBookErrorFrame
    """
    A frame of the `orderbook` channel, by its `type`.
    """


class Candle(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    timestamp: AwareDatetime
    open: str
    high: str
    low: str
    close: str
    volume: str
    session_type: Annotated[SessionType, Field(alias="sessionType")]


class CandlesMeta(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    exchange: Annotated[str, Field(examples=["CXBNCE"])]
    """
    charting.com exchange code as returned by /api/v1/marketdata/exchanges.
    """
    symbol: Annotated[str, Field(examples=["BTC/USDT"])]
    """
    charting.com security symbol as returned by /api/v1/marketdata/exchanges/{exchange}/securities. In a path segment a slash must be percent-encoded (BTC/USDT is requested as BTC%2FUSDT).
    """
    timeframe: Annotated[str, Field(examples=["1h"])]
    """
    Timeframe id returned by /api/v1/marketdata/timeframes. Canonical suffixes include M for months and Q for quarters.
    """


class CandlesResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    meta: CandlesMeta
    candles: list[Candle]


class FootprintProfile(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    profile_start: Annotated[AwareDatetime, Field(alias="profileStart")]
    profile_end: Annotated[AwareDatetime | None, Field(alias="profileEnd")] = None
    session_type: Annotated[SessionType, Field(alias="sessionType")]
    row_size: Annotated[str, Field(alias="rowSize")]
    """
    Price increment per row, in quote currency units. Identical for every profile of one response, and every row price is a whole multiple of it. Echo this value back as the rowSizeValue query parameter to pin a follow-up request to the same grid.
    """
    rows: list[FootprintRow]
    """
    Price rows ordered from lowest to highest price.
    """
    total_volume_sell: Annotated[str, Field(alias="totalVolumeSell")]
    total_volume_buy: Annotated[str, Field(alias="totalVolumeBuy")]
    total_trades_count_sell: Annotated[int, Field(alias="totalTradesCountSell")]
    total_trades_count_buy: Annotated[int, Field(alias="totalTradesCountBuy")]


class FootprintResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    meta: CandlesMeta
    profiles: list[FootprintProfile]


class FootprintRowSizeScaleResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    meta: CandlesMeta
    row_size_step: Annotated[str, Field(alias="rowSizeStep")]
    """
    The quantum of the scale, in quote currency units. A rowSizeValue that is a whole multiple of this within [minRowSize, maxRowSize] comes back verbatim. The least common grid of the security's tick size and the coarsest stored price grid of the measured window; divided by the tick size it is always a whole number of ticks.
    """
    min_row_size: Annotated[str, Field(alias="minRowSize")]
    """
    The smallest row size a request is answered with; anything below comes back as this. Equal to rowSizeStep unless the per-profile row limit binds on the widest profile period of the window.
    """
    max_row_size: Annotated[str, Field(alias="maxRowSize")]
    """
    Advisory upper end of the scale: the widest profile period's price range on the step grid. Larger values are served but render every profile as a single row.
    """


class TpoProfile(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    open_trading_day: Annotated[AwareDatetime, Field(alias="openTradingDay")]
    """
    First trading day of the profile period.
    """
    profile_end: Annotated[AwareDatetime | None, Field(alias="profileEnd")] = None
    """
    End time of the last session included in this profile, exclusive.
    """
    session_type: Annotated[SessionType, Field(alias="sessionType")]
    """
    With MERGE_ALL this is the type of the first session used to build the profile.
    """
    row_size: Annotated[str, Field(alias="rowSize")]
    """
    Effective price increment per row, in quote currency units.
    """
    point_of_control: Annotated[str | None, Field(alias="pointOfControl")] = None
    """
    Price of the row with the highest number of active time blocks.
    """
    initial_balance_high: Annotated[str | None, Field(alias="initialBalanceHigh")] = None
    """
    Highest price row reached during the first two time blocks.
    """
    initial_balance_low: Annotated[str | None, Field(alias="initialBalanceLow")] = None
    """
    Lowest price row reached during the first two time blocks.
    """
    blocks: list[int]
    """
    Active time block start offsets in seconds relative to openTradingDay, in block order. Blocks are not necessarily contiguous across session gaps; the last block of a session may be shorter than blockSize.
    """
    rows: list[TpoRow]
    """
    Price rows ordered from lowest to highest price.
    """


class TpoResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    meta: CandlesMeta
    profiles: list[TpoProfile]


class Exchange(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    code: Annotated[str, Field(examples=["CXBNCE"])]
    """
    charting.com exchange code as returned by /api/v1/marketdata/exchanges.
    """
    name: str | None = None
    source_codes: Annotated[list[str] | None, Field(alias="sourceCodes")] = None
    """
    Original exchange codes/names used by upstream sources for this exchange.
    """
    mic: str | None = None
    acronym: str | None = None
    country_code: Annotated[str | None, Field(alias="countryCode")] = None
    timezone: Annotated[str | None, Field(examples=["America/New_York"])] = None
    """
    IANA timezone of the marketdata (candle boundaries), not the exchange location.
    """


class ExchangesResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    exchanges: list[Exchange]


class Security(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    symbol: Annotated[str, Field(examples=["BTC/USDT"])]
    """
    charting.com security symbol as returned by /api/v1/marketdata/exchanges/{exchange}/securities. In a path segment a slash must be percent-encoded (BTC/USDT is requested as BTC%2FUSDT).
    """
    name: str | None = None
    source_symbol: Annotated[str | None, Field(alias="sourceSymbol")] = None
    """
    Original symbol/ticker as it is listed on the exchange.
    """
    isin: Annotated[str | None, Field(deprecated=True)] = None


class SearchHit(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    symbol: Annotated[str, Field(examples=["BTC/USDT"])]
    """
    charting.com security symbol as returned by /api/v1/marketdata/exchanges/{exchange}/securities. In a path segment a slash must be percent-encoded (BTC/USDT is requested as BTC%2FUSDT).
    """
    exchange: Annotated[str, Field(examples=["CXBNCE"])]
    """
    charting.com exchange code as returned by /api/v1/marketdata/exchanges.
    """
    name: Annotated[str | None, Field(examples=["Bitcoin / Tether"])] = None
    type: Annotated[str | None, Field(examples=["Crypto"])] = None
    """
    Top-level security type; also accepted by the type search parameter.
    """
    base_asset: Annotated[str | None, Field(alias="baseAsset", examples=["BTC"])] = None
    """
    Base asset code (BTC in BTC/USDT).
    """
    quote_asset: Annotated[str | None, Field(alias="quoteAsset", examples=["USDT"])] = None
    """
    Quote asset code (USDT in BTC/USDT).
    """


class SearchResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    hits: list[SearchHit]
    """
    Hits in ranking order.
    """


class SecurityDetails(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    symbol: Annotated[str, Field(examples=["BTC/USDT"])]
    """
    charting.com security symbol as returned by /api/v1/marketdata/exchanges/{exchange}/securities. In a path segment a slash must be percent-encoded (BTC/USDT is requested as BTC%2FUSDT).
    """
    name: str | None = None
    source_symbol: Annotated[str | None, Field(alias="sourceSymbol")] = None
    """
    Ticker as listed on the exchange itself.
    """
    isin: Annotated[str | None, Field(deprecated=True)] = None
    cusip: str | None = None
    status: Annotated[str | None, Field(examples=["ACTIVE"])] = None
    """
    Security status; publicly served securities are ACTIVE, AVAILABLE, or PRELIST.
    """
    type: Annotated[str | None, Field(examples=["Crypto"])] = None
    """
    Top-level security type.
    """
    subtype: str | None = None
    """
    More specific security class when it differs from type.
    """
    base_asset: Annotated[SecurityAsset | None, Field(alias="baseAsset")] = None
    quote_asset: Annotated[SecurityAsset | None, Field(alias="quoteAsset")] = None
    price_precision: Annotated[int | None, Field(alias="pricePrecision")] = None
    """
    Number of decimal places of the price.
    """
    tick_size: Annotated[str | None, Field(alias="tickSize", examples=["0.01"])] = None
    """
    Minimum price step as a decimal string.
    """
    price_precisions: Annotated[list[SecurityPricePrecision] | None, Field(alias="pricePrecisions")] = None
    """
    Per price range precision table; when present it takes priority over pricePrecision.
    """
    volume_precision: Annotated[int | None, Field(alias="volumePrecision")] = None
    """
    Number of decimal places of the volume.
    """
    contract_size: Annotated[str | None, Field(alias="contractSize")] = None
    """
    Contract size as a decimal string (futures and options).
    """
    contract_inversed: Annotated[bool | None, Field(alias="contractInversed")] = None
    """
    True for inversed contracts (futures and options).
    """


class SecurityDetailsResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    exchange: SecurityExchange
    security: SecurityDetails


class Timeframe(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    id: Annotated[str, Field(examples=["1h"])]
    """
    Timeframe id returned by /api/v1/marketdata/timeframes. Canonical suffixes include M for months and Q for quarters.
    """
    unit: str
    count: Annotated[int, Field(ge=1)]
    label: str | None = None


class TimeframesResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    timeframes: list[Timeframe]
    count_rules: Annotated[list[TimeframeCountRule], Field(alias="countRules")]
    """
    Which counts each unit accepts: any id made of a count within one of the unit's ranges (stepping by step) followed by its suffix is a valid timeframe, for example 3m, 2h, or 6M.
    """


class FootprintProfileFrame(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )
    type: Literal["footprint"]
    meta: StreamMeta
    is_last: Annotated[bool, Field(alias="isLast")]
    """
    True on the frame that ends the initial snapshot; delivered exactly once per subscription.
    """
    profile: FootprintProfile | None = None


class FootprintStreamFrame(
    RootModel[FootprintRowSizeFrame | FootprintRangeTruncatedFrame | FootprintProfileFrame | FootprintErrorFrame]
):
    root: Annotated[
        FootprintRowSizeFrame | FootprintRangeTruncatedFrame | FootprintProfileFrame | FootprintErrorFrame,
        Field(discriminator="type"),
    ]
    """
    A frame of the `footprint` channel, by its `type`.
    """


class SecuritiesResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    exchange: SecurityExchange
    securities: list[Security]
