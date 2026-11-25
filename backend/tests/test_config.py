import json

from homegate.config import DashboardConfig, DashboardConfigStore, WeatherLocation


def test_config_store_loads_defaults_when_missing(tmp_path):
    store = DashboardConfigStore(tmp_path / "dashboard.json")

    config = store.load()

    assert config == DashboardConfig()


def test_config_store_saves_restrictively_and_round_trips(tmp_path):
    path = tmp_path / "dashboard.json"
    store = DashboardConfigStore(path)
    config = DashboardConfig(
        selected_device_ids=["light-1", "sensor-1"],
        weather=WeatherLocation(
            name="Moscow",
            latitude=55.75,
            longitude=37.61,
        ),
    )

    store.save(config)
    loaded = store.load()

    assert loaded == config
    assert not list(tmp_path.glob("*.tmp"))
    assert not list(tmp_path.glob(".*.tmp"))
    assert json.loads(path.read_text()) == config.model_dump(mode="json")
    assert path.stat().st_mode & 0o777 == 0o600


def test_config_store_rejects_invalid_saved_file(tmp_path):
    path = tmp_path / "dashboard.json"
    path.write_text('{"selected_device_ids": [1, 2]}')
    store = DashboardConfigStore(path)

    config = store.load()

    assert config == DashboardConfig()


def test_config_store_round_trips_clock_and_background_settings(tmp_path):
    path = tmp_path / "dashboard.json"
    store = DashboardConfigStore(path)
    config = DashboardConfig.model_validate({
        "selected_device_ids": ["light-1"],
        "weather": {"name": "Moscow", "latitude": 55.75, "longitude": 37.61},
        "weather_refresh_seconds":
        15,
        "clock_timezones": [
            {"label": "Moscow", "zone": "Europe/Moscow"},
            {"label": "Beijing", "zone": "Asia/Shanghai"},
        ],
        "background_mode":
        "auto",
        "locale":
        "ru",
    })

    store.save(config)
    loaded = store.load()

    assert loaded == config


def test_config_store_rejects_bad_refresh_interval_and_timezone(tmp_path):
    path = tmp_path / "dashboard.json"
    path.write_text(
        json.dumps({
            "selected_device_ids": [],
            "weather": {"name": "Home", "latitude": 0, "longitude": 0},
            "weather_refresh_seconds": 9,
            "clock_timezones": [{"label": "Bad", "zone": "Not/AZone"}],
            "background_mode": "sunrise",
            "locale": "de",
        }))
    store = DashboardConfigStore(path)

    config = store.load()

    assert config == DashboardConfig()


def test_config_defaults_to_english():
    config = DashboardConfig()

    assert config.locale == "en"
