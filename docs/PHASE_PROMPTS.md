# JANA-NIDHI: Phase-Wise Prompts

**How to use**
1. Put `AGENTS.md` in the project root and `AUDIT.md` in `docs/`.
2. Paste ONE phase prompt at a time into the Antigravity agent. Prefer Planning mode (if available) for phases; use quick mode only for small fixes.
3. When the agent finishes, run the audit (see `AUDIT.md`), fix findings with the Fix prompt, then paste the next phase.
4. Commit after every phase and tag it (`git tag phase-0-done`).

Every prompt begins with the same instruction so the agent re-reads the rules.

---

## PHASE 0: Foundation

```
Read AGENTS.md and docs/AUDIT.md completely. Execute PHASE 0 ONLY, then stop.

GOAL: A runnable skeleton where the React frontend calls the FastAPI backend, which talks to the database.

TASKS
1. Create the repository layout from AGENTS.md section 4 (empty modules with a one-line docstring/comment), .gitignore (Python, Node, .env, *.db), README.md.
2. Backend: virtualenv instructions, requirements.txt (fastapi, uvicorn[standard], sqlalchemy, alembic, pydantic, pydantic-settings, pytest, httpx, black, ruff). Create config.py (reads env: DATABASE_URL default sqlite:///./jana_nidhi.db, CORS_ORIGINS, JWT_SECRET), db.py (engine/session that works for SQLite and MySQL), main.py with CORS and GET /health returning {"status":"ok","db":true} after a real DB ping. Initialise Alembic wired to the models Base. Add .env.example.
3. Frontend: Vite + React (JavaScript) with react-router-dom, i18next, react-i18next. Layout with header (app name "Jana-Nidhi / ಜನ-ನಿಧಿ"), a language toggle (English | ಕನ್ನಡ) that switches i18n and persists in sessionStorage, and a Home page that calls /health through api/client.js (Vite dev proxy to backend) and shows the status. Create en.json and kn.json with at least 5 keys. ESLint + Prettier.
4. Tests: backend pytest for /health; frontend: one smoke test or a documented manual check.
5. docs/PROGRESS.md with a phase checklist table; docs/audits/ and docs/phase-reports/ folders.

ACCEPTANCE
- `uvicorn app.main:app --reload` and `npm run dev` both start; the Home page shows "Backend OK".
- Toggling language changes visible text.
- `pytest` passes; `black --check`, `ruff check`, `npm run lint` clean.
- A fresh clone can run using only README steps (verify by following them).

FINISH: fill docs/audits/phase-0-audit.md, write docs/phase-reports/phase-0.md, update PROGRESS.md, then STOP.
```

---

## PHASE 1A: Database, Engine, Core API

```
Read AGENTS.md and docs/AUDIT.md completely. Execute PHASE 1A ONLY, then stop. (Phase 0 is complete.)

GOAL: Schema, seed data, deterministic rule engine and core API, with strong tests.

TASKS
1. models.py: implement every table in AGENTS.md section 5 (plus is_sample). Create the first Alembic migration; verify `alembic upgrade head` works on SQLite.
2. Attribute catalog (seed/attributes.csv), about 25 entries with bilingual questions (Kannada text should be natural and simple; mark any you are unsure about with a trailing "[verify]" in kn text so the team can review): age, gender, state, district, annual_income, category (GEN, OBC, SC, ST, OTHER), is_bpl, is_disabled, is_minority, is_widow, education_level, year_of_study, marks_percent, institution_type, course_type, occupation_sector (organised, unorganised, self_employed, farmer, unemployed, retired), employment_status, monthly_wage, land_acres, farmer_type (owner, tenant, labourer), is_entrepreneur, business_age_years, has_bank_account, family_size.
3. Personas: student, employee, senior_citizen, farmer_entrepreneur, general. persona_attributes: 5 core questions (age, gender, state, annual_income, category) for all, plus 3-5 persona-specific ones each, with display_order.
4. Sample data ONLY: 12 to 15 invented schemes prefixed "SAMPLE:" with is_sample = true, spread across personas and levels, with varied rules (single group, AND, OR groups, between, in, boolean), a few with deadlines (some past, some future, some rolling), documents, and persona weights from AGENTS.md section 6. Do NOT use real scheme names, amounts or URLs.
5. Seed loader: `python -m app.seed` loads CSVs idempotently.
6. engine/rules.py, matcher.py exactly per AGENTS.md section 6 (pure functions, no DB). Skip SAW for now: return eligible schemes sorted by annual_benefit_value desc as a placeholder.
7. Routers: GET /personas, GET /personas/{code}/questions?lang=, POST /match with Pydantic validation (unknown persona 404, wrong type or invalid enum 422).
8. Tests: unit tests for every operator incl. boundaries (income exactly at limit), UNKNOWN propagation, AND/OR groups, scheme with zero rules, state/deadline pre-filter. API tests for all three endpoints incl. invalid input. At least 8 golden-persona tests against the sample data in tests/golden/.

ACCEPTANCE
- Migration + seed run from empty DB; GET /personas returns 5 personas; questions are ordered and bilingual.
- POST /match with a partial profile returns need_info (not not_eligible) for schemes that depend on unanswered attributes.
- All tests pass; engine/ has no imports from sqlalchemy or fastapi.
- Coverage of engine/ is at least 90 percent.

FINISH: audit file, phase report, PROGRESS.md, STOP.
```

---

## PHASE 1B: Frontend MVP

```
Read AGENTS.md and docs/AUDIT.md completely. Execute PHASE 1B ONLY, then stop. (Phases 0 and 1A are complete.)

GOAL: A user can pick a persona, answer the adaptive wizard and see matching schemes, in English.

TASKS
1. Landing page: persona cards from GET /personas, large touch targets, language toggle, loading and error states.
2. Wizard: fetch questions for the persona; one question per screen; progress bar; Back; "Prefer not to say"; chips/buttons for enum and boolean; income as ranges mapped to a numeric value (document the mapping in code); number inputs with sensible min/max. Persist answers in sessionStorage.
3. Results page: POST /match; show eligible schemes as cards (name, level badge, benefit type, annual benefit, deadline, reasons list) and a separate "Need more information" section; sample-data banner when any sample scheme appears; disclaimer text.
4. All strings through i18n (en.json complete; kn.json keys present with placeholders where translation is not ready).
5. Basic responsive layout and accessible markup (labels, focus order, headings).
6. Tests: component tests for Wizard step logic (back/forward, prefer-not-to-say removes the key from answers), and a Playwright E2E for Landing -> Wizard -> Results using the running backend and sample data.

ACCEPTANCE
- Full flow works for all 5 personas against the real API.
- Refreshing mid-wizard keeps answers.
- Lint, unit and E2E tests pass; no hard-coded UI strings (grep check).

FINISH: audit file, phase report, PROGRESS.md, STOP.
```

---

## PHASE 2A: SAW, Assistant, Detail API

```
Read AGENTS.md and docs/AUDIT.md completely. Execute PHASE 2A ONLY, then stop.

GOAL: Real ranking, Eligibility Assistant and scheme detail endpoint.

TASKS
1. engine/ranking.py: SAW exactly per AGENTS.md section 6 (pure function; inject `today` for testability). Weights from persona_weights; normalise; deterministic tie-breaks.
2. engine/assistant.py: next_question selection. Wire both into POST /match (add score, next_question, not_eligible_count). Add optional `level` filter parameter.
3. GET /schemes/{id}?lang=: description, level, provider, benefit, deadline, documents (mandatory flag), apply_url, source_url, last_verified_on, is_sample. If an optional `answers` query/body is supplied via POST /schemes/{id}/explain, return per-rule PASS/FAIL/UNKNOWN with the bilingual reason text. Keep the stateless rule (no storing).
4. Tests: SAW (all equal benefits, single scheme, rolling vs dated, expired excluded, ties), assistant (most frequent, tie-break), detail endpoint, explain endpoint, and expanded golden tests verifying exact ranked order for 5 profiles.

ACCEPTANCE
- Scores are in [0,1], reproducible, and ordering matches hand-computed expectations in the golden tests (show the arithmetic in test comments).
- Answering the `next_question` moves at least one sample scheme from need_info to eligible or not_eligible in a test.
- All tests pass; engine/ still free of framework imports.

FINISH: audit file, phase report, PROGRESS.md, STOP.
```

---

## PHASE 2B: Detail Page, Filters, Kannada

```
Read AGENTS.md and docs/AUDIT.md completely. Execute PHASE 2B ONLY, then stop.

GOAL: Complete user-facing experience in both languages.

TASKS
1. Scheme detail page: description, why you match (per-rule list from the explain endpoint, with icons AND text), document checklist (checkable, state in sessionStorage), deadline, official link (opens in a new tab with rel="noopener noreferrer"), last-verified date, sample banner, disclaimer.
2. Results: filter chips (All/Central/State/Private-CSR), ranked order with score hidden from users, "Answer N more questions to unlock more schemes" that continues the wizard with next_question.
3. Print/share summary: a print-friendly view (CSS @media print) listing eligible schemes, deadlines and documents.
4. Kannada: complete kn.json for all UI strings; backend already returns _kn fields. Mark uncertain translations with "[verify]" in a docs/kn-review.md checklist for a fluent reviewer.
5. Wizard polish for elderly users: larger text option (A+ toggle), clear Back, no timeouts.
6. Tests: component tests for filters and unlock prompt; extend the Playwright E2E to cover Kannada switch, detail page and the follow-up question flow.

ACCEPTANCE
- Every screen works in English and Kannada with no missing-key warnings in the console.
- Follow-up flow visibly changes results.
- Lighthouse accessibility score >= 90 on Landing, Wizard and Results (record scores).

FINISH: audit file, phase report, PROGRESS.md, STOP.
```

---

## PHASE 3A: Admin Backend and Reminders

```
Read AGENTS.md and docs/AUDIT.md completely. Execute PHASE 3A ONLY, then stop.

GOAL: Secure admin API and a working reminder service.

TASKS
1. Auth: password hashing (bcrypt via passlib or argon2), POST /admin/login issuing short-lived JWT, dependency that protects all /admin routes, a CLI command `python -m app.create_admin` (no default password in code; read from prompt/env).
2. CRUD for schemes, eligibility_rules, documents, scheme_documents, persona links and persona_weights, with Pydantic validation: rule operator and value_json must be valid for the attribute data_type (reject `between` without a 2-item list, enum values outside enum_options, etc.).
3. Rule preview endpoint: POST /admin/rules/test with sample answers returns PASS/FAIL/UNKNOWN per rule so admins can test before publishing.
4. Reminders: POST /reminders validates email and future date; services/scheduler.py (APScheduler) runs daily, sends due email reminders through SMTP (config via env; provide a console/log backend for dev), marks sent. Idempotent: never send twice.
5. Rate-limit POST /reminders and /admin/login (simple in-memory limiter is fine for the prototype; note the limitation).
6. Tests: auth (no token, bad token, expired token), CRUD happy and invalid paths, rule validation matrix, reminder scheduling with a fake clock and fake mail backend, idempotency.

ACCEPTANCE
- No admin route is reachable without a valid token (test enumerates all routes).
- A scheme created via the API appears in /match for a matching profile with no code change.
- Passwords and JWT secret never appear in logs or responses.

FINISH: audit file, phase report, PROGRESS.md, STOP.
```

---

## PHASE 3B: Admin Frontend and Notifications

```
Read AGENTS.md and docs/AUDIT.md completely. Execute PHASE 3B ONLY, then stop.

GOAL: Admin panel the team can use to add real schemes without touching code.

TASKS
1. /admin route group with login page, token kept in memory (not localStorage), automatic logout on 401.
2. Scheme list (search, filter by level/persona/active), create/edit form for all scheme fields including English and Kannada text, deadline, rolling flag, difficulty, benefit value (with a helper explaining Rs per year conversion), documents, personas, links, last_verified_on, is_active.
3. Rule builder: grouped rules UI (AND within a group, OR between groups) with dropdowns for attribute, operator and value input adapted to data_type; bilingual reason fields; live "Test rules" panel using POST /admin/rules/test.
4. Reminder opt-in on the scheme detail page: email field + date, and browser Notification permission flow (graceful fallback when denied).
5. Tests: component tests for the rule builder (valid and invalid combinations) and an E2E: log in, create a scheme with rules, then see it in the public results for a matching profile.

ACCEPTANCE
- The E2E above passes.
- Invalid rule combinations cannot be saved from the UI and show clear messages.
- Admin pages are not linked from the public navigation.

FINISH: audit file, phase report, PROGRESS.md, STOP.
```

---

## PHASE 4: Polish and Hardening

```
Read AGENTS.md and docs/AUDIT.md completely. Execute PHASE 4 ONLY, then stop.

GOAL: Accessible, privacy-safe, performant and data-complete for the demo.

TASKS
1. Add remaining personas and tags (Women, Low-Income Families) as DATA (seed rows and optional "also applies to me" tag step), proving no code change is needed in the engine.
2. Accessibility pass: keyboard-only walkthrough, screen-reader labels, contrast, focus states, reduced-motion; optional read-aloud button using the Web Speech API with graceful fallback when no Kannada voice exists. Record axe/Lighthouse results.
3. Privacy: consent/notice banner explaining stateless matching and reminder email use; verify no answers are logged server-side (add a test that inspects logs); security headers; input size limits.
4. Performance: seed 200 sample schemes in a test and assert POST /match p95 under 500 ms on SQLite; add indexes where needed (explain what and why).
5. Error handling: friendly offline/server-error screens in both languages.
6. Documentation: docs/DATA_ENTRY_GUIDE.md (how the team converts an official scheme page into rows, with a worked example using an INVENTED scheme), docs/ADMIN_GUIDE.md.
7. Fix all open findings from earlier audits.

ACCEPTANCE
- New personas work end to end with zero engine changes.
- Performance and logging tests pass; accessibility scores recorded and >= 90.
- All previous phase audits have no open Blocker/Major items.

FINISH: audit file, phase report, PROGRESS.md, STOP.
```

---

## PHASE 5: Deploy, Document, Demo

```
Read AGENTS.md and docs/AUDIT.md completely. Execute PHASE 5 ONLY, then stop.

GOAL: Deployable, documented, demo-ready system.

TASKS
1. Docker: backend and frontend Dockerfiles, docker-compose.yml with MySQL, healthchecks, and a one-command local run as the demo backup.
2. Production config: env-based settings, CORS locked to the frontend origin, secure JWT settings, MySQL migration verified (run the full test suite against MySQL once).
3. Deployment guide docs/DEPLOY.md for backend (Render/Railway) and frontend (Vercel/Netlify) including environment variables and the order of steps. Do not hard-code any secret.
4. Demo data: a script that loads either the sample dataset or the team's verified real dataset (flag-controlled). Add a demo script document (docs/DEMO_SCRIPT.md) following: problem, student flow, senior citizen + Kannada, need-info -> eligible flow, scheme detail + reminder, admin adds scheme live, scalability close.
5. Full regression: all unit, API, golden and E2E tests; update README with architecture diagram (Mermaid) and screenshots instructions.
6. Final audit using the "Final Pre-Demo Audit" section of AUDIT.md.

ACCEPTANCE
- `docker compose up` yields a working app from a clean clone.
- Final audit has zero Blocker/Major items; Minor items are listed with owners.

FINISH: phase report with a "known limitations and future work" section, STOP.
```

---

## Utility Prompts

### Fix prompt (after an audit)
```
Read AGENTS.md. Here are the audit findings for Phase N:
<paste findings>
Fix ONLY these findings, highest severity first. For each: state root cause, change made, and the test that now proves it. Do not change anything else and do not start the next phase. Re-run the full test suite and update docs/audits/phase-N-audit.md.
```

### Resume prompt (new chat or context lost)
```
Read AGENTS.md, docs/PROGRESS.md and the latest file in docs/phase-reports/. Summarise in 10 lines: what is done, what is in progress, known issues. Run the test suite and report the result. Then wait for my instruction. Do not modify anything.
```

### Scheme-to-rules converter (for the data person)
```
Read AGENTS.md section 5 and seed/attributes.csv. I will paste the OFFICIAL eligibility text of one scheme. Produce: (1) one scheme CSV row, (2) rule rows (group_no, attribute code, operator, value_json, reason_en, reason_kn) using ONLY existing attributes, (3) document rows. If a criterion needs an attribute that does not exist, propose the new attribute instead of forcing a fit. If anything is ambiguous or missing (amount, deadline, state), list it under QUESTIONS and leave it blank. Never guess values. Keep the source URL I give you.
```
