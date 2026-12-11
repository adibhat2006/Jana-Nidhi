# Phase 0 Audit
Date: 2026-12-10   Auditor: builder   Commit: (pending final commit)

## Summary
Verdict: PASSED     Blockers: 0   Majors: 0   Minors: 0

## Global Invariants
| ID | Result | Evidence |
|---|---|---|
| G1 | PASS | `backend/requirements.txt` contains only approved packages (`fastapi`, `uvicorn[standard]`, `sqlalchemy<2.1`, `alembic`, `pydantic`, `pydantic-settings`, `pytest`, `httpx`, `black`, `ruff`). `frontend/package.json` contains only approved runtime packages (`react`, `react-dom`, `react-router-dom`, `i18next`, `react-i18next`) plus ESLint/Prettier/Vite tooling (`overrides` maps `rollup` to `@rollup/wasm-node` for Windows Application Control compatibility). |
| G2 | N/A | Deterministic engine is empty placeholder in Phase 0 (`backend/app/engine/*.py`). |
| G3 | N/A | Rule evaluation is implemented in Phase 1A. |
| G4 | PASS | `backend/app/engine/*.py` contain only module docstrings; zero `sqlalchemy` or `fastapi` imports. |
| G5 | N/A | Ranking is implemented in Phase 2A. |
| G6 | N/A | Schema models are implemented in Phase 1A (`backend/app/models.py` only exports `Base`). |
| G7 | N/A | Scheme data is implemented in Phase 1A. |
| G8 | PASS | No user profile tables or request-body logging exist. |
| G9 | PASS | `frontend/src/components/Header.jsx`, `LanguageToggle.jsx`, and `pages/Home.jsx` use `t(...)` keys only; `frontend/tests/smoke.test.mjs` verifies `en.json` and `kn.json` key parity (10 keys each) and zero missing keys. |
| G10 | PASS | `.gitignore` ignores `.env`, `*.db`, `.venv/`, `node_modules/`. Only `backend/.env.example` with placeholder `JWT_SECRET=change-me-in-production` is committed. |
| G11 | PASS | `pytest` (2/2 passed), `black --check .` (24 files unchanged), `ruff check .` (All checks passed!), `npm run lint` (0 errors), `npm run format:check` (All matched files use Prettier code style!), `npm test` (2/2 passed), `npm run build` (built in 2.14s). |
| G12 | PASS | `README.md` documents exact virtualenv, `.env.example`, `alembic upgrade head`, `uvicorn`, and `npm run dev` steps; all verified in this workspace. |
| G13 | N/A | Results and detail pages are implemented in Phase 1B/2B. |
| G14 | PASS | `docs/PROGRESS.md` and `docs/phase-reports/phase-0.md` exist and are current. |

## Phase Gate Checklist
| Item | Result | Evidence |
|---|---|---|
| Backend starts; `/health` pings the DB for real (stop/fail DB confirms failure) | PASS | Live `uvicorn app.main:app` returned `{"status":"ok","db":true}` on `GET /health`; `backend/tests/api/test_health.py::test_health_db_failure` verifies HTTP 503 `{"status":"error","db":false}` when DB raises `SQLAlchemyError`. |
| Frontend shows backend status through the dev proxy | PASS | `frontend/vite.config.js` proxies `/health` to `http://127.0.0.1:8000`; live probe to `http://localhost:5173/health` returned `{"status":"ok","db":true}` and `http://localhost:5173/` returned HTTP 200. |
| Language toggle works and persists in sessionStorage | PASS | `frontend/src/components/LanguageToggle.jsx` calls `i18n.changeLanguage(lang)` and `sessionStorage.setItem('lang', lang)`; `frontend/src/i18n/index.js` reads `sessionStorage.getItem('lang')` on init. |
| Alembic initialised and bound to the models Base | PASS | `backend/alembic/env.py` imports `Base` from `app.models`, sets `target_metadata = Base.metadata`, and `config.set_main_option("sqlalchemy.url", settings.database_url)`. `alembic upgrade head` succeeded. |
| `.env.example` present; `.env` ignored | PASS | `backend/.env.example` exists; `.gitignore` ignores `.env`. |
| Runs on SQLite; `DATABASE_URL` switch for MySQL is documented | PASS | Default `sqlite:///./jana_nidhi.db` verified with `alembic upgrade head` and `uvicorn`; MySQL `DATABASE_URL` documented in `README.md`. |
| G1, G10, G11, G12, G14 pass | PASS | See Global Invariants table above. |

## Commands Run
- `backend\.venv\Scripts\python.exe -m pytest`: 2 passed in 2.65s
- `backend\.venv\Scripts\python.exe -m black --check .`: 24 files would be left unchanged
- `backend\.venv\Scripts\python.exe -m ruff check .`: All checks passed!
- `backend\.venv\Scripts\python.exe -m alembic upgrade head`: Context impl SQLiteImpl, exited 0
- `frontend`: `npm run lint` (0 errors), `npm run format:check` (all matched files use Prettier code style), `npm test` (2/2 passed), `npm run build` (built in 2.14s)
- Live proxy probe (`uvicorn` + `vite` on ports 8000 and 5173): `BACKEND: {"status":"ok","db":true}`, `PROXY: {"status":"ok","db":true}`, `FRONTEND_HTTP: 200`

## Findings
| ID | Severity | Location | Evidence | Why it matters | Suggested fix | Status |
|---|---|---|---|---|---|---|
| - | - | - | - | - | - | - |

## Discrepancies between report and reality
- None.

## Notes and accepted Minor items (with owner)
- On Windows with Application Control enabled, SQLAlchemy Cython `.pyd` extensions and Rollup native `.node` binaries are blocked; resolved via `sqlalchemy<2.1` pure-Python wheel (`--no-binary sqlalchemy` documented in `README.md`) and `overrides: { "rollup": "npm:@rollup/wasm-node" }` in `frontend/package.json`.
