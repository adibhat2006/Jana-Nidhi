"""Scheme matching endpoint."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.engine.matcher import SchemeSpec, match_schemes
from app.engine.rules import RuleSpec
from app.models import Attribute, EligibilityRule, Persona, Scheme, SchemePersona
from app.schemas import (
    EligibleSchemeOut,
    MatchRequest,
    MatchResponse,
    NeedInfoSchemeOut,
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
    """Evaluate scheme eligibility deterministically for a persona and answer map."""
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
        next_question=None,
        not_eligible_count=result.not_eligible_count,
    )
