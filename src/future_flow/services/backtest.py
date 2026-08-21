"""Simple event-driven research backtest with explicit execution costs."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise

from future_flow.core.engine import FutureFlowEngine
from future_flow.core.schemas import Decision, MarketSnapshot


@dataclass(frozen=True)
class BacktestResult:
    observations: int
    trades: int
    total_return: float
    hit_rate: float
    max_drawdown: float


def run_backtest(snapshots: list[MarketSnapshot], engine: FutureFlowEngine) -> BacktestResult:
    if len(snapshots) < 2:
        raise ValueError("at least two snapshots are required")
    equity, peak, max_drawdown, wins, trades = 1.0, 1.0, 0.0, 0, 0
    for current, following in pairwise(snapshots):
        forecast = engine.forecast(current, now=current.timestamp)
        direction = {Decision.LONG: 1, Decision.SHORT: -1, Decision.NO_TRADE: 0}[forecast.decision]
        if direction == 0:
            continue
        raw_return = direction * (following.mid_price / current.mid_price - 1)
        cost = (engine.settings.spread_bps + engine.settings.slippage_bps) / 10_000
        net_return = raw_return - cost
        equity *= max(0.0, 1 + net_return)
        trades += 1
        wins += int(net_return > 0)
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, 1 - equity / peak)
    return BacktestResult(
        observations=len(snapshots),
        trades=trades,
        total_return=equity - 1,
        hit_rate=wins / trades if trades else 0.0,
        max_drawdown=max_drawdown,
    )
