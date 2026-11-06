<script setup lang="ts">
import type { Dashboard, PanelDevice } from "../types";
import { computed, ref } from "vue";
import { backgroundClass } from "../backgrounds";
import DeviceCard from "./DeviceCard.vue";
import WorldClock from "./WorldClock.vue";
import WeatherCard from "./WeatherCard.vue";

const props = defineProps<{
  dashboard: Dashboard | null;
  pendingActionIds: string[];
  error: string | null;
  settingsOpen: boolean;
  lastUpdated: Date | null;
}>();

const emit = defineEmits<{
  toggle: [device: PanelDevice];
  brightness: [device: PanelDevice, value: number];
  mode: [device: PanelDevice, value: string];
  pause: [device: PanelDevice, value: boolean];
  "toggle-fullscreen": [];
  "open-settings": [];
}>();

const supportedKinds = new Set(["light", "climate_sensor", "purifier", "vacuum"]);
const now = ref(new Date());

const background = computed(() => {
  if (!props.dashboard) return "background-night";
  return backgroundClass(props.dashboard.config.background_mode, now.value);
});

function selectedDevices(): PanelDevice[] {
  const devices = props.dashboard?.devices ?? [];
  const supported = devices.filter((device) => supportedKinds.has(device.kind));
  const selectedIds = props.dashboard?.config.selected_device_ids ?? [];
  if (selectedIds.length === 0) return supported;
  return supported.filter((device) => selectedIds.includes(device.id));
}
</script>

<template>
  <main
    class="dashboard-shell"
    :class="background"
  >
    <div class="corner-controls">
      <button
        class="glass-button icon-button"
        type="button"
        data-testid="fullscreen-button"
        @click="emit('toggle-fullscreen')"
      >
        <span aria-hidden="true">⛶</span>
        <span class="sr-only">Toggle fullscreen</span>
      </button>
      <button
        class="glass-button icon-button"
        type="button"
        data-testid="settings-button"
        @click="emit('open-settings')"
      >
        <span aria-hidden="true">⚙</span>
        <span class="sr-only">Settings</span>
      </button>
    </div>

    <p
      v-if="error"
      class="error-banner glass-panel"
      role="alert"
    >
      {{ error }}
    </p>
    <p
      v-else-if="dashboard && !dashboard.status.providers.devices"
      class="notice glass-panel"
    >
      Yandex Smart Home is not configured. Add YANDEX_OAUTH_TOKEN on the server.
    </p>

    <WeatherCard
      v-if="dashboard?.weather"
      :weather="dashboard.weather"
      :last-updated="lastUpdated"
    />
    <WorldClock
      v-if="dashboard?.config.clock_timezones.length"
      :timezones="dashboard.config.clock_timezones"
    />
    <section
      class="device-grid"
      aria-label="Devices"
    >
      <DeviceCard
        v-for="device in selectedDevices()"
        :key="device.id"
        :device="device"
        :pending="pendingActionIds.includes(device.id)"
        @toggle="emit('toggle', device)"
        @brightness="(value) => emit('brightness', device, value)"
        @mode="(value) => emit('mode', device, value)"
        @pause="(value) => emit('pause', device, value)"
      />
    </section>

    <footer class="dashboard-footer">
      <span>{{ dashboard?.status.providers.weather ? "Weather online" : "Weather unavailable" }}</span>
      <span>Refreshes every {{ dashboard?.config.weather_refresh_seconds ?? 30 }} seconds</span>
    </footer>
  </main>
</template>

<style scoped>
.dashboard-shell {
  min-height: 100vh;
  padding: 18px;
  display: grid;
  grid-template-rows: auto auto auto 1fr auto;
  gap: 16px;
  max-width: 1024px;
  margin: 0 auto;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dashboard-header h1 {
  margin: 0;
  font-size: 30px;
  line-height: 1.15;
}

.device-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  align-content: start;
  gap: 16px;
  overflow-y: auto;
  padding-right: 4px;
}

@media (max-width: 720px) {
  .dashboard-shell {
    padding: 12px;
    gap: 12px;
  }

  .device-grid {
    grid-template-columns: 1fr;
  }
}
</style>
