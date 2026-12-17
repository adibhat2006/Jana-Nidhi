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
    annual_benefit: float
    deadline: date | None
    is_rolling: bool
    difficulty: int
    reasons: list[str]
    is_sample: bool


@dataclass(frozen=True)
class RankedScheme:
    """Eligible scheme with deterministic SAW score and transparent breakdown."""

    id: int
    code: str
    name: str
    level: str
    benefit_type: str
    annual_benefit: float
    deadline: date | None
    score: float
    score_breakdown: dict[str, Any]
    reasons: list[str]
    is_sample: bool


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
) -> list[RankedScheme]:
    """Rank eligible schemes using Simple Additive Weighting (SAW)."""
    if not schemes:
        return []

    ref_date = today or date.today()
    wb, wu, we = _normalize_weights(w_benefit, w_urgency, w_ease)

    benefits = [s.annual_benefit for s in schemes]
    min_b = min(benefits)
    max_b = max(benefits)
    span = max_b - min_b

    ranked: list[RankedScheme] = []
    for s in schemes:
        benefit_norm = 0.5 if span == 0 else (s.annual_benefit - min_b) / span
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
            )
        )

    ranked.sort(key=lambda r: (-r.score, -r.annual_benefit, r.id))
    return ranked
