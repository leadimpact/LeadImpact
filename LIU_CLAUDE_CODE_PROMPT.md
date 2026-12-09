# Build prompt: LeadImpact University website, web portals and LIU Learn

> **How to use:** Unzip both LIU design packages into one empty folder, so you have `design/png/` and `design/html/`. Open Claude Code there and paste everything below the line.

---

You are rebuilding the digital estate of **LeadImpact University (LIU)**, a Christian leadership and theology university headquartered in Denver, USA, with affiliate campuses in Nigeria, Uganda, Ghana and Kenya. There are **three products**, and they have **different UI patterns**. Don't mix them up.

| # | Product | Pattern | Screens |
|---|---|---|---|
| 1 | **Public website** (full redesign of the existing site) | A classic, long-form university website: header with dropdowns, full-width sections, footer. Fully responsive. **No app-style bottom tab bar.** | `S01`–`S24` desktop, `SM1`–`SM4` mobile |
| 2 | **Web portals:** admissions, course registration, payments | A responsive web app with a left sidebar on desktop, collapsing to a top bar and slide-in drawer on mobile. **No bottom tab bar.** | `P01`–`P12` desktop, `PM1`–`PM4` mobile |
| 3 | **LIU Learn:** a new e-learning portal | An app-style experience: sidebar on desktop web; **bottom tab bar on mobile and in the installable app (PWA)**. Offline-first. | `L01`–`L16` |

The main user complaint is that people can't find where to apply on mobile, because everything is hidden behind "+" accordions. Many users are rural and not tech-savvy. Every decision should favour **obviousness**. Read `design/png/LIU-00b-ux-rationale.png` first; its principles are requirements.

## 1. Source of truth
- **Study every PNG before coding.** Desktop screens are 1440px wide and mobile screens 390px wide, both rendered at 2×.
- `design/html/` holds the HTML/CSS behind each PNG. **Use it for exact values and copy**, but rebuild it as proper components; don't paste it in. If a PNG and its HTML disagree, the PNG wins.
- `LIU-00-overview.png` shows every screen grouped by product.

## 2. Shared design system (v3 — LIU's own identity)
This identity is deliberately **not** a generic university template. It is built from LIU's existing brand cues: **orange, white and dark bars**.
- **Fonts** (via `next/font`):
  - **Outfit** (600/700/800) for display headings, which are often UPPERCASE with tight tracking, plus buttons, labels and navigation;
  - **Atkinson Hyperlegible** for body text, at a minimum of 17px (designed for low-vision readers).
- **Tokens:**
  ```
  orange #F7731E (fills, bars, buttons; text on orange = #0E0F12, never white)
  orange-text #C24E0B (orange text/links/icons on white — passes WCAG AA) · orange-soft #FDEEE4 · orange-tint #FFF1E6
  black #0E0F12 (utility bar, footer) · charcoal #17191E (dark sections, sidebars) · line-on-dark #2A2C31
  ink #16181D · muted #5E6168 · line #E3DFDA · bg #F6F5F3 (warm) · white #FFFFFF
  success #1E7B4F/#E2F4EA · error #B42318/#FDECEA · whatsapp #1FAF54
  corners: square to 4–10px max (buttons 4px, cards 8–10px) · tap targets ≥ 48px (buttons 52px)
  buttons: UPPERCASE, letter-spacing .06em, weight 800
  ```
- **Signature motifs:** a 6px orange rule above footers and headings; numbered section headers (`01`, `02`… in orange beside an uppercase title); a 10px orange square before eyebrow labels; a breadcrumb "tab" that sits on the bottom edge of dark page heroes.
- The hex values are sampled by eye, so **confirm them against LIU's logo files** before launch, and keep them all in one token file.
- **Hero (S01): "word window", centred, with one call to action.** This deliberately avoids the common pattern of left-aligned text with two side-by-side buttons. It is also not the current site's overlapping coverflow slider. Everything is centred:
  - a thin "intake open" label;
  - an orange, widely letter-spaced subtitle;
  - one giant word (LEAD → TRANSFORM → IMPACT), with the slide's photo showing **through the letters** (`background-clip:text`) and a solid orange full stop;
  - one line of copy;
  - **one** orange button, "Start your application", with a small reassurance line under it.
  - A faint, darkened copy of the same photo fills the background.
  - The slides use the site's own captions: Lead / Delivering impactful content; Transform / Driving holistic learning; Impact / Creating lasting legacies.
  - A 3-part navigator along the bottom (`01 LEAD · 02 TRANSFORM · 03 IMPACT`) shows a progress bar on the active slide. The word and photo change together every 7s, with a short mask-wipe; pause on hover or focus; click a navigator item to jump; swipe on touch.
  - With `prefers-reduced-motion` or Lite mode, show a static LEAD slide.
  - The word must be real text, with `aria-label` on the section, and fall back to solid white if `background-clip:text` is unsupported. Keep it to one line: size it with `clamp()` so TRANSFORM fits at 360px.
  - S01b shows the second slide. SM1 is the mobile version.
  - **S01c is an alternative (Option B):** a light, warm-white centred hero with a black headline, one button and a tilted dark strip of slider photos scrolling slowly. Build only the option the client picks.
- **Real images:** placeholders are labelled with the current site's files (`/images/birthday.jpg`, `/images/2019/03/01/leadimpact-centre.png`, `/images/thumbs/Theo_350x420.png`, `youthm_350x420.png`, `cc3_350x420.jpg`, `Courses3_350x420.jpg`, `/images/2019/03/02/liucert690-608.jpg`, plus the slider images). Download them from the live site into `public/images/` and convert them to AVIF/WebP.
- **Country selector** (US, NG, UG, GH, KE) in the website's utility bar. It sets currency display, payment methods, campus contacts and time zones, and is remembered in `localStorage` wrapped in try/catch.
- **WhatsApp help:** `wa.me` links with a prefilled message naming the current page, on every key screen.
- **Stack:** Next.js 14+ (App Router), TypeScript (strict), Tailwind, `lucide-react` icons, Radix NavigationMenu for desktop dropdowns. One monorepo with three route groups: `(site)`, `(portal)` and `(learn)`.

## 3. Product 1: website (`/`)
**Header:**
- Black utility bar: country picker, phone, email, WhatsApp, and links to Student Login · Pay Tuition · LIU Learn · Become an Affiliate.
- Main nav: Home · The University ▾ · Admissions ▾ · Academics ▾ · Programs ▾ · Affiliates ▾ · Media ▾ · Contact. Then search and an orange **Apply now** block button that fills the full header height.
- Dropdowns follow S02–S05: columns of labelled links with one-line descriptions, plus a feature card. They open on hover and click, close on Esc, support arrow keys, and dim the page behind them.

**Mobile header:**
- Thin utility row: country picker and WhatsApp.
- Logo, an orange **Apply** button that's always visible, and a **Menu** button showing an icon plus the word "Menu".
- The menu (SM2) is a full-screen panel. It shows **all links openly, grouped under headings, with no accordions**, plus Apply, Student login, search, WhatsApp and Call.

| Route | Screen |
|---|---|
| `/` | S01: long homepage. Sections: centred word-window hero with one button; orange quick-action bar; dark course finder; 01 Welcome (with Lead/Transform/Impact); stats bar; 02 featured programs (portrait cards); 03 seven colleges (numbered list on charcoal); 04 LIU Learn (angled orange panel); 05 campuses; 06 President (black band); 07 news & events; 08 testimonial carousel; 09 why choose; 10 certified programs; black CTA and footer. SM1 on mobile |
| `/about` (+ mission, vision, statement of faith as anchors) | S06 |
| `/about/president` · `/about/board-of-regents` | S07 · S08 |
| `/admissions` (+ requirements, international, policy, FAQs) | S09 (desktop) / SM4 (mobile) |
| `/admissions/scholarships` · `/admissions/tuition` | S10 · S11 |
| `/programs` · `/programs/[slug]` | S12 · S13 (desktop) / SM3 (mobile) |
| `/academics/academic-affairs` (+ credit transfer, calendar) · `/academics/faculty` · `/academics/honorary-doctorate` | S14 · S15 · S16 |
| `/affiliates/[country]` · `/affiliates/become-an-affiliate` | S17 · S18 |
| `/learn-online` (LIU Learn marketing page) | S19 |
| `/activities` (WOBICON, conferences) · `/media/blog` (+ `[slug]`) · `/media/gallery` | S20 · S21 · S22 |
| `/contact` · `/prospective-students` | S23 · S24 |

Build any route without a design (`/media/blog/[slug]`, `/about/board-of-regents/[slug]`) from existing patterns. Put all content in typed files under `src/content/`. Use the **real data already in the designs**:
- **Tuition:** $200 per course, or $500 for 3 courses.
- **Board of Regents:** 8 members.
- **Faculty**, grouped by the 7 colleges.
- **Campuses:** Denver and Houston (US); Uyo, Port Harcourt and Makurdi (Nigeria); Kampala (Uganda); Accra (Ghana).
- **Admissions requirements, honorary doctorate types and the statement of faith.**

Placeholders — statistics, testimonials, photos, Kenya details, local-currency conversions and calendar dates — must show visibly as placeholders, and every one goes into `CHANGES_NEEDED.md`.

## 4. Product 2: web portals (`/portal`)
Build a **clickable demo with mock data** (`src/demo/`) behind a typed API layer, so a real back end can be plugged in later. Add a "Demo: sign in as…" chooser on P01 for Applicant, Student, Admissions Officer, Registrar and Bursar, and show the "Demo data" chip in the top bar.

- **Shell:** a 268px charcoal sidebar with grouped navigation, an orange active indicator and count badges. The top bar has search, a term selector, notifications and a user menu. Below 1024px the sidebar becomes a top bar with a hamburger, and the drawer is PM4.
- **Admissions:**
  - P02, application form: a 6-step stepper with autosave. Documents can be uploaded from the phone camera, and applicants can "Save & exit".
  - P03 and PM1, applicant dashboard: progress timeline, offer and accept, documents to download.
  - P04, Admissions Office review: filterable table plus a side panel; decisions are logged.
- **Course registration:**
  - P05, student dashboard.
  - P06 and PM2, registration:
    - recommended courses and electives;
    - a prerequisite lock, e.g. THE 310 requires THE 210;
    - **live pricing at $200 per course, with a 3-course bundle at $500 applied automatically and the saving shown**;
    - a local-currency estimate;
    - checks for prerequisites, balance and the credit limit.
  - P07, registration slip: printable, with a verification code.
  - P12, Registrar's overview: filters and bulk approve.
- **Payments:**
  - P08 and PM3, pay tuition: invoice, currency conversion, and payment methods by country.
  - P09, success screen and receipt.
  - P10, statement of account.
  - P11, Bursar collections: by country and by method, a recent-payments table and reconciliation status. Accountants see it read-only.
  - Payment gateways are mocked behind one `PaymentProvider` interface, with adapters stubbed for **Paystack/Flutterwave (NG, GH), M-Pesa Daraja (KE), MTN MoMo and Airtel Money (UG, GH), and Stripe/PayPal (US)**.
- **Keep the mock data consistent:** Grace Udo (LIU-NG-26-0418) registers 3 courses for $500, pays ₦750,000 at the sample rate, and that same payment appears on P09, P10, P11 and P12. Samuel Okello's offer shows on both P03 and P04.

## 5. Product 3: LIU Learn (`/learn`)
Follow L01–L16 exactly. On mobile it uses the **bottom tab bar** (Home · Courses · Downloads · Exams · Me). It must be installable as a **PWA** (Serwist or Workbox, plus a manifest), and offline behaviour must **really work in the demo**:
- **Downloads:** the service worker caches sample MP4, MP3 and PDF files from `/public/demo-media/`, recorded in IndexedDB, with a storage meter from `navigator.storage.estimate()` and a Wi-Fi-only setting.
- **Video quality:** Audio only, 240p, 480p or 720p, with 240p as the default when data saver is on.
- **Offline state:** show the offline banner. Downloaded lessons stay playable; items not downloaded are disabled.
- **Quizzes and exam answers:** stored in IndexedDB and synced through a visible queue.
- **Reading view:** text size control and "Listen to this page" (`speechSynthesis`).
- **Live class:** mocked, with the join-by-phone fallback shown.
- **Exams:**
  - a lobby countdown in local time;
  - an encrypted exam pack (Web Crypto AES-GCM) whose key is released at the start time;
  - a server-anchored timer;
  - autosave, offline continuation and auto-submit;
  - a question navigator.
- **Instructor screens:** L15 upload with automatic low-data versions; L16 exam scheduler showing local start times per country, computed with `Intl`, with a warning for night-time slots.
- **Single sign-on:** the "LIU Learn" link in the portal and on the website opens `/learn` already signed in, in the demo.

## 6. Quality bar
- Accessibility at WCAG 2.1 AA, checked with axe in CI.
- Performance on the website home page, measured on Lighthouse mobile: JavaScript under 200 KB, LCP under 2.5s, AVIF/WebP images with `sizes`.
- **Lite mode:** no hero images and no autoplay. It turns on automatically when `saveData` is set or the connection is 2G.
- `@media print` for the registration slip, receipt and certificate.
- `robots: noindex` on `/portal` and `/learn`.

## 7. Order of work
Stop after each phase and show me screenshots:
1. Tokens, fonts, website header, dropdowns, mobile menu and footer.
2. Website home (S01, SM1), then the About group (S06–S08).
3. Admissions, fees and scholarships (S09–S11, SM4); programs (S12, S13, SM3); academics (S14–S16).
4. Affiliates, LIU Learn page, activities, media, contact and prospective students (S17–S24).
5. Portal shell, sign-in, and the admissions journey (P01–P04, PM1, PM4).
6. Registration and payments (P05–P12, PM2, PM3).
7. LIU Learn (L01–L16), then an offline test with DevTools set to offline.
8. Accessibility, performance and responsive passes at 360, 390, 768, 1024 and 1440px.

## 8. Verification
Write `scripts/screenshot.ts` with Playwright. Capture every route at 1440px and at 390px, compare each with its PNG, and fix every visible difference. Add tests for:
- Apply being visible without scrolling on mobile, on every website page;
- the bundle price applying when 3 courses are selected;
- the application form resuming after a reload;
- a quiz answered offline syncing once back online;
- the exam timer surviving a reload.

## 9. Deliverables
- The repo, with `dev`, `build` and `lint` all passing.
- `README.md` with a **"How to demo"** script covering website, apply, register, pay, then LIU Learn going offline live.
- `CHANGES_NEEDED.md` listing every placeholder.
- `docs/ARCHITECTURE.md`: production back end options (custom back end vs. headless Moodle for LIU Learn), payment gateways per country, hosting with African edge delivery, and how offline exams are protected against cheating.
