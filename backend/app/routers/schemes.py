"""Scheme detail endpoint."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.deps import get_validated_lang
from app.models import (
    Document,
    EligibilityRule,
    Scheme,
    SchemeDocument,
    SchemePersona,
    pick_translation,
)
from app.schemas import SchemeDetailOut, SchemeDocumentOut, SchemeRuleOut

router = APIRouter(prefix="/schemes", tags=["schemes"])


@router.get("/{scheme_id}", response_model=SchemeDetailOut)
def get_scheme_detail(
    scheme_id: int,
    db: Annotated[Session, Depends(get_db)],
    lang: Annotated[str, Depends(get_validated_lang)],
):
    """Return full localized scheme details, required documents, and eligibility rules."""
    scheme = (
        db.scalars(
            select(Scheme)
            .options(
                joinedload(Scheme.translations),
                joinedload(Scheme.personas).joinedload(SchemePersona.persona),
                joinedload(Scheme.documents)
                .joinedload(SchemeDocument.document)
                .joinedload(Document.translations),
                joinedload(Scheme.rules).joinedload(EligibilityRule.attribute),
                joinedload(Scheme.rules).joinedload(EligibilityRule.translations),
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

    documents = []
    for sd in scheme.documents:
        doc = sd.document
        d_tr = pick_translation(doc.translations, lang)
        d_en = pick_translation(doc.translations, "en")
        d_kn = pick_translation(doc.translations, "kn")
        documents.append(
            SchemeDocumentOut(
                id=doc.id,
                name=d_tr.name if d_tr else doc.name_en,
                name_en=d_en.name if d_en else doc.name_en,
                name_kn=d_kn.name if d_kn else doc.name_kn,
                is_mandatory=sd.is_mandatory,
            )
        )
    documents.sort(key=lambda d: (not d.is_mandatory, d.name_en))

    rules = []
    for r in scheme.rules:
        r_tr = pick_translation(r.translations, lang)
        r_en = pick_translation(r.translations, "en")
        r_kn = pick_translation(r.translations, "kn")
        rules.append(
            SchemeRuleOut(
                group_no=r.group_no,
                attribute_code=r.attribute.code,
                operator=r.operator,
                value=r.value_json,
                reason=r_tr.reason if r_tr else r.reason_en,
                reason_en=r_en.reason if r_en else r.reason_en,
                reason_kn=r_kn.reason if r_kn else r.reason_kn,
            )
        )
    rules.sort(key=lambda r: (r.group_no, r.attribute_code))

    s_tr = pick_translation(scheme.translations, lang)
    s_en = pick_translation(scheme.translations, "en")
    s_kn = pick_translation(scheme.translations, "kn")

    return SchemeDetailOut(
        id=scheme.id,
        code=scheme.code,
        name=s_tr.name if s_tr else scheme.name_en,
        name_en=s_en.name if s_en else scheme.name_en,
        name_kn=s_kn.name if s_kn else scheme.name_kn,
        description=s_tr.description if s_tr else scheme.description_en,
        description_en=s_en.description if s_en else scheme.description_en,
        description_kn=s_kn.description if s_kn else scheme.description_kn,
        level=scheme.level,
        state_code=scheme.state_code,
        provider=scheme.provider,
        benefit_type=scheme.benefit_type,
        benefit_kind=scheme.benefit_kind,
        annual_benefit_value=scheme.annual_benefit_value,
        deadline_date=scheme.deadline_date,
        is_rolling=scheme.is_rolling,
        difficulty=scheme.difficulty,
        apply_url=scheme.apply_url,
        source_url=scheme.source_url,
        last_verified_on=scheme.last_verified_on,
        verification_status=scheme.verification_status,
        verified_by=scheme.verified_by,
        verified_on=scheme.verified_on,
        verification_note=scheme.verification_note,
        is_active=scheme.is_active,
        is_sample=scheme.is_sample,
        personas=sorted(sp.persona.code for sp in scheme.personas),
        documents=documents,
        rules=rules,
    )
