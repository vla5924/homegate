from __future__ import annotations

from ..config import WeatherLocation
from ..models import PanelAction, PanelDevice, Weather


class DeviceProvider:
    available: bool = False

    async def list_devices(self) -> list[PanelDevice]:
        return []

    async def execute(self, device_id: str, action: PanelAction) -> bool:
        return False


class WeatherProvider:
    available: bool = False

    def set_location(self, location: WeatherLocation) -> None:
        _ = location

    async def current(self) -> Weather | None:
        return None
