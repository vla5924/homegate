import httpx

from homegate.config import WeatherLocation

from homegate.models import DeviceKind, PanelAction
from homegate.providers.base import DeviceProvider, WeatherProvider
from homegate.providers.open_meteo import OpenMeteoWeatherProvider
from homegate.providers.yandex_weather import YandexWeatherProvider
from homegate.providers.yandex import YandexIotProvider


def test_device_provider_defaults_to_unavailable():
    provider = DeviceProvider()

    assert provider.available is False


def test_weather_provider_defaults_to_unavailable():
    provider = WeatherProvider()

    assert provider.available is False


async def test_yandex_provider_lists_supported_devices():

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url == "https://api.iot.yandex.net/v1.0/user/info"
        assert request.headers["Authorization"] == "Bearer token"
        return httpx.Response(
            200, json={
                "status":
                "ok",
                "request_id":
                "request-1",
                "rooms": [{"id": "room-1", "name": "Living room"}],
                "groups": [],
                "scenarios": [],
                "devices": [
                    {
                        "id":
                        "light-1",
                        "name":
                        "Lamp",
                        "type":
                        "devices.types.light",
                        "room":
                        "room-1",
                        "capabilities": [
                            {"type": "devices.capabilities.on_off", "state": {"instance": "on", "value": True}},
                        ],
                        "properties": [],
                    },
                    {
                        "id": "camera-1",
                        "name": "Camera",
                        "type": "devices.types.camera",
                        "capabilities": [],
                        "properties": [],
                    },
                ],
            })

    provider = YandexIotProvider(token="token", transport=httpx.MockTransport(handler))

    devices = await provider.list_devices()

    assert [device.model_dump(mode="json") for device in devices] == [{
        "id": "light-1",
        "name": "Lamp",
        "kind": DeviceKind.LIGHT,
        "room": "Living room",
        "on": True,
        "brightness": None,
        "temperature": None,
        "humidity": None,
        "paused": None,
        "mode": None,
        "modes": [],
        "battery_level": None,
        "provider": "yandex",
    }]


async def test_yandex_provider_caches_device_discovery():
    requests = 0
    clock = {"now": 100.0}

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        _ = request
        return httpx.Response(200, json={"devices": []})

    provider = YandexIotProvider(
        token="token",
        transport=httpx.MockTransport(handler),
        cache_ttl_seconds=60,
        clock=lambda: clock["now"],
    )

    await provider.list_devices()
    await provider.list_devices()
    clock["now"] = 161.0
    await provider.list_devices()

    assert requests == 2


async def test_yandex_provider_backs_off_after_discovery_failure():
    requests = 0
    clock = {"now": 100.0}

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        _ = request
        return httpx.Response(503)

    provider = YandexIotProvider(
        token="token",
        transport=httpx.MockTransport(handler),
        clock=lambda: clock["now"],
    )

    assert await provider.list_devices() == []
    clock["now"] = 399.0
    assert await provider.list_devices() == []
    assert requests == 1


async def test_yandex_provider_is_unavailable_without_token():
    provider = YandexIotProvider(token="")

    assert provider.available is False
    assert await provider.list_devices() == []


async def test_yandex_provider_sends_action():
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200, json={
                "status":
                "ok",
                "request_id":
                "request-2",
                "devices": [
                    {
                        "id": "light-1", "actions":
                        [{"type": "devices.capabilities.on_off", "state": {"instance": "on", "value": False}}]
                    },
                ],
            })

    provider = YandexIotProvider(token="token", transport=httpx.MockTransport(handler))

    result = await provider.execute("light-1", PanelAction(kind=DeviceKind.LIGHT, on=False))

    assert result is True
    assert requests[0].url == "https://api.iot.yandex.net/v1.0/devices/actions"
    assert requests[0].read(
    ) == b'{"devices":[{"id":"light-1","actions":[{"type":"devices.capabilities.on_off","state":{"instance":"on","value":false}}]}]}'


async def test_open_meteo_maps_current_weather():

    def handler(request: httpx.Request) -> httpx.Response:
        assert "latitude=55.75" in str(request.url)
        assert "longitude=37.61" in str(request.url)
        return httpx.Response(
            200, json={
                "current": {
                    "temperature_2m": 8.4,
                    "relative_humidity_2m": 76,
                    "weather_code": 61,
                    "wind_speed_10m": 3.2,
                },
            })

    provider = OpenMeteoWeatherProvider(
        latitude=55.75,
        longitude=37.61,
        location_name="Moscow",
        transport=httpx.MockTransport(handler),
    )

    weather = await provider.current()

    assert weather is not None
    assert weather.location_name == "Moscow"
    assert weather.temperature == 8.4
    assert weather.humidity == 76
    assert weather.condition_code == 61
    assert weather.wind_speed == 3.2


async def test_yandex_weather_maps_graphql_response():
    requests: list[httpx.Request] = []
    import json

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200,
            json={
                "data": {
                    "weatherByPoint": {
                        "now": {
                            "temperature": 13.5,
                            "condition": "OVERCAST",
                            "windSpeed": 5.2,
                        },
                    },
                },
            },
        )

    provider = YandexWeatherProvider(
        api_key="weather-key",
        transport=httpx.MockTransport(handler),
    )
    provider.set_location(WeatherLocation(name="Moscow", latitude=55.75, longitude=37.61), )

    weather = await provider.current()

    assert weather is not None
    assert weather.location_name == "Moscow"
    assert weather.temperature == 13.5
    assert weather.humidity is None
    assert weather.wind_speed == 5.2
    assert weather.condition_code == 3
    assert requests[0].url == "https://api.weather.yandex.ru/graphql/query"
    assert requests[0].headers["X-Yandex-Weather-Key"] == "weather-key"
    assert json.loads(requests[0].read())["query"] == ("query Weather($request: PointInput!) {"
                                                       " weatherByPoint(request: $request) {"
                                                       " now { temperature condition windSpeed }"
                                                       " } }")


async def test_yandex_weather_uses_long_cache_for_daily_quota():
    requests = 0
    clock = {"now": 100.0}

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        _ = request
        return httpx.Response(
            200,
            json={
                "data": {"weatherByPoint": {"now": {
                    "temperature": 13.5,
                    "condition": "OVERCAST",
                    "windSpeed": 5.2,
                }}}
            },
        )

    provider = YandexWeatherProvider(
        api_key="weather-key",
        transport=httpx.MockTransport(handler),
        clock=lambda: clock["now"],
    )
    provider.set_location(WeatherLocation(name="Moscow", latitude=55.75, longitude=37.61))

    await provider.current()
    clock["now"] = 3599.0
    await provider.current()

    assert requests == 1


async def test_yandex_weather_preserves_cache_when_location_is_unchanged():
    requests = 0
    clock = {"now": 100.0}

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        _ = request
        return httpx.Response(
            200,
            json={
                "data": {"weatherByPoint": {"now": {
                    "temperature": 13.5,
                    "condition": "OVERCAST",
                    "windSpeed": 5.2,
                }}}
            },
        )

    provider = YandexWeatherProvider(
        api_key="weather-key",
        transport=httpx.MockTransport(handler),
        clock=lambda: clock["now"],
    )
    location = WeatherLocation(name="Moscow", latitude=55.75, longitude=37.61)
    provider.set_location(location)

    await provider.current()
    provider.set_location(location.model_copy())
    clock["now"] = 3599.0
    await provider.current()

    assert requests == 1


async def test_yandex_weather_backs_off_after_failure():
    requests = 0
    clock = {"now": 100.0}

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        _ = request
        return httpx.Response(200, json={"data": None, "errors": [{"message": "access denied"}]})

    provider = YandexWeatherProvider(
        api_key="weather-key",
        transport=httpx.MockTransport(handler),
        clock=lambda: clock["now"],
    )
    provider.set_location(WeatherLocation(name="Moscow", latitude=55.75, longitude=37.61))

    assert await provider.current() is None
    clock["now"] = 899.0
    assert await provider.current() is None
    assert requests == 1


async def test_open_meteo_is_unavailable_with_invalid_coordinates():
    provider = OpenMeteoWeatherProvider(latitude=91, longitude=181, location_name="Invalid")

    assert provider.available is False
    assert await provider.current() is None
