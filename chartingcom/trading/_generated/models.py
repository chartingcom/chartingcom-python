# Generated from the Charting trading API's contracts: https://charting.com/platform-api
# Do not edit by hand.

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, RootModel


class ErrorCode(StrEnum):
    INVALID_ARGUMENT = "invalid_argument"
    UNAUTHENTICATED = "unauthenticated"
    PERMISSION_DENIED = "permission_denied"
    NOT_FOUND = "not_found"
    METHOD_NOT_ALLOWED = "method_not_allowed"
    RATE_LIMITED = "rate_limited"
    CANCELED = "canceled"
    BAD_GATEWAY = "bad_gateway"
    UNAVAILABLE = "unavailable"
    DEADLINE_EXCEEDED = "deadline_exceeded"


class Instrument(BaseModel):
    """
    A security as the marketdata part of the API names it. Internal ids and GUIDs are not accepted.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    exchange: Annotated[str, Field(examples=["CXBNCE"])]
    """
    Charting exchange code as returned by /api/v1/marketdata/exchanges.
    """
    symbol: Annotated[str, Field(examples=["BTC/USDT"])]
    """
    Charting security symbol as returned by /api/v1/marketdata/exchanges/{exchange}/securities.
    """


class ContractType(StrEnum):
    LINEAR = "linear"
    INVERSE = "inverse"


class MarketType(StrEnum):
    SPOT = "spot"
    PERPETUAL = "perpetual"
    CFD = "cfd"


class Side(StrEnum):
    BUY = "buy"
    SELL = "sell"


class PositionSide(StrEnum):
    """
    Side of the position. Required in hedge mode, where an instrument can
    hold a long and a short position at once; must be omitted in one-way
    mode.

    """

    LONG = "long"
    SHORT = "short"


class PositionMode(StrEnum):
    ONE_WAY = "oneWay"
    HEDGE = "hedge"


class TriggerBy(StrEnum):
    """
    Price the trigger watches. Omitted means the exchange's default.
    """

    LAST_PRICE = "lastPrice"
    MARK_PRICE = "markPrice"
    INDEX_PRICE = "indexPrice"


class TriggerDirection(StrEnum):
    """
    Whether the trigger fires when the price rises to or falls to the trigger price.
    """

    RISES_TO = "risesTo"
    FALLS_TO = "fallsTo"


class SlippageTolerance(BaseModel):
    """
    How far a market order may fill from the best opposite quote at
    placement (best ask for a buy, best bid for a sell); the rest of the
    order is cancelled. Set exactly one of `priceSteps` and `percent`.
    Which ones a connector accepts is in its capabilities; their bounds
    are in `instrumentInfo.slippage` of the order-data stream. A value outside
    the bounds is sent as the nearest bound.

    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    price_steps: Annotated[
        str | None,
        Field(
            alias="priceSteps",
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ] = None
    """
    A number of price steps.
    """
    percent: Annotated[
        str | None,
        Field(
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ] = None
    """
    Percent of the quote; "0.5" means 0.5%.
    """


class Stop(BaseModel):
    """
    The order waits off the book until the price reaches `triggerPrice`.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    trigger_price: Annotated[
        str,
        Field(
            alias="triggerPrice",
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ]
    """
    Positive decimal number as a string; zero is rejected.
    """
    trigger_direction: Annotated[TriggerDirection, Field(alias="triggerDirection")]
    trigger_by: Annotated[TriggerBy | None, Field(alias="triggerBy")] = None


class TrailingStopActivation(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    price: Annotated[
        str,
        Field(
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ]
    """
    Positive decimal number as a string; zero is rejected.
    """
    direction: TriggerDirection | None = None
    """
    The side from which the price reaches `price`. Required on
    Binance spot; on Binance USD-M it follows from the order side,
    so leave it unset.

    """


class TrailingStopDistance(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    price: Annotated[
        str | None,
        Field(
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ] = None
    """
    An absolute price distance.
    """
    percent: Annotated[
        str | None,
        Field(
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ] = None
    """
    Percent of the best price; "1.5" means 1.5%.
    """


class TpSl(BaseModel):
    """
    A take-profit or stop-loss.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    trigger_price: Annotated[
        str,
        Field(
            alias="triggerPrice",
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ]
    """
    Positive decimal number as a string; zero is rejected.
    """
    limit_price: Annotated[
        str | None,
        Field(
            alias="limitPrice",
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ] = None
    """
    Price of the limit order placed on trigger. Omitted means a market order.
    """
    trigger_by: Annotated[TriggerBy | None, Field(alias="triggerBy")] = None


class CancelOrderRequest(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    connector_code: Annotated[str, Field(alias="connectorCode", examples=["binance_usdm"])]
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    order_id: Annotated[str, Field(alias="orderId", min_length=1)]
    """
    Charting id of the order, as returned by /api/v1/trading/order/create or sent on the events stream.
    """


class PlaceOrderResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    order_id: Annotated[str, Field(alias="orderId")]
    """
    Charting id of the order.
    """
    request_id: Annotated[str, Field(alias="requestId")]
    """
    Id of this request, for support.
    """
    command_id: Annotated[str, Field(alias="commandId")]
    """
    Id of the command this request queued. A `commandError` frame of the
    events stream carries it when the command fails.

    """


class OrderFilter(StrEnum):
    LIMIT = "limit"
    CONDITIONAL = "conditional"
    TPSL = "tpsl"


class PositionRef(BaseModel):
    """
    The position: either `positionId`, or `instrument` (with
    `positionSide` in hedge mode). Not both.

    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    position_id: Annotated[str | None, Field(alias="positionId")] = None
    """
    Id of the position, as sent in `positionId` on the events stream.
    """
    instrument: Instrument | None = None
    position_side: Annotated[PositionSide | None, Field(alias="positionSide")] = None


class ClosePositionRequest(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    connector_code: Annotated[str, Field(alias="connectorCode", examples=["binance_usdm"])]
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    position: PositionRef
    slippage_tolerance: Annotated[SlippageTolerance | None, Field(alias="slippageTolerance")] = None
    """
    How far the closing market order may fill from the best quote. The kinds a connector accepts are in `closePosition` of its capabilities.
    """


class UnrealizedPnlSign(StrEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"


class AddPositionTpSlRequest(BaseModel):
    """
    Set at least one of `takeProfit` and `stopLoss`.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    connector_code: Annotated[str, Field(alias="connectorCode", examples=["binance_usdm"])]
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    position: PositionRef
    size: Annotated[
        str,
        Field(
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ]
    """
    Part of the position the take-profit/stop-loss protects, in the position's quantity unit.
    """
    take_profit: Annotated[TpSl | None, Field(alias="takeProfit")] = None
    stop_loss: Annotated[TpSl | None, Field(alias="stopLoss")] = None


class AddPositionTpSlResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    request_id: Annotated[str, Field(alias="requestId")]
    """
    Id of this request, for support.
    """
    command_id: Annotated[str, Field(alias="commandId")]
    """
    Id of the command this request queued. A `commandError` frame of the
    events stream carries it when the command fails.

    """
    pair_id: Annotated[str, Field(alias="pairId")]
    """
    Id of the take-profit/stop-loss pair; the created orders carry it.
    """


class AcceptedResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    request_id: Annotated[str, Field(alias="requestId")]
    """
    Id of this request, for support.
    """
    command_id: Annotated[str, Field(alias="commandId")]
    """
    Id of the command this request queued. A `commandError` frame of the
    events stream carries it when the command fails.

    """


class QuantityUnit(StrEnum):
    """
    Unit of `quantity`, of a position's `size` and of `quantity` bounds:
    `baseAsset` - the base asset (BTC of BTC/USDT); `lots` - the
    exchange's lots of `contractSize` base-asset units each (Exness: 1 lot
    of EURUSD is 100000 EUR); `quoteAsset` - the quote asset (Bybit
    inverse contracts are sized in USD).

    """

    BASE_ASSET = "baseAsset"
    LOTS = "lots"
    QUOTE_ASSET = "quoteAsset"


class AffiliateCategory(StrEnum):
    AFFILIATE = "affiliate"
    OWNED = "owned"
    NON_AFFILIATE = "nonAffiliate"


class AccountType(StrEnum):
    EXNESS_STANDARD_CENT = "exnessStandardCent"
    EXNESS_STANDARD = "exnessStandard"
    EXNESS_PRO = "exnessPro"
    EXNESS_ZERO = "exnessZero"
    EXNESS_RAW_SPREAD = "exnessRawSpread"


class AccountStatus(StrEnum):
    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"


class MarketUnit(StrEnum):
    BASE = "base"
    QUOTE = "quote"


class SlippageToleranceKind(StrEnum):
    PRICE_STEPS = "priceSteps"
    PERCENT = "percent"


class TpSlCapabilities(BaseModel):
    """
    Take-profit/stop-loss can be attached to this order type.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    with_trigger: Annotated[bool, Field(alias="withTrigger")]
    """
    Whether `takeProfit`/`stopLoss` can be combined with `stop` on the same order.
    """


class TrailingStopDistanceKind(StrEnum):
    PRICE = "price"
    PERCENT = "percent"


class AmendRules(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    replaces_order: Annotated[bool, Field(alias="replacesOrder")]
    """
    The exchange cannot amend in place: an amend cancels the order and
    places a new one, which continues under a new `orderId` (see the
    `notification` frame of the events stream, `order.kind`
    `replaced`).

    """
    quantity_change_unsupported: Annotated[bool, Field(alias="quantityChangeUnsupported")]
    """
    The exchange cannot change the quantity of a working order; an amend with a different `quantity` is rejected.
    """


class ClosePositionCapabilities(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    slippage_tolerance: Annotated[list[SlippageToleranceKind] | None, Field(alias="slippageTolerance")] = None
    """
    Which of `slippageTolerance.priceSteps` and `slippageTolerance.percent` are accepted. Empty means slippage tolerance is not accepted.
    """


class AddPositionTpSlCapabilities(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    whole_position_only: Annotated[bool, Field(alias="wholePositionOnly")]
    """
    The take-profit/stop-loss must protect the whole position; a `size` other than the position size is rejected.
    """
    limit_price_unsupported: Annotated[bool, Field(alias="limitPriceUnsupported")]
    """
    The take-profit/stop-loss closes at market; `limitPrice` is rejected.
    """


class TrailingStopAmendCapabilities(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )


class TimeInForce(StrEnum):
    GTC = "gtc"
    IOC = "ioc"
    FOK = "fok"


class ExnessTotals(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    account_id: Annotated[str | None, Field(alias="accountId")] = None
    currency: str | None = None
    leverage: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    trade_mode: Annotated[str | None, Field(alias="tradeMode")] = None
    account_status: Annotated[str | None, Field(alias="accountStatus")] = None
    execution_mode: Annotated[str | None, Field(alias="executionMode")] = None


class BybitBalance(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    borrowed: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Borrowed for margin trading (spot margin accounts).
    """
    spot_borrow: Annotated[
        str | None,
        Field(alias="spotBorrow", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    accrued_interest: Annotated[
        str | None,
        Field(
            alias="accruedInterest",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """


class TpSlLeg(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    pair_id: Annotated[str | None, Field(alias="pairId")] = None
    """
    Both legs of one pair carry it; `pairId` of /api/v1/trading/position/add-tpsl.
    """
    pair_created_at: Annotated[AwareDatetime | None, Field(alias="pairCreatedAt")] = None


class OrderStatus(StrEnum):
    ACCEPTED = "accepted"
    PLACED = "placed"
    PENDING = "pending"
    PARTIALLY_FILLED = "partiallyFilled"
    FILLED = "filled"
    PARTIALLY_FILLED_CLOSED = "partiallyFilledClosed"
    REJECTED = "rejected"
    CANCELED = "canceled"
    CLOSED = "closed"


class PositionSideOrBoth(StrEnum):
    LONG = "long"
    SHORT = "short"
    BOTH = "both"


class ExecType(StrEnum):
    TRADE = "trade"
    FUNDING = "funding"
    ADL_TRADE = "adlTrade"
    BUST_TRADE = "bustTrade"
    SETTLE = "settle"
    DELIVERY = "delivery"
    BLOCK_TRADE = "blockTrade"


class DecimalBounds(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    min: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    max: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    step: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    precision: int | None = None
    """
    Decimal places the exchange accepts, on `price`, `quantity` and `cost`. Absent when zero or not reported; `step` is authoritative.
    """


class TrailingStopBounds(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    rises_to: Annotated[DecimalBounds | None, Field(alias="risesTo")] = None
    falls_to: Annotated[DecimalBounds | None, Field(alias="fallsTo")] = None
    percent_step: Annotated[
        str | None,
        Field(alias="percentStep", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """


class SlippageBounds(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    price_steps: Annotated[DecimalBounds | None, Field(alias="priceSteps")] = None
    percent: DecimalBounds | None = None


class Fees(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    taker: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    maker: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """


class LeverageControlReason(StrEnum):
    FIXED_BY_INSTRUMENT = "fixedByInstrument"
    CONTROLLED_BY_ACCOUNT = "controlledByAccount"


class LeverageControlMode(StrEnum):
    NONE = "none"
    READ_ONLY = "readOnly"
    EDITABLE = "editable"


class CommissionCharge(StrEnum):
    BOTH_SIDES_ON_OPEN = "bothSidesOnOpen"
    ROUND_TURN = "roundTurn"


class CommissionBasis(StrEnum):
    PER_LOT = "perLot"
    PER_MILLION_TURNOVER = "perMillionTurnover"


class CommissionTier(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    value: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    volume_from: Annotated[
        str | None,
        Field(alias="volumeFrom", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    volume_to: Annotated[
        str | None,
        Field(alias="volumeTo", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Absent on the last, unbounded tier.
    """


class DayOfWeek(StrEnum):
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"


class AssetMode(StrEnum):
    SINGLE_ASSET = "singleAsset"
    MULTI_ASSETS = "multiAssets"


class AssetCollateral(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    asset: str
    collateral_enabled: Annotated[bool, Field(alias="collateralEnabled")]


class BuyingPowerSide(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    asset: str
    margin: Annotated[str, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")]
    """
    Amount that can be traded, with leverage or borrowing.
    """
    available: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Spot only. Amount that can be traded from own funds.
    """


class RiskLimits(BaseModel):
    """
    Derivatives only.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    initial_margin_rate: Annotated[
        str | None,
        Field(
            alias="initialMarginRate",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    maintenance_margin_rate: Annotated[
        str | None,
        Field(
            alias="maintenanceMarginRate",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    position_limit: Annotated[
        str | None,
        Field(alias="positionLimit", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """


class SpotMarginBorrow(BaseModel):
    """
    Spot margin only. Borrowing terms for the instrument.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    interest_rate_buy: Annotated[
        str | None,
        Field(
            alias="interestRateBuy",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    interest_rate_sell: Annotated[
        str | None,
        Field(
            alias="interestRateSell",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    max_trade_amount_buy: Annotated[
        str | None,
        Field(
            alias="maxTradeAmountBuy",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    max_trade_amount_sell: Annotated[
        str | None,
        Field(
            alias="maxTradeAmountSell",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """


class MarginMode(StrEnum):
    CROSS = "cross"
    ISOLATED = "isolated"
    PORTFOLIO = "portfolio"


class OrderKind(StrEnum):
    """
    What the order does. `other` is a kind this API version does not describe; `exchangeOrderType` then names it.
    """

    MARKET = "market"
    LIMIT = "limit"
    TAKE_PROFIT_MARKET = "takeProfitMarket"
    TAKE_PROFIT_LIMIT = "takeProfitLimit"
    STOP_LOSS_MARKET = "stopLossMarket"
    STOP_LOSS_LIMIT = "stopLossLimit"
    CONDITIONAL_MARKET = "conditionalMarket"
    CONDITIONAL_LIMIT = "conditionalLimit"
    TPSL = "tpsl"
    TRAILING_STOP_MARKET = "trailingStopMarket"
    TRAILING_STOP_LIMIT = "trailingStopLimit"
    OTHER = "other"


class StopOrderType(StrEnum):
    TAKE_PROFIT = "takeProfit"
    STOP_LOSS = "stopLoss"
    TRAILING_STOP = "trailingStop"
    STOP = "stop"
    PARTIAL_TAKE_PROFIT = "partialTakeProfit"
    PARTIAL_STOP_LOSS = "partialStopLoss"
    TPSL_ORDER = "tpslOrder"
    OCO_ORDER = "ocoOrder"
    BIDIRECTIONAL_TPSL_ORDER = "bidirectionalTpslOrder"
    MM_RATE_CLOSE = "mmRateClose"
    TRAILING_PROFIT = "trailingProfit"


class TpSlState(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    trigger_price: Annotated[
        str | None,
        Field(alias="triggerPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    limit_price: Annotated[
        str | None,
        Field(alias="limitPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    trigger_by: Annotated[TriggerBy | None, Field(alias="triggerBy")] = None


class TrailingStopActivationState(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    price: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    direction: TriggerDirection | None = None


class TrailingStopDistanceState(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    price: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    percent: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """


class HmrLeveragePeriod(BaseModel):
    """
    Higher margin requirements (Exness): a window in which the exchange caps
    the leverage of what is opened, for example around news releases.

    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    start: AwareDatetime | None = None
    end: AwareDatetime | None = None
    period_id: Annotated[str | None, Field(alias="periodId")] = None
    """
    The exchange's id of the window; the same id across updates is the same window, possibly with moved bounds.
    """
    effective_leverage: Annotated[
        str | None,
        Field(
            alias="effectiveLeverage",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Leverage applied to what is opened during the window.
    """


class NotificationOrderKind(StrEnum):
    PLACED = "placed"
    FAILURE = "failure"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    UPDATED = "updated"
    REPLACED = "replaced"
    FAILED_REPLACE = "failedReplace"
    REPLACE_STATUS_UNKNOWN = "replaceStatusUnknown"
    REPLACE_ORDER_LOST = "replaceOrderLost"


class TpSlKind(StrEnum):
    TAKE_PROFIT = "takeProfit"
    STOP_LOSS = "stopLoss"
    SPOT_BRACKET = "spotBracket"
    TAKE_PROFIT_STOP_LOSS = "takeProfitStopLoss"


class NotificationPositionKind(StrEnum):
    CLOSED = "closed"
    REVERSED = "reversed"


class NotificationTpSl(BaseModel):
    """
    What an add or replace take-profit/stop-loss request asked for; `message` is set when it failed.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    message: str | None = None
    position: PositionRef | None = None
    pair_id: Annotated[str | None, Field(alias="pairId")] = None
    take_profit: Annotated[TpSlState | None, Field(alias="takeProfit")] = None
    stop_loss: Annotated[TpSlState | None, Field(alias="stopLoss")] = None
    size: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """


class NotificationClosePosition(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    message: str | None = None
    position: PositionRef | None = None


class HmrEntry(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    instrument: Instrument | None = None
    start: AwareDatetime | None = None
    end: AwareDatetime | None = None
    effective_leverage: Annotated[
        str | None,
        Field(
            alias="effectiveLeverage",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    leverage: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    The instrument's leverage outside the window.
    """


class ExnessOrder(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    exness_order_type: Annotated[str | None, Field(alias="exnessOrderType")] = None
    reason: str | None = None
    event_id: Annotated[str | None, Field(alias="eventId")] = None
    operation_id: Annotated[str | None, Field(alias="operationId")] = None
    parent_operation_id: Annotated[str | None, Field(alias="parentOperationId")] = None
    client_request_id: Annotated[str | None, Field(alias="clientRequestId")] = None
    transaction_status: Annotated[str | None, Field(alias="transactionStatus")] = None


class BinanceSpotOrder(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    order_list_id: Annotated[str | None, Field(alias="orderListId")] = None
    """
    Id of the OCO/OTO/OTOCO list the order is a leg of. Cancelling any leg cancels the whole list.
    """
    waits_for_working_order: Annotated[bool | None, Field(alias="waitsForWorkingOrder")] = None
    """
    A pending leg of an OTO/OTOCO list whose working order has not filled yet.
    """


class BybitOrder(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    cum_exec_fee: Annotated[
        str | None,
        Field(alias="cumExecFee", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    tpsl_mode: Annotated[str | None, Field(alias="tpslMode")] = None
    trigger_by: Annotated[TriggerBy | None, Field(alias="triggerBy")] = None
    tp_trigger_by: Annotated[TriggerBy | None, Field(alias="tpTriggerBy")] = None
    sl_trigger_by: Annotated[TriggerBy | None, Field(alias="slTriggerBy")] = None


class OrderType(StrEnum):
    MARKET = "market"
    LIMIT = "limit"


class ExnessPosition(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    state: str | None = None
    initial_volume: Annotated[
        str | None,
        Field(alias="initialVolume", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    margin_rate: Annotated[
        str | None,
        Field(alias="marginRate", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    commission: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    swap: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    create_time: Annotated[str | None, Field(alias="createTime")] = None
    rollover_time: Annotated[str | None, Field(alias="rolloverTime")] = None
    hmr_leverage_period: Annotated[HmrLeveragePeriod | None, Field(alias="hmrLeveragePeriod")] = None
    """
    The window in force, or else the nearest upcoming one. A position opened before the window keeps its regular margin.
    """


class BybitPosition(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    created_time: Annotated[AwareDatetime | None, Field(alias="createdTime")] = None
    take_profit: Annotated[
        str | None,
        Field(alias="takeProfit", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    stop_loss: Annotated[
        str | None,
        Field(alias="stopLoss", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    trailing_stop: Annotated[
        str | None,
        Field(alias="trailingStop", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    cum_realised_pnl: Annotated[
        str | None,
        Field(alias="cumRealisedPnl", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    cur_realised_pnl: Annotated[
        str | None,
        Field(alias="curRealisedPnl", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    adl_rank_indicator: Annotated[int | None, Field(alias="adlRankIndicator")] = None
    """
    Auto-deleveraging rank from 1 to 5: the higher, the sooner the position is deleveraged. Absent when the position has none.
    """


class TerminalErrorCode(StrEnum):
    EXCHANGE_ACCESS_LOST = "exchange_access_lost"
    NOT_FOUND = "not_found"
    PERMISSION_DENIED = "permission_denied"
    RATE_LIMITED = "rate_limited"
    SLOW_CONSUMER = "slow_consumer"
    UNAVAILABLE = "unavailable"
    BAD_GATEWAY = "bad_gateway"
    DEADLINE_EXCEEDED = "deadline_exceeded"


class BybitSnapshot(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    margin_mode: Annotated[MarginMode | None, Field(alias="marginMode")] = None


class ExnessSpreads(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    open_spread: Annotated[
        str | None,
        Field(alias="openSpread", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    close_spread: Annotated[
        str | None,
        Field(alias="closeSpread", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """


class CurrencyRate(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    base_asset: Annotated[str, Field(alias="baseAsset")]
    quote_asset: Annotated[str, Field(alias="quoteAsset")]
    rate: Annotated[str, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")]
    """
    Decimal number as a string.
    """


class CommandErrorCode(StrEnum):
    INVALID_ARGUMENT = "invalid_argument"
    FAILED_PRECONDITION = "failed_precondition"
    PERMISSION_DENIED = "permission_denied"
    NOT_FOUND = "not_found"
    ALREADY_EXISTS = "already_exists"
    RESOURCE_EXHAUSTED = "resource_exhausted"
    UNAVAILABLE = "unavailable"
    DEADLINE_EXCEEDED = "deadline_exceeded"
    INTERNAL = "internal"


class WarningReason(StrEnum):
    EXCHANGE_SESSION = "exchangeSession"
    DATA_MAY_BE_MISSING = "dataMayBeMissing"


class SnapshotExchangeSpecific(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    bybit: BybitSnapshot | None = None


class ExchangeError(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    code: str | None = None
    message: str | None = None


class ExecutionRebateExchangeSpecific(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    exness: ExnessSpreads | None = None


class TerminalError(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    code: TerminalErrorCode
    """
    `exchange_access_lost` - the exchange no longer accepts the
    account's API key (expired, revoked or invalid): reconnect the
    account in Charting. `not_found` - the account or connector
    was removed. `permission_denied` - the API key was revoked or
    lost the scope `trading:access:write`. `slow_consumer` - the
    client did not read its frames fast enough. The others are
    transient: reconnect after `retryAfter`.

    """
    message: str
    retry_after: Annotated[int | None, Field(alias="retryAfter")] = None
    """
    Seconds to wait before reconnecting, when the error is transient.
    """


class BuyingPowerFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["buyingPower"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    buy: BuyingPowerSide | None = None
    sell: BuyingPowerSide | None = None
    total_equity: Annotated[
        str | None,
        Field(alias="totalEquity", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """


class RiskLimitsFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["riskLimits"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    risk_limits: Annotated[RiskLimits, Field(alias="riskLimits")]
    spot_margin_borrow: Annotated[SpotMarginBorrow | None, Field(alias="spotMarginBorrow")] = None


class CurrencyRatesFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["currencyRates"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    rates: list[CurrencyRate]


class CommandErrorFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["commandError"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    command_id: Annotated[str | None, Field(alias="commandId")] = None
    """
    The `commandId` the REST response of the failed request returned.
    Match the failure to the request by it.

    """
    order_id: Annotated[str | None, Field(alias="orderId")] = None
    """
    The order the failed request was about, when it named one.
    """
    code: CommandErrorCode
    message: str
    """
    Human-readable reason.
    """
    exchange_error: Annotated[ExchangeError | None, Field(alias="exchangeError")] = None
    """
    The exchange's own error, when it returned one.
    """


class MarginModeFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["marginMode"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    margin_mode: Annotated[MarginMode, Field(alias="marginMode")]


class SpotMarginTradeFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["spotMarginTrade"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    enabled: bool


class ExecutionRebateFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["executionRebate"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    exec_id: Annotated[str, Field(alias="execId")]
    order_id: Annotated[str, Field(alias="orderId")]
    label: Annotated[str | None, Field(examples=["grid-btc-1"])] = None
    user_rebate_usdt: Annotated[
        str | None,
        Field(alias="userRebateUsdt", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    exchange_specific: Annotated[ExecutionRebateExchangeSpecific | None, Field(alias="exchangeSpecific")] = None


class HmrLeverageFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["hmrLeverage"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    period: HmrLeveragePeriod | None = None


class WarningFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["warning"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    reason: WarningReason
    message: str


class ErrorFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["error"]
    error: TerminalError


class Error(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    code: ErrorCode
    """
    Stable error code.
    """
    message: str


class Market(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    market_type: Annotated[MarketType, Field(alias="marketType")]
    contract_type: Annotated[ContractType | None, Field(alias="contractType")] = None
    """
    Derivatives markets only.
    """


class MarketOrder(BaseModel):
    """
    The order executes at the market price.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    market_unit: Annotated[MarketUnit | None, Field(alias="marketUnit")] = None
    """
    Spot only: whether `quantity` is in the base asset (BTC of BTC/USDT) or
    the quote asset (USDT). Omitted means the exchange's default.

    """
    slippage_tolerance: Annotated[SlippageTolerance | None, Field(alias="slippageTolerance")] = None


class LimitOrder(BaseModel):
    """
    The order rests on the book at `price` or better.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    price: Annotated[
        str,
        Field(
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ]
    """
    Positive decimal number as a string; zero is rejected.
    """
    time_in_force: Annotated[TimeInForce | None, Field(alias="timeInForce")] = None
    """
    Good till cancelled, immediate or cancel, fill or kill.
    """


class TrailingStop(BaseModel):
    """
    Makes the order itself a trailing-stop order: it triggers once the
    price retraces by `distance` from the best price reached since
    activation. Which distance kinds a connector accepts is in its
    capabilities (`trailingStop`); percent bounds are in
    `instrumentInfo.trailingStop` of the order-data stream.

    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    distance: TrailingStopDistance
    """
    Set exactly one of `price` and `percent`.
    """
    activation: TrailingStopActivation | None = None
    """
    The stop starts trailing once the price reaches `price`. Omitted means it trails from the next trade.
    """
    trigger_by: Annotated[TriggerBy | None, Field(alias="triggerBy")] = None


class Order(BaseModel):
    """
    An order: set exactly one of `market` and `limit`, and at most one of
    `stop` and `trailingStop`.

    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    side: Side
    quantity: Annotated[
        str,
        Field(
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ]
    """
    Quantity, in the unit given by `instrumentInfo.quantityUnit` of the order-data stream.
    """
    market: MarketOrder | None = None
    limit: LimitOrder | None = None
    stop: Stop | None = None
    trailing_stop: Annotated[TrailingStop | None, Field(alias="trailingStop")] = None
    take_profit: Annotated[TpSl | None, Field(alias="takeProfit")] = None
    """
    Take-profit attached to the order, sent to the exchange in the same
    request as the order, so it is placed with it or not at all. With
    `stopLoss` the two form one group: when one triggers, the other is
    cancelled. How a connector carries it differs, and its
    capabilities say whether it accepts it (`tpSl` of the order type):

    - Bybit: attached to the order; on derivatives, once the order
      fills, it becomes a separate take-profit/stop-loss order on the
      position, linked by `parentOrderId` and `tpSlLeg.pairId`.
    - Binance spot: an order list (OTO with one of them, OTOCO with
      both) of the order and pending legs that wait for it to fill.
      Requires `limit`, and no `stop`, `trailingStop` or
      `reduceOnly`. Cancelling any leg cancels the whole list.
    - Binance USD-M: not accepted. Place the order, then protect the
      position with /api/v1/trading/position/add-tpsl.
    - Exness: price levels set on the order and its position, not
      separate orders.

    """
    stop_loss: Annotated[TpSl | None, Field(alias="stopLoss")] = None
    """
    Stop-loss attached to the order; see `takeProfit`.
    """
    reduce_only: Annotated[bool | None, Field(alias="reduceOnly")] = None
    """
    Derivatives only. The order may only reduce the position, never open or increase it.
    """
    is_leverage: Annotated[bool | None, Field(alias="isLeverage")] = None
    """
    Spot only. Trade on margin (borrowing) where the account has spot margin enabled.
    """
    position_mode: Annotated[PositionMode | None, Field(alias="positionMode")] = None
    """
    The account's position mode as sent in `accountSettings.positionMode` of the order-data stream.
    """


class AmendedMarketOrder(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    market_unit: Annotated[MarketUnit | None, Field(alias="marketUnit")] = None


class PlaceOrderRequest(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    connector_code: Annotated[str, Field(alias="connectorCode", examples=["binance_usdm"])]
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    instrument: Instrument
    label: Annotated[str | None, Field(examples=["grid-btc-1"], min_length=1)] = None
    """
    Your tag for the orders of one strategy or script. Cancelling orders
    in bulk can be narrowed to one label.

    """
    order: Order


class CancelAllOrdersRequest(BaseModel):
    """
    Scope: one `instrument`, one `market`, or neither for every order of
    the account. Not both.

    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    connector_code: Annotated[str, Field(alias="connectorCode", examples=["binance_usdm"])]
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    instrument: Instrument | None = None
    market: Market | None = None
    label: Annotated[str | None, Field(examples=["grid-btc-1"], min_length=1)] = None
    """
    Only orders carrying this label are cancelled. Omitted means orders with any label or none.
    """
    side: Side | None = None
    """
    Cancel only buy or only sell orders. Omitted means both.
    """
    order_filter: Annotated[OrderFilter | None, Field(alias="orderFilter")] = None
    """
    Cancel only one kind of order: resting limit orders, conditional
    (stop) orders, or take-profit/stop-loss orders. Omitted means
    every kind.

    """


class CloseAllPositionsRequest(BaseModel):
    """
    Scope: one `instrument`, one `market`, or neither for every position
    of the account. Not both. A spot instrument is rejected; spot
    positions matched by a market or by the whole account are skipped.

    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    connector_code: Annotated[str, Field(alias="connectorCode", examples=["binance_usdm"])]
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    instrument: Instrument | None = None
    market: Market | None = None
    position_side: Annotated[PositionSide | None, Field(alias="positionSide")] = None
    """
    Hedge mode only. Close only the long or only the short position. Omitted means both.
    """
    unrealized_pnl: Annotated[UnrealizedPnlSign | None, Field(alias="unrealizedPnl")] = None
    """
    Close only positions in profit (`positive`, zero included) or in loss (`negative`). Omitted means both.
    """


class AccountInfo(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    title: Annotated[str, Field(examples=["Main Binance"])]
    """
    The account's title as shown in Charting.
    """
    connector_codes: Annotated[list[str], Field(alias="connectorCodes")]
    """
    Connectors of the account; the values of `connectorCode` in other requests.
    """
    exchanges: list[str] | None = None
    """
    Exchange codes, as in /api/v1/marketdata/exchanges, the account trades.
    """
    markets: list[Market] | None = None
    """
    Markets the account trades.
    """
    status: AccountStatus
    """
    Whether the exchange still accepts the account's API key.
    `expired` - the key outlived `expiredAt`; `revoked` - the exchange
    rejected it, for example because it was deleted there. A
    non-active account sends nothing to the exchange until the key is
    replaced in Charting. Meaningless once `isDeleted` is true.

    """
    is_deleted: Annotated[bool, Field(alias="isDeleted")]
    """
    The connection was deleted. Deleted accounts stay listed so that
    past orders and executions can be resolved, but they cannot trade.

    """
    expired_at: Annotated[AwareDatetime | None, Field(alias="expiredAt")] = None
    """
    When the exchange API key expires, if it does. Captured when the key was saved; not refreshed.
    """
    api_key_suffix: Annotated[str | None, Field(alias="apiKeySuffix", examples=["7Qx2"])] = None
    """
    Last four characters of the exchange API key.
    """
    is_demo: Annotated[bool | None, Field(alias="isDemo")] = None
    """
    An exchange demo account.
    """
    is_fast_connect: Annotated[bool | None, Field(alias="isFastConnect")] = None
    """
    Connected through the exchange's OAuth flow rather than a pasted key.
    """
    account_type: Annotated[AccountType | None, Field(alias="accountType")] = None
    """
    Exchange account type, where the rebate rate depends on it (Exness). Absent elsewhere.
    """
    affiliate_category: Annotated[AffiliateCategory | None, Field(alias="affiliateCategory")] = None
    user_vip_level: Annotated[str | None, Field(alias="userVipLevel")] = None
    user_rebate_rate: Annotated[str | None, Field(alias="userRebateRate", pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    total_rebate_rate: Annotated[str | None, Field(alias="totalRebateRate", pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None


class AccountListResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    accounts: list[AccountInfo]


class TrailingStopCapabilities(BaseModel):
    """
    The order type accepts `trailingStop`. Absent means it does not.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    distance_kinds: Annotated[list[TrailingStopDistanceKind] | None, Field(alias="distanceKinds")] = None
    """
    Which of `trailingStop.distance.price` and `trailingStop.distance.percent` are accepted.
    """
    trigger_by: Annotated[list[TriggerBy] | None, Field(alias="triggerBy")] = None
    """
    Values accepted in `trailingStop.triggerBy`. Empty means it must be omitted.
    """


class AmendOrderCapabilities(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    limit_orders: Annotated[AmendRules | None, Field(alias="limitOrders")] = None
    """
    Working limit orders can be amended.
    """
    conditional_orders: Annotated[AmendRules | None, Field(alias="conditionalOrders")] = None
    """
    Conditional orders waiting for their trigger can be amended.
    """
    trailing_stop_orders: Annotated[TrailingStopAmendCapabilities | None, Field(alias="trailingStopOrders")] = None
    """
    Present when orders with a trailing stop can be amended. Absent means amending one fails; cancel it and place a new one.
    """


class LimitOrderCapabilities(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    time_in_force: Annotated[list[TimeInForce] | None, Field(alias="timeInForce")] = None
    tp_sl: Annotated[TpSlCapabilities | None, Field(alias="tpSl")] = None
    trailing_stop: Annotated[TrailingStopCapabilities | None, Field(alias="trailingStop")] = None


class MarketOrderCapabilities(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    market_units: Annotated[list[MarketUnit] | None, Field(alias="marketUnits")] = None
    """
    Values accepted in `market.marketUnit`.
    """
    conditional_market_units: Annotated[list[MarketUnit] | None, Field(alias="conditionalMarketUnits")] = None
    """
    Values accepted in `market.marketUnit` when the order also has `stop`.
    """
    slippage_tolerance: Annotated[list[SlippageToleranceKind] | None, Field(alias="slippageTolerance")] = None
    """
    Which of `slippageTolerance.priceSteps` and `slippageTolerance.percent` are accepted. Empty means slippage tolerance is not accepted.
    """
    tp_sl: Annotated[TpSlCapabilities | None, Field(alias="tpSl")] = None
    trailing_stop: Annotated[TrailingStopCapabilities | None, Field(alias="trailingStop")] = None


class TotalsExchangeSpecific(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    exness: ExnessTotals | None = None


class BalanceExchangeSpecific(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    bybit: BybitBalance | None = None


class LeverageControl(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    mode: LeverageControlMode | None = None
    reason: LeverageControlReason | None = None
    """
    For `readOnly` only.
    """
    description: str | None = None


class ExnessCommissions(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    tiers: list[CommissionTier] | None = None
    currency: str | None = None
    """
    Currency of every tier value; not necessarily the quote asset.
    """
    basis: CommissionBasis | None = None
    charge: CommissionCharge | None = None
    """
    `bothSidesOnOpen` - the value applies to each side and both are charged at open; `roundTurn` - the value is the whole charge.
    """


class SwapDayMultiplier(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    day: DayOfWeek | None = None
    multiplier: int | None = None
    """
    Nights a rollover on this day charges (3 for the one covering the weekend).
    """


class ExnessAccountSettings(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    hmr_leverage_period: Annotated[HmrLeveragePeriod | None, Field(alias="hmrLeveragePeriod")] = None
    """
    The window in force, or else the nearest upcoming one. While it is in force `leverageBuy`/`leverageSell` carry its leverage.
    """


class TrailingStopState(BaseModel):
    """
    Same shape as `order.trailingStop` of /api/v1/trading/order/create.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    distance: TrailingStopDistanceState | None = None
    activation: TrailingStopActivationState | None = None
    trigger_by: Annotated[TriggerBy | None, Field(alias="triggerBy")] = None


class NotificationOrderTpSl(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    kind: TpSlKind | None = None
    pair_id: Annotated[str | None, Field(alias="pairId")] = None


class NotificationExecution(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    instrument: Instrument | None = None
    side: Side | None = None
    order_type: Annotated[OrderType | None, Field(alias="orderType")] = None
    order_kind: Annotated[OrderKind | None, Field(alias="orderKind")] = None
    order_quantity: Annotated[
        str | None,
        Field(alias="orderQuantity", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    order_price: Annotated[
        str | None,
        Field(alias="orderPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    exec_price: Annotated[
        str | None,
        Field(alias="execPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    exec_quantity: Annotated[
        str | None,
        Field(alias="execQuantity", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    leaves_quantity: Annotated[
        str | None,
        Field(alias="leavesQuantity", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """


class NotificationPosition(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    kind: NotificationPositionKind | None = None
    """
    `reversed` - the position flipped side in one-way mode.
    """
    message: str | None = None
    instrument: Instrument | None = None
    position_side: Annotated[PositionSideOrBoth | None, Field(alias="positionSide")] = None
    size: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    avg_price: Annotated[
        str | None,
        Field(alias="avgPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    position_id: Annotated[str | None, Field(alias="positionId")] = None


class NotificationHmr(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    entries: list[HmrEntry] | None = None


class NotificationSetPositionTrailingStop(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    message: str | None = None
    position: PositionRef | None = None
    trailing_stop: Annotated[TrailingStopState | None, Field(alias="trailingStop")] = None


class NotificationCloseAllPositions(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    message: str | None = None
    instrument: Instrument | None = None
    market: Market | None = None
    position_side: Annotated[PositionSide | None, Field(alias="positionSide")] = None
    unrealized_pnl: Annotated[UnrealizedPnlSign | None, Field(alias="unrealizedPnl")] = None


class NotificationCancelAllOrders(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    message: str | None = None
    label: str | None = None
    side: Side | None = None
    order_filter: Annotated[OrderFilter | None, Field(alias="orderFilter")] = None
    instrument: Instrument | None = None
    market: Market | None = None


class OrderExchangeSpecific(BaseModel):
    """
    Fields only one exchange reports. At most one arm is set.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    bybit: BybitOrder | None = None
    binance_spot: Annotated[BinanceSpotOrder | None, Field(alias="binanceSpot")] = None
    exness: ExnessOrder | None = None


class ExnessExecution(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    deal_type: Annotated[str | None, Field(alias="dealType")] = None
    position_id: Annotated[str | None, Field(alias="positionId")] = None
    profit_currency: Annotated[str | None, Field(alias="profitCurrency")] = None
    """
    Currency of `execPnl`.
    """
    order_type: Annotated[OrderType | None, Field(alias="orderType")] = None
    open_spread: Annotated[
        str | None,
        Field(alias="openSpread", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    In pips; Zero and Raw Spread accounts of partner keys only.
    """
    close_spread: Annotated[
        str | None,
        Field(alias="closeSpread", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    event_id: Annotated[str | None, Field(alias="eventId")] = None
    operation_id: Annotated[str | None, Field(alias="operationId")] = None
    parent_operation_id: Annotated[str | None, Field(alias="parentOperationId")] = None
    client_request_id: Annotated[str | None, Field(alias="clientRequestId")] = None
    transaction_status: Annotated[str | None, Field(alias="transactionStatus")] = None


class LighterExecution(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    order_type: Annotated[OrderType | None, Field(alias="orderType")] = None


class BinanceUsdmExecution(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    order_type: Annotated[OrderType | None, Field(alias="orderType")] = None


class BinanceSpotExecution(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    order_type: Annotated[OrderType | None, Field(alias="orderType")] = None


class BybitExecution(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    mark_price: Annotated[
        str | None,
        Field(alias="markPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    closed_size: Annotated[
        str | None,
        Field(alias="closedSize", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    order_type: Annotated[OrderType | None, Field(alias="orderType")] = None
    stop_order_type: Annotated[StopOrderType | None, Field(alias="stopOrderType")] = None


class PositionExchangeSpecific(BaseModel):
    """
    Fields only one exchange reports. At most one arm is set.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    bybit: BybitPosition | None = None
    exness: ExnessPosition | None = None


class ErrorResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    error: Error


class AmendedOrder(BaseModel):
    """
    The desired state of the order, not a patch. Set the same one of
    `market` and `limit` as the order has. An omitted `takeProfit` or
    `stopLoss` removes the one the order has. A trailing stop and a
    slippage tolerance cannot be set by an amend.

    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    side: Side | None = None
    """
    Optional; when set, must equal the order's side.
    """
    quantity: Annotated[
        str,
        Field(
            examples=["0.001"],
            pattern="^(0*[1-9][0-9]*(\\.[0-9]+)?|0+\\.[0-9]*[1-9][0-9]*)$",
        ),
    ]
    """
    New quantity; not below the quantity already filled.
    """
    market: AmendedMarketOrder | None = None
    """
    The order is a market order.
    """
    limit: LimitOrder | None = None
    stop: Stop | None = None
    """
    New trigger of a conditional order, or of a take-profit/stop-loss order of a position.
    """
    take_profit: Annotated[TpSl | None, Field(alias="takeProfit")] = None
    stop_loss: Annotated[TpSl | None, Field(alias="stopLoss")] = None
    reduce_only: Annotated[bool | None, Field(alias="reduceOnly")] = None
    is_leverage: Annotated[bool | None, Field(alias="isLeverage")] = None
    position_mode: Annotated[PositionMode | None, Field(alias="positionMode")] = None


class AmendOrderRequest(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    connector_code: Annotated[str, Field(alias="connectorCode", examples=["binance_usdm"])]
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    order_id: Annotated[str, Field(alias="orderId", min_length=1)]
    """
    Charting id of the order to amend.
    """
    order: AmendedOrder


class PlaceOrderCapabilities(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    market: MarketOrderCapabilities | None = None
    """
    `order.market` is supported.
    """
    limit: LimitOrderCapabilities | None = None
    """
    `order.limit` is supported.
    """
    trigger_by: Annotated[list[TriggerBy] | None, Field(alias="triggerBy")] = None
    """
    Values accepted in `triggerBy` of `stop`, `takeProfit` and `stopLoss`. Empty means conditional orders are not supported.
    """
    reduce_only: Annotated[bool | None, Field(alias="reduceOnly")] = None
    """
    Whether `reduceOnly` is accepted.
    """
    is_leverage: Annotated[bool | None, Field(alias="isLeverage")] = None
    """
    Whether `isLeverage` is accepted.
    """


class Totals(BaseModel):
    """
    Account-wide figures, in the account's valuation currency.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    equity: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    available_balance: Annotated[
        str | None,
        Field(
            alias="availableBalance",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    perpetual_unrealized_pnl: Annotated[
        str | None,
        Field(
            alias="perpetualUnrealizedPnl",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    initial_margin: Annotated[
        str | None,
        Field(alias="initialMargin", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    exchange_specific: Annotated[TotalsExchangeSpecific | None, Field(alias="exchangeSpecific")] = None
    """
    Fields only one exchange reports.
    """


class Balance(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    asset: str
    equity: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    wallet_balance: Annotated[
        str | None,
        Field(alias="walletBalance", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    available_balance: Annotated[
        str | None,
        Field(
            alias="availableBalance",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    unrealized_pnl: Annotated[
        str | None,
        Field(alias="unrealizedPnl", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    usd_value: Annotated[
        str | None,
        Field(alias="usdValue", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    precision: int | None = None
    """
    Decimal places to display the asset's amounts with. Absent when the exchange does not report it.
    """
    collateral: bool | None = None
    exchange_specific: Annotated[BalanceExchangeSpecific | None, Field(alias="exchangeSpecific")] = None
    """
    Fields only one exchange reports.
    """


class OrderState(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    order_id: Annotated[str, Field(alias="orderId")]
    exchange_order_id: Annotated[str | None, Field(alias="exchangeOrderId")] = None
    instrument: Instrument
    market_type: Annotated[MarketType | None, Field(alias="marketType")] = None
    contract_type: Annotated[ContractType | None, Field(alias="contractType")] = None
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    label: Annotated[str | None, Field(examples=["grid-btc-1"])] = None
    side: Side
    kind: OrderKind
    order_type: Annotated[OrderType | None, Field(alias="orderType")] = None
    """
    The base order type the exchange executes `kind` as.
    """
    exchange_order_type: Annotated[str | None, Field(alias="exchangeOrderType")] = None
    """
    The exchange's own order type, when `kind` is `other`.
    """
    stop_order_type: Annotated[StopOrderType | None, Field(alias="stopOrderType")] = None
    status: OrderStatus
    quantity: Annotated[str, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")]
    """
    Decimal number as a string.
    """
    cum_exec_quantity: Annotated[
        str,
        Field(
            alias="cumExecQuantity",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ]
    """
    Decimal number as a string.
    """
    cum_exec_value: Annotated[
        str | None,
        Field(alias="cumExecValue", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    price: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    avg_price: Annotated[
        str | None,
        Field(alias="avgPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    time_in_force: Annotated[TimeInForce | None, Field(alias="timeInForce")] = None
    reduce_only: Annotated[bool | None, Field(alias="reduceOnly")] = None
    position_side: Annotated[PositionSideOrBoth | None, Field(alias="positionSide")] = None
    """
    Side of the position the order belongs to. `both` - a one-way position (Binance USD-M).
    """
    position_id: Annotated[str | None, Field(alias="positionId")] = None
    """
    Id of the position the order belongs to. Absent for spot.
    """
    position_mode: Annotated[PositionMode | None, Field(alias="positionMode")] = None
    trigger_price: Annotated[
        str | None,
        Field(alias="triggerPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    trigger_direction: Annotated[TriggerDirection | None, Field(alias="triggerDirection")] = None
    trailing_stop: Annotated[TrailingStopState | None, Field(alias="trailingStop")] = None
    """
    Present only for a trailing-stop order.
    """
    take_profit: Annotated[
        str | None,
        Field(alias="takeProfit", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    stop_loss: Annotated[
        str | None,
        Field(alias="stopLoss", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    tp_limit_price: Annotated[
        str | None,
        Field(alias="tpLimitPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    sl_limit_price: Annotated[
        str | None,
        Field(alias="slLimitPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    leaves_value: Annotated[
        str | None,
        Field(alias="leavesValue", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    The notional still working, in the quote currency. Zero once the order is closed.
    """
    parent_order_id: Annotated[str | None, Field(alias="parentOrderId")] = None
    """
    The order a take-profit/stop-loss leg was spawned from.
    """
    replaces_order_id: Annotated[str | None, Field(alias="replacesOrderId")] = None
    """
    The order this one replaces while an amend on a connector that cannot
    amend in place is in flight (cancel and place): from this order's first
    frame until the replaced order is `canceled` or the amend fails. Keep
    showing the replaced order meanwhile. Absent otherwise.

    """
    tp_sl_leg: Annotated[TpSlLeg | None, Field(alias="tpSlLeg")] = None
    """
    Present when the order is a position take-profit/stop-loss leg.
    """
    created_at: Annotated[AwareDatetime | None, Field(alias="createdAt")] = None
    exchange_created_at: Annotated[AwareDatetime | None, Field(alias="exchangeCreatedAt")] = None
    """
    Absent until the exchange acknowledges the order.
    """
    updated_at: Annotated[AwareDatetime | None, Field(alias="updatedAt")] = None
    exchange_specific: Annotated[OrderExchangeSpecific | None, Field(alias="exchangeSpecific")] = None


class Position(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    instrument: Instrument
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    market_type: Annotated[MarketType | None, Field(alias="marketType")] = None
    contract_type: Annotated[ContractType | None, Field(alias="contractType")] = None
    side: PositionSideOrBoth | None = None
    """
    Absent on a closed position whose side the exchange no longer reports (Bybit one-way).
    """
    position_id: Annotated[str | None, Field(alias="positionId")] = None
    """
    Id of the position, stable across closes. Name the position by it
    in `/position/close` and `/position/add-tpsl`.

    """
    position_mode: Annotated[PositionMode | None, Field(alias="positionMode")] = None
    size: Annotated[str, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")]
    """
    Decimal number as a string.
    """
    position_value: Annotated[
        str | None,
        Field(alias="positionValue", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    avg_price: Annotated[
        str | None,
        Field(alias="avgPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    mark_price: Annotated[
        str | None,
        Field(alias="markPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    current_price: Annotated[
        str | None,
        Field(alias="currentPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    liq_price: Annotated[
        str | None,
        Field(alias="liqPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    unrealized_pnl: Annotated[
        str | None,
        Field(alias="unrealizedPnl", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    unrealized_pnl_percent: Annotated[
        str | None,
        Field(
            alias="unrealizedPnlPercent",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    initial_margin: Annotated[
        str | None,
        Field(alias="initialMargin", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    maintenance_margin: Annotated[
        str | None,
        Field(
            alias="maintenanceMargin",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    leverage: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    updated_at: Annotated[AwareDatetime | None, Field(alias="updatedAt")] = None
    exchange_specific: Annotated[PositionExchangeSpecific | None, Field(alias="exchangeSpecific")] = None


class Swap(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    per_lot_long: Annotated[
        str | None,
        Field(alias="perLotLong", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    per_lot_short: Annotated[
        str | None,
        Field(alias="perLotShort", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    currency: str | None = None
    day_multipliers: Annotated[list[SwapDayMultiplier] | None, Field(alias="dayMultipliers")] = None


class AccountSettingsExchangeSpecific(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    exness: ExnessAccountSettings | None = None


class NotificationOrder(BaseModel):
    """
    The outcome of an order request.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    kind: NotificationOrderKind
    """
    `replaced` - an amend on a connector that cannot amend in place
    (`replacesOrder`) cancelled the order and placed a new one: the
    order continues under `replacementOrderId`. `failedReplace` - such
    an amend did not apply and the order keeps its previous parameters,
    under `replacementOrderId` when it was re-placed.
    `replaceStatusUnknown` - no verdict yet: watch both ids.
    `replaceOrderLost` - the old order was cancelled and nothing could
    be placed: no working order is left.

    """
    message: str | None = None
    order_id: Annotated[str | None, Field(alias="orderId")] = None
    """
    The order the request was about.
    """
    replacement_order_id: Annotated[str | None, Field(alias="replacementOrderId")] = None
    """
    The id the order continues under after a cancel-and-place amend.
    """
    instrument: Instrument | None = None
    side: Side | None = None
    order_type: Annotated[OrderType | None, Field(alias="orderType")] = None
    order_kind: Annotated[OrderKind | None, Field(alias="orderKind")] = None
    exchange_order_type: Annotated[str | None, Field(alias="exchangeOrderType")] = None
    quantity: Annotated[str | None, Field(examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$")] = None
    """
    Decimal number as a string.
    """
    limit_price: Annotated[
        str | None,
        Field(alias="limitPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    trigger_price: Annotated[
        str | None,
        Field(alias="triggerPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    previous_quantity: Annotated[
        str | None,
        Field(
            alias="previousQuantity",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Before an amend; equal to `quantity` when the amend did not apply.
    """
    previous_limit_price: Annotated[
        str | None,
        Field(
            alias="previousLimitPrice",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    previous_trigger_price: Annotated[
        str | None,
        Field(
            alias="previousTriggerPrice",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    tp_sl: Annotated[NotificationOrderTpSl | None, Field(alias="tpSl")] = None
    """
    Present when the order is a take-profit/stop-loss leg.
    """


class Notification(BaseModel):
    """
    A notification about a request or an account event. Exactly one of the
    objects other than `timestamp` is set. A request outcome carries
    `message` when it failed.

    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    timestamp: AwareDatetime | None = None
    order: NotificationOrder | None = None
    execution: NotificationExecution | None = None
    position: NotificationPosition | None = None
    cancel_all_orders: Annotated[NotificationCancelAllOrders | None, Field(alias="cancelAllOrders")] = None
    """
    Outcome of /api/v1/trading/order/cancel-all.
    """
    close_position: Annotated[NotificationClosePosition | None, Field(alias="closePosition")] = None
    """
    Outcome of /api/v1/trading/position/close.
    """
    close_all_positions: Annotated[NotificationCloseAllPositions | None, Field(alias="closeAllPositions")] = None
    """
    Outcome of /api/v1/trading/position/close-all.
    """
    add_position_tp_sl: Annotated[NotificationTpSl | None, Field(alias="addPositionTpSl")] = None
    """
    Outcome of /api/v1/trading/position/add-tpsl.
    """
    replace_position_tp_sl: Annotated[NotificationTpSl | None, Field(alias="replacePositionTpSl")] = None
    """
    Outcome of a take-profit/stop-loss replacement made in Charting.
    """
    set_position_trailing_stop: Annotated[
        NotificationSetPositionTrailingStop | None,
        Field(alias="setPositionTrailingStop"),
    ] = None
    """
    Outcome of a position trailing stop set in Charting.
    """
    hmr: NotificationHmr | None = None
    """
    Higher margin requirements (Exness) for instruments the account
    holds a position on: sent when a window is about to start or is in
    force.

    """


class ExecutionExchangeSpecific(BaseModel):
    """
    Fields only one exchange reports. At most one arm is set.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    bybit: BybitExecution | None = None
    binance_spot: Annotated[BinanceSpotExecution | None, Field(alias="binanceSpot")] = None
    binance_usdm: Annotated[BinanceUsdmExecution | None, Field(alias="binanceUsdm")] = None
    lighter: LighterExecution | None = None
    exness: ExnessExecution | None = None


class SnapshotFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["snapshot"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    totals: Totals | None = None
    exchange_specific: Annotated[SnapshotExchangeSpecific | None, Field(alias="exchangeSpecific")] = None
    """
    Fields only one exchange reports.
    """
    balances: list[Balance]
    open_orders: Annotated[list[OrderState], Field(alias="openOrders")]
    positions: list[Position]


class OrderFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["order"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    order: OrderState


class PositionFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["position"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    position: Position


class BalanceFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["balance"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    totals: Totals | None = None
    balances: list[Balance]
    """
    The balances that changed.
    """


class NotificationFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["notification"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    notification: Notification


class MarketCapabilities(BaseModel):
    """
    What a connector supports on one market. An absent object means the operation is not supported.
    """

    model_config = ConfigDict(
        populate_by_name=True,
    )
    quantity_unit: Annotated[QuantityUnit | None, Field(alias="quantityUnit")] = None
    """
    Spot and CFD markets.
    """
    linear_quantity_unit: Annotated[QuantityUnit | None, Field(alias="linearQuantityUnit")] = None
    """
    Derivatives with linear contracts.
    """
    inverse_quantity_unit: Annotated[QuantityUnit | None, Field(alias="inverseQuantityUnit")] = None
    """
    Derivatives with inverse contracts.
    """
    place_order: Annotated[PlaceOrderCapabilities | None, Field(alias="placeOrder")] = None
    amend_order: Annotated[AmendOrderCapabilities | None, Field(alias="amendOrder")] = None
    add_position_tp_sl: Annotated[AddPositionTpSlCapabilities | None, Field(alias="addPositionTpSl")] = None
    close_position: Annotated[ClosePositionCapabilities | None, Field(alias="closePosition")] = None


class ConnectorMarkets(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    spot: MarketCapabilities | None = None
    derivatives: MarketCapabilities | None = None
    cfd: MarketCapabilities | None = None


class Execution(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    exec_id: Annotated[str, Field(alias="execId")]
    """
    The exchange's id of the execution. Deduplicate fills by it.
    """
    order_id: Annotated[str, Field(alias="orderId")]
    """
    Charting id of the order the execution belongs to.
    """
    exchange_order_id: Annotated[str | None, Field(alias="exchangeOrderId")] = None
    instrument: Instrument
    market_type: Annotated[MarketType | None, Field(alias="marketType")] = None
    contract_type: Annotated[ContractType | None, Field(alias="contractType")] = None
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    label: Annotated[str | None, Field(examples=["grid-btc-1"])] = None
    side: Side
    exec_type: Annotated[ExecType, Field(alias="execType")]
    """
    A regular fill is `trade`; the others are funding fees, auto-deleveraging, liquidation, settlement and delivery executions.
    """
    exec_price: Annotated[
        str,
        Field(alias="execPrice", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ]
    """
    Decimal number as a string.
    """
    exec_quantity: Annotated[
        str,
        Field(alias="execQuantity", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ]
    """
    Decimal number as a string.
    """
    exec_value: Annotated[
        str | None,
        Field(alias="execValue", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Executed value in `quoteCurrency`.
    """
    quote_currency: Annotated[str | None, Field(alias="quoteCurrency")] = None
    exec_fee: Annotated[
        str | None,
        Field(alias="execFee", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    fee_currency: Annotated[str | None, Field(alias="feeCurrency")] = None
    fee_rate: Annotated[
        str | None,
        Field(alias="feeRate", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    is_maker: Annotated[bool | None, Field(alias="isMaker")] = None
    exec_pnl: Annotated[
        str | None,
        Field(alias="execPnl", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Realized PnL of this execution.
    """
    exec_time: Annotated[AwareDatetime, Field(alias="execTime")]
    value_usdt: Annotated[
        str | None,
        Field(alias="valueUsdt", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    user_rebate_usdt: Annotated[
        str | None,
        Field(alias="userRebateUsdt", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Can arrive later in an `executionRebate` frame.
    """
    order_kind: Annotated[OrderKind | None, Field(alias="orderKind")] = None
    exchange_order_type: Annotated[str | None, Field(alias="exchangeOrderType")] = None
    exchange_specific: Annotated[ExecutionExchangeSpecific | None, Field(alias="exchangeSpecific")] = None


class InstrumentInfo(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    base_asset: Annotated[str, Field(alias="baseAsset")]
    quote_asset: Annotated[str, Field(alias="quoteAsset")]
    quantity_unit: Annotated[QuantityUnit, Field(alias="quantityUnit")]
    market_type: Annotated[MarketType, Field(alias="marketType")]
    contract_type: Annotated[ContractType | None, Field(alias="contractType")] = None
    price: DecimalBounds
    quantity: DecimalBounds
    max_market_quantity: Annotated[
        str | None,
        Field(
            alias="maxMarketQuantity",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Decimal number as a string.
    """
    cost: DecimalBounds | None = None
    contract_size: Annotated[
        str | None,
        Field(alias="contractSize", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    funding_rate_hourly: Annotated[
        str | None,
        Field(
            alias="fundingRateHourly",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Perpetuals only. The current funding rate, per hour.
    """
    leverage: DecimalBounds | None = None
    fees: Fees | None = None
    margin_trading_available: Annotated[bool | None, Field(alias="marginTradingAvailable")] = None
    margin_trading_enabled: Annotated[bool | None, Field(alias="marginTradingEnabled")] = None
    slippage: SlippageBounds | None = None
    trailing_stop: Annotated[TrailingStopBounds | None, Field(alias="trailingStop")] = None
    """
    Bounds of a `percent` trailing-stop distance, by the side from which
    the price reaches the activation price; without an activation price
    `risesTo` applies to a buy and `fallsTo` to a sell. Absent when the
    instrument does not accept trailing-stop orders.

    """
    exness_commissions: Annotated[ExnessCommissions | None, Field(alias="exnessCommissions")] = None
    """
    Exness commission schedule of the account on the instrument, in
    place of `fees`. Empty `tiers` means the commission is in the
    spread. Absent where the exchange charges a percentage (`fees`).

    """
    leverage_control: Annotated[LeverageControl | None, Field(alias="leverageControl")] = None
    """
    How the instrument's leverage can be shown and changed. Absent means unknown.
    """
    swap: Swap | None = None
    """
    Exness overnight swap, charged (negative) or paid for each rollover a position is held over. Absent when the exchange reports none.
    """


class AccountSettings(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    position_mode: Annotated[PositionMode | None, Field(alias="positionMode")] = None
    margin_mode: Annotated[MarginMode | None, Field(alias="marginMode")] = None
    leverage_buy: Annotated[
        str | None,
        Field(alias="leverageBuy", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    leverage_sell: Annotated[
        str | None,
        Field(alias="leverageSell", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Decimal number as a string.
    """
    leverage_buy_asset: Annotated[str | None, Field(alias="leverageBuyAsset")] = None
    """
    Spot margin only. The asset `leverageBuy` applies to (the quote asset).
    """
    leverage_sell_asset: Annotated[str | None, Field(alias="leverageSellAsset")] = None
    """
    Spot margin only. The asset `leverageSell` applies to (the base asset).
    """
    asset_mode: Annotated[AssetMode | None, Field(alias="assetMode")] = None
    """
    `singleAsset` - each margin asset is a balance of its own and backs only
    the contracts settled in it. `multiAssets` - the margin assets are pooled
    into one balance valued in USD. Absent where the exchange has no margin or
    does not say.

    """
    asset_collaterals: Annotated[list[AssetCollateral] | None, Field(alias="assetCollaterals")] = None
    """
    Whether each of the instrument's assets can back margin borrowing on the
    account. Absent when the exchange has no collateral concept or spot margin
    is off: absent means unknown, not disabled.

    """
    exchange_specific: Annotated[AccountSettingsExchangeSpecific | None, Field(alias="exchangeSpecific")] = None
    """
    Fields only one exchange reports.
    """


class OrderDataSnapshotFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["snapshot"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    account_id: Annotated[
        str,
        Field(
            alias="accountId",
            examples=["4b8e2f6a-91c3-4d57-a0e8-3f1c7b9d2e45"],
            min_length=1,
        ),
    ]
    """
    Id of the exchange account (a UUID), as listed in `accountId` by /api/v1/trading/account/list. Not the account's title.
    """
    connector_code: Annotated[str | None, Field(alias="connectorCode", examples=["binance_usdm"])] = None
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    instrument: Instrument
    instrument_info: Annotated[InstrumentInfo, Field(alias="instrumentInfo")]
    account_settings: Annotated[AccountSettings, Field(alias="accountSettings")]
    risk_limits: Annotated[RiskLimits | None, Field(alias="riskLimits")] = None
    spot_margin_borrow: Annotated[SpotMarginBorrow | None, Field(alias="spotMarginBorrow")] = None
    user_rebate_rate: Annotated[
        str | None,
        Field(alias="userRebateRate", examples=["0.001"], pattern="^-?[0-9]+(\\.[0-9]+)?$"),
    ] = None
    """
    Snapshot only; fixed for the subscription.
    """
    total_rebate_rate: Annotated[
        str | None,
        Field(
            alias="totalRebateRate",
            examples=["0.001"],
            pattern="^-?[0-9]+(\\.[0-9]+)?$",
        ),
    ] = None
    """
    Snapshot only; fixed for the subscription.
    """


class InstrumentInfoFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["instrumentInfo"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    instrument_info: Annotated[InstrumentInfo, Field(alias="instrumentInfo")]


class AccountSettingsFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["accountSettings"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    account_settings: Annotated[AccountSettings, Field(alias="accountSettings")]


class ExecutionFrame(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    type: Literal["execution"]
    seq: Annotated[int, Field(ge=1)]
    """
    Number of the data frame within this connection, starting at 1 with the snapshot.
    """
    execution: Execution


class EventsStreamFrame(
    RootModel[
        SnapshotFrame
        | OrderFrame
        | ExecutionFrame
        | PositionFrame
        | BalanceFrame
        | CommandErrorFrame
        | NotificationFrame
        | MarginModeFrame
        | SpotMarginTradeFrame
        | ExecutionRebateFrame
        | WarningFrame
        | ErrorFrame
    ]
):
    root: Annotated[
        SnapshotFrame
        | OrderFrame
        | ExecutionFrame
        | PositionFrame
        | BalanceFrame
        | CommandErrorFrame
        | NotificationFrame
        | MarginModeFrame
        | SpotMarginTradeFrame
        | ExecutionRebateFrame
        | WarningFrame
        | ErrorFrame,
        Field(discriminator="type"),
    ]
    """
    A frame of the `eventsStream` channel, by its `type`.
    """


class OrderDataStreamFrame(
    RootModel[
        OrderDataSnapshotFrame
        | BuyingPowerFrame
        | InstrumentInfoFrame
        | AccountSettingsFrame
        | RiskLimitsFrame
        | CurrencyRatesFrame
        | HmrLeverageFrame
        | ErrorFrame
    ]
):
    root: Annotated[
        OrderDataSnapshotFrame
        | BuyingPowerFrame
        | InstrumentInfoFrame
        | AccountSettingsFrame
        | RiskLimitsFrame
        | CurrencyRatesFrame
        | HmrLeverageFrame
        | ErrorFrame,
        Field(discriminator="type"),
    ]
    """
    A frame of the `orderDataStream` channel, by its `type`.
    """


class ConnectorCapabilitiesResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    connector_code: Annotated[str, Field(alias="connectorCode", examples=["binance_usdm"])]
    """
    Exchange connector the account trades the instrument through, such as
    `binance_spot` or `binance_usdm`, as listed in `connectorCodes` by
    /api/v1/trading/account/list. Required in every trading command.

    """
    exchanges: list[str] | None = None
    """
    Exchange codes, as in /api/v1/marketdata/exchanges, whose securities the connector trades.
    """
    markets: ConnectorMarkets
    """
    An absent market is not supported by the connector.
    """
