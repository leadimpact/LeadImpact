import { describe, expect, it } from "vitest";
import { buildSearchIndex, searchSite } from "./search";

describe("site search", () => {
  it("indexes each page once", () => {
    const hrefs = buildSearchIndex()
      .filter((e) => e.section !== "Courses")
      .map((e) => e.href);
    expect(new Set(hrefs).size).toBe(hrefs.length);
  });

  it("finds published curriculum courses by code or title", () => {
    const [byCode] = searchSite("CHP 213");
    expect(byCode).toMatchObject({
      label: "CHP 213 · Pastoral Care and Counselling",
      href: "/programs/chaplaincy#courses",
      description: "Bachelor of Chaplaincy and Pastoral Care · Year 2, semester 1",
    });
    expect(searchSite("trauma-informed").map((r) => r.label)).toEqual([
      "CRT 221 · Crisis Intervention and Trauma-Informed Care",
    ]);
    expect(searchSite("BIB 111").map((r) => r.href)).toEqual([
      "/programs/chaplaincy#courses",
      "/programs/christian-leadership#courses",
    ]);
    expect(buildSearchIndex().filter((e) => e.section === "Courses")).toHaveLength(40 + 39);
  });

  it("finds the application and tuition pages", () => {
    expect(searchSite("apply").map((r) => r.href)).toContain("/portal/apply");
    expect(searchSite("tuition fees").map((r) => r.href)).toContain("/admissions/tuition");
  });

  it("matches descriptions and requires every term", () => {
    expect(searchSite("prophetic").map((r) => r.href)).toContain("/programs?college=theology");
    expect(searchSite("prophetic chaplaincy")).toEqual([]);
  });

  it("returns nothing for a blank query", () => {
    expect(searchSite("   ")).toEqual([]);
  });
});
