import { describe, expect, it } from "vitest";
import { automaticBackground, partOfDay } from "../src/backgrounds";

describe("background modes", () => {
  it("maps local hours to the four visual states", () => {
    expect(partOfDay(new Date("2026-01-01T06:00:00"))).toBe("morning");
    expect(partOfDay(new Date("2026-01-01T12:00:00"))).toBe("afternoon");
    expect(partOfDay(new Date("2026-01-01T19:00:00"))).toBe("evening");
    expect(partOfDay(new Date("2026-01-01T23:00:00"))).toBe("night");
  });

  it("returns automatic mode unchanged and falls back by hour", () => {
    expect(automaticBackground("auto", new Date("2026-01-01T07:00:00"))).toBe("background-morning");
    expect(automaticBackground("morning", new Date("2026-01-01T07:00:00"))).toBe("morning");
  });
});
