# Phase 0 Report: Foundation & Skeleton

## What Was Built
- **Repository Layout**: Created the full `backend/`, `frontend/`, and `docs/` directory structure per `AGENTS.md` section 4, with one-line docstring/comment placeholders for upcoming phases, `.gitignore`, `README.md`, and `docs/PROGRESS.md`.
- **Backend (`backend/`)**:
  - `app/config.py`: Pydantic `BaseSettings` reading `DATABASE_URL` (default `sqlite:///./jana_nidhi.db`), `CORS_ORIGINS`, and `JWT_SECRET`.
  - `app/db.py`: SQLAlchemy 2.0 engine/session factory supporting both SQLite (`check_same_thread=False`) and MySQL (`pool_pre_ping=True`), plus `Base` and `get_db`.
  - `app/main.py`: FastAPI app with CORS middleware and `GET /health` performing a real `SELECT 1` DB ping (returning HTTP 200 `{"status":"ok","db":true}` or HTTP 503 `{"status":"error","db":false}` on `SQLAlchemyError`).
  - `alembic/`: Initialized Alembic and wired `alembic/env.py` to `app.models.Base.metadata` and `settings.database_url`.
  - `requirements.txt` and `.env.example`.
- **Frontend (`frontend/`)**:
  - Vite + React (JavaScript) app with `react-router-dom`, `i18next`, `react-i18next`, ESLint, and Prettier.
  - `components/Header.jsx` and `components/LanguageToggle.jsx`: Displays `"Jana-Nidhi / ಜನ-ನಿಧಿ"` and switches between English and Kannada, persisting selection in `sessionStorage`.
  - `api/client.js` and `pages/Home.jsx`: Calls `/health` via Vite dev proxy (`/health` -> `http://127.0.0.1:8000`) and displays loading, `Backend OK`, or error state.
  - `i18n/en.json` and `i18n/kn.json` with 10 matching keys.

## How to Run
Follow the steps in [README.md](../../README.md):
1. Backend: `cd backend`, create `.venv`, install `requirements.txt`, copy `.env.example` to `.env`, run `alembic upgrade head`, and start `uvicorn app.main:app --reload`.
2. Frontend: `cd frontend`, `npm install`, `npm run dev`, then open `http://localhost:5173`.

## Test Results
- `pytest` (`backend/tests/api/test_health.py`): **2 passed** (`test_health_ok`, `test_health_db_failure`).
- `black --check .`: **Passed** (24 files unchanged).
- `ruff check .`: **Passed** (0 errors).
- `npm run lint`: **Passed** (0 errors).
- `npm run format:check`: **Passed**.
- `npm test` (`frontend/tests/smoke.test.mjs`): **2 passed** (i18n key parity + no missing `t()` keys).
- `npm run build`: **Passed** (`dist/` built in 2.14s).
- Live proxy probe (`uvicorn` + `vite`): `GET http://localhost:5173/health` returned `{"status":"ok","db":true}`.

## Known Issues & Deviations
- **Windows Application Control**: Native `.pyd` extensions in SQLAlchemy 2.1 and `@rollup/rollup-win32-x64-msvc` `.node` binaries were blocked by Windows Application Control on this machine. Resolved cleanly by pinning `sqlalchemy<2.1` (pure-Python install `--no-binary sqlalchemy` documented in `README.md`) and overriding `rollup` to `@rollup/wasm-node` in `frontend/package.json`.
- **Frontend `Home.jsx`**: Added `Home.jsx` for Phase 0's `/health` status page alongside the `Landing.jsx` placeholder from `AGENTS.md` section 4; Phase 1B will replace `/` with `Landing.jsx`.
