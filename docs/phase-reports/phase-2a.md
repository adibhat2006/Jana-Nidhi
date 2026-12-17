# Phase 2A Report: SAW Ranking, Assistant & Scheme Detail Endpoint

## What Was Built
- **Pure SAW Ranking (`backend/app/engine/ranking.py`)**:
  - `rank_schemes`: Normalizes `annual_benefit` via min-max (0.5 when all equal / single scheme), `urgency` (`0.3` for rolling, `1 - min(days_left, 90)/90` for fixed deadlines), and `ease` (`1 - (difficulty - 1)/4`) to `[0, 1]`.
  - Normalizes persona weights (`w_benefit`, `w_urgency`, `w_ease`) to sum 1.
  - Returns `RankedScheme` list sorted by `(-score, -annual_benefit, id)` with transparent `score_breakdown`.
- **Pure Eligibility Assistant (`backend/app/engine/assistant.py`)**:
  - `select_next_question`: Counts `need_info` schemes per missing attribute (deduplicated per scheme) and selects the highest-impact attribute, breaking ties by `display_order` asc then `code` asc.
- **Matcher & API (`backend/app/engine/matcher.py`, `routers/match.py`, `routers/schemes.py`, `schemas.py`, `main.py`)**:
  - Wired `rank_schemes` and `select_next_question` into `match_schemes` and `POST /match` (loading `PersonaWeight` and `PersonaAttribute` order from DB).
  - Implemented `GET /schemes/{id}?lang=en|kn` returning bilingual scheme details, required documents, and readable eligibility rules (404 for unknown ID).

## Test Results
- `pytest --cov=app/engine --cov-report=term-missing`: **64 passed**, **99% engine coverage** (`assistant.py` 100%, `matcher.py` 100%, `ranking.py` 100%, `rules.py` 99%).
  - Added `tests/unit/test_ranking.py` (5 tests), `tests/unit/test_assistant.py` (4 tests), `tests/api/test_phase2a_api.py` (2 tests), and `tests/golden/test_golden_ranking.py` (1 test with explicit SAW arithmetic).
- `black --check .`: **Passed** (35 files unchanged).
- `ruff check .`: **Passed** (0 errors).

## Known Issues & Deviations
- Updated `tests/golden/test_golden_personas.py::test_golden_01_high_merit_sc_engineering_student_ka` expected order to reflect Phase 2A's SAW ranking replacing Phase 1A's placeholder `annual_benefit` sort (eligible scheme set is unchanged).
- Reinstalled `black` in `.venv` with `--no-binary black` so Windows Application Control does not block mypyc `.pyd` files.
