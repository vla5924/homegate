import { reactive } from "vue";
import type { Dashboard, DashboardConfig, PanelAction, PanelDevice } from "../types";
import { translate } from "../i18n";

export interface DashboardState {
  dashboard: Dashboard | null;
  lastUpdated: Date | null;
  pendingActionIds: string[];
  error: string | null;
  activeDialog: "account" | "weather" | "clock" | "device" | null;
  activeDeviceId: string | null;
}

export function createDashboardStore() {
  let refreshChanged: (() => void) | null = null;
  const state = reactive<DashboardState>({
    dashboard: null,
    lastUpdated: null,
    pendingActionIds: [],
    error: null,
    activeDialog: null,
    activeDeviceId: null,
  });

  async function load(): Promise<void> {
    const response = await fetch("/api/dashboard");
    if (!response.ok) throw new Error("Unable to load dashboard");
    state.dashboard = (await response.json()) as Dashboard;
    state.lastUpdated = new Date();
    state.error = null;
    refreshChanged?.();
  }

  async function saveConfig(config: DashboardConfig): Promise<void> {
    try {
      const response = await fetch("/api/config", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(config),
      });
      if (!response.ok) throw new Error("Unable to save settings");
      await load();
      state.activeDialog = null;
      state.activeDeviceId = null;
    } catch {
      state.error = translate(config.locale, "error.saveFailed");
      throw new Error("Unable to save settings");
    }
  }

  async function executeAction(device: PanelDevice, action: PanelAction): Promise<void> {
    if (state.dashboard) {
      const target = state.dashboard.devices.find((item) => item.id === device.id);
      if (target) applyOptimisticAction(target, action);
    }
    state.pendingActionIds.push(device.id);
    try {
      const response = await fetch(`/api/devices/${device.id}/actions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(action),
      });
      if (!response.ok) throw new Error("Action failed");
    } catch (error) {
      state.error = error instanceof Error ? error.message : "Action failed";
      await load();
    } finally {
      state.pendingActionIds = state.pendingActionIds.filter((id) => id !== device.id);
    }
  }

  async function startOAuth(): Promise<void> {
    const response = await fetch("/api/auth/start", { method: "POST" });
    if (!response.ok) {
      state.error = "OAuth is not configured";
      return;
    }
    const payload = (await response.json()) as { authorization_url: string };
    window.location.assign(payload.authorization_url);
  }

  async function logoutOAuth(): Promise<void> {
    const response = await fetch("/api/auth/logout", { method: "POST" });
    if (!response.ok) {
      state.error = "Unable to log out";
      return;
    }
    await load();
  }

  return {
    state,
    load,
    saveConfig,
    executeAction,
    startOAuth,
    logoutOAuth,
    setRefreshChanged(callback: () => void): void {
      refreshChanged = callback;
    },
  };
}

function applyOptimisticAction(device: PanelDevice, action: PanelAction): void {
  if (action.on !== null) device.on = action.on;
  if (action.brightness !== null) device.brightness = action.brightness;
  if (action.mode !== null) device.mode = action.mode;
  if (action.paused !== null) device.paused = action.paused;
}
