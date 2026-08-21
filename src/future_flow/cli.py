"""Command-line entrypoint."""

from __future__ import annotations

import argparse
import json

from future_flow.core.engine import FutureFlowEngine
from future_flow.data.synthetic import generate_snapshots
from future_flow.services.backtest import run_backtest


def main() -> None:
    parser = argparse.ArgumentParser(prog="future-flow")
    subparsers = parser.add_subparsers(dest="command", required=True)
    demo = subparsers.add_parser("demo", help="run a deterministic end-to-end scenario")
    demo.add_argument("--steps", type=int, default=200)
    demo.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    snapshots = generate_snapshots(args.steps, args.seed)
    engine = FutureFlowEngine()
    forecast = engine.forecast(snapshots[-1], now=snapshots[-1].timestamp)
    backtest = run_backtest(snapshots, engine)
    payload = {"forecast": forecast.model_dump(mode="json"), "backtest": backtest.__dict__}
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
