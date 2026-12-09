"use client";

import { useRef, useState, type KeyboardEvent } from "react";
import clsx from "clsx";
import { curriculumCourses, sumCredits, type Curriculum } from "@/content/curricula";

const ORDINALS = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth"];

/**
 * A full programme curriculum: totals, then one tab per year with that year's theme and a table
 * per semester (code, title with any description, credits). Tabs follow the WAI-ARIA tabs pattern (arrow keys, Home/End).
 */
export function CurriculumByYear({ curriculum }: { curriculum: Curriculum }) {
  const [active, setActive] = useState(0);
  const tabRefs = useRef<(HTMLButtonElement | null)[]>([]);
  const all = curriculumCourses(curriculum);
  const id = `curriculum-${curriculum.code.toLowerCase()}`;
  const year = curriculum.years[active];
  // A Year 2 course that is not first in its series makes the clearest code example.
  const example = all.find((c) => c.year === 2 && !c.code.endsWith("1"));

  const select = (i: number) => {
    setActive(i);
    tabRefs.current[i]?.focus();
  };
  const onKeyDown = (e: KeyboardEvent) => {
    const n = curriculum.years.length;
    const next =
      e.key === "ArrowRight" ? (active + 1) % n
      : e.key === "ArrowLeft" ? (active - 1 + n) % n
      : e.key === "Home" ? 0
      : e.key === "End" ? n - 1
      : null;
    if (next === null) return;
    e.preventDefault();
    select(next);
  };

  const stats = [
    { value: all.length, label: "courses" },
    { value: curriculum.years.length, label: "years" },
    { value: curriculum.years.length * 2, label: "semesters" },
    { value: sumCredits(all), label: "credits" },
  ];

  return (
    <div className="mt-4">
      <p className="font-display text-[18px] font-extrabold">{curriculum.award}</p>
      <dl className="mt-4 grid grid-cols-4 gap-2 md:gap-3">
        {stats.map((s) => (
          <div key={s.label} className="flex flex-col-reverse rounded-[8px] bg-orange-soft px-2 py-3 text-center">
            <dt className="text-[12px] uppercase tracking-[0.08em] text-muted md:text-[13px]">{s.label}</dt>
            <dd className="font-display text-[22px] font-extrabold md:text-[26px]">{s.value}</dd>
          </div>
        ))}
      </dl>

      <div role="tablist" aria-label="Year of study" className="mt-6 flex gap-2 overflow-x-auto" onKeyDown={onKeyDown}>
        {curriculum.years.map((y, i) => (
          <button
            key={y.year}
            ref={(el) => {
              tabRefs.current[i] = el;
            }}
            type="button"
            role="tab"
            id={`${id}-tab-${y.year}`}
            aria-selected={i === active}
            aria-controls={`${id}-panel`}
            tabIndex={i === active ? 0 : -1}
            onClick={() => setActive(i)}
            className={clsx(
              "min-h-11 shrink-0 rounded-[6px] border-[1.5px] px-4 font-display font-bold",
              i === active ? "border-charcoal bg-charcoal text-white" : "border-line hover:border-charcoal",
            )}
          >
            Year {y.year}
          </button>
        ))}
      </div>

      <div role="tabpanel" id={`${id}-panel`} aria-labelledby={`${id}-tab-${year.year}`} className="mt-5">
        <p className="text-muted">
          <span className="font-bold text-ink">{year.theme}</span> · {sumCredits(year.semesters.flat())} credits
        </p>
        <div className="mt-4 grid gap-5 lg:grid-cols-2">
          {year.semesters.map((courses, s) => (
            <table key={s} className="w-full text-left text-[15px]">
              <caption className="mb-2 text-left font-display text-[17px] font-extrabold">
                Year {year.year}, semester {s + 1}
              </caption>
              <thead className="sr-only">
                <tr>
                  <th scope="col">Code</th>
                  <th scope="col">Course</th>
                  <th scope="col">Credits</th>
                </tr>
              </thead>
              <tbody>
                {courses.map((course) => (
                  <tr key={course.code} className="border-b border-line">
                    <th scope="row" className="w-[84px] whitespace-nowrap py-3 pr-3 font-display font-extrabold text-orange-text">
                      {course.code}
                    </th>
                    <td className="py-3 pr-3">
                      <span className="font-bold">{course.title}</span>
                      {course.description && (
                        <span className="mt-1 block text-[14px] leading-snug text-muted">{course.description}</span>
                      )}
                    </td>
                    <td className="whitespace-nowrap py-3 text-right text-muted">{course.credits} cr</td>
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr>
                  <td colSpan={2} className="pt-2.5 font-bold">Semester total · {courses.length} courses</td>
                  <td className="whitespace-nowrap pt-2.5 text-right font-bold">{sumCredits(courses)} cr</td>
                </tr>
              </tfoot>
            </table>
          ))}
        </div>
      </div>

      <p className="mt-6 text-[15px] text-muted">
        <b className="text-ink">Reading a course code:</b> the first digit is the year, the second the semester, and the
        third the course&rsquo;s place in its series.
        {example && (
          <>
            {" "}
            {example.code.replace(" ", "\u00a0")} is Year {example.year}, Semester {example.semester}, the{" "}
            {ORDINALS[Number(example.code.slice(-1))]} {example.code.split(" ")[0]} course.
          </>
        )}
      </p>
    </div>
  );
}
