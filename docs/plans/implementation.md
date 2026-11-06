# Implementation plan

## Task 1: Domain models and normalization

- Add tests for Yandex device parsing into panel devices, sensor properties, light capabilities, and purifier/vacuum capabilities.
- Implement typed Pydantic panel models and normalization functions.
- Run focused pytest and watch the suite pass.

## Task 2: Provider and service layer

- Add tests for a fake HTTP transport used by the Yandex provider and Open-Meteo provider.
- Implement provider interfaces, Yandex IoT client, weather client, registry, and unavailable provider behavior.
- Run focused pytest.

## Task 3: API contract and dashboard config

- Add tests for config loading/saving, status, weather, devices, and action endpoints.
- Implement FastAPI routes with Pydantic request validation and no secret exposure.
- Run focused pytest.

## Task 4: Vue dashboard

- Add Vitest tests for dashboard state updates and core dashboard rendering.
- Implement a touch-first Liquid Glass dashboard, settings panel, device cards, and polling.
- Run frontend unit tests.

## Task 5: Deployment and verification

- Add production packaging, build scripts, sample environment files, and Raspberry Pi deployment guidance.
- Run complete backend and frontend suites, plus a production build.
- Perform a final self-review of the entire diff.
