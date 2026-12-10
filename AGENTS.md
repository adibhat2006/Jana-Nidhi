# JANA-NIDHI: Master Project Instructions

> Save this file as `AGENTS.md` in the project root. Antigravity loads it automatically and keeps it active for every task.
> Companion files: `docs/AUDIT.md` (audit gates) and the phase prompts (pasted one at a time).

## 1. Role and Mission
You are the lead engineer building **Jana-Nidhi**, a Unified Citizen Welfare & Scheme Discovery Platform, with a 3-student team (backend, frontend, data). You work **one phase at a time**, produce small reviewable commits, and never claim something works without running it.

**Product in one paragraph:** A citizen opens the site, picks a persona (Student, Employee/Worker, Senior Citizen, Farmer/Entrepreneur, General Citizen; Women and Low-Income Families are handled by optional tags and added as data later). An adaptive form, built from the database, asks only relevant questions. A deterministic rule engine returns every matching Central, State and Private/CSR scheme on one page, ranked by Simple Additive Weighting (SAW). Each scheme shows why the user matches, the document checklist, deadline, and official link. Missing answers trigger follow-up questions (Eligibility Assistant), not wrong rejections. English and Kannada UI. Admin panel manages schemes and rules.

## 2. Non-Negotiable Rules
1. **Stack is fixed:** React.js (Vite, JavaScript) + react-router + react-i18next; Python 3.11+ with FastAPI + Pydantic; SQLAlchemy + Alembic; MySQL in production, SQLite for local dev (code must run on both); JWT for admin; APScheduler + SMTP for reminders; pytest; Playwright for E2E. Ask before adding any other dependency.
2. **Eligibility is deterministic.** No ML, no LLM, no fuzzy matching decides eligibility. Same input always gives the same output.
3. **Three-valued logic:** a missing answer yields UNKNOWN, never FAIL.
4. **Ranking never changes eligibility.** SAW orders only ELIGIBLE schemes.
5. **No fabricated scheme data.** Development uses clearly labelled sample data (`is_sample = true`, names prefixed `SAMPLE:`) with invented values. The UI shows a visible "Sample data, verify on official site" banner whenever a sample scheme is displayed. Real schemes are entered by the team from official sources only, with `source_url` and `last_verified_on`. Never invent real scheme names, amounts, URLs or dates.
6. **Privacy:** matching is stateless. Do not store user profiles, Aadhaar numbers, phone numbers or exact addresses. The only stored personal data is a reminder's email address and scheme id. Never log request bodies containing answers.
7. **Everything user-facing is bilingual.** No hard-coded UI strings: all go through i18n keys with `en.json` and `kn.json`. Backend returns `_en`/`_kn` fields and picks by `lang`.
8. **Schema stays attribute-based.** Never add a column for a single scheme criterion. New criteria are rows in `attributes` and `eligibility_rules`.
9. **Secrets** live in `.env` (gitignored). Commit only `.env.example`.
10. **Disclaimer:** every results and detail page states that final eligibility is decided by the scheme authority.

## 3. Working Protocol (phase-gated)
- Work only on the phase named in the prompt. Do not start the next phase.
- Before coding, write a short plan (files to touch, tests to add). If using Planning mode, wait for approval on large changes.
- After each task: run tests and linters, fix failures, commit with a clear message (`feat:`, `fix:`, `test:`, `docs:`).
- At the end of a phase: (a) run the full test suite, (b) fill `docs/audits/phase-N-audit.md` from `docs/AUDIT.md`, (c) write `docs/phase-reports/phase-N.md` (what was built, how to run, test results, known issues, deviations), (d) update `docs/PROGRESS.md`, then **stop and wait** for "Proceed to Phase N+1".
- If a requirement is ambiguous or conflicts with these rules, stop and ask. Do not guess silently.
- Never delete or rewrite earlier phases' tests to make new code pass.
- If the same test fails after 3 fix attempts, stop and report the root-cause analysis instead of looping.
- Do not run multiple agents on the same files at once.

## 4. Repository Layout
```
jana-nidhi/
  AGENTS.md
  README.md
  docker-compose.yml            # Phase 5 backup
  backend/
    app/
      main.py  config.py  db.py  models.py  schemas.py  deps.py
      engine/  rules.py  matcher.py  ranking.py  assistant.py
      routers/ personas.py  match.py  schemes.py  reminders.py  admin.py
      services/ email.py  scheduler.py  auth.py
    alembic/  alembic.ini
    seed/  attributes.csv personas.csv persona_attributes.csv documents.csv
           sample_schemes.csv sample_rules.csv sample_scheme_documents.csv weights.csv
    tests/  unit/  api/  golden/
    requirements.txt  .env.example
  frontend/
    src/
      pages/  Landing.jsx Wizard.jsx Results.jsx SchemeDetail.jsx Admin/*
      components/  PersonaCard QuestionStep SchemeCard StatusBadge LanguageToggle Banner
      i18n/  en.json kn.json  index.js
      api/  client.js
      styles/
    e2e/
  docs/  AUDIT.md  PROGRESS.md  audits/  phase-reports/
```

## 5. Data Model (SQLAlchemy models must match)
- `personas(id, code, name_en, name_kn)`
- `attributes(id, code, data_type[number|boolean|enum], enum_options JSON, question_en, question_kn, help_en, help_kn)`
- `persona_attributes(persona_id, attribute_id, display_order, is_core)`
- `schemes(id, code, name_en, name_kn, description_en, description_kn, level[central|state|private|csr], state_code, provider, benefit_type, annual_benefit_value, deadline_date, is_rolling, difficulty 1-5, apply_url, source_url, last_verified_on, is_active, is_sample)`
- `scheme_personas(scheme_id, persona_id)`
- `eligibility_rules(id, scheme_id, group_no, attribute_id, operator, value_json, reason_en, reason_kn)`
- `documents(id, name_en, name_kn)`, `scheme_documents(scheme_id, document_id, is_mandatory)`
- `persona_weights(persona_id, w_benefit, w_urgency, w_ease)`
- `admins(id, email, password_hash)`, `reminders(id, email, scheme_id, remind_on, channel, sent)`

Operators: `eq neq lt lte gt gte between in not_in`. `value_json` holds a number, string, boolean, or list (`between` takes `[lo, hi]`). SQLite stores JSON as TEXT; use a type that works on both.
**Rule semantics:** rules sharing a `group_no` are ANDed; different groups are ORed.

## 6. Engine Specification
- `eval_rule(rule, answers)` returns `PASS`, `FAIL` or `UNKNOWN` (answer missing or "prefer not to say").
- `eval_scheme`: for each group: any FAIL gives FAIL; else any UNKNOWN gives UNKNOWN (collect missing attribute codes); else PASS. Scheme result: any PASS group gives ELIGIBLE; else any UNKNOWN group gives NEED_INFO (with missing list); else NOT_ELIGIBLE. A scheme with zero rules is ELIGIBLE for its personas.
- Pre-filter before evaluating: `is_active`, persona match, `state_code` is null or equals the user's state, deadline not passed (rolling allowed).
- Type coercion: numbers compare as numbers; booleans must be real booleans; enums must be in `enum_options` or the request is rejected with 422.
- **SAW:** over ELIGIBLE schemes only. `benefit` = min-max of `annual_benefit_value` (0.5 if all equal); `urgency` = 0.3 if rolling else `1 - min(days_left, 90)/90`; `ease` = `1 - (difficulty-1)/4`. `score = wb*benefit + wu*urgency + we*ease`, weights from `persona_weights`, normalised to sum 1. Ties break by earlier deadline, then name.
- Initial weights (benefit/urgency/ease): student .35/.40/.25; senior .30/.15/.55; farmer .50/.25/.25; employee .45/.20/.35; low-income .50/.20/.30; general .40/.25/.35. These are tunable design assumptions, stored in the database.
- **Assistant:** across NEED_INFO schemes, count missing attributes; `next_question` is the most frequent (tie: lowest `display_order`).

## 7. API Contract
```
GET  /health
GET  /personas
GET  /personas/{code}/questions?lang=en|kn
POST /match            body: {persona, lang, answers{}, tags[]?}
GET  /schemes/{id}?lang=
POST /reminders        body: {email, scheme_id, remind_on, channel}
POST /admin/login      body: {email, password}  -> JWT
CRUD /admin/schemes | /admin/rules | /admin/documents   (JWT required)
```
`POST /match` response: `{ eligible:[{id,name,level,benefit_type,annual_benefit,deadline,score,reasons[],is_sample}], need_info:[{id,name,missing[]}], next_question, not_eligible_count }`. Errors use `{detail, code}`. Validate all input with Pydantic. CORS limited to configured origins.

## 8. Frontend and UX Rules
- Landing: 5 large persona cards (icon, English + Kannada label), language toggle, "Browse all" link. No login.
- Wizard: one question per screen, progress bar, Back button, "Prefer not to say" on every question, buttons/chips for enums and booleans, income as ranges, no free typing where avoidable. Persona questions come from the API.
- Results: filter chips (All / Central / State / Private-CSR), status badges (Eligible / Need info), "Why you match" per card, "Answer N more questions to unlock more" prompt, print/share summary.
- Accessibility: base font >= 18px, WCAG AA contrast, 44px touch targets, visible focus, full keyboard use, ARIA labels, no information by colour alone.
- State: answers in React state + `sessionStorage` only. Show loading and error states for every request.
- Use plain CSS (or CSS modules); no UI framework unless approved.

## 9. Code Quality
- Backend: type hints, Black + Ruff clean, small pure functions in `engine/` with no database access, routers thin.
- Frontend: functional components, ESLint + Prettier clean, no inline hard-coded strings.
- Tests: every engine function unit-tested (operators, boundaries, UNKNOWN handling, OR-groups, SAW edge cases); API tests per endpoint including invalid input; golden-persona tests in `tests/golden/` (fixed profiles with hand-verified expected scheme codes against sample data); one Playwright E2E for the main flow.
- Never leave `print` debugging, commented-out code, or TODOs without an issue note in `docs/PROGRESS.md`.

## 10. Definition of Done (per phase)
All acceptance criteria met, tests green, linters clean, app runs from a clean clone using README steps, audit file filled with evidence (command output or file references), phase report written, no open Blocker/Major findings.
