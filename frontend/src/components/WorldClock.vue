<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import type { ClockTimezone } from "../types";
import type { Locale } from "../types";
import { translate } from "../i18n";

const props = defineProps<{ timezones: ClockTimezone[]; locale: Locale }>();
const emit = defineEmits<{ "open-settings": [] }>();
const now = ref(new Date());
let timer: number | undefined;

const times = computed(() => {
  return props.timezones.map((timezone) => ({
    ...timezone,
    time: now.value.toLocaleTimeString("en-GB", {
      timeZone: timezone.zone,
      hour: "2-digit",
      minute: "2-digit",
    }),
  }));
});

onMounted(() => {
  timer = window.setInterval(() => (now.value = new Date()), 1000);
});

onBeforeUnmount(() => {
  if (timer !== undefined) window.clearInterval(timer);
});
</script>

<template>
  <section
    class="world-clock glass-panel"
    :aria-label="translate(props.locale, 'clock.title')"
    data-testid="clock-tile"
    role="button"
    tabindex="0"
    @click="emit('open-settings')"
    @keydown.enter="emit('open-settings')"
    @keydown.space.prevent="emit('open-settings')"
  >
    <p>{{ translate(props.locale, 'clock.title') }}</p>
    <dl>
      <div
        v-for="timezone in times"
        :key="timezone.zone"
      >
        <dt>{{ timezone.label }}</dt>
        <dd>{{ timezone.time }}</dd>
      </div>
    </dl>
  </section>
</template>

<style scoped>
.world-clock {
  display: grid;
  align-content: center;
  gap: 14px;
  min-height: 150px;
}

p {
  margin: 0;
  color: var(--text-secondary);
  font-size: 15px;
  font-weight: 550;
}

dl {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px 24px;
}

dl > div {
  min-width: 0;
}

dt {
  color: var(--text-secondary);
  font-size: 14px;
  line-height: 1.3;
  overflow-wrap: anywhere;
}

dd {
  margin: 3px 0 0;
  font-size: 28px;
  font-weight: 600;
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
}

</style>
