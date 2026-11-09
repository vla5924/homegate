from __future__ import annotations

import os
from pathlib import Path

from .api import create_app
from .config import DashboardConfigStore
from .oauth import OAuthTokenStore, YandexOAuthService
from .providers.base import DeviceProvider, WeatherProvider
from .providers.open_meteo import OpenMeteoWeatherProvider
from .providers.yandex import YandexIotProvider
from .providers.yandex_weather import YandexWeatherProvider


def create_default_app() -> object:
    data_dir = Path(os.getenv("HOMEGATE_DATA_DIR", "data"))
    oauth_service = YandexOAuthService(
        client_id=os.getenv("YANDEX_OAUTH_CLIENT_ID", ""),
        client_secret=os.getenv("YANDEX_OAUTH_CLIENT_SECRET", ""),
        redirect_uri=os.getenv("YANDEX_OAUTH_REDIRECT_URI", ""),
        token_store=OAuthTokenStore(data_dir / "oauth-token.json"),
    )
    oauth_token = oauth_service.token_store.load() or ""
    latitude = float(os.getenv("HOMEGATE_WEATHER_LATITUDE", "55.7558"))
    longitude = float(os.getenv("HOMEGATE_WEATHER_LONGITUDE", "37.6173"))
    location_name = os.getenv("HOMEGATE_WEATHER_NAME", "Home")

    device_provider: DeviceProvider = YandexIotProvider(token=oauth_token)
    yandex_weather_api_key = os.getenv("YANDEX_WEATHER_API_KEY", "").strip()
    weather_provider: WeatherProvider = (YandexWeatherProvider(
        api_key=yandex_weather_api_key) if yandex_weather_api_key else OpenMeteoWeatherProvider(
            latitude=latitude,
            longitude=longitude,
            location_name=location_name,
        ))
    frontend_dist = Path(
        os.getenv(
            "HOMEGATE_FRONTEND_DIST",
            Path(__file__).resolve().parents[2] / "frontend" / "dist",
        ))
    return create_app(
        device_provider=device_provider,
        weather_provider=weather_provider,
        config_store=DashboardConfigStore(data_dir / "dashboard.json"),
        oauth_service=oauth_service,
        static_dir=frontend_dist if frontend_dist.exists() else None,
    )


app = create_default_app()
