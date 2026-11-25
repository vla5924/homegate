import { reactive } from "vue";
import type { Dashboard, DashboardConfig, PanelAction, PanelDevice } from "../types";
import { translate } from "../i18n";

export interface DashboardState {
  dashboard: Dashboard | null;
  lastUpdated: Date | null;
  pendingActionIds: string[];
  error: string | null;
  requiresLogin: boolean;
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
    requiresLogin: false,
    activeDialog: null,
    activeDeviceId: null,
  });

  function csrfToken(): string | null {
    const match = document.cookie.match(/(?:^|;\s*)homegate_csrf=([^;]+)/);
    return match?.[1] ?? null;
  }

  async function request(path: string, init: RequestInit = {}): Promise<Response> {
    const headers = { ...(init.headers as Record<string, string> | undefined) };
    const method = init.method ?? "GET";
    if (init.body && !headers["Content-Type"]) headers["Content-Type"] = "application/json";
    if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
      const token = csrfToken();
      if (token) headers["X-CSRF-Token"] = token;
    }
    const requestInit = { ...init };
    if (Object.keys(headers).length > 0) requestInit.headers = headers;
    return fetch(path, requestInit);
  }

  async function load(): Promise<void> {
    const response = await request("/api/dashboard");
    if (response.status === 401) {
      state.requiresLogin = true;
      state.dashboard = null;
      state.error = null;
      return;
    }
    if (!response.ok) throw new Error("Unable to load dashboard");
    state.dashboard = (await response.json()) as Dashboard;
    state.lastUpdated = new Date();
    state.error = null;
    refreshChanged?.();
  }

  async function saveConfig(config: DashboardConfig): Promise<void> {
    try {
      const response = await request("/api/config", {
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
      const response = await request(`/api/devices/${device.id}/actions`, {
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
    const response = await request("/api/auth/start", { method: "POST" });
    if (!response.ok) {
      state.error = "OAuth is not configured";
      return;
    }
    const payload = (await response.json()) as { authorization_url: string };
    window.location.assign(payload.authorization_url);
  }

  async function logoutOAuth(): Promise<void> {
    const response = await request("/api/auth/logout", { method: "POST" });
    if (!response.ok) {
      state.error = "Unable to log out";
      return;
    }
    await load();
  }

  async function login(password: string): Promise<void> {
    try {
      const response = await request("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ password }),
      });
      if (!response.ok) throw new Error("Login failed");
      state.requiresLogin = false;
      state.error = null;
      await load();
    } catch {
      state.error = translate("en", "error.loginFailed");
      throw new Error("Login failed");
    }
  }

  return {
    state,
    load,
    saveConfig,
    executeAction,
    startOAuth,
    logoutOAuth,
    login,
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
