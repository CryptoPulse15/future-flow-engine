"""Runtime configuration with environment overrides."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="FFE_", env_file=".env", extra="ignore")

    env: str = "development"
    log_level: str = "INFO"
    horizon_minutes: int = Field(default=240, gt=0)
    max_staleness_seconds: int = Field(default=120, gt=0)
    min_data_quality: float = Field(default=0.80, ge=0, le=1)
    min_edge_bps: float = Field(default=12.0, ge=0)
    max_signal_confidence: float = Field(default=0.85, ge=0.5, le=1)
    spread_bps: float = Field(default=2.0, ge=0)
    slippage_bps: float = Field(default=4.0, ge=0)
    funding_bps: float = Field(default=1.0, ge=0)
