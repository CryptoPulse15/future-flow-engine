from datetime import datetime

import pytest
from pydantic import ValidationError

from future_flow.data.synthetic import generate_snapshots


def test_timestamp_must_be_timezone_aware() -> None:
    snapshot = generate_snapshots(1)[0]
    with pytest.raises(ValidationError):
        snapshot.model_copy(update={"timestamp": datetime(2026, 1, 1)}).model_validate(
            snapshot.model_dump() | {"timestamp": datetime(2026, 1, 1)}
        )
