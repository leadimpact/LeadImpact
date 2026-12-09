# LeadImpact University API

FastAPI back end for the student and staff portals and the website's public data. The plan it follows is
`../LIU_BACKEND_PROMPT.md`; the design decisions for this first slice are in `../spec/curriculum-and-academic-models.md`.

```bash
make install   # uv sync (Python 3.12)
make dev       # Postgres in Docker (:5434), migrate, seed, API on :8000
make test      # unit + integration (integration uses a throwaway liu_test database)
make lint      # ruff + mypy --strict
```

## Layout

Flat, no nested package: run everything from this folder.

```
core/              config, db session, base model, health checks, logging
modules/
  identity/        users, students (reg_no LIU-CC-YY-NNNN), staff
  academics/       colleges, majors, programmes, curriculum, courses + content, terms,
                   registrations, results, grading scale, transfer credits
  admissions/      applications, documents, status history
  finance/         fee rules, invoices, payments, pricing
alembic/           migrations (`uv run alembic revision --autogenerate -m "…"`)
seed.py            reference data (idempotent)
main.py            app factory
```

Each module keeps `models.py`; modules with endpoints add `schemas.py`, `repo.py` (queries),
`service.py` (rules) and `router.py` (HTTP only).

## Data model

```
College 1─* Major 1─* Programme (major × level) 1─* ProgrammeYear (theme)
Programme *─* Course via ProgrammeCourse (year, semester, sequence)
Course 1─* CourseUnit / CourseAssessment / CourseResource; Course *─* Course (prerequisites)
User 1─1 Student ─* Registration (per term) 1─* RegistrationItem (per course) 1─1 Result → GradeBand
Student 1─* TransferCredit (credits only, never in the GPA)
User 1─* Application 1─* ApplicationDocument / ApplicationStatusChange; Application → Student on acceptance
Student 1─* Invoice 1─* InvoiceLine (→ RegistrationItem); Invoice 1─* Payment
```

Money is integer minor units plus an ISO currency. Invoice status is derived, never stored.

## Seed data

Only LIU's own data: the 7 colleges, 12 majors and their levels (50 programmes), the full **BCPC**
curriculum (40 courses) and **BCL** curriculum (39 courses, with a catalogue description each), both
120 credits with old codes, the grading scale and the default fees (USD 200 per course, USD 500 per
complete group of 3). BCPC and BCL share five Year 1 courses (BIB 111, SFM 111, COM 111, PSY 111,
BIB 122): one course row, placed in both programmes, so 74 courses and 79 placements. Other programmes
have no courses until LIU sends their curricula. Course content beyond the description (outcomes,
units, assessments, reading list) is entered by staff and marked `awaiting_content` until then; re-seeding
never overwrites a description staff have written.

## Public endpoints

| Method | Path | |
|---|---|---|
| GET | `/healthz`, `/readyz` | liveness, database readiness |
| GET | `/v1/public/programmes` | every programme |
| GET | `/v1/public/programmes/{slug or code}` | e.g. `BCPC`: curriculum by year and semester |
| GET | `/v1/public/courses/{code}` | e.g. `CHP 213`, `chp213`: course content and where it is taught |

Not built yet (later phases of the plan): sign-in, roles and audit, the admissions flow, registration
submit, payments, Moodle, certificates.
