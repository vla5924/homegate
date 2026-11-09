<script setup lang="ts">
import { reactive } from "vue";
import type { DashboardConfig, Locale } from "../types";
import { translate } from "../i18n";
import TileDialog from "./TileDialog.vue";

const props = defineProps<{ config: DashboardConfig; locale: Locale }>();
const emit = defineEmits<{ save: [config: DashboardConfig]; close: [] }>();
const local = reactive(props.config.clock_timezones.map((item) => ({ ...item })));

function addTimezone(): void {
  local.push({ label: "", zone: "" });
}

function removeTimezone(index: number): void {
  local.splice(index, 1);
}

function save(): void {
  emit("save", { ...props.config, clock_timezones: local.map((item) => ({ ...item })) });
}
</script>

<template>
  <TileDialog
    :title="translate(locale, 'clock.settings')"
    @close="emit('close')"
  >
    <template #close>
      {{ translate(locale, 'common.close') }}
    </template>
    <div
      v-for="(timezone, index) in local"
      :key="index"
      class="timezone-row"
    >
      <input
        v-model="timezone.label"
        :data-testid="index === 0 ? 'clock-label' : undefined"
        type="text"
        :aria-label="translate(locale, 'clock.label')"
        required
      >
      <input
        v-model="timezone.zone"
        :data-testid="index === 0 ? 'clock-zone' : undefined"
        type="text"
        :aria-label="translate(locale, 'clock.zone')"
        required
      >
      <button
        class="glass-button"
        type="button"
        @click="removeTimezone(index)"
      >
        {{ translate(locale, 'common.remove') }}
      </button>
    </div>
    <button
      class="glass-button"
      type="button"
      @click="addTimezone"
    >
      {{ translate(locale, 'clock.addTimezone') }}
    </button>
    <button
      class="glass-button primary"
      type="button"
      data-testid="clock-save"
      @click="save"
    >
      {{ translate(locale, 'common.save') }}
    </button>
  </TileDialog>
</template>
