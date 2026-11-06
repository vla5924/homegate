from __future__ import annotations

import json
import os
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError, field_validator


class WeatherLocation(BaseModel):
    name: str = Field(default="Home", min_length=1, max_length=80)
    latitude: float = Field(ge=-90, le=90, default=55.7558)
    longitude: float = Field(ge=-180, le=180, default=37.6173)


class DashboardConfig(BaseModel):
    selected_device_ids: list[str] = Field(default_factory=list, max_length=100)
    weather: WeatherLocation = Field(default_factory=WeatherLocation)

    @field_validator("selected_device_ids")
    @classmethod
    def keep_unique_ids(cls, value: list[str]) -> list[str]:
        return list(dict.fromkeys(item.strip() for item in value if item.strip()))


class DashboardConfigStore:

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> DashboardConfig:
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            return DashboardConfig.model_validate(payload)
        except FileNotFoundError:
            return DashboardConfig()
        except (OSError, ValueError, ValidationError):
            return DashboardConfig()

    def save(self, config: DashboardConfig) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.path.with_suffix(f"{self.path.suffix}.tmp")
        temporary_path.write_text(
            config.model_dump_json(indent=2),
            encoding="utf-8",
        )
        os.chmod(temporary_path, 0o600)
        os.replace(temporary_path, self.path)
