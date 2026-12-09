import { FOOTER_COLUMNS, MAIN_NAV, MOBILE_MENU_GROUPS, type NavLink } from "@/content/navigation";
import { PROGRAMS } from "@/content/programs";
import { curriculumCourses } from "@/content/curricula";

export interface SearchEntry extends NavLink {
  section: string;
}

/** Site-wide link index: pages from the navigation content, then published curriculum courses. */
export function buildSearchIndex(): SearchEntry[] {
  const entries: SearchEntry[] = [];
  const add = (section: string, links: NavLink[]) =>
    links.forEach((l) => entries.push({ ...l, section }));

  for (const item of MAIN_NAV) {
    if (item.kind === "link") add(item.label, [item]);
    else if (item.kind === "links") item.groups.forEach((g) => add(item.label, g.links));
    else add(item.label, [{ label: item.feature.title, href: item.feature.cta.href, description: item.feature.text }]);
  }
  MOBILE_MENU_GROUPS.forEach((g) => add(g.title, g.links));
  FOOTER_COLUMNS.forEach((g) => add(g.title, g.links));

  // One entry per destination, keeping the first (most descriptive) one.
  const seen = new Set<string>();
  const pages = entries.filter((e) => (seen.has(e.href) ? false : (seen.add(e.href), true)));
  return [...pages, ...courseEntries()];
}

/** One entry per published curriculum course, e.g. "CHP 111 · Introduction to Chaplaincy". */
function courseEntries(): SearchEntry[] {
  return PROGRAMS.flatMap((p) =>
    Object.values(p.curricula ?? {}).flatMap((cur) =>
      curriculumCourses(cur).map((c) => ({
        label: `${c.code} · ${c.title}`,
        href: `/programs/${p.slug}#courses`,
        description: `${cur.award} · Year ${c.year}, semester ${c.semester}`,
        section: "Courses",
      })),
    ),
  );
}

export function searchSite(query: string, index: SearchEntry[] = buildSearchIndex()): SearchEntry[] {
  const terms = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  if (terms.length === 0) return [];
  return index.filter((e) => {
    const haystack = `${e.label} ${e.description ?? ""} ${e.section}`.toLowerCase();
    return terms.every((t) => haystack.includes(t));
  });
}
