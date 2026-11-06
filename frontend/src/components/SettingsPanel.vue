<script setup lang="ts">
import { reactive } from "vue";
import type { DashboardConfig, PanelDevice } from "../types";

const props = defineProps<{
  config: DashboardConfig;
  devices: PanelDevice[];
}>();

const emit = defineEmits<{
  save: [config: DashboardConfig];
  close: [];
}>();

const local = reactive<DashboardConfig>({
  selected_device_ids: [...props.config.selected_device_ids],
  weather: { ...props.config.weather },
  weather_refresh_seconds: props.config.weather_refresh_seconds,
  clock_timezones: props.config.clock_timezones.map((item) => ({ ...item })),
  background_mode: props.config.background_mode,
});

function isSelected(device: PanelDevice): boolean {
  return local.selected_device_ids.includes(device.id);
}

function toggleDevice(device: PanelDevice, selected: boolean): void {
  const current = new Set(local.selected_device_ids);
  if (selected) current.add(device.id);
  else current.delete(device.id);
  local.selected_device_ids = [...current];
}

function save(): void {
  emit("save", {
    selected_device_ids: local.selected_device_ids,
    weather: { ...local.weather },
    weather_refresh_seconds: local.weather_refresh_seconds,
    clock_timezones: local.clock_timezones.map((item) => ({ ...item })),
    background_mode: local.background_mode,
  });
}

function addTimezone(): void {
  local.clock_timezones.push({ label: "", zone: "" });
}

function removeTimezone(index: number): void {
  local.clock_timezones.splice(index, 1);
}
</script>

<template>
  <section
    class="settings-backdrop"
    role="dialog"
    aria-modal="true"
    aria-label="Dashboard settings"
  >
    <form
      class="settings-panel glass-panel"
      @submit.prevent="save"
    >
      <header>
        <h2>Settings</h2>
        <button
          class="glass-button"
          type="button"
          @click="emit('close')"
        >
          Close
        </button>
      </header>

      <fieldset>
        <legend>Weather location</legend>
        <label>Name <input
          v-model="local.weather.name"
          data-testid="location-name"
          type="text"
          required
        ></label>
        <label>Latitude <input
          v-model.number="local.weather.latitude"
          data-testid="location-latitude"
          type="number"
          step="0.01"
          min="-90"
          max="90"
          required
        ></label>
        <label>Longitude <input
          v-model.number="local.weather.longitude"
          data-testid="location-longitude"
          type="number"
          step="0.01"
          min="-180"
          max="180"
          required
        ></label>
      </fieldset>

      <fieldset>
        <legend>Refresh and appearance</legend>
        <label>Weather refresh, seconds <input
          v-model.number="local.weather_refresh_seconds"
          data-testid="weather-refresh"
          type="number"
          min="10"
          max="3600"
          step="1"
          required
        ></label>
        <label>Background <select
          v-model="local.background_mode"
          data-testid="background-mode"
        >
          <option value="auto">Auto</option>
          <option value="morning">Morning</option>
          <option value="afternoon">Afternoon</option>
          <option value="evening">Evening</option>
          <option value="night">Night</option>
        </select></label>
      </fieldset>

      <fieldset>
        <legend>World clock timezones</legend>
        <div
          v-for="(timezone, index) in local.clock_timezones"
          :key="index"
          class="timezone-row"
        >
          <input
            v-model="timezone.label"
            :data-testid="index === 0 ? 'clock-label' : undefined"
            type="text"
            aria-label="Timezone label"
            required
          >
          <input
            v-model="timezone.zone"
            :data-testid="index === 0 ? 'clock-zone' : undefined"
            type="text"
            aria-label="IANA timezone"
            required
          >
          <button
            class="glass-button"
            type="button"
            @click="removeTimezone(index)"
          >
            Remove
          </button>
        </div>
        <button
          class="glass-button"
          type="button"
          data-testid="add-timezone"
          @click="addTimezone"
        >
          Add timezone
        </button>
      </fieldset>

      <fieldset>
        <legend>Visible devices</legend>
        <label
          v-for="device in devices"
          :key="device.id"
          class="device-option"
        >
          <input
            :data-testid="`device-${device.id}`"
            type="checkbox"
            :checked="isSelected(device)"
            @change="toggleDevice(device, ($event.target as HTMLInputElement).checked)"
          >
          <span>{{ device.name }}</span>
        </label>
      </fieldset>

      <button
        class="glass-button primary"
        type="submit"
      >
        Save settings
      </button>
    </form>
  </section>
</template>

<style scoped>
.settings-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(10, 12, 20, 0.48);
  backdrop-filter: blur(16px);
  display: grid;
  place-items: center;
  z-index: 20;
}

.settings-panel {
  width: min(620px, 92vw);
  max-height: 92vh;
  overflow-y: auto;
  display: grid;
  gap: 16px;
}

header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

h2 {
  margin: 0;
}

fieldset {
  border: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 10px;
}

legend {
  font-weight: 650;
}

label {
  display: grid;
  grid-template-columns: 105px 1fr;
  align-items: center;
  gap: 8px;
}

.device-option {
  grid-template-columns: 24px 1fr;
}

input[type="checkbox"] {
  width: 24px;
  height: 24px;
}

input[type="text"],
select {
  min-height: 42px;
  border: 1px solid rgba(255, 255, 255, 0.22);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.1);
  color: inherit;
  padding: 6px 10px;
}

.timezone-row {
  display: grid;
  grid-template-columns: 1fr 1.4fr auto;
  gap: 8px;
  align-items: center;
}

button[type="submit"] {
  justify-self: end;
}
</style>
