from __future__ import annotations

import logging
import time
from collections.abc import Callable

import httpx

from ..config import WeatherLocation
from ..models import Weather
from .base import WeatherProvider

logger = logging.getLogger(__name__)


class YandexWeatherProvider(WeatherProvider):

    _condition_codes = {
        "CLEAR": 0,
        "PARTLY_CLOUDY": 1,
        "CLOUDY": 2,
        "OVERCAST": 3,
        "LIGHT_RAIN": 51,
        "RAIN": 61,
        "HEAVY_RAIN": 65,
        "SHOWERS": 80,
        "SLEET": 66,
        "LIGHT_SNOW": 71,
        "SNOW": 73,
        "SNOWFALL": 75,
        "HAIL": 99,
        "THUNDERSTORM": 95,
        "THUNDERSTORM_WITH_RAIN": 95,
        "THUNDERSTORM_WITH_HAIL": 99,
    }

    def __init__(
        self,
        api_key: str,
        transport: httpx.AsyncBaseTransport | None = None,
        cache_ttl_seconds: float = 3600.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.api_key = api_key.strip()
        self.available = bool(self.api_key)
        self.latitude = 0.0
        self.longitude = 0.0
        self.location_name = "Home"
        self.cache_ttl_seconds = cache_ttl_seconds
        self.clock = clock
        self._cached_weather: Weather | None = None
        self._cache_expires_at = 0.0
        self._failure_retry_at = 0.0
        self._client = httpx.AsyncClient(
            headers={"X-Yandex-Weather-Key": self.api_key},
            transport=transport,
            timeout=httpx.Timeout(3.0),
        )

    def set_location(self, location: WeatherLocation) -> None:
        unchanged = (self.available and self.latitude == location.latitude and self.longitude == location.longitude
                     and self.location_name == location.name)
        if unchanged:
            return
        self.latitude = location.latitude
        self.longitude = location.longitude
        self.location_name = location.name
        self.available = self.available and -90 <= self.latitude <= 90 and -180 <= self.longitude <= 180
        self._cached_weather = None
        self._cache_expires_at = 0.0
        self._failure_retry_at = 0.0

    async def current(self) -> Weather | None:
        if not self.available:
            return None
        if self._cached_weather is not None and self.clock() < self._cache_expires_at:
            return self._cached_weather
        if self.clock() < self._failure_retry_at:
            return None
        try:
            response = await self._client.post(
                "https://api.weather.yandex.ru/graphql/query",
                json={
                    "query": ("query Weather($request: PointInput!) {"
                              " weatherByPoint(request: $request) {"
                              " now { temperature condition windSpeed }"
                              " } }"),
                    "variables": {"request": {"lat": self.latitude, "lon": self.longitude}},
                },
            )
            response.raise_for_status()
            payload = response.json()
            now = payload["data"]["weatherByPoint"]["now"]
            weather = Weather(
                location_name=self.location_name,
                temperature=float(now["temperature"]),
                humidity=None,
                condition_code=self._condition_codes.get(now["condition"], 3),
                wind_speed=float(now["windSpeed"]),
            )
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as error:
            logger.warning("Yandex Weather request failed: %s", error)
            if self._cached_weather is not None:
                return self._cached_weather
            self._failure_retry_at = self.clock() + 900.0
            return None

        self._cached_weather = weather
        self._cache_expires_at = self.clock() + self.cache_ttl_seconds
        self._failure_retry_at = 0.0
        return weather

    async def aclose(self) -> None:
        await self._client.aclose()
