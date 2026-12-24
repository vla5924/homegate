from __future__ import annotations

from typing import Any

from .models import DeviceKind, PanelAction, PanelDevice

_YANDEX_KINDS = {
    "devices.types.light": DeviceKind.LIGHT,
    "devices.types.light.dimmable": DeviceKind.LIGHT,
    "devices.types.light.ceiling": DeviceKind.LIGHT,
    "devices.types.sensor.climate": DeviceKind.CLIMATE_SENSOR,
    "devices.types.purifier": DeviceKind.PURIFIER,
    "devices.types.vacuum_cleaner": DeviceKind.VACUUM,
}


class YandexDeviceNormalizer:

    def normalize(self, device: dict[str, Any], rooms: dict[str, str] | None = None) -> PanelDevice | None:
        kind = _YANDEX_KINDS.get(device.get("type", ""))
        if kind is None:
            return None

        normalized = PanelDevice(
            id=device["id"],
            name=device.get("name", device["id"]),
            kind=kind,
            room=rooms.get(device.get("room")) if rooms is not None else device.get("room"),
        )
        for item in device.get("capabilities", []):
            self._apply_capability(normalized, item)
        for item in device.get("properties", []):
            self._apply_property(normalized, item)
        return normalized

    def to_yandex_actions(self, device_id: str, action: PanelAction) -> dict[str, Any]:
        actions: list[dict[str, Any]] = []
        if action.on is not None:
            actions.append({
                "type": "devices.capabilities.on_off",
                "state": {"instance": "on", "value": action.on},
            })
        if action.brightness is not None:
            actions.append({
                "type": "devices.capabilities.range",
                "state": {"instance": "brightness", "value": action.brightness},
            })
        if action.mode is not None:
            actions.append({
                "type": "devices.capabilities.mode",
                "state": {"instance": "fan_speed", "value": action.mode},
            })
        if action.paused is not None:
            actions.append({
                "type": "devices.capabilities.toggle",
                "state": {"instance": "pause", "value": action.paused},
            })
        return {"id": device_id, "actions": actions}

    def _apply_capability(self, device: PanelDevice, item: dict[str, Any]) -> None:
        capability_type = item.get("type", "")
        state = item.get("state") or {}
        instance = state.get("instance") or item.get("parameters", {}).get("instance")
        value = state.get("value")

        if capability_type == "devices.capabilities.on_off" and instance == "on":
            device.on = bool(value)
        elif capability_type == "devices.capabilities.range" and instance == "brightness":
            device.brightness = self._bounded_int(value, 0, 100)
        elif capability_type == "devices.capabilities.mode" and instance == "fan_speed":
            device.mode = value
            device.modes = [mode["value"] for mode in item.get("parameters", {}).get("modes", [])]
        elif capability_type == "devices.capabilities.toggle" and instance == "pause":
            device.paused = bool(value)

    def _apply_property(self, device: PanelDevice, item: dict[str, Any]) -> None:
        parameters = item.get("parameters", {})
        state = item.get("state") or {}
        instance = parameters.get("instance") or state.get("instance")
        value = state.get("value")
        if instance == "temperature":
            device.temperature = self._optional_float(value)
        elif instance == "humidity":
            device.humidity = self._bounded_int(value, 0, 100)
        elif instance == "battery_level":
            device.battery_level = self._bounded_int(value, 0, 100)

    @staticmethod
    def _optional_float(value: Any) -> float | None:
        return float(value) if value is not None else None

    @staticmethod
    def _bounded_int(value: Any, minimum: int, maximum: int) -> int | None:
        if value is None:
            return None
        return max(minimum, min(maximum, int(value)))
