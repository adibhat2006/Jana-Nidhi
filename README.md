# Jana-Nidhi

Unified Citizen Welfare & Scheme Discovery Platform.

## Prerequisites
- Python 3.11+
- Node.js 20+ and npm

## Quick Start (Local Development)

### 1. Backend Setup (FastAPI + SQLite)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```
On Linux/macOS, activate the virtualenv with `source .venv/bin/activate` and use `cp .env.example .env`.

> **Windows Note:** If Windows Application Control blocks SQLAlchemy Cython `.pyd` extensions, install SQLAlchemy in pure-Python mode:
> `pip install --no-binary sqlalchemy -r requirements.txt`

The backend runs at `http://127.0.0.1:8000` and exposes `GET /health`.

### 2. Frontend Setup (Vite + React)
In a new terminal:
```powershell
cd frontend
npm install
npm run dev
```
The frontend runs at `http://localhost:5173` and proxies `/health` to the backend.

## Switching to MySQL
Update `DATABASE_URL` in `backend/.env`:
```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/jana_nidhi
```
(Install a MySQL driver such as `pymysql` in your environment when connecting to MySQL.)

## Running Tests & Linters

### Backend
From `backend/` (with `.venv` activated):
```powershell
pytest
black --check .
ruff check .
```

### Frontend
From `frontend/`:
```powershell
npm run lint
npm run format:check
npm run build
```
