import { describe, expect, it } from "vitest";
import { mount } from "@vue/test-utils";
import DashboardView from "../src/components/DashboardView.vue";
import type { Dashboard } from "../src/types";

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
    { id: "light-1", name: "Lamp", kind: "light", room: "Living room", on: true, brightness: 80, temperature: null, humidity: null, paused: null, mode: null, modes: [], battery_level: null, provider: "yandex" },
    { id: "sensor-1", name: "Climate", kind: "climate_sensor", room: "Bedroom", on: null, brightness: null, temperature: 21.4, humidity: 48, paused: null, mode: null, modes: [], battery_level: null, provider: "yandex" },
  ],
  weather: { location_name: "Moscow", temperature: 7.5, humidity: 80, condition_code: 3, wind_speed: 2.1 },
};

describe("DashboardView", () => {
  it("shows weather and selected devices with touch controls", async () => {
    const wrapper = mount(DashboardView, {
      props: {
        dashboard,
        pendingActionIds: [],
        error: null,
        lastUpdated: new Date("2026-11-06T10:00:00"),
        locale: "en",
      },
    });

    expect(wrapper.text()).toContain("Moscow");
    expect(wrapper.text()).toContain("7.5°");
    expect(wrapper.text()).toContain("Lamp");
    expect(wrapper.text()).toContain("21.4°");
    expect(wrapper.text()).toContain("48%");
    expect(wrapper.text()).toContain("World time");
    expect(wrapper.text()).toContain("Moscow");
    expect(wrapper.text()).toContain("Beijing");
    expect(wrapper.classes()).toContain("background-morning");
    expect(wrapper.text()).not.toContain("Refreshes every");
    expect(wrapper.find('[data-testid="settings-button"]').exists()).toBe(true);
    expect(wrapper.find('[data-testid="fullscreen-button"]').exists()).toBe(true);

    await wrapper.find('[data-testid="light-power"]').trigger("click");
    await wrapper.find('[data-testid="brightness"]').setValue(55);

    expect(wrapper.emitted("toggle")?.[0]).toEqual([dashboard.devices[0]]);
    expect(wrapper.emitted("brightness")?.[0]).toEqual([dashboard.devices[0], 55]);
  });
});
