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
  });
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

button[type="submit"] {
  justify-self: end;
}
</style>
