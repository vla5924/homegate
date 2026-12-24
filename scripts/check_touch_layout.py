"""Check touch layout geometry against a running HomeGate preview."""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

LONG_LABEL = "VeryLongUnbrokenLocationNameThatMustWrapWithoutOverlappingAdjacentValues"[:80]


def dashboard_payload() -> dict:
    return {
        "status": {"providers": {"devices": True, "weather": True}, "oauth": {"configured": False, "connected": False}},
        "config": {
            "selected_device_ids": ["light"],
            "weather": {"name": LONG_LABEL, "latitude": 55.75, "longitude": 37.61},
            "weather_refresh_seconds": 30,
            "clock_timezones": [{"label": LONG_LABEL[:40], "zone": "Europe/Moscow"}],
            "background_mode": "evening",
            "locale": "en",
        },
        "devices": [{
            "id": "light",
            "name": LONG_LABEL,
            "kind": "light",
            "room": LONG_LABEL,
            "on": True,
            "brightness": 65,
            "temperature": None,
            "humidity": None,
            "paused": None,
            "mode": None,
            "modes": [],
            "battery_level": None,
            "provider": "yandex",
        }],
        "weather": {"location_name": LONG_LABEL, "temperature": 3, "humidity": 78, "condition_code": 3, "wind_speed": 1},
    }


def assert_within_viewport(page, selector: str) -> None:
    bounds = page.locator(selector).first.bounding_box()
    assert bounds is not None, f"Missing element: {selector}"
    assert bounds["x"] >= 0 and bounds["x"] + bounds["width"] <= 320, f"Overflow in {selector}: {bounds}"


def assert_timezone_overview_fits(page) -> None:
    page.set_viewport_size({"width": 1024, "height": 600})
    payload = dashboard_payload()
    zones = ["Europe/Moscow", "Asia/Shanghai", "Europe/London", "America/New_York", "Asia/Tokyo", "Australia/Sydney", "Europe/Berlin", "Asia/Dubai"]
    payload["config"]["clock_timezones"] = [{"label": LONG_LABEL[:40], "zone": zone} for zone in zones]
    page.unroute("**/api/dashboard")
    page.route("**/api/dashboard", lambda route: route.fulfill(json=payload))
    page.reload(wait_until="networkidle")
    page.get_by_test_id("clock-tile").wait_for()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Eight timezones cause horizontal overflow"
    for label in page.locator(".world-clock dt").all():
        assert label.evaluate("el => el.scrollWidth <= el.clientWidth + 1"), "Timezone label overflows its track"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8001")
    parser.add_argument("--browser-executable")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, executable_path=args.browser_executable)
        page = browser.new_page(viewport={"width": 320, "height": 800}, reduced_motion="reduce")
        page.route("**/api/dashboard", lambda route: route.fulfill(json=dashboard_payload()))
        page.goto(args.url, wait_until="networkidle")
        page.get_by_test_id("weather-tile").wait_for()

        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Dashboard has horizontal overflow"
        for selector in [".weather-card > div", ".weather-card dl", ".world-clock dt", ".device-card header"]:
            assert_within_viewport(page, selector)
        assert page.locator(".device-grid").evaluate("el => getComputedStyle(el).overflowY") == "visible"
        assert page.get_by_test_id("light-power").evaluate("el => getComputedStyle(el).transitionDuration") == "1e-05s"
        if args.screenshots:
            page.screenshot(path=str(args.screenshots / "long-labels-320.png"), full_page=True)

        page.get_by_test_id("device-tile-light").locator("h2").click()
        page.get_by_role("dialog").wait_for()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Dialog has horizontal overflow"
        assert_within_viewport(page, ".settings-panel")
        assert page.locator(".settings-panel dt").first.evaluate("el => el.scrollWidth <= el.clientWidth + 1"), "Device name overflows"
        if args.screenshots:
            page.screenshot(path=str(args.screenshots / "long-device-dialog-320.png"), full_page=True)
        page.get_by_test_id("dialog-close").click()

        assert_timezone_overview_fits(page)
        page.set_viewport_size({"width": 320, "height": 800})
        page.get_by_test_id("clock-tile").click()
        page.get_by_role("dialog").wait_for()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Clock dialog has horizontal overflow"
        if args.screenshots:
            page.screenshot(path=str(args.screenshots / "long-clock-dialog-320.png"), full_page=True)
        browser.close()

    print("Touch layout checks passed: long labels, eight timezones, dialogs, shadows, and reduced motion.")


if __name__ == "__main__":
    main()
