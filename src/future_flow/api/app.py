"""FastAPI serving layer."""

from fastapi import FastAPI

from future_flow import __version__
from future_flow.core.engine import FutureFlowEngine
from future_flow.core.schemas import Forecast, MarketSnapshot

app = FastAPI(title="Future Flow Engine", version=__version__)
engine = FutureFlowEngine()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/v1/forecast", response_model=Forecast)
def forecast(snapshot: MarketSnapshot) -> Forecast:
    return engine.forecast(snapshot)
