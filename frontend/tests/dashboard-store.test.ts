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
    document.cookie = "homegate_csrf=csrf-token; path=/";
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

  it("recognizes authentication-required responses", async () => {
    vi.mocked(fetch).mockResolvedValueOnce(new Response("{}", { status: 401 }));
    const store = createDashboardStore();

    await store.load();

    expect(store.state.requiresLogin).toBe(true);
    expect(store.state.dashboard).toBeNull();
  });

  it("logs in and reloads the dashboard", async () => {
    document.cookie = "homegate_csrf=csrf-token; path=/";
    vi.mocked(fetch)
      .mockResolvedValueOnce(new Response(null, { status: 204 }))
      .mockResolvedValueOnce(new Response(JSON.stringify(dashboard), { status: 200 }));
    const store = createDashboardStore();
    store.state.requiresLogin = true;

    await store.login("panel-password");

    expect(store.state.requiresLogin).toBe(false);
    expect(store.state.dashboard).toEqual(dashboard);
    expect(fetch).toHaveBeenNthCalledWith(1, "/api/auth/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRF-Token": "csrf-token",
      },
      body: JSON.stringify({ password: "panel-password" }),
    });
    expect(fetch).toHaveBeenNthCalledWith(2, "/api/dashboard", {});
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
      headers: {
        "Content-Type": "application/json",
        "X-CSRF-Token": "csrf-token",
      },
      body: JSON.stringify({
        kind: "light",
        on: false,
        brightness: 45,
        paused: null,
        mode: null,
      }),
    });
  });

  it("keeps the dialog open when settings fail to save", async () => {
    const store = createDashboardStore();
    store.state.dashboard = dashboard;
    store.state.activeDialog = "weather";
    vi.mocked(fetch).mockResolvedValueOnce(new Response("{}", { status: 500 }));

    await expect(store.saveConfig(dashboard.config)).rejects.toThrow("Unable to save settings");

    expect(store.state.activeDialog).toBe("weather");
    expect(store.state.error).toBe("Unable to save settings.");
  });

  it("closes the dialog after a successful save and reload", async () => {
    const store = createDashboardStore();
    store.state.dashboard = dashboard;
    store.state.activeDialog = "weather";
    vi.mocked(fetch)
      .mockResolvedValueOnce(new Response("{}", { status: 200 }))
      .mockResolvedValueOnce(new Response(JSON.stringify(dashboard), { status: 200 }));

    await store.saveConfig(dashboard.config);

    expect(store.state.activeDialog).toBeNull();
    expect(store.state.error).toBeNull();
  });
});
