"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.routers import admin, auth, history, match, personas, reminders, schemes
from app.services.scheduler import start_reminder_scheduler, stop_reminder_scheduler

_INSECURE_JWT_DEFAULTS = {"", "change-me-in-production"}
_INSECURE_PASSWORD_DEFAULTS = {"", "change-me-admin-password"}


def validate_production_settings() -> None:
    """Refuse to start in production with missing or default secrets."""
    if settings.env.strip().lower() != "production":
        return
    if settings.jwt_secret.strip() in _INSECURE_JWT_DEFAULTS:
        raise RuntimeError("ENV=production requires a non-default JWT_SECRET")
    if settings.admin_password.strip() in _INSECURE_PASSWORD_DEFAULTS:
        raise RuntimeError("ENV=production requires a non-default ADMIN_PASSWORD")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Run startup validation checks and manage the background reminder scheduler."""
    validate_production_settings()
    scheduler_handle = None
    if settings.env.strip().lower() != "test":
        scheduler_handle = start_reminder_scheduler()
    try:
        yield
    finally:
        if scheduler_handle is not None:
            stop_event, task = scheduler_handle
            await stop_reminder_scheduler(stop_event, task)


app = FastAPI(title="Jana-Nidhi API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(history.router)
app.include_router(personas.router)
app.include_router(personas.questions_router)
app.include_router(match.router)
app.include_router(schemes.router)
app.include_router(reminders.router)
app.include_router(admin.router)


@app.get("/health")
def health_check(db: Annotated[Session, Depends(get_db)]):
    """Ping the database and return service health status."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "db": True}
    except SQLAlchemyError:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "db": False},
        )
