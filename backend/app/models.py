"""SQLAlchemy ORM models for Jana-Nidhi."""

from datetime import UTC, date, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def pick_translation(translations: list, lang: str, fallback: str = "en"):
    """Pick translation row for `lang`, falling back to `fallback` (English)."""
    by_lang = {t.lang: t for t in translations}
    return by_lang.get(lang) or by_lang.get(fallback)


class Persona(Base):
    """Citizen persona category (e.g. student, employee)."""

    __tablename__ = "personas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False, index=True
    )
    name_en: Mapped[str] = mapped_column(String(128), nullable=False)
    name_kn: Mapped[str] = mapped_column(String(128), nullable=False)

    persona_attributes: Mapped[list["PersonaAttribute"]] = relationship(
        back_populates="persona", cascade="all, delete-orphan"
    )
    weight: Mapped["PersonaWeight | None"] = relationship(
        back_populates="persona", uselist=False, cascade="all, delete-orphan"
    )


class Attribute(Base):
    """Citizen eligibility attribute definition."""

    __tablename__ = "attributes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False, index=True
    )
    data_type: Mapped[str] = mapped_column(String(16), nullable=False)
    enum_options: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    # DEPRECATED: read from attribute_translations; dropped in a later migration.
    question_en: Mapped[str] = mapped_column(String(512), nullable=False)
    question_kn: Mapped[str] = mapped_column(String(512), nullable=False)
    help_en: Mapped[str | None] = mapped_column(String(512), nullable=True)
    help_kn: Mapped[str | None] = mapped_column(String(512), nullable=True)

    translations: Mapped[list["AttributeTranslation"]] = relationship(
        back_populates="attribute", cascade="all, delete-orphan"
    )


class AttributeTranslation(Base):
    """Localized question and help text for an attribute."""

    __tablename__ = "attribute_translations"

    attribute_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("attributes.id", ondelete="CASCADE"), primary_key=True
    )
    lang: Mapped[str] = mapped_column(String(8), primary_key=True)
    question: Mapped[str] = mapped_column(String(512), nullable=False)
    help: Mapped[str | None] = mapped_column(String(512), nullable=True)
    needs_review: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    attribute: Mapped["Attribute"] = relationship(back_populates="translations")


class PersonaAttribute(Base):
    """Ordered mapping of questions (attributes) to personas."""

    __tablename__ = "persona_attributes"

    persona_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("personas.id", ondelete="CASCADE"), primary_key=True
    )
    attribute_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("attributes.id", ondelete="CASCADE"), primary_key=True
    )
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    is_core: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    persona: Mapped["Persona"] = relationship(back_populates="persona_attributes")
    attribute: Mapped["Attribute"] = relationship()


class Scheme(Base):
    """Welfare or CSR scheme metadata."""

    __tablename__ = "schemes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False, index=True
    )
    # DEPRECATED: read from scheme_translations; dropped in a later migration.
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    name_kn: Mapped[str] = mapped_column(String(255), nullable=False)
    description_en: Mapped[str] = mapped_column(Text, nullable=False)
    description_kn: Mapped[str] = mapped_column(Text, nullable=False)
    level: Mapped[str] = mapped_column(String(16), nullable=False)
    state_code: Mapped[str | None] = mapped_column(String(16), nullable=True)
    provider: Mapped[str] = mapped_column(String(255), nullable=False)
    benefit_type: Mapped[str] = mapped_column(String(64), nullable=False)
    benefit_kind: Mapped[str] = mapped_column(
        String(16), nullable=False, default="cash"
    )
    annual_benefit_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    deadline_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_rolling: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    difficulty: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    apply_url: Mapped[str] = mapped_column(String(512), nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    last_verified_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    verification_status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="unverified"
    )
    verified_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    verified_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    verification_note: Mapped[str | None] = mapped_column(String(512), nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, index=True
    )
    is_sample: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    personas: Mapped[list["SchemePersona"]] = relationship(
        back_populates="scheme", cascade="all, delete-orphan"
    )
    rules: Mapped[list["EligibilityRule"]] = relationship(
        back_populates="scheme", cascade="all, delete-orphan"
    )
    documents: Mapped[list["SchemeDocument"]] = relationship(
        back_populates="scheme", cascade="all, delete-orphan"
    )
    translations: Mapped[list["SchemeTranslation"]] = relationship(
        back_populates="scheme", cascade="all, delete-orphan"
    )


class SchemeTranslation(Base):
    """Localized name and description for a scheme."""

    __tablename__ = "scheme_translations"

    scheme_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("schemes.id", ondelete="CASCADE"), primary_key=True
    )
    lang: Mapped[str] = mapped_column(String(8), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    needs_review: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    scheme: Mapped["Scheme"] = relationship(back_populates="translations")


class SchemePersona(Base):
    """Many-to-many link between schemes and display personas."""

    __tablename__ = "scheme_personas"

    scheme_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("schemes.id", ondelete="CASCADE"), primary_key=True
    )
    persona_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("personas.id", ondelete="CASCADE"), primary_key=True
    )

    scheme: Mapped["Scheme"] = relationship(back_populates="personas")
    persona: Mapped["Persona"] = relationship()


class EligibilityRule(Base):
    """Single eligibility condition belonging to an AND-group on a scheme."""

    __tablename__ = "eligibility_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scheme_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("schemes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    group_no: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    attribute_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("attributes.id", ondelete="CASCADE"), nullable=False
    )
    operator: Mapped[str] = mapped_column(String(16), nullable=False)
    value_json: Mapped[object] = mapped_column(JSON, nullable=False)
    # DEPRECATED: read from rule_translations; dropped in a later migration.
    reason_en: Mapped[str] = mapped_column(String(512), nullable=False)
    reason_kn: Mapped[str] = mapped_column(String(512), nullable=False)

    scheme: Mapped["Scheme"] = relationship(back_populates="rules")
    attribute: Mapped["Attribute"] = relationship()
    translations: Mapped[list["RuleTranslation"]] = relationship(
        back_populates="rule", cascade="all, delete-orphan"
    )


class RuleTranslation(Base):
    """Localized reason text for an eligibility rule."""

    __tablename__ = "rule_translations"

    rule_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("eligibility_rules.id", ondelete="CASCADE"),
        primary_key=True,
    )
    lang: Mapped[str] = mapped_column(String(8), primary_key=True)
    reason: Mapped[str] = mapped_column(String(512), nullable=False)
    needs_review: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    rule: Mapped["EligibilityRule"] = relationship(back_populates="translations")


class Document(Base):
    """Required or optional document type."""

    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # DEPRECATED: read from document_translations; dropped in a later migration.
    name_en: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    name_kn: Mapped[str] = mapped_column(String(255), nullable=False)

    translations: Mapped[list["DocumentTranslation"]] = relationship(
        back_populates="document", cascade="all, delete-orphan"
    )


class DocumentTranslation(Base):
    """Localized name for a document."""

    __tablename__ = "document_translations"

    document_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True
    )
    lang: Mapped[str] = mapped_column(String(8), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    needs_review: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    document: Mapped["Document"] = relationship(back_populates="translations")


class SchemeDocument(Base):
    """Many-to-many link between schemes and required documents."""

    __tablename__ = "scheme_documents"

    scheme_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("schemes.id", ondelete="CASCADE"), primary_key=True
    )
    document_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True
    )
    is_mandatory: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    scheme: Mapped["Scheme"] = relationship(back_populates="documents")
    document: Mapped["Document"] = relationship()


class PersonaWeight(Base):
    """SAW ranking weights per persona."""

    __tablename__ = "persona_weights"

    persona_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("personas.id", ondelete="CASCADE"), primary_key=True
    )
    w_benefit: Mapped[float] = mapped_column(Float, nullable=False)
    w_urgency: Mapped[float] = mapped_column(Float, nullable=False)
    w_ease: Mapped[float] = mapped_column(Float, nullable=False)

    persona: Mapped["Persona"] = relationship(back_populates="weight")


class Admin(Base):
    """Admin user account."""

    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)


class User(Base):
    """Registered citizen user account (email and/or phone)."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str | None] = mapped_column(
        String(255), unique=True, nullable=True, index=True
    )
    phone_number: Mapped[str | None] = mapped_column(
        String(20), unique=True, nullable=True, index=True
    )
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    preferred_lang: Mapped[str] = mapped_column(String(8), nullable=False, default="en")
    preferred_channel: Mapped[str] = mapped_column(
        String(16), nullable=False, default="email"
    )
    persona_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    profile_answers: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )


class OtpCode(Base):
    """Hashed one-time passcode for phone authentication."""

    __tablename__ = "otp_codes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    phone_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    code_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    purpose: Mapped[str] = mapped_column(String(16), nullable=False, default="login")
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    used: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )


class SearchHistory(Base):
    """Saved search history snapshot for a logged-in user."""

    __tablename__ = "search_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    persona_code: Mapped[str] = mapped_column(String(64), nullable=False)
    profile_answers: Mapped[dict] = mapped_column(JSON, nullable=False)
    match_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
    )


class Reminder(Base):
    """Deadline reminder / wishlist subscription."""

    __tablename__ = "reminders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    scheme_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False
    )
    remind_on: Mapped[date] = mapped_column(Date, nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False, default="email")
    sent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
