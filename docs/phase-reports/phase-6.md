# Phase 6 Report: Cross-Persona Matching, Data Integrity, Ranking, Translations & Hygiene

## What Was Built
1. **Cross-Persona Matching (`backend/app/engine/matcher.py`, `routers/match.py`, `routers/personas.py`)**:
   - `match_schemes` now evaluates **all active schemes** regardless of `persona_code`; `persona` controls question order (`GET /questions?persona=...` & `display_order_map` in Eligibility Assistant), while `scheme_personas` is retained for display and filtering only.
2. **Data Integrity & Verification (`models.py`, `seed_real_schemes.py`, `routers/admin.py`)**:
   - Removed hard-coded `VERIFIED_DATE`. Added `schemes.verification_status` (`unverified | verified`), `verified_by`, `verified_on`, and `verification_note`.
   - Seeded all 19 real Central & Karnataka schemes as `unverified`. Only `POST /admin/schemes/{id}/verify` marks a scheme `verified` with the admin's email and date.
   - Frontend (`SchemeCard.jsx`, `SchemeDetail.jsx`) displays `"Unverified, check the official site"` for unverified schemes.
3. **Rule Fixes (`seed/attributes.csv`, `seed_real_schemes.py`)**:
   - `IN_NSP_CSS`: replaced `marks_percent >= 80` with boolean `above_80_percentile_class12 == true` and `regular_course == true`.
   - `KA_KBOCWWB`: added `is_construction_worker == true`.
   - `KA_AB_ARK` & `KA_ANNA_BHAGYA`: removed tautological rules (`is_bpl == true OR false`, `family_size >= 1`).
   - `KA_GANGA_KALYANA`: set `is_active = false`, `verification_status = "unverified"`, `verification_note = "Awaiting official guidelines"` (no guessed income/land/category values; TODO logged in `docs/PROGRESS.md`).
4. **Ranking & Benefit Kind (`engine/ranking.py`, `Results.jsx`, `SchemeCard.jsx`, `SchemeDetail.jsx`)**:
   - Added `schemes.benefit_kind` (`cash | cover | in_kind`) and nullable `annual_benefit_value`.
   - Kept official amounts only for `IN_PM_KISAN` (`6000`, `cash`) and `IN_AB_VAY_VANDANA` (`500000`, `cover`); set all other 17 schemes to `NULL`.
   - `rank_schemes` normalizes benefit only across `cash` schemes with non-null `annual_benefit` (`null` or `cover`/`in_kind` score `0.5`).
   - Frontend displays `"Amount varies, see official site"` when `annual_benefit` is `null`, and separates `cover` / `in_kind` schemes into their own section on `Results.jsx`.
5. **Translation Tables (`models.py`, Alembic `9daf8b70c3ef`, `seed.py`, `seed_real_schemes.py`, routers)**:
   - Added `scheme_translations`, `attribute_translations`, `document_translations`, and `rule_translations` (with `needs_review` boolean) and backfilled `en` and `kn` data from deprecated `*_en` / `*_kn` columns (to be dropped in a future batch migration).
   - Populated `hi` with `needs_review = true` only for short, low-risk text (`attributes` and `documents`); scheme names, descriptions, and rule reasons fall back to English.
6. **Hygiene (`.gitattributes`, `.gitignore`, `conftest.py`, `main.py`, `Results.jsx`)**:
   - Added `.gitattributes` (`* text=auto`), added `.coverage` and `.env` to `.gitignore`, untracked `backend/.coverage`.
   - Isolated `tests/conftest.py` from `.env` via `monkeypatch` on `settings`.
   - Added `validate_production_settings()` lifespan check in `app/main.py` refusing default `JWT_SECRET` or `ADMIN_PASSWORD` when `ENV=production`.
   - Added `"State schemes are available only for Karnataka for now"` banner on `Results.jsx` when a non-`KA` state is selected.

## Test Results
- **Backend**: `pytest` **84 passed** (including new golden tests in `tests/golden/test_phase6_cross_persona.py` for BPL senior in KA -> `KA_ANNA_BHAGYA`, woman farmer in KA -> `KA_GRUHA_LAKSHMI`, `unverified` + `hi` fallback, and `ENV=production` startup guard; plus `test_ranking.py` cash-only & null benefit tests), `black --check .` **Passed** (42 files), `ruff check .` **Passed**.
- **Frontend**: `npm run format:check`, `npm run lint`, `npm test`, `npm run build` (see status below).

## Known Issues & Deviations
- Updated earlier persona-filtered assertions in `tests/unit/test_matcher.py`, `tests/api/test_phase2a_api.py`, and `tests/golden/test_golden_personas.py` to match the new cross-persona matching behavior, and `tests/api/test_dynamic_questions.py` to expect `verification_status == "unverified"` instead of `last_verified_on is not None`.
- Legacy `*_en` / `*_kn` columns remain in place (marked deprecated in `models.py`) and will be dropped in a separate later migration.
