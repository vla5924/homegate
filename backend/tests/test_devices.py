from homegate.models import PanelAction, PanelDevice, DeviceKind
from homegate.normalization import YandexDeviceNormalizer


def make_yandex_device(**overrides):
    device = {
        "id": "device-1",
        "name": "Living room",
        "type": "devices.types.light",
        "room": "room-1",
        "capabilities": [],
        "properties": [],
    }
    device.update(overrides)
    return device


def test_normalizer_resolves_room_title():
    normalizer = YandexDeviceNormalizer()

    result = normalizer.normalize(make_yandex_device(), {"room-1": "Living room"})

    assert result.room == "Living room"


def test_normalizer_omits_unknown_room_id():
    normalizer = YandexDeviceNormalizer()

    result = normalizer.normalize(make_yandex_device(room="missing"), {"room-1": "Living room"})

    assert result.room is None


def test_normalizer_omits_missing_room_metadata():
    normalizer = YandexDeviceNormalizer()
    device = make_yandex_device()
    del device["room"]

    result = normalizer.normalize(device, {})

    assert result.room is None


def test_normalizes_light_with_dimming():
    normalizer = YandexDeviceNormalizer()

    result = normalizer.normalize(
        make_yandex_device(
            capabilities=[
                {"type": "devices.capabilities.on_off", "state": {"instance": "on", "value": True}},
                {
                    "type": "devices.capabilities.range",
                    "state": {"instance": "brightness", "value": 72},
                    "parameters": {"instance": "brightness", "range": {"min": 0, "max": 100}},
                },
            ], ), {"room-1": "Living room"})

    assert result == PanelDevice(
        id="device-1",
        name="Living room",
        kind=DeviceKind.LIGHT,
        room="Living room",
        on=True,
        brightness=72,
    )


def test_normalizes_climate_sensor_properties():
    normalizer = YandexDeviceNormalizer()

    result = normalizer.normalize(
        make_yandex_device(
            type="devices.types.sensor.climate",
            properties=[
                {
                    "type": "devices.properties.float",
                    "parameters": {"instance": "temperature", "unit": "unit.temperature.celsius"},
                    "state": {"instance": "temperature", "value": 21.4},
                },
                {
                    "type": "devices.properties.float",
                    "parameters": {"instance": "humidity", "unit": "unit.percent"},
                    "state": {"instance": "humidity", "value": 48},
                },
            ],
        ))

    assert result.kind == DeviceKind.CLIMATE_SENSOR
    assert result.temperature == 21.4
    assert result.humidity == 48


def test_normalizes_purifier_and_vacuum():
    normalizer = YandexDeviceNormalizer()

    purifier = normalizer.normalize(
        make_yandex_device(
            type="devices.types.purifier",
            capabilities=[
                {"type": "devices.capabilities.on_off", "state": {"instance": "on", "value": False}},
                {
                    "type": "devices.capabilities.mode",
                    "parameters": {"instance": "fan_speed", "modes": [{"value": "auto"}, {"value": "turbo"}]},
                    "state": {"instance": "fan_speed", "value": "auto"},
                },
            ],
        ))
    vacuum = normalizer.normalize(
        make_yandex_device(
            type="devices.types.vacuum_cleaner",
            capabilities=[
                {"type": "devices.capabilities.on_off", "state": {"instance": "on", "value": True}},
                {"type": "devices.capabilities.toggle", "state": {"instance": "pause", "value": False}},
            ],
        ))

    assert purifier.kind == DeviceKind.PURIFIER
    assert purifier.on is False
    assert purifier.modes == ["auto", "turbo"]
    assert purifier.mode == "auto"
    assert vacuum.kind == DeviceKind.VACUUM
    assert vacuum.on is True
    assert vacuum.paused is False


def test_maps_panel_actions_to_yandex_actions():
    normalizer = YandexDeviceNormalizer()

    action = normalizer.to_yandex_actions("device-1",
                                          PanelAction(
                                              kind=DeviceKind.LIGHT,
                                              on=True,
                                              brightness=55,
                                              mode="turbo",
                                          ))

    assert action["id"] == "device-1"
    assert action["actions"] == [
        {"type": "devices.capabilities.on_off", "state": {"instance": "on", "value": True}},
        {"type": "devices.capabilities.range", "state": {"instance": "brightness", "value": 55}},
        {"type": "devices.capabilities.mode", "state": {"instance": "fan_speed", "value": "turbo"}},
    ]


def test_ignores_unknown_device_types_without_error():
    normalizer = YandexDeviceNormalizer()

    result = normalizer.normalize(make_yandex_device(type="devices.types.camera"))

    assert result is None
