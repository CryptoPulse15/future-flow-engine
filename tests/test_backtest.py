import pytest

from future_flow.core.config import Settings
from future_flow.core.engine import FutureFlowEngine
from future_flow.data.synthetic import generate_snapshots
from future_flow.services.backtest import run_backtest


def test_backtest_is_deterministic() -> None:
    engine = FutureFlowEngine(Settings(min_edge_bps=0, slippage_bps=0, spread_bps=0, funding_bps=0))
    first = run_backtest(generate_snapshots(100, seed=12), engine)
    second = run_backtest(generate_snapshots(100, seed=12), engine)
    assert first == second
    assert first.observations == 100
    assert 0 <= first.hit_rate <= 1
    assert 0 <= first.max_drawdown <= 1


def test_backtest_requires_two_observations() -> None:
    with pytest.raises(ValueError):
        run_backtest(generate_snapshots(1), FutureFlowEngine())
