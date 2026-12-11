"""SQLAlchemy ORM models for Jana-Nidhi."""

from datetime import date

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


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
    question_en: Mapped[str] = mapped_column(String(512), nullable=False)
    question_kn: Mapped[str] = mapped_column(String(512), nullable=False)
    help_en: Mapped[str | None] = mapped_column(String(512), nullable=True)
    help_kn: Mapped[str | None] = mapped_column(String(512), nullable=True)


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
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    name_kn: Mapped[str] = mapped_column(String(255), nullable=False)
    description_en: Mapped[str] = mapped_column(Text, nullable=False)
    description_kn: Mapped[str] = mapped_column(Text, nullable=False)
    level: Mapped[str] = mapped_column(String(16), nullable=False)
    state_code: Mapped[str | None] = mapped_column(String(16), nullable=True)
    provider: Mapped[str] = mapped_column(String(255), nullable=False)
    benefit_type: Mapped[str] = mapped_column(String(64), nullable=False)
    annual_benefit_value: Mapped[float] = mapped_column(
        Float, nullable=False, default=0.0
    )
    deadline_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_rolling: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    difficulty: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    apply_url: Mapped[str] = mapped_column(String(512), nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    last_verified_on: Mapped[date | None] = mapped_column(Date, nullable=True)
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


class SchemePersona(Base):
    """Many-to-many link between schemes and eligible personas."""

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
    reason_en: Mapped[str] = mapped_column(String(512), nullable=False)
    reason_kn: Mapped[str] = mapped_column(String(512), nullable=False)

    scheme: Mapped["Scheme"] = relationship(back_populates="rules")
    attribute: Mapped["Attribute"] = relationship()


class Document(Base):
    """Required or optional document type."""

    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name_en: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    name_kn: Mapped[str] = mapped_column(String(255), nullable=False)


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


class Reminder(Base):
    """Deadline reminder subscription."""

    __tablename__ = "reminders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    scheme_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False
    )
    remind_on: Mapped[date] = mapped_column(Date, nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False, default="email")
    sent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
