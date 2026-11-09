export type DeviceKind = "light" | "climate_sensor" | "purifier" | "vacuum";

export interface PanelDevice {
  id: string;
  name: string;
  kind: DeviceKind;
  room: string | null;
  on: boolean | null;
  brightness: number | null;
  temperature: number | null;
  humidity: number | null;
  paused: boolean | null;
  mode: string | null;
  modes: string[];
  battery_level: number | null;
  provider: string;
}

export interface Weather {
  location_name: string;
  temperature: number;
  humidity: number | null;
  condition_code: number | null;
  wind_speed: number;
}

export interface WeatherLocation {
  name: string;
  latitude: number;
  longitude: number;
}

export type BackgroundMode = "auto" | "morning" | "afternoon" | "evening" | "night";
export type Locale = "en" | "ru";

export interface ClockTimezone {
  label: string;
  zone: string;
}

export interface DashboardConfig {
  selected_device_ids: string[];
  weather: WeatherLocation;
  weather_refresh_seconds: number;
  clock_timezones: ClockTimezone[];
  background_mode: BackgroundMode;
  locale: Locale;
}

export interface ProviderStatus {
  devices: boolean;
  weather: boolean;
}

export interface OAuthStatus {
  configured: boolean;
  connected: boolean;
}

export interface Dashboard {
  status: { providers: ProviderStatus; oauth: OAuthStatus };
  config: DashboardConfig;
  devices: PanelDevice[];
  weather: Weather | null;
}

export interface PanelAction {
  kind: DeviceKind;
  on: boolean | null;
  brightness: number | null;
  paused: boolean | null;
  mode: string | null;
}
