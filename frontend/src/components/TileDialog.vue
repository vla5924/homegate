<script setup lang="ts">
defineProps<{ title: string }>();
defineEmits<{ close: [] }>();
</script>

<template>
  <section
    class="settings-backdrop"
    role="dialog"
    aria-modal="true"
    :aria-label="title"
  >
    <form
      class="settings-panel glass-panel"
      @submit.prevent
    >
      <header>
        <h2>{{ title }}</h2>
        <button
          class="glass-button"
          type="button"
          @click="$emit('close')"
        >
          <slot name="close">
            Close
          </slot>
        </button>
      </header>
      <slot />
    </form>
  </section>
</template>
