<script setup lang="ts">
import type { Dashboard, PanelDevice } from "../types";
import { computed, ref } from "vue";
import { backgroundClass } from "../backgrounds";
import DeviceCard from "./DeviceCard.vue";
import WorldClock from "./WorldClock.vue";
import WeatherCard from "./WeatherCard.vue";
import { translate } from "../i18n";
import type { Locale } from "../types";

const props = defineProps<{
  dashboard: Dashboard | null;
  pendingActionIds: string[];
  error: string | null;
  lastUpdated: Date | null;
  locale: Locale;
}>();

const emit = defineEmits<{
  toggle: [device: PanelDevice];
  brightness: [device: PanelDevice, value: number];
  mode: [device: PanelDevice, value: string];
  pause: [device: PanelDevice, value: boolean];
  "toggle-fullscreen": [];
  "open-account-settings": [];
  "open-weather-settings": [];
  "open-clock-settings": [];
  "open-device-settings": [device: PanelDevice];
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
        <span class="sr-only">{{ translate(locale, 'common.fullscreen') }}</span>
      </button>
      <button
        class="glass-button icon-button"
        type="button"
        data-testid="settings-button"
        @click="emit('open-account-settings')"
      >
        <span aria-hidden="true">⚙</span>
        <span class="sr-only">{{ translate(locale, 'account.title') }}</span>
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
      v-else-if="dashboard === null"
      class="loading-panel glass-panel"
      role="status"
      aria-live="polite"
    >
      {{ translate(locale, 'common.loading') }}
    </p>
    <p
      v-else-if="dashboard !== null && !dashboard.status.providers.devices"
      class="notice glass-panel"
    >
      {{ translate(locale, 'error.yandexMissing') }}
    </p>

    <WeatherCard
      v-if="dashboard?.weather"
      :weather="dashboard.weather"
      :last-updated="lastUpdated"
      :locale="locale"
      @open-settings="emit('open-weather-settings')"
    />
    <WorldClock
      v-if="dashboard?.config.clock_timezones.length"
      :timezones="dashboard.config.clock_timezones"
      :locale="locale"
      @open-settings="emit('open-clock-settings')"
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
        :locale="locale"
        @toggle="emit('toggle', device)"
        @brightness="(value) => emit('brightness', device, value)"
        @mode="(value) => emit('mode', device, value)"
        @pause="(value) => emit('pause', device, value)"
        @open-settings="emit('open-device-settings', device)"
      />
    </section>
  </main>
</template>

<style scoped>
.dashboard-shell {
  min-height: 100vh;
  padding: 18px;
  display: grid;
  grid-template-rows: auto auto auto 1fr;
  gap: 16px;
  max-width: 1024px;
  margin: 0 auto;
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.loading-panel {
  margin: 0;
  color: rgba(255, 255, 255, 0.72);
  text-align: center;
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
