"""Scheme detail endpoint."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.models import EligibilityRule, Scheme, SchemeDocument, SchemePersona
from app.schemas import SchemeDetailOut, SchemeDocumentOut, SchemeRuleOut

router = APIRouter(prefix="/schemes", tags=["schemes"])


@router.get("/{scheme_id}", response_model=SchemeDetailOut)
def get_scheme_detail(
    scheme_id: int,
    db: Annotated[Session, Depends(get_db)],
    lang: Annotated[Literal["en", "kn"], Query()] = "en",
):
    """Return full bilingual scheme details, required documents, and eligibility rules."""
    scheme = (
        db.scalars(
            select(Scheme)
            .options(
                joinedload(Scheme.personas).joinedload(SchemePersona.persona),
                joinedload(Scheme.documents).joinedload(SchemeDocument.document),
                joinedload(Scheme.rules).joinedload(EligibilityRule.attribute),
            )
            .where(Scheme.id == scheme_id)
        )
        .unique()
        .one_or_none()
    )

    if scheme is None:
        raise HTTPException(
            status_code=404,
            detail={
                "detail": f"Scheme '{scheme_id}' not found",
                "code": "SCHEME_NOT_FOUND",
            },
        )

    documents = sorted(
        [
            SchemeDocumentOut(
                id=sd.document.id,
                name=sd.document.name_kn if lang == "kn" else sd.document.name_en,
                name_en=sd.document.name_en,
                name_kn=sd.document.name_kn,
                is_mandatory=sd.is_mandatory,
            )
            for sd in scheme.documents
        ],
        key=lambda d: (not d.is_mandatory, d.name_en),
    )

    rules = sorted(
        [
            SchemeRuleOut(
                group_no=r.group_no,
                attribute_code=r.attribute.code,
                operator=r.operator,
                value=r.value_json,
                reason=r.reason_kn if lang == "kn" else r.reason_en,
                reason_en=r.reason_en,
                reason_kn=r.reason_kn,
            )
            for r in scheme.rules
        ],
        key=lambda r: (r.group_no, r.attribute_code),
    )

    return SchemeDetailOut(
        id=scheme.id,
        code=scheme.code,
        name=scheme.name_kn if lang == "kn" else scheme.name_en,
        name_en=scheme.name_en,
        name_kn=scheme.name_kn,
        description=scheme.description_kn if lang == "kn" else scheme.description_en,
        description_en=scheme.description_en,
        description_kn=scheme.description_kn,
        level=scheme.level,
        state_code=scheme.state_code,
        provider=scheme.provider,
        benefit_type=scheme.benefit_type,
        annual_benefit_value=scheme.annual_benefit_value,
        deadline_date=scheme.deadline_date,
        is_rolling=scheme.is_rolling,
        difficulty=scheme.difficulty,
        apply_url=scheme.apply_url,
        source_url=scheme.source_url,
        last_verified_on=scheme.last_verified_on,
        is_active=scheme.is_active,
        is_sample=scheme.is_sample,
        personas=sorted(sp.persona.code for sp in scheme.personas),
        documents=documents,
        rules=rules,
    )
