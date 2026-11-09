<script setup lang="ts">
import { ref } from "vue";
import type { DashboardConfig, Locale, PanelDevice } from "../types";
import { translate } from "../i18n";
import TileDialog from "./TileDialog.vue";

const props = defineProps<{
  config: DashboardConfig;
  device: PanelDevice;
  locale: Locale;
  onDashboard: boolean;
  saveError?: string | null;
}>();
const emit = defineEmits<{ save: [config: DashboardConfig]; close: [] }>();
const visible = ref(props.onDashboard);

function save(): void {
  const ids = new Set(props.config.selected_device_ids);
  if (visible.value) ids.add(props.device.id);
  else ids.delete(props.device.id);
  emit("save", { ...props.config, selected_device_ids: [...ids] });
}
</script>

<template>
  <TileDialog
    :title="translate(locale, 'device.settings')"
    :locale="locale"
    :save-error="saveError"
    @close="emit('close')"
  >
    <dl>
      <div><dt>{{ device.name }}</dt><dd>{{ device.provider }}</dd></div>
      <div><dt>{{ translate(locale, 'device.room') }}</dt><dd>{{ device.room ?? "—" }}</dd></div>
    </dl>
    <label class="device-option">
      <input
        v-model="visible"
        data-testid="device-visible"
        type="checkbox"
      >
      <span>{{ translate(locale, 'device.visible') }}</span>
    </label>
    <button
      class="glass-button primary"
      type="button"
      data-testid="device-save"
      @click="save"
    >
      {{ translate(locale, 'common.save') }}
    </button>
  </TileDialog>
</template>
