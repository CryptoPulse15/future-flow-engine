from datetime import UTC, datetime, timedelta

from future_flow.core.config import Settings
from future_flow.core.engine import FutureFlowEngine
from future_flow.core.schemas import Decision
from future_flow.data.synthetic import generate_snapshots


def test_probabilities_sum_to_one() -> None:
    snapshot = generate_snapshots(1)[0]
    forecast = FutureFlowEngine().forecast(snapshot, now=snapshot.timestamp)
    assert (
        abs(forecast.probability_up + forecast.probability_neutral + forecast.probability_down - 1)
        < 1e-9
    )


def test_stale_snapshot_is_rejected() -> None:
    snapshot = generate_snapshots(1)[0]
    now = snapshot.timestamp + timedelta(seconds=121)
    forecast = FutureFlowEngine().forecast(snapshot, now=now)
    assert forecast.decision is Decision.NO_TRADE
    assert "stale" in forecast.reason


def test_directional_scenario_can_clear_risk_gate() -> None:
    snapshot = generate_snapshots(1, seed=22)[0].model_copy(
        update={
            "timestamp": datetime.now(UTC),
            "order_book_imbalance": 1.0,
            "trade_flow_imbalance": 1.0,
            "liquidation_pressure_up": 1000.0,
            "liquidation_pressure_down": 1.0,
            "macro_liquidity_z": 4.0,
            "source_quality": 1.0,
        }
    )
    engine = FutureFlowEngine(Settings(min_edge_bps=0, slippage_bps=0, spread_bps=0, funding_bps=0))
    assert engine.forecast(snapshot).decision is Decision.LONG
