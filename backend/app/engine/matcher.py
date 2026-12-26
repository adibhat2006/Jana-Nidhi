"""Pure deterministic scheme pre-filtering and matching (no DB or framework imports)."""

from dataclasses import dataclass, field
from datetime import date
from typing import Any

from app.engine.assistant import select_next_question
from app.engine.ranking import RankableScheme, rank_schemes
from app.engine.rules import RuleSpec, SchemeStatus, eval_scheme


@dataclass(frozen=True)
class SchemeSpec:
    """Immutable scheme specification passed into the pure matcher."""

    id: int
    code: str
    name_en: str
    name_kn: str
    level: str
    state_code: str | None
    benefit_type: str
    annual_benefit_value: float | None
    deadline_date: date | None
    is_rolling: bool
    is_active: bool
    is_sample: bool
    persona_codes: frozenset[str]
    difficulty: int = 3
    benefit_kind: str = "cash"
    verification_status: str = "unverified"
    name: str | None = None
    rules: list[RuleSpec] = field(default_factory=list)


@dataclass(frozen=True)
class EligibleSchemeResult:
    """Matched eligible scheme output with SAW score and breakdown."""

    id: int
    code: str
    name: str
    level: str
    benefit_type: str
    annual_benefit: float | None
    deadline: date | None
    score: float
    score_breakdown: dict[str, Any]
    reasons: list[str]
    is_sample: bool
    benefit_kind: str = "cash"
    verification_status: str = "unverified"
    personas: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class NeedInfoSchemeResult:
    """Scheme needing additional answers to determine eligibility."""

    id: int
    code: str
    name: str
    missing: list[str]
    personas: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MatchOutput:
    """Complete deterministic match output for a persona and answer set."""

    eligible: list[EligibleSchemeResult]
    need_info: list[NeedInfoSchemeResult]
    next_question_code: str | None
    not_eligible_count: int


def is_scheme_applicable(
    scheme: SchemeSpec,
    persona_code: str | None,
    user_state: str | None,
    today: date,
) -> bool:
    """Pre-filter a scheme by active flag, persona (+ general), state, and deadline."""
    if not scheme.is_active:
        return False
    if (
        persona_code is not None
        and scheme.persona_codes
        and persona_code not in scheme.persona_codes
        and "general" not in scheme.persona_codes
    ):
        return False
    if (
        user_state is not None
        and scheme.state_code is not None
        and scheme.state_code != user_state
    ):
        return False
    return (
        scheme.is_rolling
        or scheme.deadline_date is None
        or scheme.deadline_date >= today
    )


def match_schemes(
    schemes: list[SchemeSpec],
    persona_code: str,
    answers: dict[str, Any],
    lang: str = "en",
    today: date | None = None,
    weights: tuple[float, float, float] = (0.40, 0.25, 0.35),
    display_order_map: dict[str, int] | None = None,
) -> MatchOutput:
    """Pre-filter active schemes, evaluate rules across all personas, rank via SAW, and pick next_question."""
    ref_date = today or date.today()
    raw_state = answers.get("state")
    user_state = raw_state if isinstance(raw_state, str) else None

    rankables: list[RankableScheme] = []
    need_info: list[NeedInfoSchemeResult] = []
    not_eligible_count = 0

    for scheme in schemes:
        if not is_scheme_applicable(scheme, persona_code, user_state, ref_date):
            continue

        result = eval_scheme(scheme.rules, answers, lang=lang)
        name = (
            scheme.name
            if scheme.name is not None
            else (scheme.name_kn if lang == "kn" else scheme.name_en)
        )

        if result.status == SchemeStatus.ELIGIBLE:
            rankables.append(
                RankableScheme(
                    id=scheme.id,
                    code=scheme.code,
                    name=name,
                    level=scheme.level,
                    benefit_type=scheme.benefit_type,
                    annual_benefit=scheme.annual_benefit_value,
                    deadline=scheme.deadline_date,
                    is_rolling=scheme.is_rolling,
                    difficulty=scheme.difficulty,
                    reasons=result.reasons,
                    is_sample=scheme.is_sample,
                    benefit_kind=scheme.benefit_kind,
                    verification_status=scheme.verification_status,
                    personas=tuple(sorted(scheme.persona_codes)),
                )
            )
        elif result.status == SchemeStatus.NEED_INFO:
            need_info.append(
                NeedInfoSchemeResult(
                    id=scheme.id,
                    code=scheme.code,
                    name=name,
                    missing=result.missing,
                    personas=sorted(scheme.persona_codes),
                )
            )
        else:
            not_eligible_count += 1

    ranked = rank_schemes(
        rankables,
        w_benefit=weights[0],
        w_urgency=weights[1],
        w_ease=weights[2],
        today=ref_date,
        user_persona=persona_code,
    )
    eligible = [
        EligibleSchemeResult(
            id=r.id,
            code=r.code,
            name=r.name,
            level=r.level,
            benefit_type=r.benefit_type,
            annual_benefit=r.annual_benefit,
            deadline=r.deadline,
            score=r.score,
            score_breakdown=r.score_breakdown,
            reasons=r.reasons,
            is_sample=r.is_sample,
            benefit_kind=r.benefit_kind,
            verification_status=r.verification_status,
            personas=list(r.personas),
        )
        for r in ranked
    ]

    need_info.sort(key=lambda s: (len(s.missing), s.name))
    next_q_code = select_next_question(
        [n.missing for n in need_info],
        display_order_map=display_order_map,
    )

    return MatchOutput(
        eligible=eligible,
        need_info=need_info,
        next_question_code=next_q_code,
        not_eligible_count=not_eligible_count,
    )
