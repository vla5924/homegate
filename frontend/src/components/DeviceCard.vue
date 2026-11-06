<script setup lang="ts">
import type { PanelDevice } from "../types";

defineProps<{ device: PanelDevice; pending: boolean }>();
const emit = defineEmits<{
  toggle: [];
  brightness: [value: number];
  mode: [value: string];
  pause: [value: boolean];
}>();

const kindLabels = {
  light: "Light",
  climate_sensor: "Climate",
  purifier: "Purifier",
  vacuum: "Vacuum",
} as const;
</script>

<template>
  <article
    class="device-card glass-panel"
    :class="{ active: device.on === true }"
  >
    <header>
      <div>
        <p class="kind">
          {{ kindLabels[device.kind] }}
        </p>
        <h2>{{ device.name }}</h2>
      </div>
      <button
        v-if="device.on !== null"
        class="glass-button power-button"
        type="button"
        data-testid="light-power"
        :aria-pressed="device.on === true"
        :aria-label="device.on ? `Turn off ${device.name}` : `Turn on ${device.name}`"
        @click="emit('toggle')"
      >
        {{ device.on ? "On" : "Off" }}
      </button>
    </header>

    <dl
      v-if="device.kind === 'climate_sensor'"
      class="readings"
    >
      <div><dt>Temperature</dt><dd>{{ device.temperature?.toFixed(1) ?? "--" }}°</dd></div>
      <div><dt>Humidity</dt><dd>{{ device.humidity ?? "--" }}%</dd></div>
    </dl>

    <label
      v-if="device.brightness !== null || device.kind === 'light'"
      class="slider-row"
    >
      <span>Brightness</span>
      <input
        data-testid="brightness"
        type="range"
        min="0"
        max="100"
        step="5"
        :value="device.brightness ?? 0"
        @change="emit('brightness', Number(($event.target as HTMLInputElement).value))"
      >
      <span>{{ device.brightness ?? 0 }}%</span>
    </label>

    <div
      v-if="device.modes.length"
      class="mode-row"
      role="group"
      aria-label="Mode"
    >
      <button
        v-for="mode in device.modes"
        :key="mode"
        class="glass-button mode-button"
        :class="{ selected: device.mode === mode }"
        type="button"
        @click="emit('mode', mode)"
      >
        {{ mode }}
      </button>
    </div>

    <div
      v-if="device.paused !== null"
      class="pause-row"
    >
      <button
        class="glass-button"
        type="button"
        @click="emit('pause', false)"
      >
        Resume
      </button>
      <button
        class="glass-button"
        type="button"
        @click="emit('pause', true)"
      >
        Pause
      </button>
    </div>

    <footer v-if="device.battery_level !== null">
      Battery {{ device.battery_level }}%
    </footer>
    <span
      v-if="pending"
      class="pending"
    >Saving…</span>
  </article>
</template>

<style scoped>
.device-card {
  display: grid;
  gap: 14px;
  min-height: 165px;
  position: relative;
}

.device-card.active {
  border-color: rgba(125, 211, 252, 0.62);
}

header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}

h2 {
  margin: 0;
  font-size: 23px;
}

.kind {
  margin: 0 0 2px;
  color: rgba(255, 255, 255, 0.6);
  font-size: 12px;
  text-transform: uppercase;
}

.readings {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
}

dt {
  color: rgba(255, 255, 255, 0.6);
  font-size: 12px;
}

dd {
  margin: 3px 0 0;
  font-size: 28px;
  font-weight: 620;
}

.slider-row {
  display: grid;
  grid-template-columns: 82px 1fr 48px;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
}

.mode-row,
.pause-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

footer {
  color: rgba(255, 255, 255, 0.58);
  font-size: 12px;
}

.pending {
  position: absolute;
  top: 14px;
  right: 78px;
  color: rgba(196, 181, 253, 0.9);
  font-size: 11px;
}
</style>
