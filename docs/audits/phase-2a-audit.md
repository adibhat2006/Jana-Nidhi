# Phase 2A Audit
Date: 2026-12-17   Auditor: builder   Commit: (working tree on phase-0-foundation)

## Summary
Verdict: PASSED     Blockers: 0   Majors: 0   Minors: 0

## Global Invariants
| ID | Result | Evidence |
|---|---|---|
| G1 | PASS | No new dependencies added to `backend/requirements.txt` in Phase 2A. |
| G2 | PASS | `Select-String -Path app\engine\*.py -Pattern "sqlalchemy\|fastapi\|random\|openai\|anthropic\|sklearn"` returned zero matches. |
| G3 | PASS | Three-valued logic unchanged; `test_match_returns_saw_scores_and_next_question_resolves_scheme` verifies `need_info` + `next_question`. |
| G4 | PASS | `app/engine/ranking.py` and `app/engine/assistant.py` have zero `sqlalchemy` or `fastapi` imports. |
| G5 | PASS | `matcher.py` determines eligibility first, then passes only `ELIGIBLE` schemes to `rank_schemes`; `test_golden_01` has the exact same eligible set as Phase 1A. |
| G6 | PASS | `models.py` unchanged. |
| G7 | PASS | Sample data unchanged (`is_sample=true`). |
| G8 | PASS | `POST /match` and `GET /schemes/{id}` are stateless; zero PII stored or logged. |
| G9–G10 | PASS | No secrets in code; no frontend changes in Phase 2A. |
| G11 | PASS | `pytest --cov=app/engine`: 64 passed, 99% engine coverage; `black --check .` (35 files unchanged); `ruff check .` (All checks passed). |
| G12–G14 | PASS | `docs/PROGRESS.md`, `docs/phase-reports/phase-2a.md`, and `docs/audits/phase-2a-audit.md` updated. |

## Phase Gate Checklist
| Item | Result | Evidence |
|---|---|---|
| SAW values in [0,1]; all-equal benefits give 0.5; no division by zero with single scheme | PASS | `tests/unit/test_ranking.py::test_rank_single_scheme_and_all_equal_benefit_gives_0_5`. |
| Expired schemes never ranked; ties deterministic | PASS | `matcher.py` pre-filters expired schemes before `rank_schemes`; `test_rank_urgency_deadline_and_deterministic_tie_break` verifies `(-score, -annual_benefit, id)`. |
| Weights come from the database and are normalised | PASS | `routers/match.py` loads `PersonaWeight`; `ranking.py::_normalize_weights` normalizes to sum 1; verified in `test_rank_weights_normalization_and_different_weights_change_order`. |
| `next_question` resolves at least one scheme in a test; tie-break rule verified | PASS | `tests/api/test_phase2a_api.py::test_match_returns_saw_scores_and_next_question_resolves_scheme` and `tests/unit/test_assistant.py::test_select_next_question_tie_breaks_by_display_order_then_code`. |
| Detail endpoint returns bilingual reasons and documents; nothing stored | PASS | `routers/schemes.py::get_scheme_detail` + `tests/api/test_phase2a_api.py::test_get_scheme_detail_en_kn_and_404`. |
| Golden tests assert exact ranked order with arithmetic shown | PASS | `tests/golden/test_golden_ranking.py::test_golden_saw_student_ranking_arithmetic`. |
| G2 to G5 re-verified | PASS | See Global Invariants table above. |

## Commands Run
- `backend\.venv\Scripts\python.exe -m black --check .`: 35 files would be left unchanged
- `backend\.venv\Scripts\python.exe -m ruff check .`: All checks passed!
- `Select-String -Path app\engine\*.py -Pattern "sqlalchemy|fastapi|random|openai|anthropic|sklearn"`: 0 matches
- `backend\.venv\Scripts\python.exe -m pytest --cov=app/engine --cov-report=term-missing`: 64 passed, 99% coverage on `app/engine` (`assistant.py` 100%, `matcher.py` 100%, `ranking.py` 100%, `rules.py` 99%)

## Findings
| ID | Severity | Location | Evidence | Why it matters | Suggested fix | Status |
|---|---|---|---|---|---|---|
| - | - | - | - | - | - | - |

## Discrepancies between report and reality
- None.

## Notes and accepted Minor items (with owner)
- Updated `tests/golden/test_golden_personas.py::test_golden_01_high_merit_sc_engineering_student_ka` expected order from Phase 1A's placeholder `annual_benefit` sort to Phase 2A's SAW-ranked order (same eligible set).
