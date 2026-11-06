import { describe, expect, it } from "vitest";
import { mount } from "@vue/test-utils";
import SettingsPanel from "../src/components/SettingsPanel.vue";
import type { PanelDevice } from "../src/types";

const devices: PanelDevice[] = [
  { id: "light-1", name: "Lamp", kind: "light", room: "Living room", on: true, brightness: 80, temperature: null, humidity: null, paused: null, mode: null, modes: [], battery_level: null, provider: "yandex" },
  { id: "sensor-1", name: "Climate", kind: "climate_sensor", room: "Bedroom", on: null, brightness: null, temperature: 21, humidity: 48, paused: null, mode: null, modes: [], battery_level: null, provider: "yandex" },
];

describe("SettingsPanel", () => {
  it("edits location and selected devices", async () => {
    const wrapper = mount(SettingsPanel, {
      props: {
        config: {
          selected_device_ids: ["light-1"],
          weather: { name: "Moscow", latitude: 55.75, longitude: 37.61 },
          weather_refresh_seconds: 30,
          clock_timezones: [
            { label: "Moscow", zone: "Europe/Moscow" },
            { label: "Beijing", zone: "Asia/Shanghai" },
          ],
          background_mode: "auto",
        },
        devices,
      },
    });

    await wrapper.find('[data-testid="location-name"]').setValue("Dacha");
    await wrapper.find('[data-testid="location-latitude"]').setValue("56.01");
    await wrapper.find('[data-testid="device-sensor-1"]').setValue(true);
    await wrapper.find('[data-testid="weather-refresh"]').setValue("60");
    await wrapper.find('[data-testid="background-mode"]').setValue("night");
    await wrapper.find("form").trigger("submit");

    expect(wrapper.emitted("save")?.[0]).toEqual([
      {
        selected_device_ids: ["light-1", "sensor-1"],
        weather: { name: "Dacha", latitude: 56.01, longitude: 37.61 },
        weather_refresh_seconds: 60,
        clock_timezones: [
          { label: "Moscow", zone: "Europe/Moscow" },
          { label: "Beijing", zone: "Asia/Shanghai" },
        ],
        background_mode: "night",
      },
    ]);
  });
});
