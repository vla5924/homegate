from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from ..models import PanelAction, PanelDevice
from ..normalization import YandexDeviceNormalizer
from .base import DeviceProvider

logger = logging.getLogger(__name__)


class YandexIotProvider(DeviceProvider):

    def __init__(
        self,
        token: str,
        transport: httpx.AsyncBaseTransport | None = None,
        base_url: str = "https://api.iot.yandex.net",
    ) -> None:
        self.token = token.strip()
        self.available = bool(self.token)
        self.base_url = base_url.rstrip("/")
        self.normalizer = YandexDeviceNormalizer()
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.token}"},
            transport=transport,
            timeout=httpx.Timeout(10.0),
        )

    async def list_devices(self) -> list[PanelDevice]:
        if not self.available:
            return []
        try:
            response = await self._client.get("/v1.0/user/info")
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError) as error:
            logger.warning("Yandex device discovery failed: %s", error)
            return []

        devices: list[PanelDevice] = []
        for item in payload.get("devices", []):
            normalized = self.normalizer.normalize(item)
            if normalized is not None:
                devices.append(normalized)
        return devices

    async def execute(self, device_id: str, action: PanelAction) -> bool:
        if not self.available:
            return False
        request_payload = {"devices": [self.normalizer.to_yandex_actions(device_id, action)]}
        try:
            response = await self._client.post(
                "/v1.0/devices/actions",
                content=json.dumps(request_payload, separators=(",", ":")),
                headers={"Content-Type": "application/json"},
            )
            response.raise_for_status()
            payload = response.json()
        except (httpx.HTTPError, ValueError) as error:
            logger.warning("Yandex action failed for %s: %s", device_id, error)
            return False

        return self._action_succeeded(device_id, payload)

    async def aclose(self) -> None:
        await self._client.aclose()

    def set_token(self, token: str) -> None:
        self.token = token.strip()
        self.available = bool(self.token)
        self._client.headers["Authorization"] = f"Bearer {self.token}"

    @staticmethod
    def _action_succeeded(device_id: str, payload: dict[str, Any]) -> bool:
        if payload.get("status") != "ok":
            return False
        for device in payload.get("devices", []):
            if device.get("id") != device_id:
                continue
            return all(action.get("status", "ok") == "ok" for action in device.get("actions", []))
        return False
