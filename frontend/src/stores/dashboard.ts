import { reactive } from "vue";
import type { Dashboard, DashboardConfig, PanelAction, PanelDevice } from "../types";

export interface DashboardState {
  dashboard: Dashboard | null;
  lastUpdated: Date | null;
  pendingActionIds: string[];
  error: string | null;
  settingsOpen: boolean;
}

export function createDashboardStore() {
  let refreshChanged: (() => void) | null = null;
  const state = reactive<DashboardState>({
    dashboard: null,
    lastUpdated: null,
    pendingActionIds: [],
    error: null,
    settingsOpen: false,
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
    const response = await fetch("/api/config", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(config),
    });
    if (!response.ok) throw new Error("Unable to save settings");
    await load();
    state.settingsOpen = false;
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

  return {
    state,
    load,
    saveConfig,
    executeAction,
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
