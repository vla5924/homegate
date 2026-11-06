# Agent Guidelines for HomeGate

- Do not commit or push without explicit user consent.
- This project targets a Raspberry Pi 5 with a 7-inch 1024x600 touchscreen.
- Keep the server lightweight; Node.js is a development/build dependency, not a runtime dependency.
- Never send OAuth tokens or provider credentials to the browser.
- Add new device or weather providers in `backend/homegate/providers/`.
- Keep dashboard components small and put shared state in `frontend/src/stores/`.
