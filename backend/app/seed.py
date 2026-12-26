"""Idempotent CSV seed loader for Jana-Nidhi."""

import csv
import json
from datetime import date
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.db import SessionLocal
from app.models import (
    Admin,
    Attribute,
    AttributeTranslation,
    Document,
    DocumentTranslation,
    EligibilityRule,
    Persona,
    PersonaAttribute,
    PersonaWeight,
    RuleTranslation,
    Scheme,
    SchemeDocument,
    SchemePersona,
    SchemeTranslation,
)
from app.services.auth import hash_password

DEFAULT_SEED_DIR = Path(__file__).resolve().parent.parent / "seed"


def _parse_bool(val: str) -> bool:
    return val.strip().lower() in {"true", "1", "yes"}


def _parse_date(val: str) -> date | None:
    cleaned = val.strip()
    return date.fromisoformat(cleaned) if cleaned else None


def _parse_json(val: str):
    cleaned = val.strip()
    return json.loads(cleaned) if cleaned else None


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def seed_all(db: Session, seed_dir: Path | None = None) -> None:
    """Load all seed CSVs into the database idempotently."""
    base = seed_dir or DEFAULT_SEED_DIR

    # 1. Personas
    persona_by_code: dict[str, Persona] = {}
    for row in _read_csv(base / "personas.csv"):
        code = row["code"].strip()
        persona = db.scalar(select(Persona).where(Persona.code == code))
        if persona is None:
            persona = Persona(code=code, name_en=row["name_en"], name_kn=row["name_kn"])
            db.add(persona)
        else:
            persona.name_en = row["name_en"]
            persona.name_kn = row["name_kn"]
        db.flush()
        persona_by_code[code] = persona

    # 2. Attributes
    attr_by_code: dict[str, Attribute] = {}
    for row in _read_csv(base / "attributes.csv"):
        code = row["code"].strip()
        attr = db.scalar(select(Attribute).where(Attribute.code == code))
        enum_opts = _parse_json(row["enum_options"])
        if attr is None:
            attr = Attribute(
                code=code,
                data_type=row["data_type"].strip(),
                enum_options=enum_opts,
                question_en=row["question_en"],
                question_kn=row["question_kn"],
                help_en=row["help_en"] or None,
                help_kn=row["help_kn"] or None,
            )
            db.add(attr)
        else:
            attr.data_type = row["data_type"].strip()
            attr.enum_options = enum_opts
            attr.question_en = row["question_en"]
            attr.question_kn = row["question_kn"]
            attr.help_en = row["help_en"] or None
            attr.help_kn = row["help_kn"] or None
        db.flush()
        for lang, q, h in [
            ("en", attr.question_en, attr.help_en),
            ("kn", attr.question_kn, attr.help_kn),
        ]:
            t = db.get(AttributeTranslation, (attr.id, lang))
            needs_rev = lang == "kn" and ("[verify]" in q or "[verify]" in (h or ""))
            if t is None:
                db.add(
                    AttributeTranslation(
                        attribute_id=attr.id,
                        lang=lang,
                        question=q,
                        help=h,
                        needs_review=needs_rev,
                    )
                )
            else:
                t.question = q
                t.help = h
                t.needs_review = needs_rev
        attr_by_code[code] = attr

    # 3. Persona attributes
    for row in _read_csv(base / "persona_attributes.csv"):
        persona = persona_by_code[row["persona_code"].strip()]
        attr = attr_by_code[row["attribute_code"].strip()]
        pa = db.get(PersonaAttribute, (persona.id, attr.id))
        order = int(row["display_order"])
        is_core = _parse_bool(row["is_core"])
        if pa is None:
            db.add(
                PersonaAttribute(
                    persona_id=persona.id,
                    attribute_id=attr.id,
                    display_order=order,
                    is_core=is_core,
                )
            )
        else:
            pa.display_order = order
            pa.is_core = is_core

    # 4. Persona weights
    for row in _read_csv(base / "weights.csv"):
        persona = persona_by_code[row["persona_code"].strip()]
        pw = db.get(PersonaWeight, persona.id)
        if pw is None:
            db.add(
                PersonaWeight(
                    persona_id=persona.id,
                    w_benefit=float(row["w_benefit"]),
                    w_urgency=float(row["w_urgency"]),
                    w_ease=float(row["w_ease"]),
                )
            )
        else:
            pw.w_benefit = float(row["w_benefit"])
            pw.w_urgency = float(row["w_urgency"])
            pw.w_ease = float(row["w_ease"])

    # 5. Documents
    doc_by_name: dict[str, Document] = {}
    for row in _read_csv(base / "documents.csv"):
        name_en = row["name_en"].strip()
        doc = db.scalar(select(Document).where(Document.name_en == name_en))
        if doc is None:
            doc = Document(name_en=name_en, name_kn=row["name_kn"].strip())
            db.add(doc)
        else:
            doc.name_kn = row["name_kn"].strip()
        db.flush()
        for lang, name in [("en", doc.name_en), ("kn", doc.name_kn)]:
            t = db.get(DocumentTranslation, (doc.id, lang))
            needs_rev = lang == "kn" and "[verify]" in name
            if t is None:
                db.add(
                    DocumentTranslation(
                        document_id=doc.id,
                        lang=lang,
                        name=name,
                        needs_review=needs_rev,
                    )
                )
            else:
                t.name = name
                t.needs_review = needs_rev
        doc_by_name[name_en] = doc

    # 6. Sample schemes + scheme_personas
    scheme_by_code: dict[str, Scheme] = {}
    for row in _read_csv(base / "sample_schemes.csv"):
        code = row["code"].strip()
        scheme = db.scalar(select(Scheme).where(Scheme.code == code))
        fields = {
            "name_en": row["name_en"].strip(),
            "name_kn": row["name_kn"].strip(),
            "description_en": row["description_en"].strip(),
            "description_kn": row["description_kn"].strip(),
            "level": row["level"].strip(),
            "state_code": row["state_code"].strip() or None,
            "provider": row["provider"].strip(),
            "benefit_type": row["benefit_type"].strip(),
            "annual_benefit_value": float(row["annual_benefit_value"]),
            "deadline_date": _parse_date(row["deadline_date"]),
            "is_rolling": _parse_bool(row["is_rolling"]),
            "difficulty": int(row["difficulty"]),
            "apply_url": row["apply_url"].strip(),
            "source_url": row["source_url"].strip() or None,
            "last_verified_on": _parse_date(row["last_verified_on"]),
            "is_active": _parse_bool(row["is_active"]),
            "is_sample": _parse_bool(row["is_sample"]),
        }
        if scheme is None:
            scheme = Scheme(code=code, **fields)
            db.add(scheme)
        else:
            for k, v in fields.items():
                setattr(scheme, k, v)
        db.flush()
        for lang, s_name, s_desc in [
            ("en", scheme.name_en, scheme.description_en),
            ("kn", scheme.name_kn, scheme.description_kn),
        ]:
            t = db.get(SchemeTranslation, (scheme.id, lang))
            needs_rev = lang == "kn" and ("[verify]" in s_name or "[verify]" in s_desc)
            if t is None:
                db.add(
                    SchemeTranslation(
                        scheme_id=scheme.id,
                        lang=lang,
                        name=s_name,
                        description=s_desc,
                        needs_review=needs_rev,
                    )
                )
            else:
                t.name = s_name
                t.description = s_desc
                t.needs_review = needs_rev
        scheme_by_code[code] = scheme

        target_persona_codes = {
            c.strip() for c in row["persona_codes"].split(",") if c.strip()
        }
        existing_sp = db.scalars(
            select(SchemePersona).where(SchemePersona.scheme_id == scheme.id)
        ).all()
        existing_pid = {sp.persona_id for sp in existing_sp}
        target_pid = {persona_by_code[c].id for c in target_persona_codes}
        for sp in existing_sp:
            if sp.persona_id not in target_pid:
                db.delete(sp)
        for pid in target_pid - existing_pid:
            db.add(SchemePersona(scheme_id=scheme.id, persona_id=pid))

    # 7. Sample rules (replace per seeded scheme for idempotency)
    rules_by_scheme: dict[str, list[dict[str, str]]] = {}
    for row in _read_csv(base / "sample_rules.csv"):
        rules_by_scheme.setdefault(row["scheme_code"].strip(), []).append(row)

    for code, scheme in scheme_by_code.items():
        for existing_rule in db.scalars(
            select(EligibilityRule).where(EligibilityRule.scheme_id == scheme.id)
        ).all():
            db.delete(existing_rule)
        db.flush()
        for row in rules_by_scheme.get(code, []):
            attr = attr_by_code[row["attribute_code"].strip()]
            rule = EligibilityRule(
                scheme_id=scheme.id,
                group_no=int(row["group_no"]),
                attribute_id=attr.id,
                operator=row["operator"].strip(),
                value_json=_parse_json(row["value_json"]),
                reason_en=row["reason_en"].strip(),
                reason_kn=row["reason_kn"].strip(),
            )
            db.add(rule)
            db.flush()
            for lang, reason in [("en", rule.reason_en), ("kn", rule.reason_kn)]:
                db.add(
                    RuleTranslation(
                        rule_id=rule.id,
                        lang=lang,
                        reason=reason,
                        needs_review=(lang == "kn" and "[verify]" in reason),
                    )
                )

    # 8. Sample scheme documents
    for row in _read_csv(base / "sample_scheme_documents.csv"):
        scheme = scheme_by_code[row["scheme_code"].strip()]
        doc = doc_by_name[row["document_name_en"].strip()]
        is_mandatory = _parse_bool(row["is_mandatory"])
        sd = db.get(SchemeDocument, (scheme.id, doc.id))
        if sd is None:
            db.add(
                SchemeDocument(
                    scheme_id=scheme.id,
                    document_id=doc.id,
                    is_mandatory=is_mandatory,
                )
            )
        else:
            sd.is_mandatory = is_mandatory

    # 9. Optional Admin seed from environment variables (never hardcoded)
    if settings.admin_email.strip() and settings.admin_password.strip():
        admin_email = settings.admin_email.strip().lower()
        admin = db.scalar(select(Admin).where(Admin.email == admin_email))
        if admin is None:
            db.add(
                Admin(
                    email=admin_email,
                    password_hash=hash_password(settings.admin_password),
                )
            )

    db.commit()


def main() -> None:
    """CLI entrypoint for `python -m app.seed`."""
    with SessionLocal() as db:
        seed_all(db)


if __name__ == "__main__":
    main()
