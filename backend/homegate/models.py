from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class DeviceKind(str, Enum):
    LIGHT = "light"
    CLIMATE_SENSOR = "climate_sensor"
    PURIFIER = "purifier"
    VACUUM = "vacuum"


class PropertyKind(str, Enum):
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"


class PanelDevice(BaseModel):
    id: str
    name: str
    kind: DeviceKind
    room: str | None = None
    on: bool | None = None
    brightness: int | None = Field(default=None, ge=0, le=100)
    temperature: float | None = None
    humidity: int | None = Field(default=None, ge=0, le=100)
    paused: bool | None = None
    mode: str | None = None
    modes: list[str] = Field(default_factory=list)
    battery_level: int | None = Field(default=None, ge=0, le=100)
    provider: str = "yandex"


class PanelAction(BaseModel):
    kind: DeviceKind
    on: bool | None = None
    brightness: int | None = Field(default=None, ge=0, le=100)
    paused: bool | None = None
    mode: str | None = None


class Weather(BaseModel):
    location_name: str
    temperature: float
    humidity: int | None = None
    condition_code: int | None = None
    wind_speed: float
