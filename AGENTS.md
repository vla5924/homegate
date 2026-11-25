# Agent Guidelines for HomeGate

## Project Constraints

- Do not commit or push without explicit user consent.
- Target a Raspberry Pi 5 with a 7-inch 1024×600 touchscreen.
- Keep the Python/FastAPI runtime lightweight; Node.js is a development/build dependency only.
- Keep the default deployment local-network-oriented and loopback-safe unless the user explicitly requests broader exposure.
- Python backend code must target Python 3.12+.

## Security Boundaries

- Never send OAuth tokens, client secrets, API keys, session signing keys, or provider credentials to the browser.
- Keep credentials in environment variables or backend-only persistent storage. Do not place them in frontend code, TypeScript types, URLs, logs, tests with real values, or browser storage.
- Do not add support for browser-supplied provider URLs, arbitrary tokens, or raw provider credentials.
- Validate all browser input with Pydantic models and field constraints. Keep dashboard configuration strictly allowlisted.
- Preserve authentication, CSRF, same-origin checks, signed cookies, security headers, and device-action validation when changing `backend/homegate/api.py` or `backend/homegate/security.py`.
- Every state-changing API request must carry the current CSRF token and pass the same-origin check. Add an explicit exception only for pre-session login-style flows and document why.
- Persist sensitive or stateful JSON atomically through `backend/homegate/storage.py`; do not write OAuth tokens, session secrets, or dashboard state with plain file writes.
- OAuth must use the server-side authorization-code flow. OAuth state values must be single-use and CSRF-safe.
- Keep `.env` out of Git and enforce mode `0600`. Never copy real secrets into `.env.example`.
- When modifying auth, cookies, OAuth, headers, storage, CSRF, or action validation, add or update focused backend tests before considering the work complete.

## Backend Architecture

- Put application routing in `backend/homegate/api.py` and app composition in `backend/homegate/app.py`; avoid adding route handlers in unrelated modules.
- Put provider adapters in `backend/homegate/providers/`. Integrate new providers through stable abstractions rather than teaching the UI each provider's protocol.
- Weather providers must respect the configured refresh interval and use caching/backoff. Yandex Weather has hard personal-key limits, so avoid designs that can make one dashboard refresh per browser poll.
- Normalize external provider payloads in `backend/homegate/normalization.py` and contracts in `backend/homegate/models.py` before exposing them to the frontend.
- Dashboard configuration belongs to `backend/homegate/config.py` and must remain a small, validated, versionable schema.
- Return useful but non-sensitive API errors. Log details server-side without credentials or full provider response bodies.
- Prefer `httpx` for external calls, set reasonable timeouts, and make failures degrade to an empty/unavailable state instead of breaking the panel.

## Frontend Architecture

- The frontend is Vue 3 plus TypeScript with Vite. Keep it componentized; do not turn `App.vue` into a monolithic page.
- Shared dashboard state and API request behavior belong in `frontend/src/stores/`. Keep components focused on presentation and events.
- New user-visible settings belong in a tile-specific dialog component under `frontend/src/components/`; do not reintroduce a monolithic settings panel.
- Keep TypeScript types aligned with backend contracts in `frontend/src/types.ts`; do not duplicate divergent model shapes in components.
- All request methods that can mutate state must use the store request helper so the CSRF header is attached consistently.
- All user-visible strings must be added to both English and Russian dictionaries in `frontend/src/i18n.ts`.
- Keep controls touch-first: large targets, readable text, modal dialogs, and safe spacing for 1024×600.
- Maintain Apple Liquid Glass-inspired styling through `frontend/src/styles/global.css` and the established glass classes. Avoid introducing a second visual system.
- Backgrounds use the shared part-of-day helpers and class names in `frontend/src/backgrounds.ts`.
- Do not use browser storage for secrets or durable dashboard state. The backend remains the source of truth.

## Testing And Quality

- Run focused tests first, then the relevant full suite before finalizing a change.
- Backend: `cd backend && python -m pytest`.
- Frontend: `cd frontend && npm run lint`, `npm run typecheck`, `npm test`, and `npm run build`.
- Dependency-sensitive changes: run `npm audit` and update the lockfile; do not edit `package-lock.json` by hand.
- Deployment changes: run `python scripts/check_env_permissions.py` and `docker compose config --quiet`.
- Add tests for configuration validation, provider normalization/failures, API security boundaries, and frontend state behavior when those areas change.
- Keep frontend component tests in `frontend/tests/`; do not create a second test layout.
- Do not weaken tests to make a security change pass. If a test is obsolete, replace it with equivalent coverage.

## Deployment And Dependencies

- Docker runtime dependencies must be installed from `backend/requirements.lock` with hash verification.
- Keep the Docker image multi-stage: Node builds static assets, but the final image runs only Python and compiled frontend files.
- Pin base image digests when changing `Dockerfile`. Review architecture-specific digest pinning before cross-building for Raspberry Pi.
- Preserve the non-root container user, `/data` persistence, and ownership setup.
- Keep Compose examples suitable for a simple local-network setup; avoid adding complex networking by default.

## Documentation

- Update `README.md` whenever setup, required environment variables, deployment behavior, or user-facing features change.
- Update `docs/DESIGN.md` for architectural or security-model changes.
- Keep `.env.example` synchronized with supported environment variables, using empty placeholders only.
