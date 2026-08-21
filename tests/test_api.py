from datetime import UTC, datetime

from fastapi.testclient import TestClient

from future_flow.api.app import app
from future_flow.data.synthetic import generate_snapshots

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_forecast_endpoint() -> None:
    snapshot = generate_snapshots(1)[0].model_copy(update={"timestamp": datetime.now(UTC)})
    response = client.post("/v1/forecast", json=snapshot.model_dump(mode="json"))
    assert response.status_code == 200
    assert response.json()["symbol"] == "BTCUSDT"
