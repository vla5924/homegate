<script setup lang="ts">
import type { Locale } from "../types";
import { translate } from "../i18n";

defineProps<{ title: string; locale: Locale; saveError?: string | null }>();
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
          class="glass-button dialog-close-button"
          type="button"
          data-testid="dialog-close"
          :aria-label="translate(locale, 'common.close')"
          @click="$emit('close')"
        >
          ×
        </button>
      </header>
      <slot />
      <p
        v-if="saveError"
        class="error-banner"
        role="alert"
      >
        {{ saveError }}
      </p>
    </form>
  </section>
</template>
