<script setup lang="ts">
import { computed } from "vue";
import type { Weather } from "../types";
import type { Locale } from "../types";
import { translate } from "../i18n";

const props = defineProps<{ weather: Weather; lastUpdated: Date | null; locale: Locale }>();
const emit = defineEmits<{ "open-settings": [] }>();

const conditions = computed(() => {
  const code = props.weather.condition_code;
  if (code === null) return "—";
  if (code === 0) return translate(props.locale, "weather.clear");
  if ([1, 2].includes(code)) return translate(props.locale, "weather.partlyCloudy");
  if (code === 3) return translate(props.locale, "weather.overcast");
  if ([45, 48].includes(code)) return translate(props.locale, "weather.fog");
  if (code >= 51 && code <= 67) return translate(props.locale, "weather.rain");
  if (code >= 71 && code <= 77) return translate(props.locale, "weather.snow");
  if (code >= 80 && code <= 82) return translate(props.locale, "weather.showers");
  return translate(props.locale, "weather.title");
});
</script>

<template>
  <section
    class="weather-card glass-panel"
    data-testid="weather-tile"
    :aria-label="translate(locale, 'weather.title')"
    role="button"
    tabindex="0"
    @click="emit('open-settings')"
    @keydown.enter="emit('open-settings')"
    @keydown.space.prevent="emit('open-settings')"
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
      <div><dt>{{ translate(locale, 'weather.humidity') }}</dt><dd>{{ weather.humidity === null ? "--" : `${weather.humidity}%` }}</dd></div>
      <div><dt>{{ translate(locale, 'weather.wind') }}</dt><dd>{{ weather.wind_speed.toFixed(1) }} m/s</dd></div>
    </dl>
    <p class="updated">
      {{ translate(locale, 'common.updated') }} {{ lastUpdated?.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) ?? "—" }}
    </p>
  </section>
</template>

<style scoped>
.weather-card {
  position: relative;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  min-height: 150px;
  padding-bottom: 34px;
}

.weather-card > div {
  min-width: 0;
}

.location,
.condition {
  margin: 0;
  color: var(--text-secondary);
  font-size: 15px;
  line-height: 1.3;
  overflow-wrap: anywhere;
}

.location {
  color: var(--text-primary);
  font-weight: 550;
}

.temperature {
  margin: 3px 0;
  font-size: 44px;
  font-weight: 600;
  line-height: 1.05;
  letter-spacing: -0.04em;
  font-variant-numeric: tabular-nums;
}

dl {
  display: grid;
  flex: none;
  gap: 12px;
  margin: 0;
  text-align: right;
}

dt {
  color: var(--text-secondary);
  font-size: 14px;
  line-height: 1.25;
}

dd {
  margin: 2px 0 0;
  font-size: 21px;
  font-weight: 550;
  line-height: 1.15;
  font-variant-numeric: tabular-nums;
}

.updated {
  position: absolute;
  right: 20px;
  bottom: 12px;
  margin: 0;
  color: var(--text-secondary);
  font-size: 14px;
  font-variant-numeric: tabular-nums;
}

</style>
