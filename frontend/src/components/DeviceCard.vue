<script setup lang="ts">
import type { PanelDevice } from "../types";
import type { Locale } from "../types";
import { translate } from "../i18n";
import DeviceIcon from "./DeviceIcon.vue";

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
    :aria-label="`${device.name}, ${translate(locale, kindLabels[device.kind])}`"
    @click="emit('open-settings')"
    @keydown.enter="emit('open-settings')"
    @keydown.space.prevent="emit('open-settings')"
  >
    <header>
      <div class="device-heading">
        <span class="device-icon-wrap">
          <DeviceIcon :kind="device.kind" />
        </span>
        <div class="device-title">
          <h2>{{ device.name }}</h2>
          <p
            v-if="device.room"
            class="device-room"
          >
            {{ device.room }}
          </p>
        </div>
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
      <span class="slider-value">{{ device.brightness ?? 0 }}%</span>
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
  align-content: start;
  gap: 14px;
  min-height: 190px;
  position: relative;
}

.device-card.active {
  border-color: rgba(147, 197, 253, 0.62);
  background: linear-gradient(145deg, rgba(147, 197, 253, 0.2), rgba(255, 255, 255, 0.06)), rgba(15, 21, 36, 0.62);
}

header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
}

.device-heading {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.device-icon-wrap {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  flex: none;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 14px;
  color: rgba(247, 248, 252, 0.85);
  background: rgba(255, 255, 255, 0.07);
}

.active .device-icon-wrap {
  color: #bfdbfe;
  background: rgba(96, 165, 250, 0.14);
}

.device-title {
  min-width: 0;
}

h2 {
  margin: 0;
  font-size: 22px;
  font-weight: 600;
  line-height: 1.2;
  overflow-wrap: anywhere;
}

.device-room {
  margin: 5px 0 0;
  color: var(--text-secondary);
  font-size: 14px;
  line-height: 1.3;
  overflow-wrap: anywhere;
}

.ios-toggle {
  position: relative;
  flex: none;
  width: 68px;
  min-width: 68px;
  height: 44px;
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: 999px;
  padding: 3px;
  background: rgba(8, 12, 24, 0.42);
  box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.2);
  cursor: pointer;
  transition: background-color 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
  touch-action: manipulation;
}

.ios-toggle[aria-checked="true"] {
  border-color: rgba(191, 219, 254, 0.72);
  background: linear-gradient(180deg, #93c5fd, #60a5fa);
  box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.35), 0 4px 14px rgba(30, 64, 175, 0.2);
}

.ios-toggle-knob {
  display: block;
  width: 36px;
  height: 36px;
  border-radius: 999px;
  background: linear-gradient(180deg, #ffffff, #e9eef5);
  box-shadow: 0 3px 8px rgba(4, 8, 18, 0.3);
  transition: transform 180ms cubic-bezier(0.22, 1, 0.36, 1);
}

.ios-toggle[aria-checked="true"] .ios-toggle-knob {
  transform: translateX(24px);
}

.readings {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.readings > div + div {
  border-left: 1px solid rgba(255, 255, 255, 0.12);
  padding-left: 18px;
}

dt {
  color: var(--text-secondary);
  font-size: 14px;
  line-height: 1.35;
}

dd {
  margin: 5px 0 0;
  font-size: 30px;
  font-weight: 600;
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
}

.slider-row {
  display: grid;
  grid-template-columns: minmax(88px, auto) minmax(0, 1fr) 52px;
  align-items: center;
  gap: 12px;
  font-size: 15px;
  color: var(--text-secondary);
}

.slider-value {
  color: var(--text-primary);
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.mode-row,
.pause-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.mode-button {
  text-transform: capitalize;
}

.mode-button.selected {
  color: #eff6ff;
  background: rgba(96, 165, 250, 0.25);
  box-shadow: inset 0 0 0 1px rgba(147, 197, 253, 0.14);
}

footer {
  color: var(--text-secondary);
  font-size: 14px;
  font-variant-numeric: tabular-nums;
}

.pending {
  position: static;
  color: #bfdbfe;
  font-size: 14px;
  line-height: 1.3;
}

</style>
