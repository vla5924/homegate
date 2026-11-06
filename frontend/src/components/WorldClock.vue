<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import type { ClockTimezone } from "../types";

const props = defineProps<{ timezones: ClockTimezone[] }>();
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
    aria-label="World time"
  >
    <p>World time</p>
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
  display: flex;
  justify-content: space-between;
  align-items: center;
}

p {
  margin: 0;
  color: rgba(255, 255, 255, 0.65);
  font-size: 12px;
  text-transform: uppercase;
}

dl {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

dt {
  color: rgba(255, 255, 255, 0.62);
  font-size: 12px;
}

dd {
  margin: 2px 0 0;
  font-size: 24px;
  font-weight: 640;
}
</style>
