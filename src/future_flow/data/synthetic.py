"""Deterministic synthetic feed for local development and invariant tests."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from random import Random

from future_flow.core.schemas import MarketSnapshot


def generate_snapshots(steps: int = 200, seed: int = 7) -> list[MarketSnapshot]:
    if steps < 1:
        raise ValueError("steps must be positive")
    rng = Random(seed)
    start = datetime.now(timezone.utc) - timedelta(minutes=steps - 1)
    price = 100_000.0
    snapshots: list[MarketSnapshot] = []
    latent = 0.0
    for index in range(steps):
        latent = 0.88 * latent + rng.gauss(0, 0.18)
        book = max(-1.0, min(1.0, latent + rng.gauss(0, 0.12)))
        flow = max(-1.0, min(1.0, 0.7 * latent + rng.gauss(0, 0.18)))
        price *= 1 + 0.0008 * latent + rng.gauss(0, 0.0007)
        snapshots.append(
            MarketSnapshot(
                timestamp=start + timedelta(minutes=index),
                mid_price=price,
                spread_bps=max(0.5, 3.0 + rng.gauss(0, 0.5)),
                order_book_imbalance=book,
                trade_flow_imbalance=flow,
                open_interest_change=max(-1, min(1, 0.08 * latent)),
                funding_rate=max(-0.1, min(0.1, 0.0001 * latent)),
                basis=max(-0.5, min(0.5, 0.01 * latent)),
                liquidation_pressure_up=max(0, 100 + 90 * latent + rng.gauss(0, 20)),
                liquidation_pressure_down=max(0, 100 - 90 * latent + rng.gauss(0, 20)),
                options_skew=max(-2, min(2, 0.25 * latent)),
                implied_volatility=max(0.05, min(5, 0.55 + abs(latent) * 0.1)),
                macro_liquidity_z=max(-6, min(6, 0.4 * latent)),
                catalyst_proximity=0.2 if index % 60 else 0.8,
                source_quality=0.98,
            )
        )
    return snapshots

