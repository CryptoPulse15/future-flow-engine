"""High-level forecasting engine and safety gates."""

from __future__ import annotations

from datetime import UTC, datetime

from future_flow.core.config import Settings
from future_flow.core.schemas import Decision, Forecast, MarketSnapshot
from future_flow.models.pressure import PressureModel


class FutureFlowEngine:
    def __init__(
        self, settings: Settings | None = None, model: PressureModel | None = None
    ) -> None:
        self.settings = settings or Settings()
        self.model = model or PressureModel()

    def forecast(self, snapshot: MarketSnapshot, now: datetime | None = None) -> Forecast:
        reference = now or datetime.now(UTC)
        features = self.model.features(snapshot)
        pressure = self.model.pressure(features)
        up, neutral, down, uncertainty = self.model.probabilities(pressure, features.data_quality)
        gross_edge_bps = pressure * snapshot.implied_volatility * 100.0
        costs = self.settings.spread_bps + self.settings.slippage_bps + self.settings.funding_bps
        net_edge_bps = abs(gross_edge_bps) - costs

        age = snapshot.age_seconds(reference)
        if age > self.settings.max_staleness_seconds:
            decision, reason = Decision.NO_TRADE, f"stale data: {age:.0f}s"
        elif features.data_quality < self.settings.min_data_quality:
            decision, reason = Decision.NO_TRADE, "data quality below safety threshold"
        elif net_edge_bps < self.settings.min_edge_bps:
            decision, reason = Decision.NO_TRADE, "estimated edge does not clear costs and margin"
        elif uncertainty > 0.55:
            decision, reason = Decision.NO_TRADE, "model uncertainty too high"
        elif pressure > 0:
            decision, reason = Decision.LONG, "expected forced buy flow exceeds sell flow"
        else:
            decision, reason = Decision.SHORT, "expected forced sell flow exceeds buy flow"

        cap = self.settings.max_signal_confidence
        up, down = min(up, cap), min(down, cap)
        total = up + neutral + down
        return Forecast(
            timestamp=snapshot.timestamp,
            symbol=snapshot.symbol,
            horizon_minutes=self.settings.horizon_minutes,
            pressure=pressure,
            probability_up=up / total,
            probability_neutral=neutral / total,
            probability_down=down / total,
            uncertainty=uncertainty,
            expected_edge_bps=net_edge_bps,
            decision=decision,
            reason=reason,
            features=features,
        )
