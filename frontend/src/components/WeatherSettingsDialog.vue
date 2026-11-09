<script setup lang="ts">
import { reactive } from "vue";
import type { DashboardConfig, Locale } from "../types";
import { translate } from "../i18n";
import TileDialog from "./TileDialog.vue";

const props = defineProps<{ config: DashboardConfig; locale: Locale }>();
const emit = defineEmits<{ save: [config: DashboardConfig]; close: [] }>();
const local = reactive({
  weather: { ...props.config.weather },
  weather_refresh_seconds: props.config.weather_refresh_seconds,
});

function save(): void {
  emit("save", { ...props.config, weather: { ...local.weather }, weather_refresh_seconds: local.weather_refresh_seconds });
}
</script>

<template>
  <TileDialog
    :title="translate(locale, 'weather.settings')"
    @close="emit('close')"
  >
    <template #close>
      {{ translate(locale, 'common.close') }}
    </template>
    <label>{{ translate(locale, 'weather.location') }}
      <input
        v-model="local.weather.name"
        data-testid="location-name"
        type="text"
        required
      >
    </label>
    <label>{{ translate(locale, 'weather.latitude') }}
      <input
        v-model.number="local.weather.latitude"
        data-testid="location-latitude"
        type="number"
        step="0.01"
        min="-90"
        max="90"
        required
      >
    </label>
    <label>{{ translate(locale, 'weather.longitude') }}
      <input
        v-model.number="local.weather.longitude"
        data-testid="location-longitude"
        type="number"
        step="0.01"
        min="-180"
        max="180"
        required
      >
    </label>
    <label>{{ translate(locale, 'weather.refreshSeconds') }}
      <input
        v-model.number="local.weather_refresh_seconds"
        data-testid="weather-refresh"
        type="number"
        min="10"
        max="3600"
        step="1"
        required
      >
    </label>
    <button
      class="glass-button primary"
      type="button"
      data-testid="weather-save"
      @click="save"
    >
      {{ translate(locale, 'common.save') }}
    </button>
  </TileDialog>
</template>
