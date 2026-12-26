# Phase 7A Report — Assistant Relevance, Need-Info Grouping, Tie-Breaking & Score Hiding

## 1. What Was Built

### 1.1 Eligibility Assistant Relevance (`backend/app/engine/assistant.py`, `frontend/src/pages/Results.jsx`)
- **Persona-first selection**: Updated `select_next_question` in `backend/app/engine/assistant.py` to sort missing attributes by `(0 if code in order_map else 1, -counts[code], order_map.get(code, 999999), code)`, ensuring attributes in the user's persona question list are always asked before attributes from other personas' schemes.
- **Session prompt cap & Skip**: Updated `frontend/src/pages/Results.jsx` to track follow-up assistant prompts in `sessionStorage` (`jn_assistant_${code}` storing `{ count, skipped }`), cap follow-up prompts at `MAX_ASSISTANT_PROMPTS = 3` per session, and provide a **Skip** button (`data-testid="assistant-skip"`) that stops further follow-up prompts for that session.

### 1.2 `NEED_INFO` Two-Group Display (`backend/app/engine/matcher.py`, `backend/app/schemas.py`, `backend/app/routers/match.py`, `frontend/src/pages/Results.jsx`)
- **Backend**: Added `personas: list[str]` to `NeedInfoSchemeResult` (`matcher.py`) and `NeedInfoSchemeOut` (`schemas.py`), populated in `match_schemes` and returned by `POST /match`.
- **Frontend**: Split `needInfo` schemes in `Results.jsx` into two sections:
  - **Need one more detail** (`data-testid="primary-need-info"`, open by default): schemes whose `personas` includes the user's selected persona OR that are missing exactly 1 attribute.
  - **More schemes you could check** (`data-testid="secondary-need-info"`, collapsed `<details>` by default): remaining `need_info` schemes.

### 1.3 Deterministic Tie-Breaking & UI Score Hiding (`backend/app/engine/ranking.py`, `backend/app/engine/matcher.py`, `frontend/src/components/SchemeCard.jsx`)
- **Tie-breaking**: Added `user_persona: str | None = None` to `rank_schemes` in `backend/app/engine/ranking.py` (passed from `match_schemes` in `matcher.py`). When `score` ties, schemes are sorted by `(0 if (user_persona and user_persona in r.personas) else 1, _level_order.get(r.level, 4), r.name)` (user's persona first, state-level before central, then name).
- **Score hiding**: Removed numeric `score-badge` and `score-breakdown` rendering from `frontend/src/components/SchemeCard.jsx` while keeping `score` and `score_breakdown` intact in the `POST /match` API response.

### 1.4 Multilingual Keys (`frontend/src/i18n/{en,kn,hi}.json`)
- Added `results.assistantSkip`, `results.needOneMoreHeading`, and `results.moreSchemesHeading` across `en.json`, `kn.json`, and `hi.json` with full key parity.

### 1.5 Tests Added/Updated
- `backend/tests/conftest.py` & `backend/tests/golden/test_phase7a.py`: Added `real_client` fixture and golden tests verifying:
  - `test_senior_72_never_asked_education_or_farmer_before_persona_exhausted`
  - `test_student_tn_sees_at_most_2_cards_in_main_need_info_group`
- `backend/tests/unit/test_ranking.py`: Added `test_rank_tie_break_persona_then_state_before_central_then_name` and updated `test_rank_urgency_deadline_and_deterministic_tie_break`.
- `frontend/tests/results.test.jsx` & `frontend/e2e/citizen-flow.spec.js`: Updated for hidden numeric scores, `primary-need-info` vs `secondary-need-info` grouping, and `assistant-skip`.

## 2. Verification Results

### Backend (`d:\Jana-Nidhi\backend`)
- `.\.venv\Scripts\python.exe -m black --check .` -> Passed (43 files unchanged).
- `.\.venv\Scripts\python.exe -m ruff check .` -> Passed (All checks passed).
- `.\.venv\Scripts\python.exe -m pytest` -> **87 passed**, 1 warning in 12.33s.

### Frontend (`d:\Jana-Nidhi\frontend`)
- `npm run format:check` -> Passed (All matched files use Prettier code style).
- `npm run lint` -> Passed (0 errors).
- `npm test` (`vitest run`) -> **7 test files passed, 11 tests passed**.
- `npm run build` -> Passed (`vite v6.4.6` built in 1.62s).
