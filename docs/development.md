# Development workflow

## Local setup

1. Install Python 3.11 or 3.12 and the VS Code Python and Ruff extensions.
2. Create `.venv`, activate it and run `python -m pip install -e ".[dev]"`.
3. Copy `.env.example` to `.env` for local overrides.
4. Run the VS Code task `quality` before opening a pull request.

## Data-contract rule

Every field used by a model must carry an event timestamp and an availability timestamp in
the future live adapters. No row may enter training before its availability time. Revisions
must be stored as new versions rather than overwriting history.

## Promotion gates

- unit and integration tests pass;
- point-in-time and leakage audit passes;
- purged walk-forward evaluation beats declared baselines after costs;
- probability calibration is stable across regimes;
- paper-trading observation window completes without risk-control violations.

The baseline pressure model is deliberately transparent. It is a reference implementation,
not evidence of alpha.

