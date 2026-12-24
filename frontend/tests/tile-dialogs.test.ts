import { describe, expect, it } from "vitest";
import { mount } from "@vue/test-utils";
import "../src/styles/global.css";
import TileDialog from "../src/components/TileDialog.vue";
import WeatherSettingsDialog from "../src/components/WeatherSettingsDialog.vue";
import ClockSettingsDialog from "../src/components/ClockSettingsDialog.vue";
import DeviceSettingsDialog from "../src/components/DeviceSettingsDialog.vue";
import AccountDialog from "../src/components/AccountDialog.vue";
import type { DashboardConfig, PanelDevice } from "../src/types";

const config: DashboardConfig = {
  selected_device_ids: ["light-1"],
  weather: { name: "Moscow", latitude: 55.75, longitude: 37.61 },
  weather_refresh_seconds: 30,
  clock_timezones: [
    { label: "Moscow", zone: "Europe/Moscow" },
    { label: "Beijing", zone: "Asia/Shanghai" },
  ],
  background_mode: "auto",
  locale: "en",
};

const device: PanelDevice = {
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
};

describe("tile dialogs", () => {
  it("provides readable, touch-friendly form controls", () => {
    const wrapper = mount(WeatherSettingsDialog, { props: { config, locale: "en" } });
    const label = wrapper.find("label");
    const input = wrapper.find('[data-testid="location-name"]');

    expect(getComputedStyle(label.element).display).toBe("grid");
    expect(getComputedStyle(label.element).fontSize).toBe("16px");
    expect(getComputedStyle(input.element).minHeight).toBe("48px");
    expect(getComputedStyle(input.element).borderRadius).toBe("12px");
  });

  it("makes account and device options easy to tap", () => {
    const account = mount(AccountDialog, { props: { config, oauth: { configured: true, connected: false } } });
    const deviceDialog = mount(DeviceSettingsDialog, {
      props: { config, device, locale: "en", onDashboard: true },
    });

    expect(getComputedStyle(account.find("select").element).minHeight).toBe("48px");
    expect(getComputedStyle(deviceDialog.find(".device-option").element).minHeight).toBe("48px");
    expect(getComputedStyle(deviceDialog.find('input[type="checkbox"]').element).width).toBe("24px");
  });

  it("aligns timezone fields for touch editing", () => {
    const wrapper = mount(ClockSettingsDialog, { props: { config, locale: "en" } });
    const row = wrapper.find(".timezone-row");

    expect(getComputedStyle(row.element).display).toBe("grid");
    expect(getComputedStyle(row.element).gap).toBe("12px");
    expect(getComputedStyle(row.element).gridTemplateColumns).toBe("minmax(0, 1fr) minmax(0, 1fr) auto");
  });
  it("renders a modal overlay above dashboard content", () => {
    const wrapper = mount(TileDialog, {
      props: { title: "Weather settings", locale: "en" },
      slots: { default: "<p>Content</p>" },
    });

    expect(getComputedStyle(wrapper.element).position).toBe("fixed");
    expect(getComputedStyle(wrapper.element).zIndex).toBe("20");
    const close = wrapper.find('[data-testid="dialog-close"]');
    expect(close.attributes("aria-label")).toBe("Close");
    expect(close.text()).toBe("×");
    expect(close.classes()).toContain("dialog-close-button");
    expect(wrapper.find("header button").classes()).not.toContain("primary");
  });

  it("shows a save error inside the dialog", () => {
    const wrapper = mount(TileDialog, {
      props: { title: "Weather settings", locale: "en", saveError: "Unable to save settings." },
      slots: { default: "<p>Content</p>" },
    });

    const error = wrapper.find('[role="alert"]');
    expect(error.text()).toBe("Unable to save settings.");
    expect(error.classes()).toContain("error-banner");
  });

  it("saves weather tile settings", async () => {
    const wrapper = mount(WeatherSettingsDialog, { props: { config, locale: "en" } });
    await wrapper.find('[data-testid="location-name"]').setValue("Dacha");
    await wrapper.find('[data-testid="weather-refresh"]').setValue("60");
    await wrapper.find('[data-testid="weather-save"]').trigger("click");
    expect(wrapper.emitted("save")?.[0]).toEqual([
      { ...config, weather: { ...config.weather, name: "Dacha" }, weather_refresh_seconds: 60 },
    ]);
  });

  it("saves clock timezones", async () => {
    const wrapper = mount(ClockSettingsDialog, { props: { config, locale: "en" } });
    await wrapper.find('[data-testid="clock-label"]').setValue("Beijing");
    await wrapper.find('[data-testid="clock-zone"]').setValue("Asia/Shanghai");
    await wrapper.find('[data-testid="clock-save"]').trigger("click");
    expect(wrapper.emitted("save")?.[0]).toEqual([
      { ...config, clock_timezones: [{ label: "Beijing", zone: "Asia/Shanghai" }, config.clock_timezones[1]] },
    ]);
  });

  it("changes device visibility", async () => {
    const wrapper = mount(DeviceSettingsDialog, {
      props: { config, device, locale: "en", onDashboard: true },
    });
    await wrapper.find('[data-testid="device-visible"]').setValue(false);
    await wrapper.find('[data-testid="device-save"]').trigger("click");
    expect(wrapper.emitted("save")?.[0]).toEqual([{ ...config, selected_device_ids: [] }]);
  });

  it("changes language and starts OAuth", async () => {
    const wrapper = mount(AccountDialog, {
      props: { config, oauth: { configured: true, connected: false } },
    });
    await wrapper.find('[data-testid="locale"]').setValue("ru");
    await wrapper.find('[data-testid="account-save"]').trigger("click");
    expect(wrapper.emitted("save")?.[0]).toEqual([{ ...config, locale: "ru" }]);
    await wrapper.find('[data-testid="oauth-start"]').trigger("click");
    expect(wrapper.emitted("start-oauth")?.[0]).toEqual([]);
  });
});
