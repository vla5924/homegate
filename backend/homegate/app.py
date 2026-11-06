from __future__ import annotations

import os
from pathlib import Path

from .api import create_app
from .config import DashboardConfigStore
from .providers.base import DeviceProvider, WeatherProvider
from .providers.open_meteo import OpenMeteoWeatherProvider
from .providers.yandex import YandexIotProvider


def create_default_app() -> object:
    data_dir = Path(os.getenv("HOMEGATE_DATA_DIR", "data"))
    yandex_token = os.getenv("YANDEX_OAUTH_TOKEN", "")
    latitude = float(os.getenv("HOMEGATE_WEATHER_LATITUDE", "55.7558"))
    longitude = float(os.getenv("HOMEGATE_WEATHER_LONGITUDE", "37.6173"))
    location_name = os.getenv("HOMEGATE_WEATHER_NAME", "Home")

    device_provider: DeviceProvider = YandexIotProvider(token=yandex_token)
    weather_provider: WeatherProvider = OpenMeteoWeatherProvider(
        latitude=latitude,
        longitude=longitude,
        location_name=location_name,
    )
    frontend_dist = Path(
        os.getenv(
            "HOMEGATE_FRONTEND_DIST",
            Path(__file__).resolve().parents[2] / "frontend" / "dist",
        ))
    return create_app(
        device_provider=device_provider,
        weather_provider=weather_provider,
        config_store=DashboardConfigStore(data_dir / "dashboard.json"),
        static_dir=frontend_dist if frontend_dist.exists() else None,
    )


app = create_default_app()
