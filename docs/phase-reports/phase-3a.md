# Phase 3A Report: Admin Auth, CRUD API & Deadline Reminders

## What Was Built
- **Auth Service (`backend/app/services/auth.py`, `config.py`, `seed.py`, `.env.example`)**:
  - PBKDF2-HMAC-SHA256 password hashing with random 16-byte salt and `hmac.compare_digest`.
  - HS256 JWT creation/verification (`create_access_token`, `decode_access_token`) and `get_current_admin` FastAPI dependency returning 401 on missing/invalid/expired tokens.
  - Idempotent admin seeding in `app/seed.py` triggered only when `ADMIN_EMAIL` and `ADMIN_PASSWORD` env vars are provided (no hardcoded default password in code).
- **Admin API (`backend/app/routers/admin.py`, `schemas.py`)**:
  - `POST /admin/login` (rate-limited).
  - Protected endpoints (`get_current_admin`): `GET /admin/schemes`, `POST /admin/schemes`, `PUT /admin/schemes/{id}`, `DELETE /admin/schemes/{id}`, `POST /admin/schemes/{id}/rules`, `DELETE /admin/rules/{rule_id}`, `POST /admin/schemes/{id}/verify`, `GET /admin/documents`, `POST /admin/documents`.
  - Strict rule validation rejecting unknown attributes, type-incompatible operators, malformed `between` bounds, and invalid enum options with 422.
- **Reminders, Email & Scheduler (`app/routers/reminders.py`, `services/email.py`, `services/scheduler.py`)**:
  - `POST /reminders` (rate-limited): validates email and scheme existence, prevents duplicate active reminders (409), saves to `reminders`.
  - `send_email`: safe dry-run logging when `SMTP_HOST` is unset; SMTP TLS when configured.
  - `get_due_reminders` & `dispatch_due_reminders`: selects unsent reminders for active non-rolling schemes due within `days_ahead`, dispatches idempotently, and isolates per-email failures.

## Test Results
- `pytest`: **77 passed** (added `tests/unit/test_auth_and_scheduler.py` and `tests/api/test_phase3a_api.py`).
- `black --check .`: **Passed** (38 files unchanged).
- `ruff check .`: **Passed** (0 errors).

## Known Issues & Deviations
- **Rate Limiting Limitation**: `InMemoryRateLimiter` in `app/deps.py` is per-process in memory (20 requests / 60s per IP on `/admin/login` and `/reminders`); multi-worker deployments would require a shared store such as Redis.
