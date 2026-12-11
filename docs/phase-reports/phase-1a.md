# Phase 1A Report: Schema, Seed Data, Deterministic Engine & Core API

## What Was Built
- **Database Schema & Migration**:
  - `backend/app/models.py`: Implemented all 11 ORM models (`Persona`, `Attribute`, `PersonaAttribute`, `Scheme`, `SchemePersona`, `EligibilityRule`, `Document`, `SchemeDocument`, `PersonaWeight`, `Admin`, `Reminder`).
  - `backend/alembic/versions/4d3850f55d29_initial_schema.py`: Initial Alembic migration verified on SQLite.
- **Seed Data & Idempotent Loader**:
  - `backend/seed/`: `personas.csv` (5 personas), `attributes.csv` (24 bilingual attributes; `is_disabled` marked `[verify]` in Kannada), `persona_attributes.csv` (5 core + 4–5 specific questions per persona), `weights.csv`, `documents.csv`, `sample_schemes.csv` (14 `SAMPLE:` schemes with `is_sample=true`), `sample_rules.csv` (34 rules across single/AND/OR groups), `sample_scheme_documents.csv`.
  - `backend/app/seed.py`: Idempotent `python -m app.seed` loader.
- **Deterministic Engine (`backend/app/engine/`)**:
  - `rules.py`: Pure three-valued `eval_rule` (`PASS`, `FAIL`, `UNKNOWN`) for all 9 operators (`eq`, `neq`, `lt`, `lte`, `gt`, `gte`, `between`, `in`, `not_in`) and `eval_scheme` (AND within `group_no`, OR across groups, zero-rule schemes eligible).
  - `matcher.py`: Pure `is_scheme_applicable` pre-filter (`is_active`, persona, `state_code`, deadline/rolling) and `match_schemes` (Phase 1A placeholder sort by `annual_benefit` desc). Zero `sqlalchemy` or `fastapi` imports.
- **Core API (`backend/app/routers/`, `schemas.py`, `main.py`)**:
  - `GET /personas?lang=en|kn`
  - `GET /personas/{code}/questions?lang=en|kn` (404 on unknown persona)
  - `POST /match` (stateless, Pydantic + attribute catalog validation: 404 unknown persona, 422 invalid type/enum/attribute)

## How to Run
```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## Test Results
- `pytest --cov=app/engine --cov-report=term-missing`: **52 passed**, **99% coverage** on `app/engine` (`matcher.py` 100%, `rules.py` 99%).
  - Unit tests (`tests/unit/`): 35 tests covering all operators, boundaries, `UNKNOWN` propagation, AND/OR groups, pre-filtering, and sorting.
  - API tests (`tests/api/`): 7 tests (`test_health.py` + `test_phase1a_api.py`).
  - Golden tests (`tests/golden/`): 10 golden-persona tests against seeded sample data.
- `black --check .`: **Passed** (31 files unchanged).
- `ruff check .`: **Passed** (0 errors).

## Known Issues & Deviations
- Installed `pytest-cov` in `.venv` to run `pytest --cov=app/engine` per `docs/AUDIT.md` (not added to `requirements.txt` without approval).
