from __future__ import annotations

from contextlib import asynccontextmanager
import asyncio
import secrets
from pathlib import Path
from typing import AsyncIterator
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException
from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from .config import DashboardConfig, DashboardConfigStore
from .models import ActionValidationError, PanelAction, validate_device_action
from .oauth import YandexOAuthService
from .providers.base import DeviceProvider, WeatherProvider
from .security import CSRF_COOKIE_NAME, SESSION_COOKIE_NAME, LoginRequest, SessionService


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


def _security_error(status_code: int, detail: str) -> JSONResponse:
    response = JSONResponse({"detail": detail}, status_code=status_code)
    _set_security_headers(response)
    return response


def _set_security_headers(response: Response) -> None:
    response.headers["Content-Security-Policy"] = ("default-src 'self'; script-src 'self'; style-src 'self'; "
                                                   "img-src 'self' data:; connect-src 'self'; font-src 'self'; "
                                                   "object-src 'none'; base-uri 'none'; form-action 'self'; "
                                                   "frame-ancestors 'none'")
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"


def _same_origin_if_present(request: Request) -> bool:
    origin = request.headers.get("Origin")
    referer = request.headers.get("Referer")
    if origin is not None:
        return _matches_request_origin(request, origin)
    if referer is not None:
        return _matches_request_origin(request, referer)
    return True


def _matches_request_origin(request: Request, value: str) -> bool:
    parsed = urlsplit(value)
    return (parsed.scheme in {"http", "https"} and parsed.scheme == request.url.scheme
            and parsed.netloc == request.url.netloc)


def _csrf_token_valid(request: Request, session_service: SessionService) -> bool:
    header_token = request.headers.get("X-CSRF-Token")
    if not header_token:
        return False
    session_csrf = session_service.validate_session(request.cookies.get(SESSION_COOKIE_NAME))
    if session_csrf is not None:
        return secrets.compare_digest(header_token, session_csrf)
    cookie_token = request.cookies.get(CSRF_COOKIE_NAME)
    return bool(cookie_token) and secrets.compare_digest(header_token, cookie_token)


def create_app(
    device_provider: DeviceProvider,
    weather_provider: WeatherProvider,
    config_store: DashboardConfigStore,
    oauth_service: YandexOAuthService | None = None,
    static_dir: Path | None = None,
    access_password: str | None = None,
    session_secret: bytes | None = None,
) -> FastAPI:
    runtime = Runtime(device_provider, weather_provider, config_store, oauth_service)
    session_service = SessionService(
        session_secret=session_secret or secrets.token_bytes(32),
        access_password=access_password,
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await runtime.aclose()

    app = FastAPI(title="HomeGate", lifespan=lifespan)
    app.state.runtime = runtime
    app.state.session_service = session_service

    public_api_paths = {"/api/health", "/api/auth/login", "/api/auth/callback"}

    @app.middleware("http")
    async def enforce_security(request: Request, call_next):
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            if not _same_origin_if_present(request):
                return _security_error(403, "Cross-origin request rejected")
            if request.url.path.startswith("/api") and request.url.path != "/api/auth/login":
                if not _csrf_token_valid(request, session_service):
                    return _security_error(403, "Missing or invalid CSRF token")

        if (session_service.authentication_enabled and request.url.path.startswith("/api")
                and request.url.path not in public_api_paths):
            session_token = request.cookies.get(SESSION_COOKIE_NAME)
            if session_service.validate_session(session_token) is None:
                return _security_error(401, "Authentication required")

        response = await call_next(request)
        if (request.method in {"GET", "HEAD", "OPTIONS"} and request.url.path.startswith("/api")
                and not response.headers.getlist("set-cookie")):
            session_csrf = session_service.validate_session(request.cookies.get(SESSION_COOKIE_NAME))
            csrf_token = session_csrf or request.cookies.get(CSRF_COOKIE_NAME)
            if csrf_token is None:
                csrf_token = session_service.issue_csrf_token()
            response.set_cookie(
                CSRF_COOKIE_NAME,
                csrf_token,
                httponly=False,
                samesite="strict",
            )
        _set_security_headers(response)
        return response

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/auth/login")
    def login(request: LoginRequest) -> Response:
        cookies = session_service.login(request.password)
        if cookies is None:
            if session_service.authentication_enabled:
                raise HTTPException(status_code=401, detail="Invalid password")
            raise HTTPException(status_code=503, detail="Authentication is not configured")
        response = Response(status_code=204)
        response.set_cookie(
            SESSION_COOKIE_NAME,
            cookies.session_token,
            httponly=True,
            samesite="strict",
        )
        response.set_cookie(
            CSRF_COOKIE_NAME,
            cookies.csrf_token,
            httponly=False,
            samesite="strict",
        )
        return response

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
        device = next((device for device in devices if device.id == device_id), None)
        if device is None:
            raise HTTPException(status_code=404, detail="Device not found")
        try:
            validate_device_action(device, action)
        except ActionValidationError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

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
