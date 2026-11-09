<script setup lang="ts">
import type { PanelDevice } from "../types";
import type { Locale } from "../types";
import { translate } from "../i18n";

defineProps<{ device: PanelDevice; pending: boolean; locale: Locale }>();
const emit = defineEmits<{
  toggle: [];
  brightness: [value: number];
  mode: [value: string];
  pause: [value: boolean];
  "open-settings": [];
}>();

const kindLabels = {
  light: "device.light",
  climate_sensor: "device.climate",
  purifier: "device.purifier",
  vacuum: "device.vacuum",
} as const;
</script>

<template>
  <article
    class="device-card glass-panel"
    :class="{ active: device.on === true }"
    :data-testid="`device-tile-${device.id}`"
    role="button"
    tabindex="0"
    :aria-label="device.name"
    @click="emit('open-settings')"
    @keydown.enter="emit('open-settings')"
    @keydown.space.prevent="emit('open-settings')"
  >
    <header>
      <div>
        <p class="kind">
          {{ translate(locale, kindLabels[device.kind]) }}
        </p>
        <h2>{{ device.name }}</h2>
      </div>
      <button
        v-if="device.on !== null"
        class="ios-toggle"
        type="button"
        data-testid="light-power"
        role="switch"
        :aria-checked="device.on === true"
        :aria-label="device.on ? `${translate(locale, 'device.turnOff')} ${device.name}` : `${translate(locale, 'device.turnOn')} ${device.name}`"
        @click.stop="emit('toggle')"
      >
        <span
          class="ios-toggle-knob"
          aria-hidden="true"
        />
      </button>
    </header>

    <dl
      v-if="device.kind === 'climate_sensor'"
      class="readings"
    >
      <div><dt>{{ translate(locale, 'device.temperature') }}</dt><dd>{{ device.temperature?.toFixed(1) ?? "--" }}°</dd></div>
      <div><dt>{{ translate(locale, 'device.humidity') }}</dt><dd>{{ device.humidity ?? "--" }}%</dd></div>
    </dl>

    <label
      v-if="device.brightness !== null || device.kind === 'light'"
      class="slider-row"
      @click.stop
    >
      <span>{{ translate(locale, 'device.brightness') }}</span>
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
      :aria-label="translate(locale, 'device.settings')"
    >
      <button
        v-for="mode in device.modes"
        :key="mode"
        class="glass-button mode-button"
        :class="{ selected: device.mode === mode }"
        type="button"
        @click.stop="emit('mode', mode)"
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
        @click.stop="emit('pause', false)"
      >
        {{ translate(locale, 'device.resume') }}
      </button>
      <button
        class="glass-button"
        type="button"
        @click.stop="emit('pause', true)"
      >
        {{ translate(locale, 'device.pause') }}
      </button>
    </div>

    <footer v-if="device.battery_level !== null">
      {{ translate(locale, 'device.battery') }} {{ device.battery_level }}%
    </footer>
    <span
      v-if="pending"
      class="pending"
    >{{ translate(locale, 'device.saving') }}</span>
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

.ios-toggle {
  flex: none;
  width: 62px;
  min-width: 62px;
  height: 38px;
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: 999px;
  padding: 0;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.24), rgba(255, 255, 255, 0.1)),
    rgba(8, 12, 24, 0.5);
  box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.25);
  cursor: pointer;
  transition: background-color 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
  touch-action: manipulation;
}

.ios-toggle[aria-checked="true"] {
  border-color: rgba(125, 211, 252, 0.72);
  background:
    linear-gradient(180deg, rgba(147, 197, 253, 0.92), rgba(59, 130, 246, 0.86));
  box-shadow: inset 0 2px 8px rgba(37, 99, 235, 0.28), 0 8px 20px rgba(59, 130, 246, 0.2);
}

.ios-toggle-knob {
  display: block;
  width: 30px;
  height: 30px;
  margin: 3px;
  border-radius: 999px;
  background: linear-gradient(180deg, #ffffff, #e9eef5);
  box-shadow: 0 4px 10px rgba(4, 8, 18, 0.35);
  transition: transform 180ms cubic-bezier(0.22, 1, 0.36, 1);
}

.ios-toggle[aria-checked="true"] .ios-toggle-knob {
  transform: translateX(24px);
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
