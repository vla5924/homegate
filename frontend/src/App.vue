<script setup lang="ts">
import { onBeforeUnmount, onMounted } from "vue";
import DashboardView from "./components/DashboardView.vue";
import AccountDialog from "./components/AccountDialog.vue";
import ClockSettingsDialog from "./components/ClockSettingsDialog.vue";
import DeviceSettingsDialog from "./components/DeviceSettingsDialog.vue";
import WeatherSettingsDialog from "./components/WeatherSettingsDialog.vue";
import { createDashboardStore } from "./stores/dashboard";
import type { PanelDevice } from "./types";

const store = createDashboardStore();
let refreshTimer: number | undefined;

function toggle(device: PanelDevice): void {
  void store.executeAction(device, {
    kind: device.kind,
    on: device.on !== true,
    brightness: null,
    paused: null,
    mode: null,
  });
}

function setBrightness(device: PanelDevice, brightness: number): void {
  void store.executeAction(device, {
    kind: device.kind,
    on: brightness > 0,
    brightness,
    paused: null,
    mode: null,
  });
}

function setMode(device: PanelDevice, mode: string): void {
  void store.executeAction(device, {
    kind: device.kind,
    on: null,
    brightness: null,
    paused: null,
    mode,
  });
}

function setPause(device: PanelDevice, paused: boolean): void {
  void store.executeAction(device, {
    kind: device.kind,
    on: null,
    brightness: null,
    paused,
    mode: null,
  });
}

function saveSettings(config: Parameters<typeof store.saveConfig>[0]): void {
  void store.saveConfig(config).catch(() => undefined);
}

function openAccountSettings(): void {
  store.state.activeDialog = "account";
}

function openDeviceSettings(device: Parameters<typeof toggle>[0]): void {
  store.state.activeDialog = "device";
  store.state.activeDeviceId = device.id;
}

function toggleFullscreen(): void {
  if (document.fullscreenElement) void document.exitFullscreen();
  else void document.documentElement.requestFullscreen();
}

function configureRefreshListener(): void {
  const storeWithRefresh = store as typeof store & {
    setRefreshChanged?: (callback: () => void) => void;
  };
  storeWithRefresh.setRefreshChanged?.(scheduleRefresh);
}

onMounted(async () => {
  configureRefreshListener();
  await store.load();
  scheduleRefresh();
});

onBeforeUnmount(() => {
  if (refreshTimer !== undefined) window.clearInterval(refreshTimer);
});

function scheduleRefresh(): void {
  if (refreshTimer !== undefined) window.clearInterval(refreshTimer);
  const seconds = store.state.dashboard?.config.weather_refresh_seconds ?? 30;
  refreshTimer = window.setInterval(() => void store.load(), seconds * 1000);
}
</script>

<template>
  <DashboardView
    :dashboard="store.state.dashboard"
    :pending-action-ids="store.state.pendingActionIds"
    :error="store.state.error"
    :last-updated="store.state.lastUpdated"
    :locale="store.state.dashboard?.config.locale ?? 'en'"
    @toggle="toggle"
    @brightness="setBrightness"
    @mode="setMode"
    @pause="setPause"
    @open-account-settings="openAccountSettings"
    @open-weather-settings="store.state.activeDialog = 'weather'"
    @open-clock-settings="store.state.activeDialog = 'clock'"
    @open-device-settings="openDeviceSettings"
    @toggle-fullscreen="toggleFullscreen"
  />
  <WeatherSettingsDialog
    v-if="store.state.activeDialog === 'weather' && store.state.dashboard"
    :config="store.state.dashboard.config"
    :locale="store.state.dashboard.config.locale"
    :save-error="store.state.error"
    @save="saveSettings"
    @close="store.state.activeDialog = null"
  />
  <ClockSettingsDialog
    v-if="store.state.activeDialog === 'clock' && store.state.dashboard"
    :config="store.state.dashboard.config"
    :locale="store.state.dashboard.config.locale"
    :save-error="store.state.error"
    @save="saveSettings"
    @close="store.state.activeDialog = null"
  />
  <DeviceSettingsDialog
    v-if="store.state.activeDialog === 'device' && store.state.dashboard"
    :config="store.state.dashboard.config"
    :device="store.state.dashboard.devices.find((device) => device.id === store.state.activeDeviceId) ?? store.state.dashboard.devices[0]"
    :locale="store.state.dashboard.config.locale"
    :save-error="store.state.error"
    :on-dashboard="store.state.dashboard.config.selected_device_ids.includes(store.state.activeDeviceId ?? '')"
    @save="saveSettings"
    @close="store.state.activeDialog = null"
  />
  <AccountDialog
    v-if="store.state.activeDialog === 'account' && store.state.dashboard"
    :config="store.state.dashboard.config"
    :locale="store.state.dashboard.config.locale"
    :save-error="store.state.error"
    :oauth="store.state.dashboard.status.oauth"
    @save="saveSettings"
    @close="store.state.activeDialog = null"
    @start-oauth="() => void store.startOAuth()"
    @logout="() => void store.logoutOAuth()"
  />
</template>
