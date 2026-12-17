# Phase 1B Report: Landing, Wizard & Basic Results UI

## What Was Built
- **API Client & Vite Proxy (`frontend/vite.config.js`, `frontend/src/api/client.js`)**:
  - Proxied `/personas`, `/match`, `/schemes`, and `/health` to `http://127.0.0.1:8000`.
  - Added `getPersonas`, `getPersonaQuestions`, and `postMatch`.
- **Components (`frontend/src/components/`)**:
  - `PersonaCard.jsx`: Touch-friendly (`>= 72px` height) persona card with English + Kannada labels.
  - `QuestionStep.jsx`: Supports `boolean` chips, `enum` chips, numeric inputs, and documented `annual_income` range chips (mapped to bracket upper bounds).
  - `SchemeCard.jsx`, `StatusBadge.jsx`, `Banner.jsx`.
- **Pages (`frontend/src/pages/`)**:
  - `Landing.jsx`: Loads `GET /personas`, shows loading skeletons, error+retry, and empty state.
  - `Wizard.jsx`: One question per screen, progress bar (`Question X of Y`), Back/Next, `"Prefer not to say"` (omits key from `answers`), and `sessionStorage` persistence (`jn_wizard_${code}`).
  - `Results.jsx`: Calls `POST /match`, displays sample-data banner (`is_sample`), official-eligibility disclaimer, eligible `SchemeCard`s with reasons, and collapsible `"Need more information"` section.
  - `SchemeDetail.jsx`: Placeholder detail view with disclaimer banner.
- **Styles & Tests**:
  - `src/styles/index.css`: Mobile-first 360px layout, >= 18px base font, >= 48px tap targets, visible focus rings, zero horizontal overflow.
  - `tests/wizard.test.jsx`, `tests/results.test.jsx`, `tests/smoke.test.mjs`, and `e2e/citizen-flow.spec.js`.

## How to Run
1. Start backend from `backend/`: `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload`
2. Start frontend from `frontend/`: `npm run dev`
3. Run tests from `frontend/`: `npm test` (Vitest) and `npm run test:e2e` (Playwright, with backend + frontend running).

## Test Results
- `npm run lint`: **Passed** (0 errors).
- `npm run format:check`: **Passed**.
- `npm test` (`vitest run`): **5 passed** across 3 files (`smoke.test.mjs`, `wizard.test.jsx`, `results.test.jsx`).
- `npx playwright test` (`e2e/citizen-flow.spec.js` against live backend + Vite): **1 passed** (verified 360px viewport, no horizontal overflow, mid-wizard reload persistence, and Results banners).

## Known Issues & Deviations
- None.
