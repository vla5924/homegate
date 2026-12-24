# Touchscreen UI Refinement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Improve HomeGate's typography, alignment, touch interactions, category icons, and Yandex room labels while retaining its glass dashboard.

**Architecture:** Refine the existing Vue components and global glass styles without adding runtime dependencies. Resolve Yandex room IDs during provider normalization, then render the existing nullable `PanelDevice.room` value in a reusable device icon/header treatment.

**Tech Stack:** Python 3.12+, pytest, Vue 3, TypeScript, Vite, Vitest, CSS, inline SVG.

**Spec:** `docs/superpowers/specs/2026-12-22-touchscreen-ui-refinement-design.md`

## Global Constraints

- Target a 1024×600 touchscreen with touch targets of at least 44px and readable secondary text.
- Preserve the existing glass styling and all dashboard interactions, translations, and API contracts.
- Use no new runtime dependencies; preserve the user's Dockerfile changes and do not commit or push without consent.

## Review Focus

- Unknown or absent Yandex room IDs: render no room rather than a raw ID; test in Task 1, Step 1.
- Long device/room names and Russian labels: wrap or truncate without covering switches; test DOM behavior in Task 2, Step 1 and browser layout in Task 3, Step 4.
- Additional clock timezones and small screens: keep the overview responsive and content scrollable; verify in Task 3, Step 4.
- Slider/switch interaction and keyboard focus: preserve emitted values and visible focus; test in Task 2, Step 1 and Task 3, Step 4.
- Reduced-motion preference: remove nonessential transitions/animations; test computed CSS in Task 2, Step 1.

---

### Task 1: Resolve Yandex room titles

**Files:**
- Modify: `backend/homegate/providers/yandex.py`
- Modify: `backend/homegate/normalization.py`
- Test: `backend/tests/test_providers.py`
- Test: `backend/tests/test_devices.py`

**Interfaces:**
- Consumes: Yandex `/v1.0/user/info` payloads with top-level `rooms` and device `room` IDs.
- Produces: `YandexDeviceNormalizer.normalize(device: dict[str, Any], rooms: dict[str, str] | None = None) -> PanelDevice | None`, resolving `room` through `rooms`; unknown IDs produce `None`.

- [ ] **Step 1: Write failing tests**
  - Change `test_yandex_provider_lists_supported_devices` to return `rooms: [{"id": "room-1", "name": "Living room"}]`, set the light's `room` to `"room-1"`, and expect `"room": "Living room"`.
  - Add `test_normalizer_omits_unknown_room_id` asserting `normalizer.normalize(make_yandex_device(room="missing"), {"room-1": "Living room"}).room is None`.
  - Update existing direct normalizer fixtures to use `room="room-1"` and pass `{"room-1": "Living room"}` where a title is expected.
- [ ] **Step 2: Verify the new coverage fails**
  - Run: `cd backend && python -m pytest tests/test_providers.py::test_yandex_provider_lists_supported_devices tests/test_devices.py::test_normalizer_omits_unknown_room_id -q`
  - Expected: the provider returns `None` and the normalizer returns the raw ID.
- [ ] **Step 3: Implement room resolution**
  - Build the `dict[str, str]` room map in `YandexIotProvider.list_devices()` and pass it to `normalize()`.
  - Add the optional mapping parameter and resolve only known IDs; omit missing/unknown values.
- [ ] **Step 4: Verify provider and normalization suites**
  - Run: `cd backend && python -m pytest tests/test_providers.py tests/test_devices.py -q`
  - Expected: all tests pass.

### Task 2: Refine tiles, icons, and touch interactions

**Files:**
- Create: `frontend/src/components/DeviceIcon.vue`
- Modify: `frontend/src/components/DeviceCard.vue`
- Modify: `frontend/src/components/DashboardView.vue`
- Modify: `frontend/src/components/WeatherCard.vue`
- Modify: `frontend/src/components/WorldClock.vue`
- Modify: `frontend/src/styles/global.css`
- Modify: `frontend/tests/dashboard-view.test.ts`
- Test: `frontend/tests/dashboard-view.test.ts`

**Interfaces:**
- Consumes: `PanelDevice.kind`, `PanelDevice.room`, and existing dashboard events.
- Produces: `DeviceIcon` with prop `kind: DeviceKind`; renders a decorative inline SVG with `data-testid="device-icon-<kind>"`. Device cards expose room text in `.device-room`.

- [ ] **Step 1: Write failing component/style tests**
  - Assert each supported device kind renders its matching icon and that a device with `room: "Living room"` displays it in `.device-room`; the kind text no longer appears as the subtitle.
  - Assert a null room has no `.device-room`, and existing toggle, brightness, settings, and keyboard events still work; cover mode and pause events with purifier/vacuum fixtures.
  - Import `global.css` and assert `.device-grid` has shadow-safe padding, range inputs have a 44px minimum target, and a reduced-motion rule disables transitions.
  - Extend fixtures with a long device/room name and null room to pin conditional rendering.
- [ ] **Step 2: Verify the new tests fail**
  - Run: `cd frontend && npm test -- --run tests/dashboard-view.test.ts`
  - Expected: missing `DeviceIcon`, absent room subtitle, and unmet sizing/style assertions fail.
- [ ] **Step 3: Implement reusable icons and card refinements**
  - Add four monochrome, stroke-based inline SVG drawings to `DeviceIcon.vue`; mark the SVG `aria-hidden="true"`.
  - Put the icon beside the device name, replace the textual category with the optional room subtitle, and retain an accessible device/category label.
  - Align readings, units, slider values, toggles, mode buttons, saving feedback, and battery information using shared sizing tokens; preserve all event semantics.
- [ ] **Step 4: Refine dashboard and shared glass CSS**
  - Add a two-column overview row containing weather and clock, balanced two-column device tiles, and scroll/grid padding that does not clip shadows or focus rings.
  - Use responsive breakpoints for narrower displays, tabular numerals for readings, 44px minimum touch controls, visible focus states, and reduced-motion overrides.
  - Make the corner controls visually quiet without obscuring tile content.
- [ ] **Step 5: Run focused tests and static checks**
  - Run: `cd frontend && npm test -- --run tests/dashboard-view.test.ts && npm run lint && npm run typecheck`
  - Expected: all pass.

### Task 3: Polish dialogs and verify the complete panel

**Files:**
- Modify: `frontend/src/styles/global.css`
- Modify: `frontend/src/components/TileDialog.vue` only if structural form styling requires it
- Modify: `frontend/tests/tile-dialogs.test.ts`
- Modify: `README.md` if user-facing setup or behavior documentation is needed
- Modify: `docs/DESIGN.md` with the resolved Yandex room-title behavior

**Interfaces:**
- Consumes: the existing tile dialog slots and shared glass classes from Task 2.
- Produces: consistent, touch-friendly dialog fields and controls without changing emitted save data.

- [ ] **Step 1: Add failing dialog style coverage**
  - Assert selects, text/number inputs, checkboxes, close/save buttons, and timezone rows have touch-friendly sizing and consistent layout; preserve current emitted configuration assertions.
- [ ] **Step 2: Verify focused dialog tests fail**
  - Run: `cd frontend && npm test -- --run tests/tile-dialogs.test.ts`
  - Expected: new computed-style/layout assertions fail against unstyled fields.
- [ ] **Step 3: Implement dialog styling and documentation**
  - Add global select/checkbox styling, readable labels, 44px inputs, safe modal scrolling, and responsive timezone rows without altering dialog behavior.
  - Document Yandex room-title resolution in `docs/DESIGN.md`; update `README.md` only if user-facing behavior warrants it.
- [ ] **Step 4: Verify in a real browser**
  - Run the frontend against the local backend and inspect dashboard and dialogs at 1024×600.
  - Verify icons and room titles, no clipped shadows or overlaps, touch/focus states, long and Russian labels, overflow scrolling, and reduced motion.
  - Use a local test backend/data if real-provider credentials or stateful device actions would interfere with testing; do not operate real devices for visual checks.
- [ ] **Step 5: Run all required checks**
  - Run: `cd backend && python -m pytest`
  - Run: `cd frontend && npm run lint && npm run typecheck && npm test && npm run build`
  - Expected: all commands pass; report any limitation in browser or real-device verification explicitly.
