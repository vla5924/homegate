import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createDashboardStore } from "../src/stores/dashboard";
import type { Dashboard } from "../src/types";

const dashboard: Dashboard = {
  status: { providers: { devices: true, weather: true }, oauth: { configured: true, connected: false } },
  config: {
    selected_device_ids: ["light-1"],
    weather: { name: "Moscow", latitude: 55.75, longitude: 37.61 },
    weather_refresh_seconds: 30,
    clock_timezones: [
      { label: "Moscow", zone: "Europe/Moscow" },
      { label: "Beijing", zone: "Asia/Shanghai" },
    ],
    background_mode: "auto",
    locale: "en",
  },
  devices: [
    {
      id: "light-1",
      name: "Lamp",
      kind: "light",
      room: "Living room",
      on: true,
      brightness: 80,
      temperature: null,
      humidity: null,
      paused: null,
      mode: null,
      modes: [],
      battery_level: null,
      provider: "yandex",
    },
  ],
  weather: {
    location_name: "Moscow",
    temperature: 7.5,
    humidity: 80,
    condition_code: 3,
    wind_speed: 2.1,
  },
};

describe("dashboard store", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("loads dashboard state", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(new Response(JSON.stringify(dashboard), { status: 200 }));
    const store = createDashboardStore();

    await store.load();

    expect(store.state.dashboard).toEqual(dashboard);
    expect(store.state.error).toBeNull();
  });

  it("optimistically applies actions and posts them", async () => {
    vi.mocked(fetch)
      .mockResolvedValueOnce(new Response("{}", { status: 200 }));
    const store = createDashboardStore();
    store.state.dashboard = dashboard;

    await store.executeAction(dashboard.devices[0], {
      kind: "light",
      on: false,
      brightness: 45,
      paused: null,
      mode: null,
    });

    expect(store.state.dashboard?.devices[0].on).toBe(false);
    expect(store.state.dashboard?.devices[0].brightness).toBe(45);
    expect(store.state.pendingActionIds).toEqual([]);
    expect(fetch).toHaveBeenLastCalledWith("/api/devices/light-1/actions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        kind: "light",
        on: false,
        brightness: 45,
        paused: null,
        mode: null,
      }),
    });
  });
});
