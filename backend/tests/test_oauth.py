import json

import httpx
from fastapi.testclient import TestClient

from homegate.api import create_app
from homegate.config import DashboardConfigStore
from homegate.models import DeviceKind, PanelDevice
from homegate.oauth import OAuthTokenStore, YandexOAuthService
from homegate.providers.base import DeviceProvider


def test_oauth_token_store_round_trips_restrictively(tmp_path):
    path = tmp_path / "oauth-token.json"
    store = OAuthTokenStore(path)

    store.save("token-value")
    loaded = store.load()
    persisted = json.loads(path.read_text())
    store.delete()

    assert loaded == "token-value"
    assert not list(tmp_path.glob("*.tmp"))
    assert not list(tmp_path.glob(".*.tmp"))
    assert store.load() is None
    assert persisted == {"token": "token-value"}


async def test_oauth_begin_adds_state_and_complete_exchanges_code(tmp_path):
    requests: list[httpx.Request] = []

    def transport(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"access_token": "new-token", "token_type": "bearer"})

    service = YandexOAuthService(
        client_id="client-id",
        client_secret="client-secret",
        redirect_uri="http://127.0.0.1:8000/api/auth/callback",
        token_store=OAuthTokenStore(tmp_path / "token.json"),
        transport=httpx.MockTransport(transport),
    )

    authorization_url = service.begin()
    assert authorization_url is not None
    assert authorization_url.startswith("https://oauth.yandex.ru/authorize?")
    state = authorization_url.split("state=", 2)[1].split("&", 1)[0]

    completed = await service.complete("authorization-code", state)

    assert completed is True
    assert service.token_store.load() == "new-token"
    assert requests[0].url == "https://oauth.yandex.ru/token"
    assert requests[0].headers["Content-Type"] == "application/x-www-form-urlencoded"
    body = requests[0].content.decode()
    assert "grant_type=authorization_code" in body
    assert "code=authorization-code" in body
    assert "client_id=client-id" in body
    assert "client_secret=client-secret" in body


async def test_oauth_rejects_missing_or_reused_state(tmp_path):
    service = YandexOAuthService(
        client_id="client-id",
        client_secret="secret",
        redirect_uri="http://127.0.0.1:8000/api/auth/callback",
        token_store=OAuthTokenStore(tmp_path / "token.json"),
    )
    url = service.begin()
    state = url.split("state=", 2)[1]

    assert await service.complete("code", "wrong-state") is False
    assert await service.complete("code", state) is False


async def test_oauth_service_requires_client_configuration(tmp_path):
    service = YandexOAuthService(
        client_id="",
        client_secret="",
        redirect_uri="",
        token_store=OAuthTokenStore(tmp_path / "token.json"),
    )

    assert service.configured is False
    assert service.begin() is None
    assert await service.complete("code", "state") is False


class FakeDeviceProvider(DeviceProvider):
    available = False

    def __init__(self):
        self.token = ""

    def set_token(self, token: str):
        self.token = token
        self.available = bool(token)

    async def list_devices(self):
        if not self.available:
            return []
        return [PanelDevice(id="device-1", name="Lamp", kind=DeviceKind.LIGHT)]


def make_client(tmp_path, provider):
    service = YandexOAuthService(
        client_id="client-id",
        client_secret="client-secret",
        redirect_uri="http://127.0.0.1:8000/api/auth/callback",
        token_store=OAuthTokenStore(tmp_path / "token.json"),
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json={"access_token": "ui-token"})),
    )
    app = create_app(
        device_provider=provider,
        weather_provider=None,
        config_store=DashboardConfigStore(tmp_path / "dashboard.json"),
        oauth_service=service,
    )
    return TestClient(app, follow_redirects=False), service


def issue_csrf(client: TestClient) -> str:
    response = client.get("/api/status")
    assert response.status_code == 200
    token = client.cookies.get("homegate_csrf")
    assert token
    return token


def test_oauth_api_status_start_callback_and_logout(tmp_path):
    provider = FakeDeviceProvider()
    client, service = make_client(tmp_path, provider)
    csrf_token = issue_csrf(client)

    initial_status = client.get("/api/status").json()
    assert initial_status["oauth"] == {"configured": True, "connected": False}
    assert "client-secret" not in json.dumps(initial_status)

    start = client.post("/api/auth/start", headers={"X-CSRF-Token": csrf_token})
    assert start.status_code == 200
    assert start.json()["authorization_url"].startswith("https://oauth.yandex.ru/authorize?")
    state = start.json()["authorization_url"].split("state=", 2)[1]

    callback = client.get("/api/auth/callback", params={"code": "auth-code", "state": state})
    assert callback.status_code == 307
    assert callback.headers["location"] == "/"
    assert service.token_store.load() is not None
    assert provider.available is True

    connected_status = client.get("/api/status").json()
    assert connected_status["oauth"] == {"configured": True, "connected": True}

    logout = client.post("/api/auth/logout", headers={"X-CSRF-Token": csrf_token})
    assert logout.status_code == 204
    assert service.token_store.load() is None
    assert provider.available is False


def test_oauth_api_rejects_bad_state(tmp_path):
    provider = FakeDeviceProvider()
    client, _ = make_client(tmp_path, provider)

    response = client.get("/api/auth/callback", params={"code": "code", "state": "bad"})

    assert response.status_code == 400
