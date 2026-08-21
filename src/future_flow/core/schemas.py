"""Validated domain models shared by ingestion, modelling and serving."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Decision(StrEnum):
    LONG = "LONG"
    SHORT = "SHORT"
    NO_TRADE = "NO_TRADE"


class MarketSnapshot(BaseModel):
    """A point-in-time snapshot; every value must have been observable at ``timestamp``."""

    model_config = ConfigDict(frozen=True)

    timestamp: datetime
    symbol: str = "BTCUSDT"
    mid_price: float = Field(gt=0)
    spread_bps: float = Field(ge=0, le=500)
    order_book_imbalance: float = Field(ge=-1, le=1)
    trade_flow_imbalance: float = Field(ge=-1, le=1)
    open_interest_change: float = Field(ge=-1, le=1)
    funding_rate: float = Field(ge=-0.1, le=0.1)
    basis: float = Field(ge=-0.5, le=0.5)
    liquidation_pressure_up: float = Field(ge=0)
    liquidation_pressure_down: float = Field(ge=0)
    options_skew: float = Field(ge=-2, le=2)
    implied_volatility: float = Field(gt=0, le=5)
    macro_liquidity_z: float = Field(ge=-6, le=6)
    catalyst_proximity: float = Field(ge=0, le=1)
    source_quality: float = Field(default=1, ge=0, le=1)

    @model_validator(mode="after")
    def ensure_timezone(self) -> MarketSnapshot:
        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise ValueError("timestamp must be timezone-aware")
        return self

    def age_seconds(self, now: datetime | None = None) -> float:
        reference = now or datetime.now(UTC)
        return max(0.0, (reference - self.timestamp).total_seconds())


class FlowFeatures(BaseModel):
    ignition: float = Field(ge=-1, le=1)
    fuel: float = Field(ge=-1, le=1)
    propagation: float = Field(ge=-1, le=1)
    regime: float = Field(ge=-1, le=1)
    data_quality: float = Field(ge=0, le=1)


class Forecast(BaseModel):
    timestamp: datetime
    symbol: str
    horizon_minutes: int = Field(gt=0)
    pressure: float = Field(ge=-1, le=1)
    probability_up: float = Field(ge=0, le=1)
    probability_neutral: float = Field(ge=0, le=1)
    probability_down: float = Field(ge=0, le=1)
    uncertainty: float = Field(ge=0, le=1)
    expected_edge_bps: float
    decision: Decision
    reason: str
    features: FlowFeatures

    @model_validator(mode="after")
    def probabilities_sum_to_one(self) -> Forecast:
        total = self.probability_up + self.probability_neutral + self.probability_down
        if abs(total - 1.0) > 1e-6:
            raise ValueError("forecast probabilities must sum to one")
        return self
