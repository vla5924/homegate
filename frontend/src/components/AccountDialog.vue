<script setup lang="ts">
import { reactive } from "vue";
import type { DashboardConfig, Locale, OAuthStatus } from "../types";
import { translate } from "../i18n";
import TileDialog from "./TileDialog.vue";

const props = defineProps<{ config: DashboardConfig; oauth: OAuthStatus }>();
const emit = defineEmits<{ save: [config: DashboardConfig]; close: []; "start-oauth": []; logout: [] }>();
const local = reactive({ locale: props.config.locale, background_mode: props.config.background_mode });

function save(): void {
  emit("save", { ...props.config, locale: local.locale as Locale, background_mode: local.background_mode });
}
</script>

<template>
  <TileDialog
    :title="translate(local.locale, 'account.title')"
    @close="emit('close')"
  >
    <template #close>
      {{ translate(local.locale, 'common.close') }}
    </template>
    <label>{{ translate(local.locale, 'account.language') }}
      <select
        v-model="local.locale"
        data-testid="locale"
      >
        <option value="en">English</option>
        <option value="ru">Русский</option>
      </select>
    </label>
    <label>{{ translate(local.locale, 'account.background') }}
      <select
        v-model="local.background_mode"
        data-testid="background-mode"
      >
        <option value="auto">{{ translate(local.locale, 'background.auto') }}</option>
        <option value="morning">{{ translate(local.locale, 'background.morning') }}</option>
        <option value="afternoon">{{ translate(local.locale, 'background.afternoon') }}</option>
        <option value="evening">{{ translate(local.locale, 'background.evening') }}</option>
        <option value="night">{{ translate(local.locale, 'background.night') }}</option>
      </select>
    </label>
    <fieldset>
      <legend>{{ translate(local.locale, 'account.oauth') }}</legend>
      <button
        v-if="oauth.connected"
        class="glass-button"
        type="button"
        data-testid="oauth-logout"
        @click="emit('logout')"
      >
        {{ translate(local.locale, 'account.logout') }}
      </button>
      <button
        v-else-if="oauth.configured"
        class="glass-button primary"
        type="button"
        data-testid="oauth-start"
        @click="emit('start-oauth')"
      >
        {{ translate(local.locale, 'account.connect') }}
      </button>
      <p v-else>
        {{ translate(local.locale, 'account.oauthUnavailable') }}
      </p>
    </fieldset>
    <button
      class="glass-button primary"
      type="button"
      data-testid="account-save"
      @click="save"
    >
      {{ translate(local.locale, 'common.save') }}
    </button>
  </TileDialog>
</template>
