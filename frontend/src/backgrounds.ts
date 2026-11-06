export type PartOfDay = "morning" | "afternoon" | "evening" | "night";

export function partOfDay(date: Date): PartOfDay {
  const hour = date.getHours();
  if (hour >= 5 && hour < 12) return "morning";
  if (hour >= 12 && hour < 18) return "afternoon";
  if (hour >= 18 && hour < 22) return "evening";
  return "night";
}

export function automaticBackground(mode: string, date: Date): string {
  if (mode !== "auto") return mode;
  return backgroundClass(mode, date);
}

export function backgroundClass(mode: string, date: Date): string {
  if (mode !== "auto") return `background-${mode}`;
  return `background-${partOfDay(date)}`;
}
