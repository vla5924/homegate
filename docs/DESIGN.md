# HomeGate control panel design

## Goal

HomeGate is a local control panel for a 7-inch 1024x600 touchscreen. It shows weather, selected lights, Yandex climate sensor readings, and controls for a Mijia air purifier and Midea vacuum when those devices are available.

## Architecture

- **Backend:** Python 3.12+, FastAPI, uvicorn, Pydantic, and httpx. Runs on Raspberry Pi 5.
- **Frontend:** Vue 3 + TypeScript, built by Vite to static files. The Pi serves those files from FastAPI.
- **Provider layer:** Stable Python interfaces for Yandex IoT, weather, Xiaomi local, and Midea. Yandex is the primary device provider; direct Xiaomi/Midea adapters can be added without UI rewrites.
- **Secrets:** Backend-only environment variables. The frontend receives only non-secret state and device identifiers.
- **OAuth:** Yandex authorization-code flow with one-time CSRF state and server-side token storage.
- **Persistence:** A small JSON dashboard config under a data directory with safe defaults when absent.

## Yandex API capabilities

The official API host is `https://api.iot.yandex.net`:

- `GET /v1.0/user/info` with `iot:view` returns devices, rooms, groups, scenarios, and state.
- `POST /v1.0/devices/actions` with `iot:control` controls device capabilities.
- Device types include lights, climate sensors, purifiers, and vacuum cleaners.
- Device `room` IDs are resolved against the discovery response's `rooms` collection before reaching the UI. Missing or unknown IDs remain `null`, so the frontend displays a room title or no room, never a raw ID.
- Useful capabilities include on/off, brightness, color temperature, color, fan/cleanup mode, pause, and scenario execution.

Yandex OAuth scopes required are `iot:view` and `iot:control`. The preferred path is browser-based OAuth using `YANDEX_OAUTH_CLIENT_ID`, `YANDEX_OAUTH_CLIENT_SECRET`, and `YANDEX_OAUTH_REDIRECT_URI`; `YANDEX_OAUTH_TOKEN` remains a fallback.

## Weather

Open-Meteo is the default provider because it requires no API key. Location is configurable through the UI. A Yandex Weather API provider can be added by implementing the weather interface.

## Direct Xiaomi and Midea support

Direct Xiaomi cloud APIs are unofficial and reverse-engineered, so the default provider adapter is intentionally disabled. A safer direct Mijia path is local LAN control with `python-miio`, if the device is reachable and tokens are provisioned. Midea support can either use devices already linked through Yandex or a separate local/cloud adapter. Both paths plug into the same UI contract.

## Security

- No credentials in frontend code or localStorage.
- Backend does not accept arbitrary provider URLs or tokens from the browser.
- Dashboard config accepts only an allowlisted schema.
- API errors are logged server-side without leaking credentials.
- The app is intended to run on a trusted LAN behind a reverse proxy with TLS if exposed beyond localhost.
