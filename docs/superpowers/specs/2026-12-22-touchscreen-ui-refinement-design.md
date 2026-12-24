# Touchscreen UI refinement

## Intent

Make HomeGate quicker to read and operate on its 7-inch 1024×600 touchscreen while preserving the existing glass tile design and dashboard behavior.

## Approach

Refine the existing Vue components and shared styling rather than introducing a new layout system, icon package, or runtime dependency. A wholesale redesign was considered and rejected because the current tile design is already a good fit. Adding isolated overrides without resolving the Yandex room mapping was also rejected because it would leave incorrect room data in the UI.

## Design

- Arrange weather and world time in a balanced overview row, with device tiles in two columns below. Keep fullscreen and account controls unobtrusive in the top-right corner.
- Establish consistent spacing, typography, alignment, and readable contrast. Secondary text should generally be at least 14px on the target display; values use consistent baselines and tabular numerals.
- Give interactive controls touch-friendly targets of at least 44px. Enlarge sliders and switches, provide visible focus and selected states, and add restrained transitions that respect reduced-motion preferences.
- Leave enough padding in scrollable/grid areas for shadows and focus rings. Prevent long names and English/Russian labels from disturbing tile alignment.
- Display a monochrome inline SVG category icon beside each device name: light, climate sensor, purifier, or vacuum. Icons are decorative because the device name remains visible. Show the room below the name instead of the textual category label; omit the room line when no title is available.
- Apply the shared typography, larger fields, and touch treatment to tile settings dialogs, including selects, checkboxes, and timezone controls.
- In the Yandex provider, resolve each device room ID against the room titles returned by `/v1.0/user/info`. Missing or unknown room IDs remain `null`; raw IDs are not shown as titles.

## Boundaries

- No changes to provider configuration, API security, dashboard settings behavior, or deployment exposure.
- No new frontend runtime dependencies or icon assets downloaded from third parties.
- Preserve existing component composition and both English and Russian translations.
- Preserve unrelated working-tree changes, including the Dockerfile.

## Verification

- Add provider coverage for Yandex room-ID resolution and frontend coverage for category icons, room subtitles, and touch semantics.
- Run the complete backend pytest suite and frontend lint, typecheck, tests, and production build.
- Inspect the dashboard and dialogs in a browser at 1024×600, including long labels, scrolling, focus states, and reduced motion.
