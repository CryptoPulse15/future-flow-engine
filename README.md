# Future Flow Engine

Future Flow Engine is a production-oriented quantitative research platform. It does not
pretend to observe the future: it estimates **future buying and selling pressure already
committed in current positioning, derivatives, forced liquidations, scheduled catalysts,
and available liquidity**.

The first release focuses on BTC perpetual markets at 1h and 4h horizons. It ships with a
deterministic synthetic feed so the complete pipeline is testable without API keys.

## What it does

- validates point-in-time market snapshots and rejects stale or incomplete data;
- estimates ignition, fuel, propagation and macro-regime pressure;
- returns calibrated bullish, neutral and bearish probabilities;
- has an explicit `NO_TRADE` state after estimated costs and uncertainty;
- runs an event-driven backtest with spread, slippage and funding;
- exposes a FastAPI service, Streamlit dashboard and command-line interface;
- includes unit, integration and invariant tests plus GitHub Actions.

## Architecture

```mermaid
flowchart TD
    A["Point-in-time feeds"] --> B["Validation & quality gate"]
    B --> C["Flow features"]
    C --> D["Pressure model"]
    D --> E["Probability & uncertainty"]
    E --> F["Risk-aware decision"]
    F --> G["API / Dashboard / Backtest"]
```

## Quick start

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
future-flow demo --steps 200
uvicorn future_flow.api.app:app --reload
streamlit run src/future_flow/dashboard.py
```

Open <http://127.0.0.1:8000/docs> for the API and <http://localhost:8501> for the dashboard.

## VS Code + Codex

Open the repository folder in VS Code and choose **Dev Containers: Reopen in Container**,
or select `.venv` as the Python interpreter. Tasks for tests, lint, API and dashboard are
included in `.vscode/tasks.json`. See [docs/development.md](docs/development.md).

## Model boundary

This is research software, not investment advice and not an execution bot. Live trading is
intentionally disabled. A model should only be promoted after point-in-time data ingestion,
purged walk-forward validation, calibration tests, cost stress tests and paper trading.

