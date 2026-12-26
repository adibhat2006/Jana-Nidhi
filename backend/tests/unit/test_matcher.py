"""Unit tests for pure pre-filtering and matching in app.engine.matcher."""

from datetime import date

from app.engine.matcher import SchemeSpec, match_schemes
from app.engine.rules import RuleSpec


def _scheme(
    id_: int,
    code: str,
    *,
    benefit: float = 10000,
    state_code: str | None = None,
    deadline: date | None = None,
    is_rolling: bool = True,
    is_active: bool = True,
    personas: tuple[str, ...] = ("student",),
    rules: list[RuleSpec] | None = None,
) -> SchemeSpec:
    return SchemeSpec(
        id=id_,
        code=code,
        name_en=f"SAMPLE: {code}",
        name_kn=f"KN: {code}",
        level="central",
        state_code=state_code,
        benefit_type="scholarship",
        annual_benefit_value=benefit,
        deadline_date=deadline,
        is_rolling=is_rolling,
        is_active=is_active,
        is_sample=True,
        persona_codes=frozenset(personas),
        rules=rules or [],
    )


def test_prefilter_active_persona_state_and_deadline():
    today = date(2026, 12, 11)
    schemes = [
        _scheme(
            1, "OK_HIGH", benefit=30000, deadline=date(2027, 1, 1), is_rolling=False
        ),
        _scheme(2, "OK_LOW", benefit=10000, is_rolling=True),
        _scheme(3, "INACTIVE", is_active=False),
        _scheme(4, "OTHER_PERSONA_ELIGIBLE", benefit=25000, personas=("employee",)),
        _scheme(5, "UNIVERSAL_GENERAL", benefit=15000, personas=("general",)),
        _scheme(6, "WRONG_STATE", state_code="MH"),
        _scheme(7, "MATCH_STATE", benefit=20000, state_code="KA"),
        _scheme(8, "EXPIRED", deadline=date(2026, 12, 10), is_rolling=False),
    ]

    out = match_schemes(schemes, "student", {"state": "KA"}, today=today)
    assert [s.code for s in out.eligible] == [
        "OK_HIGH",
        "MATCH_STATE",
        "UNIVERSAL_GENERAL",
        "OK_LOW",
    ]
    assert out.not_eligible_count == 0
    assert out.need_info == []


def test_matcher_splits_eligible_need_info_and_not_eligible():
    today = date(2026, 12, 11)
    schemes = [
        _scheme(1, "ZERO_RULES", benefit=5000),
        _scheme(
            2,
            "NEED_TWO",
            rules=[
                RuleSpec(1, "a", "eq", 1, "a=1", "kn"),
                RuleSpec(1, "b", "eq", 2, "b=2", "kn"),
            ],
        ),
        _scheme(
            3,
            "NEED_ONE",
            rules=[RuleSpec(1, "a", "eq", 1, "a=1", "kn")],
        ),
        _scheme(
            4,
            "FAIL_ONE",
            rules=[RuleSpec(1, "age", "gte", 60, "60+", "kn")],
        ),
    ]

    out = match_schemes(schemes, "student", {"age": 20}, lang="kn", today=today)
    assert [s.code for s in out.eligible] == ["ZERO_RULES"]
    assert out.eligible[0].name == "KN: ZERO_RULES"
    assert [s.code for s in out.need_info] == ["NEED_ONE", "NEED_TWO"]
    assert out.not_eligible_count == 1
