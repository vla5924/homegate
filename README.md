# HomeGate

HomeGate is a touch-first control panel for a 7-inch 1024×600 Raspberry Pi display. It integrates the official Yandex Smart Home device API, Yandex Weather (with an Open-Meteo fallback), and leaves a provider interface for direct Xiaomi/Midea adapters.

## Features

- Weather with configurable location
- Selected Yandex lights with on/off and brightness
- Yandex climate sensor temperature and humidity
- Yandex purifier and vacuum controls when the provider exposes the matching capabilities
- Vue 3 dashboard styled for small touchscreens, with category icons and room titles for supported devices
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
# Put OAuth and Yandex Weather credentials in .env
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

The dashboard includes a world clock, configurable weather refresh interval, and automatic or manual morning/afternoon/evening/night gradients. Tile-specific dialogs edit these settings. Timezones use IANA identifiers such as `Europe/Moscow` and `Asia/Shanghai`.

## Yandex Smart Home setup

1. Create an OAuth app at <https://oauth.yandex.ru/client/new/>.
2. Request the `iot:view` and `iot:control` scopes.
3. Set the redirect URI to the same value as `YANDEX_OAUTH_REDIRECT_URI`, for example `http://127.0.0.1:8000/api/auth/callback`.
4. Set `YANDEX_OAUTH_CLIENT_ID`, `YANDEX_OAUTH_CLIENT_SECRET`, and `YANDEX_OAUTH_REDIRECT_URI`.
5. Open the account dialog in the UI and choose **Log in with Yandex**.
6. Link your lights, climate sensors, purifier, and vacuum in Yandex Smart Home.

The backend calls:

- `GET https://api.iot.yandex.net/v1.0/user/info`
- `POST https://api.iot.yandex.net/v1.0/devices/actions`

Weather location is stored in `backend/data/dashboard.json`; no secret is written there or exposed to the browser.
Language, clock timezones, background mode, weather location, refresh interval, and visible devices are edited through dialogs opened from their corresponding tiles. Account, language, and background settings are in the account dialog.

The browser receives only the authorization URL and connection status. The client secret and access token remain server-side; the token is persisted in `oauth-token.json` with mode `0600`. You can disconnect from the account dialog. The legacy `YANDEX_OAUTH_TOKEN` fallback is no longer supported.

## Configuration

Copy `.env.example` and export the variables before starting uvicorn:

```bash
set -a; source .env; set +a
```

| Variable | Purpose |
| --- | --- |
| `YANDEX_OAUTH_CLIENT_ID` | Enables browser-based Yandex OAuth |
| `YANDEX_OAUTH_CLIENT_SECRET` | Enables browser-based Yandex OAuth; server-side only |
| `YANDEX_OAUTH_REDIRECT_URI` | Must match the URI registered with Yandex |
| `YANDEX_WEATHER_API_KEY` | Enables Yandex Weather; Open-Meteo is used when unset |
| `HOMEGATE_ACCESS_PASSWORD` | Optional panel password; required before exposing the API beyond localhost |
| `HOMEGATE_SESSION_SECRET` | Optional 32-byte signing secret; generated under the data directory when unset |
| `HOMEGATE_DATA_DIR` | Dashboard config directory, default `backend/data` |
| `HOMEGATE_FRONTEND_DIST` | Override the built frontend directory |

The initial weather location can also be set with `HOMEGATE_WEATHER_NAME`, `HOMEGATE_WEATHER_LATITUDE`, and `HOMEGATE_WEATHER_LONGITUDE`; after first startup, the UI setting is persisted.

For Docker Compose, `HOMEGATE_DATA_DIR` and `HOMEGATE_FRONTEND_DIST` are set inside the image to `/data` and `/app/frontend/dist`; the `.env` file only needs OAuth, Yandex Weather, and optional initial weather values.

Keep the local `.env` private:

```bash
chmod 600 .env
python scripts/check_env_permissions.py
```

If the file was previously group- or world-readable, rotate the Yandex OAuth client secret and Weather API key.

Yandex Weather personal keys have hard daily and monthly limits. HomeGate caches successful Yandex Weather responses for one hour, even when the dashboard refresh interval is shorter, to avoid spending the 30 daily requests too quickly. Failed requests are retried no more often than every 15 minutes, and restarting the service clears the in-memory cache. Free-role keys provide temperature, condition, and wind speed; humidity is denied by Yandex for that role.

## Security defaults

- Docker Compose publishes HomeGate only on `127.0.0.1`; use the touchscreen browser on the same Raspberry Pi at <http://127.0.0.1:8000/>.
- For access from another device, use an authenticated TLS reverse proxy, or publish the port yourself and set `HOMEGATE_ACCESS_PASSWORD` to at least eight characters.
- State-changing API requests require a CSRF token and reject cross-origin requests. The browser receives a signed session cookie, never provider credentials.
- Dashboard responses set `Content-Security-Policy`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `X-Content-Type-Options: nosniff`, and a restrictive `Permissions-Policy`.
- Device actions are checked against the discovered device kind, capabilities, and advertised modes.
- Runtime base images are digest-pinned and Python runtime dependencies are installed from `backend/requirements.lock` with hashes.

## Verification

```bash
cd backend && python -m pytest
cd frontend && npm run lint && npm run typecheck && npm test && npm run build && npm audit
```

For optional browser-based layout verification, start a local preview, install Playwright in a development environment, and run:

```bash
python scripts/check_touch_layout.py --url http://127.0.0.1:8001 --screenshots /tmp/homegate-layout
```

The check uses synthetic dashboard data in the browser, verifies long-label bounds and reduced motion, and never sends device actions. Use `--browser-executable` to select an existing Chromium binary, or install Playwright's Chromium with `python -m playwright install chromium`.

Regenerate the Python runtime lock when `backend/pyproject.toml` changes:

```bash
uv pip compile backend/pyproject.toml --universal --generate-hashes \
  --no-strip-extras --python-version 3.12 --output-file backend/requirements.lock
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
- **Weather:** Yandex Weather is used when `YANDEX_WEATHER_API_KEY` is configured; otherwise Open-Meteo is the fallback.

## Safety

- Run HomeGate on a trusted LAN.
- Put credentials only in environment variables or your process manager.
- Use HTTPS through a reverse proxy if access is needed beyond localhost.
- The API accepts only allowlisted dashboard config, not arbitrary provider URLs or tokens.
