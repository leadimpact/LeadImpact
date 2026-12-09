# Build prompt: LeadImpact University back end (FastAPI)

> **How to use:**
> - Create `apps/api/` inside the same project folder as the frontend, or in a separate repo next to it.
> - Put this file in its root, open Claude Code there, and say:
>   "Read LIU_BACKEND_PROMPT.md, plus ../LIU_CLAUDE_CODE_PROMPT.md, ../LIU_PROMPT_ADDENDUM_v5.md and the frontend's api/openapi.yaml. Then do phase 1 only."
> - Work phase by phase. Keep `PROGRESS.md` and commit after each phase.

---

You are building the **production back end** for LeadImpact University (LIU). LIU is a Christian leadership and theology university with headquarters in Denver (USA) and affiliate campuses in **Nigeria, Uganda, Ghana and Kenya** (Kenya to be confirmed). The Next.js frontend is already being built against a mock API. **Your API must implement the same contract** (`api/openapi.yaml`), so the frontend can switch from mock to real by changing one setting.

The back end serves:
- the **student portal** (admissions, course registration, payments, results);
- the **staff portal** (lecturers, admissions, registry, bursary, management, and the super admin / President);
- **public endpoints** for the website: certificate verification, the programme catalogue and contact forms;
- integrations with **payment gateways, Moodle (LIU Learn), Bunny Stream, email, SMS and WhatsApp**.

## 1. Stack (use these unless there's a strong reason not to; ask first)

| Concern | Choice |
|---|---|
| Language and framework | Python 3.12, **FastAPI**, Pydantic v2 |
| Database | **PostgreSQL 16**, SQLAlchemy 2 (async) and **Alembic** migrations |
| Queue and jobs | **Redis 7** plus **Arq** workers and its cron scheduler. Every external call that can fail runs as a retried job |
| Authentication | Argon2id (`argon2-cffi`); TOTP via `pyotp`; httpOnly session cookies backed by a Redis session store. **No JWTs in localStorage** |
| Single sign-on to LIU Learn | FastAPI acts as an **OpenID Connect provider** (Authlib), used by Moodle's OIDC auth plugin. Fallback: one-time login-key links |
| PDFs | WeasyPrint (receipts, registration slips, admission letters, verification letters, board report) and `qrcode` |
| HTTP client | `httpx` with timeouts and retries (tenacity) |
| Observability | `structlog` JSON logs, Sentry, Prometheus metrics at `/metrics` (internal only) |
| Quality | ruff, mypy (strict), pytest, `testcontainers` for Postgres and Redis, `schemathesis` for contract tests against the OpenAPI file |
| Packaging | Docker and docker-compose; `uv` for dependencies |

## 2. Architecture: a modular monolith

Use one deployable API with clear module boundaries:

```
app/
  core/          config, db, security, permissions, audit, money, fx, errors, pagination, outbox
  modules/
    identity/      users, students, staff, roles, permissions, sessions, 2FA, password reset, OIDC provider
    admissions/    applications, documents, decisions, offers
    academics/     colleges, programmes, courses, terms, prerequisites, registration, results, transcripts
    finance/       fee rules, invoices, payments, providers/, refunds, reconciliation, receipts, FX
    learning/      Moodle sync, media library (Bunny), LIU Learn SSO
    certificates/  issuing, numbering, QR, verification, revocation
    notifications/ email, SMS, WhatsApp, templates, preferences
    reporting/     executive dashboard, department dashboards, exports, board report
    migration/     importers for the old WordPress, Joomla and Tutor LMS data
  workers/       Arq job definitions and the cron schedule
```

Each module has `router.py` (HTTP only), `service.py` (**all business rules**), `repo.py` (database), `schemas.py` (Pydantic) and `models.py`. Routers never touch the database directly.

**Cross-module side effects** go through a **transactional outbox**: write the event in the same database transaction, and a worker delivers it. Examples:
- "payment confirmed" → enrol in Moodle, issue a receipt, send an SMS;
- "offer accepted" → issue a registration number, create the Moodle user.

This guarantees that an external outage never loses an action.

## 3. Core data model (minimum)

Keep each table tied to its module. All money is stored as **integer minor units plus an ISO currency code**, never floats.

- **Identity:** `users` (one per person) → `students` (`reg_no` unique) and `staff` (`staff_no` unique).
- **Roles:** `roles`, `permissions` and `role_permissions` (module + level: none, view, full).
- **Role assignments:** `staff_roles`, with scope (`country_codes[]`, `college_id`).
- **Security:** `sessions`, `mfa_factors`, `password_resets`, `audit_log` (append-only; revoke update and delete at the database level).
- **Admissions:** `applications`, `application_documents`, `decisions` and `offers`, with a status history table.
- **Academics:**
  - `colleges`, `programmes` (level × major), `courses` and `course_prerequisites`;
  - `terms` (registration open/close dates, credit limit);
  - `registrations` and `registration_items`;
  - `results`, `transcripts`.
- **Finance:**
  - `fee_rules` (per course, bundle rule, per term, per country overrides);
  - `invoices` and `invoice_lines`;
  - `payments`, with unique (`provider`, `provider_ref`);
  - `payment_attempts`, `refunds` (needs a second approver), `fx_rates` (snapshot per invoice);
  - `receipts` (sequential numbers per year: `RCT-{YY}-{NNNNN}`);
  - `reconciliation_runs`.
- **Learning:** `moodle_users`, `moodle_course_map` (course code ↔ Moodle course id), `media_items` (Bunny video GUID, status, renditions, MP3 key).
- **Certificates:** `certificates` (`cert_no` unique, status valid or revoked, issued_at), `verification_checks` (logged).
- **Infrastructure:** `outbox_events`, `notifications`, `idempotency_keys`.

## 4. Identity, sign-in and permissions

Implement exactly what `LIU_PROMPT_ADDENDUM_v5.md` sections 3 and 4 describe. In short:

- **Separate sign-ins:**
  - students: `POST /v1/auth/student/sign-in` with the registration number;
  - applicants: email or phone;
  - staff: `POST /v1/auth/staff/sign-in` with staff number or email, then `POST /v1/auth/staff/mfa`.
- **Registration and staff numbers:**
  - Normalise the registration number: uppercase, and dashes optional.
  - Format `LIU-{CC}-{YY}-{NNNN}`, with numbering per country per year generated inside a transaction.
  - Staff numbers: `LIU-STF-{NNNN}`.
- **Two-step verification is required** for Super admin, Registrar, Admissions, Bursar, Accountant and Country coordinator.
- **Failed sign-ins:** lock for 15 minutes after 5 failures, rate-limit by IP, and give neutral error messages that don't say which part was wrong.
- **Permission checks on every route:** use a FastAPI dependency `require(module, level)`. **Scope filtering** applies inside services, for example an admissions officer for NG and UG only gets NG and UG applications.
  - Write tests proving each role gets 403 on everything outside its permissions.
- **Separation of duties:**
  - Nobody can edit their own roles.
  - Refunds need two different approvers.
  - At least two active super admins must always exist; enforce this when removing roles.
- **Audit:**
  - Log every write, every export, every role change, every sign-in and every failed sign-in, with who, what, when, IP and before/after values for changed fields.
  - Mask personal data in logs.

## 5. Admissions to student

**Application flow:**
- Statuses: draft → submitted → under review → interview (optional) → decision (admitted, rejected or waitlisted) → offer → accepted or declined.
- Fields are exactly those of the current LIU form (addendum section 6).
- Uploads: PDF or image, at most 10 MB each, virus-scanned (ClamAV container), stored privately.

**When an applicant accepts their offer:**
- **Issue the registration number** and attach it to the same user. Their email and phone still work for password recovery.
- **Create the first invoice** if the programme bills on acceptance; otherwise wait for course registration.
- Emit `offer.accepted` to the outbox. That triggers the Moodle user creation and a welcome SMS/WhatsApp message with the registration number.

**Admissions office:** list, filter, assign reviewer, decide, and send templated letters as PDFs. Each decision records who made it and why.

## 6. Course registration and pricing

- **Prices live in `fee_rules`, never in code.**
  - Default: **USD 200 per course**.
  - **Bundle: each complete group of 3 courses in one term costs USD 500.** Courses beyond a group of 3 are charged at the per-course price (4 courses = 500 + 200).
  - Rules can be overridden per country and per term.
  - Put this rule in a dedicated pricing service and unit-test the edge cases.
- **Checks before submitting:** prerequisites, the credit limit (default 15 per term), no outstanding balance (configurable), and that registration is open.
- **On submit:**
  - create or adjust the invoice;
  - if the term requires it, the registration waits for Registrar approval;
  - produce a printable slip with a verification code;
  - emit `registration.submitted`.
- **Enrolment in Moodle depends on payment status:**
  - a configurable rule decides when (paid in full, or first instalment paid);
  - unpaid enrolments are **suspended**, not deleted, after a grace period.

## 7. Payments: multi-country, one interface

### Gateway choice (verify current coverage before signing contracts)

- **Paystack** operates in Nigeria, Ghana, Kenya, South Africa, Rwanda and Côte d'Ivoire. It **does not cover Uganda**, and needs a **local registered business and bank account per country**.
- **Flutterwave** lists card plus mobile money for **Uganda (UGX)**, M-Pesa for **Kenya (KES)**, Ghana mobile money (GHS), and Nigerian cards, transfer and USSD (NGN).
- For **US and international cards in USD**, use **Stripe**, through the US entity.

**Default routing,** configurable per country in the database:

| Country | Currency | Primary | Fallback |
|---|---|---|---|
| Nigeria | NGN | Paystack (cards, transfer, USSD) | Flutterwave |
| Ghana | GHS | Paystack (cards, MoMo) | Flutterwave |
| Kenya | KES | Flutterwave (M-Pesa, cards) | Paystack, if LIU has a Kenyan entity |
| Uganda | UGX | **Flutterwave** (MTN / Airtel mobile money, cards) | None. Manual bank transfer |
| USA / anywhere | USD | **Stripe** (cards) | PayPal (optional, phase 2) |
| Any | Any | **Manual bank transfer**: upload proof, Bursar confirms | — |

**Decision for LIU (blocks go-live):** which **legal entity** collects money in each country? It could be the US headquarters for everything, or each affiliate collecting locally and remitting. That decides which merchant accounts to open, where settlement lands, and the tax treatment. Record the answer in `docs/PAYMENTS.md`.

### Implementation

1. **One interface:**
   ```python
   class PaymentProvider(Protocol):
       async def create_checkout(self, invoice, amount_minor, currency, customer, idempotency_key) -> CheckoutSession
       async def verify(self, provider_ref) -> ProviderPaymentStatus
       async def refund(self, provider_ref, amount_minor) -> RefundResult
       def verify_webhook(self, raw_body: bytes, headers) -> WebhookEvent
   ```
   Write adapters for Paystack, Flutterwave and Stripe, plus a `ManualBankTransfer` adapter and a `FakeProvider` for tests and demos.
2. **Invoices are in USD.** At checkout, convert to local currency using an **FX rate snapshot** stored on the payment attempt.
   - The rate source is configurable, with a manual override by the Bursar.
   - The rate is locked for 30 minutes and is shown to the student exactly as in P08.
   - **Store both amounts:** the USD equivalent and the local amount.
3. **Webhooks:** `POST /v1/webhooks/{provider}`.
   - Verify the signature using each provider's documented method, over the **raw body**.
   - Then always **re-verify by calling the provider's verify API** before marking anything paid. **Never trust the redirect page.**
   - Store the raw event.
   - Process idempotently: unique (`provider`, `provider_ref`) and an event-id dedupe table.
   - Return 200 quickly, and do the work in a job.
4. **Allocation:**
   - A payment is allocated to invoice lines.
   - Partial payments and instalments are supported, controlled by a per-term setting.
   - The invoice status (unpaid, part-paid or paid) is derived, never set by hand.
5. **Refunds:** requested by the Bursar, approved by a second finance user, executed through the provider, and recorded with a reason.
6. **Reconciliation:**
   - A nightly job pulls each provider's transactions and settlements for the previous day.
   - It matches them to payments and flags mismatches: missing locally, missing at the provider, or a different amount.
   - The result feeds the "Reconciled 99.1%" figure and the review list on P11.
7. **Receipts:** a sequential number, a PDF with a QR code to `/verify/receipt/{no}`, emailed and SMSed automatically.
8. **Testing:** use every provider's sandbox. Write contract tests with recorded webhook payloads, and a full flow test: register 3 courses → USD 500 → pay in NGN → receipt → Moodle enrolment job queued.

## 8. LIU Learn: Moodle integration (phase 1)

LIU Learn phase 1 is a **self-hosted Moodle**, themed in LIU's colours, on its own server. Students use the Moodle web interface and the free Moodle mobile app for offline study. The back end connects to it through Moodle's REST web services:

- **Setup:**
  - Enable web services and the REST protocol.
  - Create a dedicated **service user and token** with only the functions listed below.
  - Store the token in secrets; it must never reach the frontend.
- **`MoodleClient`** (async httpx). It calls `/webservice/rest/server.php` with `wstoken`, `wsfunction` and `moodlewsrestformat=json`, and handles Moodle's error payloads. HTTP status is 200 even on errors, so check the body for `exception`.
- **Functions used:**

| Purpose | Function |
|---|---|
| Find a user | `core_user_get_users_by_field` |
| Create or update a user | `core_user_create_users`, `core_user_update_users` |
| Find courses | `core_course_get_courses_by_field` |
| Enrol, suspend or unenrol | `enrol_manual_enrol_users` (use the suspend flag), `enrol_manual_unenrol_users` |
| Pull grades | `gradereport_user_get_grade_items` |
| Pull completion | `core_completion_get_course_completion_status` |

- **Sync jobs,** all retried with backoff, and always checking what already exists before changing anything, so a retry never duplicates or overwrites data:
  - `offer.accepted` → create the Moodle user;
  - payment rule met → enrol;
  - grace period expired → suspend;
  - nightly → pull grades and completion into `results` (marked "provisional" until the Registrar publishes them).
- **Course mapping:** `moodle_course_map` links LIU course codes to Moodle course IDs, editable by the Registrar.
- **Single sign-on:**
  - FastAPI is the OpenID Connect provider; Moodle uses an OIDC authentication plugin.
  - The "LIU Learn" button calls `GET /v1/learn/launch`, which redirects to Moodle and signs the user in automatically.
  - Students sign in to Moodle with the same identity, and the registration number is the Moodle username.
  - Verify that the chosen plugin supports the installed Moodle version.
- **Feature flag:** `LEARN_PROVIDER=moodle|custom`, so a future custom LIU Learn front end can replace the Moodle UI without changing the portal.

## 9. Video: Bunny Stream

**Lecturer uploads:**
1. A lecturer uploads in the staff portal ("Upload study content", P13).
2. The API creates the video in the Bunny library and returns a **pre-signed TUS upload** to the browser, so large files never pass through our server.
3. The browser uploads directly to Bunny.

**Library settings:** enable **MP4 Fallback** in the library's encoding settings **before** any uploads. Only videos uploaded after enabling it get MP4 files. These MP4s (`play_240p.mp4`, `play_360p.mp4` …, served from the pull zone) are the **offline download** files.

**Webhooks:** Bunny sends `VideoLibraryId`, `VideoGuid` and `Status`.
- **Verify the signature:** HMAC-SHA256 over the **raw body**, using the library's read-only API key as the secret, compared in constant time with `X-BunnyStream-Signature`. The headers `X-BunnyStream-Signature-Version: v1` and `X-BunnyStream-Signature-Algorithm: hmac-sha256` must also be present.
- **Status codes:** 3 = finished, 4 = first resolution ready (already playable), 5 = failed.
- On status 3, a worker:
  - downloads the lowest MP4;
  - creates a **mono MP3 at about 48 kbps** with ffmpeg, for the audio-only version;
  - stores it in Bunny Storage, or Cloudflare R2;
  - updates the media item.

**Playback security:**
- Turn on **embed token authentication** for iframe playback and **CDN token authentication** for direct MP4/HLS URLs.
- Generate tokens server-side with a short expiry, following Bunny's token-authentication docs exactly.
- Restrict allowed domains to LIU's site, Moodle and the app.

**Getting videos into Moodle:** Moodle's standard web services **cannot create course activities**. In phase 1 the API produces a ready-to-paste **embed snippet** (iframe with token) and an MP4/MP3 download link for the lecturer to add in Moodle. Write `docs/MOODLE_MEDIA.md` describing the option of a small Moodle local plugin to automate this later. Don't build the plugin unless asked.

**Public videos** (sermons, promotions, WOBICON) stay on LIU's **YouTube** channel. The CMS stores only their YouTube IDs.

## 10. Certificates

- **Issuing:** issued by the Registrar after results are published. Numbering is `LIU-CERT-{YYYY}-{NNNNN}`. The PDF includes a QR code to `${SITE_URL}/verify/{cert_no}`.
- **Public verification endpoint:** `GET /v1/public/certificates/verify?cert_no=&surname=`.
  - Rate-limited.
  - Every check is logged.
  - Returns **only**: valid or revoked, plus graduate name, award, college, campus and date when there's a match.
  - On no match, return a generic "no match". Never return partial data.
- **Revocation:** needs a reason and a second approver.
- **Importer:** loads certificates from the old system first. Go-live is blocked until this import is done.

## 11. Notifications

- **Channels:** email, SMS and WhatsApp, each behind an interface:
  - email via Resend, Postmark or Amazon SES;
  - SMS via Africa's Talking (NG, KE, UG, GH), with Twilio as fallback;
  - WhatsApp via the Meta WhatsApp Business Cloud API, using approved templates.
- **Templates:** stored in the database with variables, in English for now; make them translatable.
- **Events:**
  - application received or decided;
  - offer letter;
  - registration number issued;
  - invoice created;
  - payment received, with receipt;
  - payment overdue (reminders on days 3, 7 and 14);
  - registration approved;
  - exam scheduled (with **local time** per country);
  - certificate issued.
- **Preferences:** students choose channels. Critical messages (receipts, security) always go out.

## 12. Reporting: executive dashboard (P15)

- Aggregates come from **materialised views refreshed every 15 minutes** by a cron job, never from live heavy queries:
  - students by country;
  - admissions funnel;
  - collections by month and country;
  - outstanding fees;
  - pass rates by college;
  - LIU Learn activity (from Moodle's nightly pull);
  - content completeness per course.
- **"Needs attention" rules,** configurable thresholds:
  - collections below target;
  - applications waiting more than 7 days;
  - courses missing this week's content;
  - failed sync jobs.
- **Exports:** CSV/XLSX and the **board report PDF** are generated as background jobs. Downloads are watermarked with the staff number and logged.
- **Department dashboards** reuse the same views, filtered by the viewer's scope.

## 13. Migration from the old systems

The old systems are:
- a Joomla website, whose admission form uses BreezingForms;
- a WordPress portal (certificate verification);
- WordPress with Tutor LMS (courses).

Importers read **CSV exports**. They can be re-run safely, offer `--dry-run`, and write a conflicts report:

1. **Certificates** (blocks go-live).
2. **Users and students:** match on email; never merge automatically when there's a conflict.
   - If WordPress password hashes (phpass) are exported, verify them once at first sign-in with `passlib`, then re-hash to Argon2id.
   - Otherwise send "set your password" links.
3. **Past applications,** if exported from BreezingForms, and **enrolment history** from Tutor LMS.

## 14. API conventions

- Versioned under `/v1`.
- JSON in `snake_case`. Errors use **RFC 9457 problem+json**, with a machine-readable `code`.
- Cursor pagination. Timestamps in ISO 8601 UTC; the client localises them.
- Money as `{ "amount_minor": 50000, "currency": "USD" }`.
- An `Idempotency-Key` header is **required** on payment, refund, registration-submit and application-submit requests.
- `GET /healthz` (liveness) and `GET /readyz` (database, Redis and queue). `/metrics` stays internal.
- **CORS:** only the frontend origins from environment settings.
- The OpenAPI file is generated from code. **CI fails if it drifts** from the frontend's `api/openapi.yaml` contract.

## 15. Security and data protection

- Follow OWASP ASVS level 2 as the checklist.
- All secrets come from environment variables or a secrets file never committed. Provide `.env.example`.
- Encrypt highly sensitive fields at the application level (date of birth, ID document references); documents go in private object storage behind short-lived signed URLs.
- Security headers come from the reverse proxy. TLS everywhere; HSTS.
- **Rate limits** (Redis): sign-in, password reset, certificate verification, webhooks (per provider IP list where available) and public forms.
- **Backups:**
  - nightly `pg_dump`, plus continuous WAL archiving (pgBackRest or WAL-G) to Cloudflare R2, encrypted;
  - 30-day retention;
  - a monthly **restore test** script.
- **Data protection:** students are in Nigeria, Ghana, Kenya, Uganda and the US, each with its own data-protection law. Write `docs/DATA_PROTECTION.md` listing what personal data is stored, where, why and for how long, so LIU's lawyer can review it. **Don't assume compliance.**

## 16. Infrastructure and deployment

- **Servers:** two Linux VPSs, Ubuntu 24.04 LTS, on Hetzner or DigitalOcean. **Keep it provider-agnostic: Docker only, no provider-specific services required.**
  - **App server** (start with 4 vCPU / 8 GB): Caddy (automatic TLS, reverse proxy), `api` (gunicorn + uvicorn workers), `worker`, `scheduler`, PostgreSQL 16 and Redis 7, all in `docker-compose.prod.yml`. Use managed Postgres instead if the budget allows (optional).
  - **Learning server** (start with 4 vCPU / 8 GB): Moodle (PHP-FPM + nginx), its own database, Redis cache and cron. Provide `infra/moodle/` with a compose file and an LIU theme placeholder.
- **Edge:** Cloudflare in front of both, with the proxy on, caching static content and DDoS protection. The public website frontend can be hosted on Cloudflare too, so it stays up if a VPS is down.
- **Hardening:** a server setup script (`infra/provision.sh`) that:
  - creates a non-root user;
  - allows SSH keys only;
  - enables UFW, opening only 22/80/443, and 22 only from an allowlist;
  - turns on unattended security upgrades;
  - installs fail2ban and Docker.
- **CI/CD** with GitHub Actions:
  - lint → type-check → tests → build image → push to the GitHub container registry;
  - deploy over SSH with `docker compose pull && docker compose up -d`;
  - run Alembic migrations as a separate step **before** switching traffic.
  - Keep a **staging** environment that mirrors production.
- **Monitoring:** Sentry, uptime checks on `/readyz` and Moodle (Better Stack or UptimeRobot), disk and memory alerts, and alerts for failed jobs and webhook errors.
- **Runbooks** in `docs/RUNBOOK.md`:
  - restore from backup;
  - rotate secrets;
  - payment webhook outage;
  - Moodle down during exams;
  - scale up the Moodle server before exam week.

## 17. Order of work (stop after each phase and report)

1. Repo skeleton, Docker, config, database, Alembic, logging, health checks, CI, and **identity + permissions + audit** (including tests that each role gets 403 outside its permissions).
2. Academics catalogue (real majors and levels), terms, and the **pricing service** with exhaustive tests.
3. Admissions flow, document storage, decisions and offers, and registration-number issuing.
4. Course registration, invoices and FX.
5. **Payments:** the `FakeProvider` first, then Paystack, Flutterwave and Stripe in sandbox, plus manual transfer, webhooks, receipts, refunds and reconciliation.
6. Notifications: email first, then SMS and WhatsApp.
7. Moodle client, sync jobs and OIDC single sign-on (against a local Moodle in Docker).
8. Bunny Stream: uploads, webhooks, MP3 job and signed playback.
9. Certificates and public verification; importers.
10. Reporting views, the executive dashboard API, exports and the board report.
11. Infrastructure: provisioning, production compose, backups, monitoring and runbooks. Deploy to staging and run the full test suite.

## 18. Deliverables

- The repo, with `make dev` (everything local in Docker, including Moodle and a fake payment provider), `make test` and `make lint` all passing.
- `README.md`, `.env.example`, and the docs listed above: `PAYMENTS.md`, `MOODLE_MEDIA.md`, `DATA_PROTECTION.md` and `RUNBOOK.md`.
- `docs/DECISIONS_NEEDED.md` listing everything LIU must confirm:
  - the collecting entity per country and which merchant accounts to open;
  - the FX source and refund policy;
  - instalment rules;
  - Kenya;
  - the new domain;
  - email, SMS and WhatsApp sender IDs;
  - the retention periods for personal data.
