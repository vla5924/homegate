from pathlib import Path
import time
import asyncio

from fastapi.testclient import TestClient

from homegate.app import create_default_app
from homegate.api import create_app
from homegate.config import DashboardConfig, DashboardConfigStore
from homegate.models import DeviceKind, PanelAction, PanelDevice, Weather
from homegate.providers.base import DeviceProvider, WeatherProvider
from homegate.providers.open_meteo import OpenMeteoWeatherProvider
from homegate.providers.yandex_weather import YandexWeatherProvider


class FakeDeviceProvider(DeviceProvider):
    available = True

    def __init__(self):
        self.actions: list[tuple[str, PanelAction]] = []

    async def list_devices(self):
        return [
            PanelDevice(id="light-1", name="Lamp", kind=DeviceKind.LIGHT, on=True),
            PanelDevice(id="sensor-1", name="Climate", kind=DeviceKind.CLIMATE_SENSOR, temperature=21.2, humidity=45),
        ]

    async def execute(self, device_id: str, action: PanelAction) -> bool:
        self.actions.append((device_id, action))
        return True


class FakeWeatherProvider(WeatherProvider):
    available = True

    def __init__(self):
        self.location = None

    async def current(self):
        return Weather(
            location_name=self.location.name if self.location else "Moscow",
            temperature=7.5,
            humidity=80,
            condition_code=3,
            wind_speed=2.1,
        )

    def set_location(self, location):
        self.location = location


class SlowDeviceProvider(DeviceProvider):
    available = True

    async def list_devices(self):
        await asyncio.sleep(0.15)
        return [PanelDevice(id="light-1", name="Lamp", kind=DeviceKind.LIGHT, on=True)]


class SlowWeatherProvider(WeatherProvider):
    available = True

    async def current(self):
        await asyncio.sleep(0.15)
        return Weather(location_name="Moscow", temperature=7.5, humidity=80, condition_code=3, wind_speed=2.1)


def make_client(tmp_path: Path, static_dir: Path | None = None):
    devices = FakeDeviceProvider()
    weather = FakeWeatherProvider()
    store = DashboardConfigStore(tmp_path / "dashboard.json")
    app = create_app(
        device_provider=devices,
        weather_provider=weather,
        config_store=store,
        static_dir=static_dir,
    )
    return TestClient(app), devices, store


def test_status_exposes_configuration_without_secrets(tmp_path):
    client, _, _ = make_client(tmp_path)

    response = client.get("/api/status")

    assert response.status_code == 200
    assert response.json() == {
        "providers": {"devices": True, "weather": True},
        "oauth": {"configured": False, "connected": True},
        "dashboard": DashboardConfig().model_dump(mode="json"),
    }


def test_dashboard_returns_weather_devices_and_selection(tmp_path):
    client, _, _ = make_client(tmp_path)
    client.put(
        "/api/config", json={
            "selected_device_ids": ["light-1"],
            "weather": {"name": "Moscow", "latitude": 55.75, "longitude": 37.61},
        })

    response = client.get("/api/dashboard")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == {
        "providers": {"devices": True, "weather": True},
        "oauth": {"configured": False, "connected": True},
    }
    assert payload["weather"]["temperature"] == 7.5


def test_dashboard_loads_providers_in_parallel(tmp_path):
    started = time.monotonic()
    client = TestClient(
        create_app(
            device_provider=SlowDeviceProvider(),
            weather_provider=SlowWeatherProvider(),
            config_store=DashboardConfigStore(tmp_path / "dashboard.json"),
        ), )

    response = client.get("/api/dashboard")
    elapsed = time.monotonic() - started

    assert response.status_code == 200
    assert elapsed < 0.29
    assert [device["id"] for device in response.json()["devices"]] == ["light-1"]


def test_default_app_selects_yandex_weather_and_ignores_legacy_token(tmp_path, monkeypatch):
    monkeypatch.setenv("HOMEGATE_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("YANDEX_OAUTH_TOKEN", "legacy-token")
    monkeypatch.setenv("YANDEX_OAUTH_CLIENT_ID", "")
    monkeypatch.setenv("YANDEX_OAUTH_CLIENT_SECRET", "")
    monkeypatch.setenv("YANDEX_OAUTH_REDIRECT_URI", "")
    monkeypatch.setenv("YANDEX_WEATHER_API_KEY", "weather-key")

    app = create_default_app()

    runtime = app.state.runtime
    assert isinstance(runtime.weather_provider, YandexWeatherProvider)
    assert not isinstance(runtime.weather_provider, OpenMeteoWeatherProvider)
    assert runtime.device_provider.available is False


def test_config_round_trip_uses_allowlisted_schema(tmp_path):
    client, _, _ = make_client(tmp_path)
    payload = {
        "selected_device_ids": ["light-1", "sensor-1"],
        "weather": {"name": "Dacha", "latitude": 56.0, "longitude": 38.0},
        "weather_refresh_seconds": 60,
        "clock_timezones": [
            {"label": "Moscow", "zone": "Europe/Moscow"},
            {"label": "Beijing", "zone": "Asia/Shanghai"},
        ],
        "background_mode": "evening",
        "locale": "en",
    }

    saved = client.put("/api/config", json=payload)
    loaded = client.get("/api/config")

    assert saved.status_code == 200
    assert saved.json() == payload
    assert loaded.json() == payload


def test_config_rejects_out_of_range_location(tmp_path):
    client, _, _ = make_client(tmp_path)

    response = client.put(
        "/api/config", json={
            "selected_device_ids": [],
            "weather": {"name": "Invalid", "latitude": 100, "longitude": 0},
        })

    assert response.status_code == 422


def test_action_executes_through_provider(tmp_path):
    client, devices, _ = make_client(tmp_path)

    response = client.post("/api/devices/light-1/actions", json={"kind": "light", "on": False})

    assert response.status_code == 200
    assert response.json() == {"success": True}
    assert devices.actions == [("light-1", PanelAction(kind=DeviceKind.LIGHT, on=False))]


def test_action_rejects_unknown_device(tmp_path):
    client, _, _ = make_client(tmp_path)

    response = client.post("/api/devices/missing/actions", json={"kind": "light", "on": True})

    assert response.status_code == 404


def test_dashboard_uses_saved_weather_location(tmp_path):
    client, _, store = make_client(tmp_path)
    client.put("/api/config", json={
        "selected_device_ids": [],
        "weather": {"name": "Dacha", "latitude": 56.01, "longitude": 38.02},
    })

    response = client.get("/api/dashboard")

    assert response.status_code == 200
    assert response.json()["weather"]["location_name"] == "Dacha"
    assert store.load().weather.name == "Dacha"


def test_serves_built_frontend_when_available(tmp_path):
    static_dir = tmp_path / "static"
    assets_dir = static_dir / "assets"
    assets_dir.mkdir(parents=True)
    (static_dir / "index.html").write_text("<p>HomeGate UI</p>")
    (assets_dir / "app.js").write_text("console.log('ready')")
    client, _, _ = make_client(tmp_path, static_dir=static_dir)

    root = client.get("/")
    asset = client.get("/assets/app.js")

    assert root.status_code == 200
    assert root.text == "<p>HomeGate UI</p>"
    assert asset.status_code == 200
    assert asset.text == "console.log('ready')"
