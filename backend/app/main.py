"""FastAPI application entrypoint."""

from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.routers import admin, match, personas, reminders, schemes

app = FastAPI(title="Jana-Nidhi API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
