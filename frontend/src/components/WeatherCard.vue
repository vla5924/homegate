<script setup lang="ts">
import { computed } from "vue";
import type { Weather } from "../types";

const props = defineProps<{ weather: Weather }>();

const conditions = computed(() => {
  const code = props.weather.condition_code;
  if (code === 0) return "Clear";
  if ([1, 2].includes(code)) return "Partly cloudy";
  if (code === 3) return "Overcast";
  if ([45, 48].includes(code)) return "Fog";
  if (code >= 51 && code <= 67) return "Rain";
  if (code >= 71 && code <= 77) return "Snow";
  if (code >= 80 && code <= 82) return "Showers";
  return "Weather";
});
</script>

<template>
  <section
    class="weather-card glass-panel"
    aria-label="Weather"
  >
    <div>
      <p class="location">
        {{ weather.location_name }}
      </p>
      <p class="temperature">
        {{ weather.temperature.toFixed(1) }}°
      </p>
      <p class="condition">
        {{ conditions }}
      </p>
    </div>
    <dl>
      <div><dt>Humidity</dt><dd>{{ weather.humidity }}%</dd></div>
      <div><dt>Wind</dt><dd>{{ weather.wind_speed.toFixed(1) }} m/s</dd></div>
    </dl>
  </section>
</template>

<style scoped>
.weather-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.location,
.condition {
  margin: 0;
  color: rgba(255, 255, 255, 0.68);
}

.temperature {
  margin: 2px 0;
  font-size: 44px;
  font-weight: 650;
}

dl {
  display: grid;
  gap: 12px;
  margin: 0;
  text-align: right;
}

dt {
  color: rgba(255, 255, 255, 0.62);
  font-size: 12px;
}

dd {
  margin: 2px 0 0;
  font-size: 20px;
}
</style>
