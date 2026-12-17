"""Scheme matching endpoint."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.config import pick_localized
from app.db import get_db
from app.engine.matcher import SchemeSpec, match_schemes
from app.engine.rules import RuleSpec
from app.models import (
    Attribute,
    EligibilityRule,
    Persona,
    PersonaAttribute,
    PersonaWeight,
    Scheme,
    SchemePersona,
)
from app.schemas import (
    EligibleSchemeOut,
    MatchRequest,
    MatchResponse,
    NeedInfoSchemeOut,
    QuestionOut,
)

router = APIRouter(tags=["match"])


def _validate_answers(
    answers: dict[str, Any], attr_by_code: dict[str, Attribute]
) -> dict[str, Any]:
    """Validate answer keys and coerce/verify types against the attribute catalog."""
    cleaned: dict[str, Any] = {}
    for code, value in answers.items():
        attr = attr_by_code.get(code)
        if attr is None:
            raise HTTPException(
                status_code=422,
                detail={
                    "detail": f"Unknown attribute '{code}'",
                    "code": "UNKNOWN_ATTRIBUTE",
                },
            )
        if value is None:
            continue

        if attr.data_type == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise HTTPException(
                    status_code=422,
                    detail={
                        "detail": f"Attribute '{code}' expects a number",
                        "code": "INVALID_TYPE",
                    },
                )
            cleaned[code] = float(value)
        elif attr.data_type == "boolean":
            if not isinstance(value, bool):
                raise HTTPException(
                    status_code=422,
                    detail={
                        "detail": f"Attribute '{code}' expects a boolean",
                        "code": "INVALID_TYPE",
                    },
                )
            cleaned[code] = value
        elif attr.data_type == "enum":
            options = attr.enum_options or []
            if not isinstance(value, str) or value not in options:
                raise HTTPException(
                    status_code=422,
                    detail={
                        "detail": f"Invalid value for enum attribute '{code}'",
                        "code": "INVALID_ENUM_VALUE",
                    },
                )
            cleaned[code] = value

    return cleaned


@router.post("/match", response_model=MatchResponse)
def match(payload: MatchRequest, db: Annotated[Session, Depends(get_db)]):
    """Evaluate scheme eligibility deterministically, rank via SAW, and suggest next_question."""
    persona = db.scalar(select(Persona).where(Persona.code == payload.persona))
    if persona is None:
        raise HTTPException(
            status_code=404,
            detail={
                "detail": f"Persona '{payload.persona}' not found",
                "code": "PERSONA_NOT_FOUND",
            },
        )

    attributes = db.scalars(select(Attribute)).all()
    attr_by_code = {a.code: a for a in attributes}
    validated_answers = _validate_answers(payload.answers, attr_by_code)

    pw = db.get(PersonaWeight, persona.id)
    weights = (
        (pw.w_benefit, pw.w_urgency, pw.w_ease)
        if pw is not None
        else (0.40, 0.25, 0.35)
    )

    persona_attrs = (
        db.scalars(
            select(PersonaAttribute)
            .options(joinedload(PersonaAttribute.attribute))
            .where(PersonaAttribute.persona_id == persona.id)
        )
        .unique()
        .all()
    )
    display_order_map = {pa.attribute.code: pa.display_order for pa in persona_attrs}

    schemes = (
        db.scalars(
            select(Scheme).options(
                joinedload(Scheme.personas).joinedload(SchemePersona.persona),
                joinedload(Scheme.rules).joinedload(EligibilityRule.attribute),
            )
        )
        .unique()
        .all()
    )

    scheme_specs = [
        SchemeSpec(
            id=s.id,
            code=s.code,
            name_en=s.name_en,
            name_kn=s.name_kn,
            level=s.level,
            state_code=s.state_code,
            benefit_type=s.benefit_type,
            annual_benefit_value=s.annual_benefit_value,
            deadline_date=s.deadline_date,
            is_rolling=s.is_rolling,
            is_active=s.is_active,
            is_sample=s.is_sample,
            persona_codes=frozenset(sp.persona.code for sp in s.personas),
            difficulty=s.difficulty,
            rules=[
                RuleSpec(
                    group_no=r.group_no,
                    attribute_code=r.attribute.code,
                    operator=r.operator,
                    value=r.value_json,
                    reason_en=r.reason_en,
                    reason_kn=r.reason_kn,
                )
                for r in s.rules
            ],
        )
        for s in schemes
    ]

    result = match_schemes(
        schemes=scheme_specs,
        persona_code=persona.code,
        answers=validated_answers,
        lang=payload.lang,
        weights=weights,
        display_order_map=display_order_map,
    )

    next_question_out: QuestionOut | None = None
    if result.next_question_code and result.next_question_code in attr_by_code:
        attr = attr_by_code[result.next_question_code]
        pa_match = next(
            (pa for pa in persona_attrs if pa.attribute_id == attr.id), None
        )
        next_question_out = QuestionOut(
            code=attr.code,
            data_type=attr.data_type,
            enum_options=attr.enum_options,
            question=pick_localized(payload.lang, attr.question_en, attr.question_kn)
            or attr.question_en,
            question_en=attr.question_en,
            question_kn=attr.question_kn,
            help=pick_localized(payload.lang, attr.help_en, attr.help_kn),
            help_en=attr.help_en,
            help_kn=attr.help_kn,
            display_order=pa_match.display_order if pa_match else 999,
            is_core=pa_match.is_core if pa_match else False,
        )

    return MatchResponse(
        eligible=[
            EligibleSchemeOut(
                id=s.id,
                code=s.code,
                name=s.name,
                level=s.level,
                benefit_type=s.benefit_type,
                annual_benefit=s.annual_benefit,
                deadline=s.deadline,
                score=s.score,
                score_breakdown=s.score_breakdown,
                reasons=s.reasons,
                is_sample=s.is_sample,
            )
            for s in result.eligible
        ],
        need_info=[
            NeedInfoSchemeOut(
                id=s.id,
                code=s.code,
                name=s.name,
                missing=s.missing,
            )
            for s in result.need_info
        ],
        next_question=next_question_out,
        not_eligible_count=result.not_eligible_count,
    )
