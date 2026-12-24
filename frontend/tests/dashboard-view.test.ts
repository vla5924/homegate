import { describe, expect, it } from "vitest";
import { mount } from "@vue/test-utils";
import "../src/styles/global.css";
import DashboardView from "../src/components/DashboardView.vue";
import DeviceCard from "../src/components/DeviceCard.vue";
import type { Dashboard, PanelDevice } from "../src/types";

const dashboard: Dashboard = {
  status: { providers: { devices: true, weather: true }, oauth: { configured: true, connected: false } },
  config: {
    selected_device_ids: ["light-1", "sensor-1"],
    weather: { name: "Moscow", latitude: 55.75, longitude: 37.61 },
    weather_refresh_seconds: 30,
    clock_timezones: [
      { label: "Moscow", zone: "Europe/Moscow" },
      { label: "Beijing", zone: "Asia/Shanghai" },
    ],
    background_mode: "morning",
    locale: "en",
  },
  devices: [
    { id: "light-1", name: "A very long bedside lamp name", kind: "light", room: "Living room", on: true, brightness: 80, temperature: null, humidity: null, paused: null, mode: null, modes: [], battery_level: null, provider: "yandex" },
    { id: "sensor-1", name: "Climate", kind: "climate_sensor", room: "Bedroom", on: null, brightness: null, temperature: 21.4, humidity: 48, paused: null, mode: null, modes: [], battery_level: null, provider: "yandex" },
  ],
  weather: { location_name: "Moscow", temperature: 7.5, humidity: 80, condition_code: 3, wind_speed: 2.1 },
};

function mountDashboard(locale: "en" | "ru" = "en") {
  return mount(DashboardView, {
    props: {
      dashboard,
      pendingActionIds: [],
      error: null,
      lastUpdated: new Date("2026-11-06T10:00:00"),
      locale,
    },
  });
}

function device(overrides: Partial<PanelDevice>): PanelDevice {
  return {
    ...dashboard.devices[0],
    ...overrides,
  };
}

describe("DashboardView", () => {
  it("shows an immediate loading state", () => {
    const wrapper = mount(DashboardView, {
      props: { dashboard: null, pendingActionIds: [], error: null, lastUpdated: null, locale: "en" },
    });

    expect(wrapper.find('[role="status"]').text()).toBe("Loading dashboard…");
    expect(wrapper.classes()).toContain("background-night");
  });

  it("shows weather and selected devices with touch controls", async () => {
    const wrapper = mountDashboard();

    expect(wrapper.find(".overview-grid").exists()).toBe(true);
    expect(wrapper.text()).toContain("Moscow");
    expect(wrapper.text()).toContain("7.5°");
    expect(wrapper.text()).toContain("21.4°");
    expect(wrapper.text()).toContain("48%");
    expect(wrapper.text()).toContain("World time");
    expect(wrapper.text()).toContain("Beijing");
    expect(wrapper.classes()).toContain("background-morning");
    expect(wrapper.find('[data-testid="settings-button"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="fullscreen-button"]').exists()).toBe(true);
    const power = wrapper.find('[data-testid="light-power"]');
    expect(power.attributes("role")).toBe("switch");
    expect(power.attributes("aria-checked")).toBe("true");
    expect(power.classes()).toContain("ios-toggle");

    await power.trigger("click");
    await wrapper.find('[data-testid="brightness"]').setValue(55);

    expect(wrapper.emitted("toggle")?.[0]).toEqual([dashboard.devices[0]]);
    expect(wrapper.emitted("brightness")?.[0]).toEqual([dashboard.devices[0], 55]);
  });

  it("uses category icons and room subtitles instead of kind text", () => {
    const wrapper = mountDashboard();

    expect(wrapper.find('[data-testid="device-icon-light"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="device-icon-climate_sensor"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="device-icon-light"]').attributes("aria-hidden")).toBe("true");
    expect(wrapper.findAll(".device-room").map((room) => room.text())).toEqual(["Living room", "Bedroom"]);
    expect(wrapper.find(".kind").exists()).toBe(false);
  });

  it.each([
    ["purifier", "devices.types.purifier"],
    ["vacuum", "devices.types.vacuum_cleaner"],
  ])("renders the %s icon and preserves its controls", async (kind) => {
    const wrapper = mount(DeviceCard, {
      props: {
        device: device({ kind: kind as PanelDevice["kind"], room: null, modes: ["auto"], mode: "auto", paused: false }),
        pending: false,
        locale: "en",
      },
    });

    expect(wrapper.find(`[data-testid="device-icon-${kind}"]`).exists()).toBe(true);
    expect(wrapper.find(".device-room").exists()).toBe(false);
    await wrapper.find(".mode-button").trigger("click");
    await wrapper.find(".pause-row button").trigger("click");
    await wrapper.find("article").trigger("keydown.enter");
    expect(wrapper.emitted("mode")?.[0]).toEqual(["auto"]);
    expect(wrapper.emitted("pause")?.[0]).toEqual([false]);
    expect(wrapper.emitted("open-settings")).toHaveLength(1);
  });

  it("keeps saving feedback in the tile flow instead of covering controls", () => {
    const wrapper = mount(DeviceCard, {
      props: { device: device({ battery_level: 100 }), pending: true, locale: "en" },
    });

    expect(wrapper.find(".pending").text()).toBe("Saving…");
    expect(getComputedStyle(wrapper.find(".pending").element).position).toBe("static");
    expect(getComputedStyle(wrapper.find(".pending").element).fontSize).toBe("14px");
  });

  it("reserves shadow space and supports reduced motion", () => {
    const wrapper = mountDashboard();
    const grid = wrapper.find(".device-grid");
    const slider = wrapper.find('[data-testid="brightness"]');
    const reducedMotion = Array.from(document.styleSheets).flatMap((sheet) => Array.from(sheet.cssRules))
      .filter((rule): rule is CSSMediaRule => rule instanceof CSSMediaRule && rule.conditionText.includes("prefers-reduced-motion"));

    expect(getComputedStyle(grid.element).paddingLeft).toBe("12px");
    expect(getComputedStyle(slider.element).minHeight).toBe("44px");
    expect(reducedMotion.some((rule) => rule.cssText.includes("transition-duration: 0.01ms"))).toBe(true);
  });
});
