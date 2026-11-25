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


class ActionValidationError(ValueError):
    pass


def validate_device_action(device: PanelDevice, action: PanelAction) -> None:
    if action.kind != device.kind:
        raise ActionValidationError("Action kind does not match device kind")
    if action.on is None and action.brightness is None and action.paused is None and action.mode is None:
        raise ActionValidationError("Action contains no supported changes")
    if action.on is not None and device.on is None:
        raise ActionValidationError("Device does not support on/off actions")
    if action.brightness is not None and device.brightness is None:
        raise ActionValidationError("Device does not support brightness actions")
    if action.paused is not None and device.paused is None:
        raise ActionValidationError("Device does not support pause actions")
    if action.mode is not None and (not device.modes or action.mode not in device.modes):
        raise ActionValidationError("Device does not advertise the requested mode")


class Weather(BaseModel):
    location_name: str
    temperature: float
    humidity: int | None = None
    condition_code: int | None = None
    wind_speed: float
