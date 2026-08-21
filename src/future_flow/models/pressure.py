"""Transparent baseline model for directional forced-flow pressure."""

from __future__ import annotations

import math
from typing import ClassVar

from future_flow.core.schemas import FlowFeatures, MarketSnapshot


def _clip(value: float, low: float = -1.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


class PressureModel:
    """Economic baseline that can later be replaced by a calibrated estimator."""

    weights: ClassVar[dict[str, float]] = {
        "ignition": 0.25,
        "fuel": 0.30,
        "propagation": 0.25,
        "regime": 0.20,
    }

    def features(self, snapshot: MarketSnapshot) -> FlowFeatures:
        ignition = _clip(
            0.45 * snapshot.trade_flow_imbalance
            + 0.35 * snapshot.order_book_imbalance
            + 0.20 * snapshot.catalyst_proximity * math.copysign(1, snapshot.options_skew or 1)
        )
        vulnerable_total = snapshot.liquidation_pressure_up + snapshot.liquidation_pressure_down
        fuel = 0.0
        if vulnerable_total > 0:
            fuel = _clip(
                (snapshot.liquidation_pressure_up - snapshot.liquidation_pressure_down)
                / vulnerable_total
                - 2.0 * snapshot.funding_rate
            )
        propagation = _clip(
            0.6 * snapshot.order_book_imbalance
            + 0.4 * snapshot.trade_flow_imbalance
            - snapshot.spread_bps / 100.0 * math.copysign(1, snapshot.trade_flow_imbalance or 1)
        )
        regime = _clip(
            0.55 * math.tanh(snapshot.macro_liquidity_z / 2)
            + 0.25 * math.tanh(snapshot.basis * 10)
            + 0.20 * math.tanh(snapshot.open_interest_change * 5)
        )
        freshness_penalty = min(0.25, snapshot.spread_bps / 1000)
        quality = _clip(snapshot.source_quality - freshness_penalty, 0.0, 1.0)
        return FlowFeatures(
            ignition=ignition,
            fuel=fuel,
            propagation=propagation,
            regime=regime,
            data_quality=quality,
        )

    def pressure(self, features: FlowFeatures) -> float:
        raw = sum(getattr(features, name) * weight for name, weight in self.weights.items())
        return _clip(math.tanh(1.6 * raw))

    @staticmethod
    def probabilities(pressure: float, quality: float) -> tuple[float, float, float, float]:
        uncertainty = _clip(1.0 - quality * (0.55 + 0.45 * abs(pressure)), 0.05, 0.95)
        directional_mass = 0.72 * (1.0 - 0.45 * uncertainty)
        up_share = 1.0 / (1.0 + math.exp(-4.0 * pressure))
        up = directional_mass * up_share
        down = directional_mass * (1.0 - up_share)
        neutral = 1.0 - directional_mass
        return up, neutral, down, uncertainty
