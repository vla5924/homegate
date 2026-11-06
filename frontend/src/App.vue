<script setup lang="ts">
import { onBeforeUnmount, onMounted } from "vue";
import DashboardView from "./components/DashboardView.vue";
import SettingsPanel from "./components/SettingsPanel.vue";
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
  void store.saveConfig(config);
}

onMounted(async () => {
  await store.load();
  refreshTimer = window.setInterval(() => void store.load(), 30000);
});

onBeforeUnmount(() => {
  if (refreshTimer !== undefined) window.clearInterval(refreshTimer);
});
</script>

<template>
  <DashboardView
    :dashboard="store.state.dashboard"
    :pending-action-ids="store.state.pendingActionIds"
    :error="store.state.error"
    :settings-open="store.state.settingsOpen"
    @toggle="toggle"
    @brightness="setBrightness"
    @mode="setMode"
    @pause="setPause"
    @open-settings="store.state.settingsOpen = true"
  />
  <SettingsPanel
    v-if="store.state.settingsOpen && store.state.dashboard"
    :config="store.state.dashboard.config"
    :devices="store.state.dashboard.devices"
    @save="saveSettings"
    @close="store.state.settingsOpen = false"
  />
</template>
