"""Admin authentication and scheme/rule/document CRUD endpoints."""

from datetime import date
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.deps import login_rate_limiter
from app.models import (
    Admin,
    Attribute,
    Document,
    DocumentTranslation,
    EligibilityRule,
    Persona,
    RuleTranslation,
    Scheme,
    SchemeDocument,
    SchemePersona,
    SchemeTranslation,
)
from app.schemas import (
    AdminDocumentCreate,
    AdminDocumentOut,
    AdminLoginRequest,
    AdminRuleIn,
    AdminRuleOut,
    AdminSchemeCreate,
    AdminSchemeOut,
    AdminSchemeUpdate,
    AdminVerifyRequest,
    TokenResponse,
)
from app.services.auth import create_access_token, get_current_admin, verify_password

router = APIRouter(prefix="/admin", tags=["admin"])

_ALLOWED_OPS_BY_TYPE: dict[str, set[str]] = {
    "number": {"eq", "neq", "lt", "lte", "gt", "gte", "between", "in", "not_in"},
    "boolean": {"eq", "neq"},
    "enum": {"eq", "neq", "in", "not_in"},
}


def _is_real_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def _validate_rule_payload(
    rule: AdminRuleIn, attr_by_code: dict[str, Attribute]
) -> Attribute:
    """Validate rule attribute, operator compatibility, and value shape."""
    attr = attr_by_code.get(rule.attribute_code)
    if attr is None:
        raise HTTPException(
            status_code=422,
            detail={
                "detail": f"Unknown attribute '{rule.attribute_code}'",
                "code": "UNKNOWN_ATTRIBUTE",
            },
        )

    allowed_ops = _ALLOWED_OPS_BY_TYPE.get(attr.data_type, set())
    if rule.operator not in allowed_ops:
        raise HTTPException(
            status_code=422,
            detail={
                "detail": f"Operator '{rule.operator}' is not valid for type '{attr.data_type}'",
                "code": "INVALID_OPERATOR",
            },
        )

    val = rule.value
    if rule.operator == "between":
        if (
            not isinstance(val, list)
            or len(val) != 2
            or not (_is_real_number(val[0]) and _is_real_number(val[1]))
            or val[0] > val[1]
        ):
            raise HTTPException(
                status_code=422,
                detail={
                    "detail": "Operator 'between' requires [lo, hi] numeric bounds with lo <= hi",
                    "code": "INVALID_RULE_VALUE",
                },
            )
    elif rule.operator in {"in", "not_in"}:
        if not isinstance(val, list) or len(val) == 0:
            raise HTTPException(
                status_code=422,
                detail={
                    "detail": f"Operator '{rule.operator}' requires a non-empty list",
                    "code": "INVALID_RULE_VALUE",
                },
            )
        if attr.data_type == "enum":
            options = set(attr.enum_options or [])
            if not all(isinstance(item, str) and item in options for item in val):
                raise HTTPException(
                    status_code=422,
                    detail={
                        "detail": f"Enum list contains option outside {sorted(options)}",
                        "code": "INVALID_ENUM_VALUE",
                    },
                )
        elif attr.data_type == "number" and not all(
            _is_real_number(item) for item in val
        ):
            raise HTTPException(
                status_code=422,
                detail={
                    "detail": "Numeric list must contain only numbers",
                    "code": "INVALID_RULE_VALUE",
                },
            )
    else:
        if attr.data_type == "number" and not _is_real_number(val):
            raise HTTPException(
                status_code=422,
                detail={
                    "detail": f"Attribute '{attr.code}' requires a numeric rule value",
                    "code": "INVALID_RULE_VALUE",
                },
            )
        if attr.data_type == "boolean" and not isinstance(val, bool):
            raise HTTPException(
                status_code=422,
                detail={
                    "detail": f"Attribute '{attr.code}' requires a boolean rule value",
                    "code": "INVALID_RULE_VALUE",
                },
            )
        if attr.data_type == "enum":
            options = set(attr.enum_options or [])
            if not isinstance(val, str) or val not in options:
                raise HTTPException(
                    status_code=422,
                    detail={
                        "detail": f"Enum value must be one of {sorted(options)}",
                        "code": "INVALID_ENUM_VALUE",
                    },
                )

    return attr


def _to_admin_scheme_out(scheme: Scheme) -> AdminSchemeOut:
    return AdminSchemeOut(
        id=scheme.id,
        code=scheme.code,
        name_en=scheme.name_en,
        name_kn=scheme.name_kn,
        description_en=scheme.description_en,
        description_kn=scheme.description_kn,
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
        rule_count=len(scheme.rules),
        personas=sorted(sp.persona.code for sp in scheme.personas),
    )


def _load_scheme_or_404(db: Session, scheme_id: int) -> Scheme:
    scheme = (
        db.scalars(
            select(Scheme)
            .options(
                joinedload(Scheme.personas).joinedload(SchemePersona.persona),
                joinedload(Scheme.rules),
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
    return scheme


@router.post("/login", response_model=TokenResponse)
def admin_login(
    payload: AdminLoginRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    """Authenticate an admin user and return a signed JWT."""
    login_rate_limiter.check(request)
    admin = db.scalar(select(Admin).where(Admin.email == payload.email.strip().lower()))
    if admin is None or not verify_password(payload.password, admin.password_hash):
        raise HTTPException(
            status_code=401,
            detail={
                "detail": "Invalid email or password",
                "code": "INVALID_CREDENTIALS",
            },
        )
    return TokenResponse(access_token=create_access_token(admin.email))


@router.get("/schemes", response_model=list[AdminSchemeOut])
def list_admin_schemes(
    _admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
):
    """List all schemes with rule counts and verification metadata."""
    schemes = (
        db.scalars(
            select(Scheme)
            .options(
                joinedload(Scheme.personas).joinedload(SchemePersona.persona),
                joinedload(Scheme.rules),
            )
            .order_by(Scheme.id)
        )
        .unique()
        .all()
    )
    return [_to_admin_scheme_out(s) for s in schemes]


@router.post("/schemes", response_model=AdminSchemeOut, status_code=201)
def create_admin_scheme(
    payload: AdminSchemeCreate,
    _admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
):
    """Create a new scheme with optional personas, rules, and document links."""
    if db.scalar(select(Scheme).where(Scheme.code == payload.code)) is not None:
        raise HTTPException(
            status_code=409,
            detail={
                "detail": f"Scheme code '{payload.code}' already exists",
                "code": "DUPLICATE_CODE",
            },
        )

    personas = db.scalars(select(Persona)).all()
    persona_by_code = {p.code: p for p in personas}
    for p_code in payload.persona_codes:
        if p_code not in persona_by_code:
            raise HTTPException(
                status_code=422,
                detail={
                    "detail": f"Unknown persona '{p_code}'",
                    "code": "UNKNOWN_PERSONA",
                },
            )

    attributes = db.scalars(select(Attribute)).all()
    attr_by_code = {a.code: a for a in attributes}
    validated_attrs = [_validate_rule_payload(r, attr_by_code) for r in payload.rules]

    for doc_in in payload.documents:
        if db.get(Document, doc_in.document_id) is None:
            raise HTTPException(
                status_code=422,
                detail={
                    "detail": f"Unknown document_id '{doc_in.document_id}'",
                    "code": "UNKNOWN_DOCUMENT",
                },
            )

    scheme = Scheme(
        code=payload.code.strip(),
        name_en=payload.name_en,
        name_kn=payload.name_kn,
        description_en=payload.description_en,
        description_kn=payload.description_kn,
        level=payload.level,
        state_code=payload.state_code,
        provider=payload.provider,
        benefit_type=payload.benefit_type,
        benefit_kind=payload.benefit_kind,
        annual_benefit_value=payload.annual_benefit_value,
        deadline_date=payload.deadline_date,
        is_rolling=payload.is_rolling,
        difficulty=payload.difficulty,
        apply_url=payload.apply_url,
        source_url=payload.source_url,
        last_verified_on=payload.last_verified_on,
        verification_status="unverified",
        is_active=payload.is_active,
        is_sample=payload.is_sample,
    )
    db.add(scheme)
    db.flush()

    for lang, s_name, s_desc in [
        ("en", payload.name_en, payload.description_en),
        ("kn", payload.name_kn, payload.description_kn),
    ]:
        db.add(
            SchemeTranslation(
                scheme_id=scheme.id,
                lang=lang,
                name=s_name,
                description=s_desc,
                needs_review=(
                    lang == "kn" and ("[verify]" in s_name or "[verify]" in s_desc)
                ),
            )
        )

    for p_code in set(payload.persona_codes):
        db.add(
            SchemePersona(scheme_id=scheme.id, persona_id=persona_by_code[p_code].id)
        )

    for rule_in, attr in zip(payload.rules, validated_attrs, strict=True):
        rule = EligibilityRule(
            scheme_id=scheme.id,
            group_no=rule_in.group_no,
            attribute_id=attr.id,
            operator=rule_in.operator,
            value_json=rule_in.value,
            reason_en=rule_in.reason_en,
            reason_kn=rule_in.reason_kn,
        )
        db.add(rule)
        db.flush()
        for lang, reason in [("en", rule_in.reason_en), ("kn", rule_in.reason_kn)]:
            db.add(
                RuleTranslation(
                    rule_id=rule.id,
                    lang=lang,
                    reason=reason,
                    needs_review=(lang == "kn" and "[verify]" in reason),
                )
            )

    for doc_in in payload.documents:
        db.add(
            SchemeDocument(
                scheme_id=scheme.id,
                document_id=doc_in.document_id,
                is_mandatory=doc_in.is_mandatory,
            )
        )

    db.commit()
    return _to_admin_scheme_out(_load_scheme_or_404(db, scheme.id))


@router.put("/schemes/{scheme_id}", response_model=AdminSchemeOut)
def update_admin_scheme(
    scheme_id: int,
    payload: AdminSchemeUpdate,
    _admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
):
    """Update fields on an existing scheme."""
    scheme = _load_scheme_or_404(db, scheme_id)
    update_data = payload.model_dump(exclude_unset=True)
    persona_codes = update_data.pop("persona_codes", None)

    for field, value in update_data.items():
        setattr(scheme, field, value)

    for lang, s_name, s_desc in [
        ("en", scheme.name_en, scheme.description_en),
        ("kn", scheme.name_kn, scheme.description_kn),
    ]:
        st = db.get(SchemeTranslation, (scheme.id, lang))
        if st is None:
            db.add(
                SchemeTranslation(
                    scheme_id=scheme.id,
                    lang=lang,
                    name=s_name,
                    description=s_desc,
                    needs_review=False,
                )
            )
        else:
            st.name = s_name
            st.description = s_desc

    if persona_codes is not None:
        persona_by_code = {p.code: p for p in db.scalars(select(Persona)).all()}
        for p_code in persona_codes:
            if p_code not in persona_by_code:
                raise HTTPException(
                    status_code=422,
                    detail={
                        "detail": f"Unknown persona '{p_code}'",
                        "code": "UNKNOWN_PERSONA",
                    },
                )
        for existing_sp in list(scheme.personas):
            db.delete(existing_sp)
        db.flush()
        for p_code in set(persona_codes):
            db.add(
                SchemePersona(
                    scheme_id=scheme.id, persona_id=persona_by_code[p_code].id
                )
            )

    db.commit()
    return _to_admin_scheme_out(_load_scheme_or_404(db, scheme_id))


@router.delete("/schemes/{scheme_id}", status_code=204)
def delete_admin_scheme(
    scheme_id: int,
    _admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
):
    """Delete a scheme and its cascaded rules, personas, and document links."""
    scheme = db.get(Scheme, scheme_id)
    if scheme is None:
        raise HTTPException(
            status_code=404,
            detail={
                "detail": f"Scheme '{scheme_id}' not found",
                "code": "SCHEME_NOT_FOUND",
            },
        )
    db.delete(scheme)
    db.commit()


@router.post("/schemes/{scheme_id}/rules", response_model=AdminRuleOut, status_code=201)
def add_scheme_rule(
    scheme_id: int,
    payload: AdminRuleIn,
    _admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
):
    """Add a validated eligibility rule to a scheme."""
    scheme = db.get(Scheme, scheme_id)
    if scheme is None:
        raise HTTPException(
            status_code=404,
            detail={
                "detail": f"Scheme '{scheme_id}' not found",
                "code": "SCHEME_NOT_FOUND",
            },
        )

    attr_by_code = {a.code: a for a in db.scalars(select(Attribute)).all()}
    attr = _validate_rule_payload(payload, attr_by_code)

    rule = EligibilityRule(
        scheme_id=scheme.id,
        group_no=payload.group_no,
        attribute_id=attr.id,
        operator=payload.operator,
        value_json=payload.value,
        reason_en=payload.reason_en,
        reason_kn=payload.reason_kn,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    for lang, reason in [("en", rule.reason_en), ("kn", rule.reason_kn)]:
        db.add(
            RuleTranslation(
                rule_id=rule.id,
                lang=lang,
                reason=reason,
                needs_review=(lang == "kn" and "[verify]" in reason),
            )
        )
    db.commit()
    return AdminRuleOut(
        id=rule.id,
        scheme_id=rule.scheme_id,
        group_no=rule.group_no,
        attribute_code=attr.code,
        operator=rule.operator,
        value=rule.value_json,
        reason_en=rule.reason_en,
        reason_kn=rule.reason_kn,
    )


@router.delete("/rules/{rule_id}", status_code=204)
def delete_scheme_rule(
    rule_id: int,
    _admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
):
    """Delete an individual eligibility rule."""
    rule = db.get(EligibilityRule, rule_id)
    if rule is None:
        raise HTTPException(
            status_code=404,
            detail={"detail": f"Rule '{rule_id}' not found", "code": "RULE_NOT_FOUND"},
        )
    db.delete(rule)
    db.commit()


@router.post("/schemes/{scheme_id}/verify", response_model=AdminSchemeOut)
def verify_admin_scheme(
    scheme_id: int,
    admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
    payload: AdminVerifyRequest | None = None,
):
    """Mark a scheme as verified today by the authenticated admin."""
    scheme = _load_scheme_or_404(db, scheme_id)
    today = date.today()
    scheme.last_verified_on = today
    scheme.verified_on = today
    scheme.verified_by = admin.email
    scheme.verification_status = "verified"
    if payload is not None and payload.is_sample is not None:
        scheme.is_sample = payload.is_sample
    db.commit()
    return _to_admin_scheme_out(_load_scheme_or_404(db, scheme_id))


@router.get("/documents", response_model=list[AdminDocumentOut])
def list_admin_documents(
    _admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
):
    """List all document types."""
    docs = db.scalars(select(Document).order_by(Document.id)).all()
    return [
        AdminDocumentOut(id=d.id, name_en=d.name_en, name_kn=d.name_kn) for d in docs
    ]


@router.post("/documents", response_model=AdminDocumentOut, status_code=201)
def create_admin_document(
    payload: AdminDocumentCreate,
    _admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
):
    """Create a new document type."""
    existing = db.scalar(
        select(Document).where(Document.name_en == payload.name_en.strip())
    )
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail={"detail": "Document already exists", "code": "DUPLICATE_DOCUMENT"},
        )
    doc = Document(name_en=payload.name_en.strip(), name_kn=payload.name_kn.strip())
    db.add(doc)
    db.flush()
    for lang, name in [("en", doc.name_en), ("kn", doc.name_kn)]:
        db.add(
            DocumentTranslation(
                document_id=doc.id, lang=lang, name=name, needs_review=False
            )
        )
    db.commit()
    db.refresh(doc)
    return AdminDocumentOut(id=doc.id, name_en=doc.name_en, name_kn=doc.name_kn)
