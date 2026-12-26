"""Pure Simple Additive Weighting (SAW) ranking for eligible schemes (no DB or framework imports)."""

from dataclasses import dataclass
from datetime import date
from typing import Any


@dataclass(frozen=True)
class RankableScheme:
    """Scheme attributes required for SAW scoring."""

    id: int
    code: str
    name: str
    level: str
    benefit_type: str
    annual_benefit: float | None
    deadline: date | None
    is_rolling: bool
    difficulty: int
    reasons: list[str]
    is_sample: bool
    benefit_kind: str = "cash"
    verification_status: str = "unverified"
    personas: tuple[str, ...] = ()


@dataclass(frozen=True)
class RankedScheme:
    """Eligible scheme with deterministic SAW score and transparent breakdown."""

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
    personas: tuple[str, ...] = ()


def _normalize_weights(
    w_benefit: float, w_urgency: float, w_ease: float
) -> tuple[float, float, float]:
    total = w_benefit + w_urgency + w_ease
    if total <= 0:
        return (1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0)
    return (w_benefit / total, w_urgency / total, w_ease / total)


def _urgency_score(deadline: date | None, is_rolling: bool, today: date) -> float:
    if is_rolling or deadline is None:
        return 0.3
    days_left = max((deadline - today).days, 0)
    return 1.0 - min(days_left, 90) / 90.0


def _ease_score(difficulty: int) -> float:
    clamped = min(max(difficulty, 1), 5)
    return 1.0 - (clamped - 1) / 4.0


def rank_schemes(
    schemes: list[RankableScheme],
    *,
    w_benefit: float = 0.40,
    w_urgency: float = 0.25,
    w_ease: float = 0.35,
    today: date | None = None,
    user_persona: str | None = None,
) -> list[RankedScheme]:
    """Rank eligible schemes using SAW.

    Benefit is normalized only across `cash` schemes with a non-null `annual_benefit`.
    Schemes with `annual_benefit is None` or `benefit_kind != "cash"` receive 0.5 benefit score.
    """
    if not schemes:
        return []

    ref_date = today or date.today()
    wb, wu, we = _normalize_weights(w_benefit, w_urgency, w_ease)

    cash_benefits = [
        s.annual_benefit
        for s in schemes
        if s.benefit_kind == "cash" and s.annual_benefit is not None
    ]
    if cash_benefits:
        min_b = min(cash_benefits)
        max_b = max(cash_benefits)
        span = max_b - min_b
    else:
        min_b = 0.0
        span = 0.0

    ranked: list[RankedScheme] = []
    for s in schemes:
        if s.benefit_kind != "cash" or s.annual_benefit is None or span == 0:
            benefit_norm = 0.5
        else:
            benefit_norm = (s.annual_benefit - min_b) / span

        urgency_norm = _urgency_score(s.deadline, s.is_rolling, ref_date)
        ease_norm = _ease_score(s.difficulty)

        total_score = wb * benefit_norm + wu * urgency_norm + we * ease_norm
        breakdown = {
            "benefit": round(benefit_norm, 6),
            "urgency": round(urgency_norm, 6),
            "ease": round(ease_norm, 6),
            "weights": {
                "benefit": round(wb, 6),
                "urgency": round(wu, 6),
                "ease": round(we, 6),
            },
        }
        ranked.append(
            RankedScheme(
                id=s.id,
                code=s.code,
                name=s.name,
                level=s.level,
                benefit_type=s.benefit_type,
                annual_benefit=s.annual_benefit,
                deadline=s.deadline,
                score=round(total_score, 6),
                score_breakdown=breakdown,
                reasons=s.reasons,
                is_sample=s.is_sample,
                benefit_kind=s.benefit_kind,
                verification_status=s.verification_status,
                personas=s.personas,
            )
        )

    _level_order = {"state": 0, "central": 1, "private": 2, "csr": 3}
    ranked.sort(
        key=lambda r: (
            -r.score,
            0 if (user_persona and user_persona in r.personas) else 1,
            _level_order.get(r.level, 4),
            r.name,
        )
    )
    return ranked
