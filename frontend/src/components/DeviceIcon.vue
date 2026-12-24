<script setup lang="ts">
import type { DeviceKind } from "../types";

defineProps<{ kind: DeviceKind }>();
</script>

<template>
  <svg
    class="device-icon"
    :data-testid="`device-icon-${kind}`"
    viewBox="0 0 32 32"
    fill="none"
    stroke="currentColor"
    stroke-width="1.7"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <template v-if="kind === 'light'">
      <path d="M10.5 19.5a8 8 0 1 1 11 0c-1.8 1.5-2.2 3-2.2 4.5h-6.6c0-1.5-.4-3-2.2-4.5Z" />
      <path d="M13 27h6M16 1V0M4.7 6.7l-1.4-1.4M27.3 6.7l1.4-1.4M2 15H0M32 15h-2" />
    </template>
    <template v-else-if="kind === 'climate_sensor'">
      <path d="M12 18.5V7a4 4 0 0 1 8 0v11.5a6 6 0 1 1-8 0Z" />
      <path d="M16 11v11M16 24h.01M25 10h3M25 15h4M25 20h3" />
      <circle
        cx="16"
        cy="24"
        r="2"
        fill="currentColor"
        stroke="none"
      />
    </template>
    <template v-else-if="kind === 'purifier'">
      <rect
        x="8"
        y="3"
        width="16"
        height="26"
        rx="4"
      />
      <circle
        cx="16"
        cy="16"
        r="5"
      />
      <path d="M16 11v5l3.5 3M12 7h4M13 25h6" />
    </template>
    <template v-else>
      <circle
        cx="16"
        cy="18"
        r="11"
      />
      <circle
        cx="16"
        cy="18"
        r="7"
      />
      <path d="M11 7V4h10v3M14 16h4M16 14v4M8 29l-2 2M24 29l2 2" />
    </template>
  </svg>
</template>

<style scoped>
.device-icon {
  display: block;
  width: 28px;
  height: 28px;
  flex: none;
}
</style>
