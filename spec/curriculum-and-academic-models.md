# Curriculum, academic models and back-end start — Spec

## Overview

LIU sent its first real programme curriculum: the **Bachelor of Chaplaincy and Pastoral Care (BCPC)**
(`~/Downloads/BCPC_Course_Curriculum.pdf`). It has 40 courses over 4 years and 8 semesters, 120 credits.
Each course has a code, title, credits and old code, and each year has a theme.

This work does two things:
1. Shows the BCPC curriculum on the public Chaplaincy page.
2. Starts the FastAPI back end planned in `LIU_BACKEND_PROMPT.md`, at `app/`. It holds the academic
   data model (courses with full content fields, students, results and grades), plus groundwork for the
   admissions, registration and fees models the portals will use. The real BCPC data is seeded.

**Seeding: real data only.** BCPC is seeded in full. Theology's 8 titles come from the S13 design
(see `CHANGES_NEEDED.md`) and have no codes, so they stay on the website but are **not** seeded. The other
majors and levels are seeded as programmes with no courses until LIU sends their curricula. No course codes,
descriptions or outcomes are invented. The content fields exist but stay empty, marked `content_status = "awaiting_content"`.

## Phase 1: Public site — Chaplaincy curriculum

- **Data:** a new `src/content/curricula.ts` holds `BCPC`: degree title, level `bachelor`, and for each
  year a theme and two semesters of `{ code, title, credits }`. The old codes stay out of the public site.
  `Program` gets an optional `curricula?: Partial<Record<LevelId, Curriculum>>`, set on Chaplaincy.
- **UI:** a `CurriculumByYear` component in the "Courses you'll take" section. It has the degree title, totals
  (40 courses · 4 years · 120 credits), one tab per year showing the theme, and a semester table
  (code, title, credits, semester total). A short explainer covers how to read a course code. The tabs are
  accessible: roving tabindex, `aria-selected`. On phones the semesters stack.
  - Chaplaincy's other levels (certificate, diploma, master's) show "published for the Bachelor's; other levels to be published".
  - Theology keeps the existing `CourseList`.
- **Search:** BCPC course titles and codes become searchable in site search, linking to `/programs/chaplaincy#courses`.
- **Docs:** update the `CHANGES_NEEDED.md` row about course lists.
- **Tests:** extend the existing tests only: `search.test.ts` and `admissions-programs.spec.ts` (Chaplaincy shows 40 courses / Year 2 tab).
- **Acceptance:** `/programs/chaplaincy` lists all 40 courses by year and semester. Each semester shows 15 credits.
  lint, vitest, build and e2e pass.

## Phase 2: Back-end skeleton (`app/`)

- Python 3.12 via `uv`, FastAPI, Pydantic v2, SQLAlchemy 2 (async, asyncpg), Alembic, structlog.
- Flat layout, no nested package: `app/pyproject.toml`, `app/core/`, `app/modules/<module>/`, `app/alembic/`, `app/tests/` (imports `from core… / from modules…`).
- `core/` holds config (pydantic-settings, `.env.example`), the db session and the base model with timestamps.
- `docker-compose.yml` runs Postgres 16. A `Makefile` has `dev`, `test`, `lint`, `migrate` and `seed`.
- Health checks: `GET /healthz` (liveness) and `GET /readyz` (checks the database).
- ruff, mypy and pytest. Integration tests use `testcontainers` Postgres, skipped when Docker isn't running.
- **Acceptance:** `make lint` and `make test` pass, and `alembic upgrade head` runs on an empty database.

## Phase 3: Data model + migration

All money is stored as integer minor units plus a currency code.

| Module | Tables |
|---|---|
| identity | `users`, `students` (`reg_no` unique `LIU-{CC}-{YY}-{NNNN}`, user, programme, country, status, admitted term), `staff` (`staff_no`) |
| academics | `colleges`; `majors` (college); `programmes` (major × level, code e.g. `BCPC`, award title, duration, total credits); `programme_years` (year theme); `courses` (code unique, title, credits, old_code, description, learning outcomes, delivery mode, content_status, active); `course_prerequisites`; `course_units` (week/order, title, summary, topics); `course_assessments` (name, kind, weight %, must total 100 when published); `course_resources` (reading list: title, author, kind, url, required); `programme_courses` (programme, course, year, semester, sequence, core/elective; a course can belong to several programmes); `terms` (academic year, semester, registration window, credit limit) |
| academics (registration) | `registrations` (student, term, status), `registration_items` (course) |
| academics (results) | `grade_scale` (letter, min/max score, points, passes, transferable); `results` (registration item → score, letter, points, status provisional/published, published by/at) |
| admissions | `applications` (applicant user, programme, status, form fields as JSON), `application_status_history` |
| finance | `fee_rules` (per course / bundle, country and term overrides), `invoices`, `invoice_lines`, `payments` (unique provider + provider_ref) |

- **Relationships:** student → programme → major → college. Student → registrations → items → course → result.
  Programme ↔ course through `programme_courses`. Invoice → student (+ term), lines → registration items.
- **Acceptance:** the Alembic migration creates everything. Model tests check constraints such as the
  duplicate course code, the duplicate programme placement and the result → item uniqueness.

## Phase 4: Services + seed

- **Seed** (`python -m app.seed`, idempotent): the 7 colleges, the 12 majors, programmes per major × level as on
  the website, BCPC with its 4 year themes and 40 courses placed by year and semester, and the grading scale
  (A–F from `academics.ts`). Old code `COM 402` maps to `CPS 421`.
- **Services, with unit tests:**
  - course-code parser and validator: the digits match the year and semester;
  - curriculum totals per year, semester and programme;
  - grade from a score and GPA (credit-weighted; excludes transfers);
  - pricing: USD 200 per course, each full group of 3 in a term = USD 500.
- **Public read endpoints** (the catalogue the website will switch to):
  - `GET /v1/public/programmes`
  - `GET /v1/public/programmes/{code}` with the curriculum by year and semester
  - `GET /v1/public/courses/{code}`
- **Acceptance:** after seeding, the BCPC endpoint returns 40 courses, 120 credits and 15 credits per semester.
  Seeding twice changes nothing. All tests pass.

## Out of scope (later phases of LIU_BACKEND_PROMPT.md)

Auth, sessions, roles and permissions, and the audit log. The admissions flow, registration submit, payments,
Moodle and certificates. Portal UI screens. The website keeps reading its own TS content until the API is deployed.
