import { describe, expect, it } from "vitest";
import { translate } from "../src/i18n";

describe("i18n", () => {
  it("translates keys for both supported locales", () => {
    expect(translate("en", "weather.settings")).toBe("Weather settings");
    expect(translate("ru", "weather.settings")).toBe("Настройки погоды");
    expect(translate("en", "common.close")).toBe("Close");
    expect(translate("ru", "common.close")).toBe("Закрыть");
  });
});
