import { describe, expect, it } from "vitest";
import { mount } from "@vue/test-utils";
import WorldClock from "../src/components/WorldClock.vue";

describe("WorldClock", () => {
  it("shows configured timezones", () => {
    const wrapper = mount(WorldClock, {
      props: {
        timezones: [
          { label: "Moscow", zone: "Europe/Moscow" },
          { label: "Beijing", zone: "Asia/Shanghai" },
        ],
        locale: "en",
      },
    });

    expect(wrapper.text()).toContain("World time");
    expect(wrapper.text()).toContain("Moscow");
    expect(wrapper.text()).toContain("Beijing");
  });
});
