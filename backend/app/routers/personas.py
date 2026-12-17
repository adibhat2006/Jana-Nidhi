"""Persona and question endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.config import pick_localized
from app.db import get_db
from app.deps import get_validated_lang
from app.models import Persona, PersonaAttribute
from app.schemas import PersonaOut, QuestionOut

router = APIRouter(prefix="/personas", tags=["personas"])


@router.get("", response_model=list[PersonaOut])
def list_personas(
    db: Annotated[Session, Depends(get_db)],
    lang: Annotated[str, Depends(get_validated_lang)],
):
    """Return all citizen personas with localized names."""
    personas = db.scalars(select(Persona).order_by(Persona.id)).all()
    return [
        PersonaOut(
            id=p.id,
            code=p.code,
            name=pick_localized(lang, p.name_en, p.name_kn) or p.name_en,
            name_en=p.name_en,
            name_kn=p.name_kn,
        )
        for p in personas
    ]


@router.get("/{code}/questions", response_model=list[QuestionOut])
def get_persona_questions(
    code: str,
    db: Annotated[Session, Depends(get_db)],
    lang: Annotated[str, Depends(get_validated_lang)],
):
    """Return ordered bilingual questions for the given persona code."""
    persona = db.scalar(select(Persona).where(Persona.code == code))
    if persona is None:
        raise HTTPException(
            status_code=404,
            detail={
                "detail": f"Persona '{code}' not found",
                "code": "PERSONA_NOT_FOUND",
            },
        )

    mappings = (
        db.scalars(
            select(PersonaAttribute)
            .options(joinedload(PersonaAttribute.attribute))
            .where(PersonaAttribute.persona_id == persona.id)
            .order_by(PersonaAttribute.display_order)
        )
        .unique()
        .all()
    )

    questions: list[QuestionOut] = []
    for mapping in mappings:
        attr = mapping.attribute
        questions.append(
            QuestionOut(
                code=attr.code,
                data_type=attr.data_type,
                enum_options=attr.enum_options,
                question=pick_localized(lang, attr.question_en, attr.question_kn)
                or attr.question_en,
                question_en=attr.question_en,
                question_kn=attr.question_kn,
                help=pick_localized(lang, attr.help_en, attr.help_kn),
                help_en=attr.help_en,
                help_kn=attr.help_kn,
                display_order=mapping.display_order,
                is_core=mapping.is_core,
            )
        )
    return questions
