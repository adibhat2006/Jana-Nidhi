# Phase 1A Audit
Date: 2026-12-11   Auditor: builder   Commit: (working tree on phase-0-foundation)

## Summary
Verdict: PASSED     Blockers: 0   Majors: 0   Minors: 1

## Global Invariants
| ID | Result | Evidence |
|---|---|---|
| G1 | PASS | `backend/requirements.txt` contains only approved packages; `pytest-cov` was installed in `.venv` for the `docs/AUDIT.md` coverage gate (`pytest --cov=app/engine`). |
| G2 | PASS | `Select-String -Path app\engine\*.py -Pattern "sqlalchemy\|fastapi\|random\|openai\|anthropic\|sklearn"` returned zero matches. |
| G3 | PASS | `backend/tests/unit/test_rules.py::test_eval_rule_unknown_on_missing_or_none` and `backend/tests/api/test_phase1a_api.py::test_match_partial_profile_returns_need_info_not_not_eligible` verify `UNKNOWN` / `need_info` on missing or `None` answers. |
| G4 | PASS | `Select-String -Path app\engine\*.py -Pattern "sqlalchemy\|fastapi\|..."` returned zero matches. |
| G5 | N/A | SAW ranking is implemented in Phase 2A (Phase 1A orders by `annual_benefit` desc). |
| G6 | PASS | `backend/app/models.py` uses `attributes`, `persona_attributes`, and `eligibility_rules`; zero scheme criteria stored as columns. |
| G7 | PASS | All 14 schemes in `backend/seed/sample_schemes.csv` have `is_sample=true`, `SAMPLE:` prefix, and `example.org` URLs. |
| G8 | PASS | `backend/app/routers/match.py` is stateless, stores nothing in DB, and does not log request bodies or answers. |
| G9 | N/A | Frontend UI for Phase 1A is implemented in Phase 1B. |
| G10 | PASS | `.env` and `*.db` remain gitignored; no secrets in code. |
| G11 | PASS | `pytest --cov=app/engine`: 52 passed, 99% engine coverage; `black --check .` (31 files unchanged); `ruff check .` (All checks passed). |
| G12 | PASS | `alembic upgrade head` and `python -m app.seed` verified from empty SQLite DB. |
| G13 | N/A | Results/detail UI is implemented in Phase 1B/2B. |
| G14 | PASS | `docs/PROGRESS.md` and `docs/phase-reports/phase-1a.md` updated. |

## Phase Gate Checklist
| Item | Result | Evidence |
|---|---|---|
| `alembic upgrade head` from empty DB succeeds; seed is idempotent | PASS | Ran `Remove-Item jana_nidhi.db; alembic upgrade head; python -m app.seed; python -m app.seed` -> `(5, 24, 14, 34)` rows; verified in `test_seed_is_idempotent`. |
| 5 personas; each has 5 core and 3 to 5 specific questions in order, bilingual | PASS | `seed/personas.csv` (5), `seed/persona_attributes.csv` (5 core + 4–5 specific each); `test_get_personas_en_and_kn` and `test_get_persona_questions_ordered_and_404`. |
| Every operator tested incl. boundary values; between uses inclusive range | PASS | `backend/tests/unit/test_rules.py` parametrized over `eq`, `neq`, `lt`, `lte`, `gt`, `gte`, `between`, `in`, `not_in` + boundaries. |
| UNKNOWN propagation tested for AND and OR groups | PASS | `test_eval_scheme_and_group_unknown_and_fail_precedence` and `test_eval_scheme_or_groups_and_bilingual_reasons`. |
| Zero-rule scheme eligible; inactive/wrong-state/expired excluded; rolling allowed | PASS | `backend/tests/unit/test_matcher.py::test_prefilter_active_persona_state_and_deadline` and `test_golden_10_general_citizen_ka_excludes_inactive_and_mh`. |
| Invalid persona gives 404; wrong type or enum value gives 422 | PASS | `backend/tests/api/test_phase1a_api.py::test_match_validation_errors`. |
| At least 8 golden tests with hand-verified expected scheme codes | PASS | `backend/tests/golden/test_golden_personas.py` contains 10 golden tests, all passing. |
| `engine/` coverage >= 90 percent (`pytest --cov=app/engine`) | PASS | 99% coverage (182 statements, 1 missed). |
| G2 to G8 pass | PASS | See Global Invariants table above. |

## Commands Run
- `backend\.venv\Scripts\python.exe -m black --check .`: 31 files would be left unchanged
- `backend\.venv\Scripts\python.exe -m ruff check .`: All checks passed!
- `backend\.venv\Scripts\python.exe -m pytest --cov=app/engine --cov-report=term-missing`: 52 passed, 99% coverage on `app/engine`
- `Select-String -Path app\engine\*.py -Pattern "sqlalchemy|fastapi|random|openai|anthropic|sklearn"`: 0 matches
- `alembic upgrade head` + `python -m app.seed` x2 from empty DB: exited 0

## Findings
| ID | Severity | Location | Evidence | Why it matters | Suggested fix | Status |
|---|---|---|---|---|---|---|
| P1A-M1 | Minor | `backend/requirements.txt` | `pytest-cov` installed in `.venv` for audit gate, not yet listed in `requirements.txt` | Fresh clone needs `pytest-cov` to run `--cov` flag | Add `pytest-cov` to `requirements.txt` if approved | Open (builder) |

## Discrepancies between report and reality
- None.

## Notes and accepted Minor items (with owner)
- `P1A-M1`: `pytest-cov` was installed in `.venv` to satisfy `docs/AUDIT.md` Phase 1A gate (`pytest --cov=app/engine`); owner: builder.
- One attribute in `seed/attributes.csv` (`is_disabled`) has `[verify]` in `question_kn` for fluent Kannada review.
