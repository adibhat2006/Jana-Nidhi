"""Pure deterministic eligibility rule evaluation (no DB or framework imports)."""

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class RuleStatus(str, Enum):
    """Three-valued rule evaluation result."""

    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class SchemeStatus(str, Enum):
    """Three-valued scheme eligibility result."""

    ELIGIBLE = "ELIGIBLE"
    NEED_INFO = "NEED_INFO"
    NOT_ELIGIBLE = "NOT_ELIGIBLE"


VALID_OPERATORS = frozenset(
    {"eq", "neq", "lt", "lte", "gt", "gte", "between", "in", "not_in"}
)


@dataclass(frozen=True)
class RuleSpec:
    """Immutable rule specification passed into the pure engine."""

    group_no: int
    attribute_code: str
    operator: str
    value: Any
    reason_en: str
    reason_kn: str
    reason: str | None = None


@dataclass(frozen=True)
class SchemeEvalResult:
    """Result of evaluating all rule groups for a single scheme."""

    status: SchemeStatus
    reasons: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)


def _is_number(val: Any) -> bool:
    return (
        isinstance(val, (int, float))
        and not isinstance(val, bool)
        and math.isfinite(val)
    )


def _compare_numeric(operator: str, answer: Any, target: Any) -> RuleStatus:
    if not _is_number(answer):
        return RuleStatus.FAIL
    if operator == "between":
        if not isinstance(target, (list, tuple)) or len(target) != 2:
            raise ValueError(
                f"Operator 'between' requires a 2-element list, got {target!r}"
            )
        lo, hi = target
        if not (_is_number(lo) and _is_number(hi)):
            raise ValueError(
                f"Operator 'between' bounds must be numbers, got {target!r}"
            )
        return RuleStatus.PASS if lo <= answer <= hi else RuleStatus.FAIL

    if not _is_number(target):
        raise ValueError(
            f"Operator '{operator}' requires a numeric target, got {target!r}"
        )

    ops = {
        "lt": answer < target,
        "lte": answer <= target,
        "gt": answer > target,
        "gte": answer >= target,
    }
    return RuleStatus.PASS if ops[operator] else RuleStatus.FAIL


def eval_rule(rule: RuleSpec, answers: dict[str, Any]) -> RuleStatus:
    """Evaluate a single rule against user answers using three-valued logic."""
    if rule.operator not in VALID_OPERATORS:
        raise ValueError(f"Unsupported operator: {rule.operator!r}")

    if rule.attribute_code not in answers or answers[rule.attribute_code] is None:
        return RuleStatus.UNKNOWN

    answer = answers[rule.attribute_code]
    target = rule.value

    if rule.operator in {"lt", "lte", "gt", "gte", "between"}:
        return _compare_numeric(rule.operator, answer, target)

    if rule.operator == "eq":
        if isinstance(target, bool) and not isinstance(answer, bool):
            return RuleStatus.FAIL
        if isinstance(answer, bool) and not isinstance(target, bool):
            return RuleStatus.FAIL
        return RuleStatus.PASS if answer == target else RuleStatus.FAIL

    if rule.operator == "neq":
        if isinstance(target, bool) and not isinstance(answer, bool):
            return RuleStatus.FAIL
        if isinstance(answer, bool) and not isinstance(target, bool):
            return RuleStatus.FAIL
        return RuleStatus.PASS if answer != target else RuleStatus.FAIL

    if rule.operator in {"in", "not_in"}:
        if not isinstance(target, (list, tuple, set, frozenset)):
            raise ValueError(
                f"Operator '{rule.operator}' requires a list target, got {target!r}"
            )
        contained = answer in target
        if rule.operator == "in":
            return RuleStatus.PASS if contained else RuleStatus.FAIL
        return RuleStatus.PASS if not contained else RuleStatus.FAIL

    raise ValueError(f"Unsupported operator: {rule.operator!r}")  # pragma: no cover


def eval_scheme(
    rules: list[RuleSpec], answers: dict[str, Any], lang: str = "en"
) -> SchemeEvalResult:
    """Evaluate all rule groups for a scheme (AND within group, OR across groups)."""
    if not rules:
        return SchemeEvalResult(status=SchemeStatus.ELIGIBLE, reasons=[], missing=[])

    groups: dict[int, list[RuleSpec]] = {}
    for rule in rules:
        groups.setdefault(rule.group_no, []).append(rule)

    passing_reasons: list[str] = []
    unknown_missing: list[str] = []
    any_pass_group = False
    any_unknown_group = False

    for group_no in sorted(groups):
        group_rules = groups[group_no]
        group_failed = False
        group_missing: list[str] = []
        group_reasons: list[str] = []

        for rule in group_rules:
            status = eval_rule(rule, answers)
            if status == RuleStatus.FAIL:
                group_failed = True
                break
            if status == RuleStatus.UNKNOWN:
                if rule.attribute_code not in group_missing:
                    group_missing.append(rule.attribute_code)
            else:
                reason = (
                    rule.reason
                    if rule.reason is not None
                    else (rule.reason_kn if lang == "kn" else rule.reason_en)
                )
                if reason not in group_reasons:
                    group_reasons.append(reason)

        if group_failed:
            continue
        if group_missing:
            any_unknown_group = True
            for attr_code in group_missing:
                if attr_code not in unknown_missing:
                    unknown_missing.append(attr_code)
        else:
            any_pass_group = True
            for reason in group_reasons:
                if reason not in passing_reasons:
                    passing_reasons.append(reason)

    if any_pass_group:
        return SchemeEvalResult(
            status=SchemeStatus.ELIGIBLE,
            reasons=passing_reasons,
            missing=[],
        )
    if any_unknown_group:
        return SchemeEvalResult(
            status=SchemeStatus.NEED_INFO,
            reasons=[],
            missing=unknown_missing,
        )
    return SchemeEvalResult(status=SchemeStatus.NOT_ELIGIBLE, reasons=[], missing=[])
