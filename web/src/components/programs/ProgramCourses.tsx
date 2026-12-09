"use client";

import clsx from "clsx";
import { LEVELS, type LevelId, type Program } from "@/content/programs";
import { Tbc } from "@/components/ui/Tbc";
import { CourseList } from "./CourseList";
import { CurriculumByYear } from "./CurriculumByYear";
import { useProgramLevel } from "./ProgramLevel";

type Props = Pick<Program, "name" | "levels" | "curricula" | "courses">;

/**
 * "Courses you'll take" for the level chosen in the level picker (or the buttons here): the full
 * curriculum where LIU has published one for that level, otherwise a note that it is still to come.
 */
export function ProgramCourses({ name, levels, curricula, courses }: Props) {
  const [level, setLevel] = useProgramLevel();
  const curriculum = curricula?.[level];
  const label = LEVELS[level].label;

  return (
    <>
      {levels.length > 1 && (
        <div role="group" aria-label="Show courses for" className="mt-4 flex flex-wrap gap-2">
          {levels.map((id: LevelId) => (
            <button
              key={id}
              type="button"
              aria-pressed={id === level}
              onClick={() => setLevel(id)}
              className={clsx(
                "min-h-11 rounded-full border-[1.5px] px-4 font-display text-[15px] font-bold",
                id === level ? "border-orange-text bg-orange-soft" : "border-line hover:border-charcoal",
              )}
            >
              {LEVELS[id].short}
            </button>
          ))}
        </div>
      )}

      {curriculum ? (
        <CurriculumByYear key={curriculum.code} curriculum={curriculum} />
      ) : courses && !curricula ? (
        <CourseList courses={courses} />
      ) : (
        <p className="mt-5 text-muted">
          <Tbc>
            The {label} course list for {name} will be published here.
          </Tbc>{" "}
          Ask Admissions for the current curriculum.
        </p>
      )}
    </>
  );
}
