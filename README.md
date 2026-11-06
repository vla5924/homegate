# HomeGate

HomeGate is a touch-first control panel for a 7-inch 1024×600 Raspberry Pi display. It integrates the official Yandex Smart Home device API with Open-Meteo weather and leaves a provider interface for direct Xiaomi/Midea adapters.

## Features

- Weather with configurable location
- Selected Yandex lights with on/off and brightness
- Yandex climate sensor temperature and humidity
- Yandex purifier and vacuum controls when the provider exposes the matching capabilities
- Vue 3 dashboard styled for small touchscreens
- FastAPI backend that keeps all OAuth tokens and credentials server-side

## Stack

- **Backend:** Python 3.12+, FastAPI, httpx, Pydantic
- **Frontend:** Vue 3, TypeScript, Vite, Vitest
- **Pi runtime:** compiled static files served by FastAPI with uvicorn; Node.js is not required on the Pi

## Setup

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
uvicorn homegate.app:app --host 0.0.0.0 --port 8000
```

### Frontend development

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Vite proxies `/api` requests to `http://127.0.0.1:8000`.

### Production build

```bash
cd frontend
npm ci
npm run build
```

The backend automatically serves `frontend/dist` when it exists.

### Docker Compose deployment

For a Raspberry Pi 5 or another Docker host on your local network:

```bash
cp .env.example .env
# Put your Yandex OAuth token in .env
docker compose up -d --build
```

Open `http://<device-ip>:8000` from another computer on the same LAN.

Useful commands:

```bash
docker compose ps
docker compose logs -f homegate
docker compose restart homegate
docker compose down
```

The dashboard settings are persisted in the `homegate-data` Docker volume. Removing the container does not remove the volume; `docker compose down -v` also deletes saved dashboard settings.

The image is built in two stages: Node builds the Vue bundle, then a Python 3.12 slim runtime serves it. Node is not present in the final image.

### Timezones and themes

The dashboard includes a world clock, configurable weather refresh interval, and automatic or manual morning/afternoon/evening/night gradients. These settings are saved in dashboard config and edited from the settings dialog. Timezones use IANA identifiers such as `Europe/Moscow` and `Asia/Shanghai`.

## Yandex Smart Home setup

1. Create an OAuth app at <https://oauth.yandex.ru/client/new/>.
2. Request the `iot:view` and `iot:control` scopes.
3. Generate a user token and provide it as `YANDEX_OAUTH_TOKEN`.
4. Link your lights, climate sensors, purifier, and vacuum in Yandex Smart Home.

The backend calls:

- `GET https://api.iot.yandex.net/v1.0/user/info`
- `POST https://api.iot.yandex.net/v1.0/devices/actions`

Weather location is stored in `backend/data/dashboard.json`; no secret is written there or exposed to the browser.

## Configuration

Copy `.env.example` and export the variables before starting uvicorn:

```bash
set -a; source .env; set +a
```

| Variable | Purpose |
| --- | --- |
| `YANDEX_OAUTH_TOKEN` | Required for Yandex device access |
| `HOMEGATE_DATA_DIR` | Dashboard config directory, default `backend/data` |
| `HOMEGATE_FRONTEND_DIST` | Override the built frontend directory |

The initial weather location can also be set with `HOMEGATE_WEATHER_NAME`, `HOMEGATE_WEATHER_LATITUDE`, and `HOMEGATE_WEATHER_LONGITUDE`; after first startup, the UI setting is persisted.

For Docker Compose, `HOMEGATE_DATA_DIR` and `HOMEGATE_FRONTEND_DIST` are set inside the image to `/data` and `/app/frontend/dist`; the `.env` file only needs the token and optional initial weather values.

## Verification

```bash
cd backend && python -m pytest
cd frontend && npm run lint && npm run typecheck && npm test && npm run build
```

Install and run the configured hooks:

```bash
python -m pip install pre-commit
pre-commit run --all-files
pre-commit run --all-files --hook-stage pre-push
```

The local hooks run ESLint and `vue-tsc` on frontend changes. Vitest and backend pytest run at pre-push to keep normal commits fast.

## External providers

- **Xiaomi/Mijia:** the preferred direct path is local LAN control with `python-miio` because Xiaomi cloud APIs are unofficial. Install the optional `xiaomi-local` extra and add a provider in `backend/homegate/providers/`.
- **Midea:** use a Midea device linked to Yandex first; a direct adapter can implement the same `DeviceProvider` interface.
- **Weather:** Open-Meteo is built in; a Yandex Weather API client can implement `WeatherProvider`.

## Safety

- Run HomeGate on a trusted LAN.
- Put credentials only in environment variables or your process manager.
- Use HTTPS through a reverse proxy if access is needed beyond localhost.
- The API accepts only allowlisted dashboard config, not arbitrary provider URLs or tokens.
