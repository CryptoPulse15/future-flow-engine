import json
import sys

from future_flow.cli import main


def test_demo_cli(monkeypatch, capsys) -> None:
    monkeypatch.setattr(sys, "argv", ["future-flow", "demo", "--steps", "10", "--seed", "2"])
    main()
    payload = json.loads(capsys.readouterr().out)
    assert payload["backtest"]["observations"] == 10
    assert payload["forecast"]["symbol"] == "BTCUSDT"
