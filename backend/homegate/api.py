from __future__ import annotations

from contextlib import asynccontextmanager
import asyncio
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from .config import DashboardConfig, DashboardConfigStore
from .models import PanelAction
from .oauth import YandexOAuthService
from .providers.base import DeviceProvider, WeatherProvider


class Runtime:

    def __init__(
        self,
        device_provider: DeviceProvider,
        weather_provider: WeatherProvider | None,
        config_store: DashboardConfigStore,
        oauth_service: YandexOAuthService | None = None,
    ) -> None:
        self.device_provider = device_provider
        self.weather_provider = weather_provider
        self.config_store = config_store
        self.oauth_service = oauth_service

    async def aclose(self) -> None:
        for provider in (self.device_provider, self.weather_provider, self.oauth_service):
            aclose = getattr(provider, "aclose", None)
            if aclose is not None:
                await aclose()

    async def current_weather(self):
        if self.weather_provider is None:
            return None
        self.weather_provider.set_location(self.config_store.load().weather)
        return await self.weather_provider.current()


def create_app(
    device_provider: DeviceProvider,
    weather_provider: WeatherProvider,
    config_store: DashboardConfigStore,
    oauth_service: YandexOAuthService | None = None,
    static_dir: Path | None = None,
) -> FastAPI:
    runtime = Runtime(device_provider, weather_provider, config_store, oauth_service)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await runtime.aclose()

    app = FastAPI(title="HomeGate", lifespan=lifespan)
    app.state.runtime = runtime

    def status() -> dict[str, object]:
        oauth_status = {
            "configured":
            runtime.oauth_service.configured if runtime.oauth_service else False,
            "connected": (runtime.oauth_service.connected if runtime.oauth_service else False)
            or runtime.device_provider.available,
        }
        return {
            "providers": {
                "devices": runtime.device_provider.available,
                "weather": runtime.weather_provider.available if runtime.weather_provider else False,
            },
            "oauth": oauth_status,
        }

    @app.get("/api/status")
    def get_status() -> dict[str, object]:
        return {**status(), "dashboard": runtime.config_store.load().model_dump(mode="json")}

    @app.get("/api/config")
    def get_config() -> dict[str, object]:
        return runtime.config_store.load().model_dump(mode="json")

    @app.put("/api/config")
    def put_config(config: DashboardConfig) -> dict[str, object]:
        runtime.config_store.save(config)
        return config.model_dump(mode="json")

    @app.get("/api/devices")
    async def get_devices() -> list[dict[str, object]]:
        devices = await runtime.device_provider.list_devices()
        return [device.model_dump(mode="json") for device in devices]

    @app.get("/api/weather")
    async def get_weather() -> dict[str, object] | None:
        weather = await runtime.current_weather()
        return weather.model_dump(mode="json") if weather is not None else {}

    @app.get("/api/dashboard")
    async def get_dashboard() -> dict[str, object]:
        devices, weather = await asyncio.gather(
            runtime.device_provider.list_devices(),
            runtime.current_weather(),
        )
        return {
            "status": status(),
            "config": runtime.config_store.load().model_dump(mode="json"),
            "devices": [device.model_dump(mode="json") for device in devices],
            "weather": weather.model_dump(mode="json") if weather is not None else None,
        }

    @app.post("/api/devices/{device_id}/actions")
    async def execute_action(device_id: str, action: PanelAction) -> dict[str, bool]:
        devices = await runtime.device_provider.list_devices()
        if not any(device.id == device_id for device in devices):
            raise HTTPException(status_code=404, detail="Device not found")

        success = await runtime.device_provider.execute(device_id, action)
        if not success:
            raise HTTPException(status_code=502, detail="Provider rejected action")
        return {"success": True}

    @app.post("/api/auth/start")
    def start_oauth() -> dict[str, str]:
        if runtime.oauth_service is None or not runtime.oauth_service.configured:
            raise HTTPException(status_code=503, detail="OAuth is not configured")
        authorization_url = runtime.oauth_service.begin()
        if authorization_url is None:
            raise HTTPException(status_code=503, detail="OAuth is not configured")
        return {"authorization_url": authorization_url}

    @app.get("/api/auth/callback")
    async def oauth_callback(code: str | None = None, state: str | None = None) -> RedirectResponse:
        if runtime.oauth_service is None or code is None or state is None:
            raise HTTPException(status_code=400, detail="Invalid OAuth callback")
        completed = await runtime.oauth_service.complete(code, state)
        if not completed:
            raise HTTPException(status_code=400, detail="Invalid OAuth state or token exchange")
        token = runtime.oauth_service.token_store.load()
        set_token = getattr(runtime.device_provider, "set_token", None)
        if token is not None and set_token is not None:
            set_token(token)
        return RedirectResponse("/", status_code=307)

    @app.post("/api/auth/logout")
    def logout_oauth() -> Response:
        if runtime.oauth_service is None:
            raise HTTPException(status_code=503, detail="OAuth is not configured")
        runtime.oauth_service.token_store.delete()
        set_token = getattr(runtime.device_provider, "set_token", None)
        if set_token is not None:
            set_token("")
        return Response(status_code=204)

    if static_dir is not None:
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="frontend")

    return app
