# Phase 3A Audit
Date: 2026-12-17   Auditor: builder   Commit: (working tree on phase-0-foundation)

## Summary
Verdict: PASSED     Blockers: 0   Majors: 0   Minors: 0

## Global Invariants
| ID | Result | Evidence |
|---|---|---|
| G1 | PASS | No new external dependencies added; PBKDF2-HMAC-SHA256 + HS256 JWT + email regex use Python stdlib. |
| G2–G8 | PASS | `app/engine/` untouched and pure; `reminders` stores only email, `scheme_id`, `remind_on`, `channel`, `sent` (no user profile or answers). |
| G9 | N/A | Frontend Admin UI is Phase 3B. |
| G10 | PASS | No default admin password in code (`config.py` defaults `admin_email`/`admin_password` to `""`); `.env.example` has placeholders only; `email.py` never logs SMTP passwords. |
| G11 | PASS | `pytest`: 77 passed; `black --check .`: 38 files unchanged; `ruff check .`: All checks passed. |
| G12–G14 | PASS | `docs/PROGRESS.md`, `docs/phase-reports/phase-3a.md`, and `docs/audits/phase-3a-audit.md` updated. |

## Phase Gate Checklist
| Item | Result | Evidence |
|---|---|---|
| Every `/admin` route returns 401 without valid token | PASS | `tests/api/test_phase3a_api.py::test_every_protected_admin_route_returns_401_without_token` enumerates all `/admin` routes in `app.openapi()["paths"]` and asserts 401. |
| Expired and tampered JWTs rejected | PASS | `test_admin_login_and_invalid_tokens` and `tests/unit/test_auth_and_scheduler.py::test_jwt_create_decode_expired_and_tampered`. |
| No default admin password in code; passwords hashed | PASS | `app/services/auth.py::hash_password` uses `pbkdf2_sha256` with 16-byte random salt; `seed.py` seeds admin only when `ADMIN_EMAIL` & `ADMIN_PASSWORD` env vars are set. |
| Rule validation rejects bad operator, malformed `between`, bad enum, unknown attribute | PASS | `app/routers/admin.py::_validate_rule_payload` + `test_admin_rule_validation_rejects_invalid_rules` (4/4 return 422). |
| Scheme created via API appears in `/match` with no code change | PASS | `test_admin_crud_verify_rules_and_live_match` creates `CUSTOM_NEW_SCHEME` and matches it immediately via `POST /match`. |
| Reminders idempotent; fake-clock tests; failures do not crash scheduler | PASS | `test_scheduler_due_reminders_and_idempotent_dispatch` tests fake `today`, rolling/far exclusion, idempotency, and exception resilience. |
| Rate limiting present on login and reminders (limitation documented) | PASS | `app/deps.py::InMemoryRateLimiter` applied to `/admin/login` and `/reminders`; single-process limitation documented in `phase-3a.md`. |

## Commands Run
- `backend\.venv\Scripts\python.exe -m black --check .`: 38 files would be left unchanged
- `backend\.venv\Scripts\python.exe -m ruff check .`: All checks passed!
- `backend\.venv\Scripts\python.exe -m pytest`: 77 passed

## Findings
| ID | Severity | Location | Evidence | Why it matters | Suggested fix | Status |
|---|---|---|---|---|---|---|
| - | - | - | - | - | - | - |

## Discrepancies between report and reality
- None.

## Notes and accepted Minor items (with owner)
- None.
