"""Persona and question endpoints."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.config import pick_localized
from app.db import get_db
from app.deps import get_validated_lang
from app.models import (
    Attribute,
    EligibilityRule,
    Persona,
    PersonaAttribute,
    Scheme,
    SchemePersona,
    pick_translation,
)
from app.schemas import DynamicQuestionOut, PersonaOut, QuestionOut

router = APIRouter(prefix="/personas", tags=["personas"])
questions_router = APIRouter(tags=["questions"])

_INPUT_TYPE_MAP = {
    "number": "number",
    "boolean": "boolean",
    "enum": "select",
}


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
            .options(
                joinedload(PersonaAttribute.attribute).joinedload(
                    Attribute.translations
                )
            )
            .where(PersonaAttribute.persona_id == persona.id)
            .order_by(PersonaAttribute.display_order)
        )
        .unique()
        .all()
    )

    questions: list[QuestionOut] = []
    for mapping in mappings:
        attr = mapping.attribute
        tr = pick_translation(attr.translations, lang)
        tr_en = pick_translation(attr.translations, "en")
        tr_kn = pick_translation(attr.translations, "kn")
        questions.append(
            QuestionOut(
                code=attr.code,
                data_type=attr.data_type,
                enum_options=attr.enum_options,
                question=tr.question if tr else attr.question_en,
                question_en=tr_en.question if tr_en else attr.question_en,
                question_kn=tr_kn.question if tr_kn else attr.question_kn,
                help=tr.help if tr else attr.help_en,
                help_en=tr_en.help if tr_en else attr.help_en,
                help_kn=tr_kn.help if tr_kn else attr.help_kn,
                display_order=mapping.display_order,
                is_core=mapping.is_core,
            )
        )
    return questions


@questions_router.get("/questions", response_model=list[DynamicQuestionOut])
def get_dynamic_questions(
    db: Annotated[Session, Depends(get_db)],
    lang: Annotated[str, Depends(get_validated_lang)],
    persona: str | None = None,
):
    """Return deduplicated input fields required by active schemes' rules for a persona."""
    today = date.today()
    stmt = (
        select(Scheme)
        .options(
            joinedload(Scheme.rules)
            .joinedload(EligibilityRule.attribute)
            .joinedload(Attribute.translations),
            joinedload(Scheme.personas).joinedload(SchemePersona.persona),
        )
        .where(
            Scheme.is_active.is_(True),
            or_(
                Scheme.is_rolling.is_(True),
                Scheme.deadline_date.is_(None),
                Scheme.deadline_date >= today,
            ),
        )
    )

    order_map: dict[str, tuple[int, bool]] = {}
    if persona is not None:
        persona_obj = db.scalar(select(Persona).where(Persona.code == persona))
        if persona_obj is None:
            raise HTTPException(
                status_code=404,
                detail={
                    "detail": f"Persona '{persona}' not found",
                    "code": "PERSONA_NOT_FOUND",
                },
            )
        stmt = stmt.join(SchemePersona, SchemePersona.scheme_id == Scheme.id).where(
            SchemePersona.persona_id == persona_obj.id
        )
        pa_rows = (
            db.scalars(
                select(PersonaAttribute)
                .options(
                    joinedload(PersonaAttribute.attribute).joinedload(
                        Attribute.translations
                    )
                )
                .where(PersonaAttribute.persona_id == persona_obj.id)
            )
            .unique()
            .all()
        )
        order_map = {
            pa.attribute.code: (pa.display_order, pa.is_core) for pa in pa_rows
        }

    schemes = db.scalars(stmt).unique().all()

    attrs_by_code: dict[str, Attribute] = {}
    needs_state = False
    for scheme in schemes:
        if scheme.state_code is not None:
            needs_state = True
        for rule in scheme.rules:
            attrs_by_code[rule.attribute.code] = rule.attribute

    if needs_state and "state" not in attrs_by_code:
        state_attr = (
            db.scalars(
                select(Attribute)
                .options(joinedload(Attribute.translations))
                .where(Attribute.code == "state")
            )
            .unique()
            .one_or_none()
        )
        if state_attr is not None:
            attrs_by_code["state"] = state_attr

    sorted_attrs = sorted(
        attrs_by_code.values(),
        key=lambda a: (order_map.get(a.code, (999999, False))[0], a.id),
    )

    result: list[DynamicQuestionOut] = []
    for idx, attr in enumerate(sorted_attrs, start=1):
        display_order, is_core = order_map.get(attr.code, (idx, False))
        tr = pick_translation(attr.translations, lang)
        tr_en = pick_translation(attr.translations, "en")
        tr_kn = pick_translation(attr.translations, "kn")
        result.append(
            DynamicQuestionOut(
                field=attr.code,
                code=attr.code,
                input_type=_INPUT_TYPE_MAP.get(attr.data_type, "text"),
                data_type=attr.data_type,
                options=attr.enum_options,
                enum_options=attr.enum_options,
                i18n_key=f"questions.{attr.code}",
                question=tr.question if tr else attr.question_en,
                question_en=tr_en.question if tr_en else attr.question_en,
                question_kn=tr_kn.question if tr_kn else attr.question_kn,
                help=tr.help if tr else attr.help_en,
                help_en=tr_en.help if tr_en else attr.help_en,
                help_kn=tr_kn.help if tr_kn else attr.help_kn,
                display_order=display_order,
                is_core=is_core,
            )
        )
    return result
