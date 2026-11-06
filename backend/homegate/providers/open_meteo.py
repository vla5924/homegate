from __future__ import annotations

import logging

import httpx

from ..config import WeatherLocation
from ..models import Weather
from .base import WeatherProvider

logger = logging.getLogger(__name__)


class OpenMeteoWeatherProvider(WeatherProvider):

    def __init__(
        self,
        latitude: float,
        longitude: float,
        location_name: str = "Home",
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.latitude = latitude
        self.longitude = longitude
        self.location_name = location_name
        self.available = -90 <= latitude <= 90 and -180 <= longitude <= 180
        self._client = httpx.AsyncClient(transport=transport, timeout=httpx.Timeout(10.0))

    def set_location(self, location: WeatherLocation) -> None:
        self.latitude = location.latitude
        self.longitude = location.longitude
        self.location_name = location.name
        self.available = -90 <= self.latitude <= 90 and -180 <= self.longitude <= 180

    async def current(self) -> Weather | None:
        if not self.available:
            return None
        try:
            response = await self._client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": self.latitude,
                    "longitude": self.longitude,
                    "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                },
            )
            response.raise_for_status()
            current = response.json()["current"]
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as error:
            logger.warning("Open-Meteo request failed: %s", error)
            return None

        return Weather(
            location_name=self.location_name,
            temperature=float(current["temperature_2m"]),
            humidity=int(current["relative_humidity_2m"]),
            condition_code=int(current["weather_code"]),
            wind_speed=float(current["wind_speed_10m"]),
        )

    async def aclose(self) -> None:
        await self._client.aclose()
