"""Unit tests for pure rule and scheme evaluation in app.engine.rules."""

import pytest

from app.engine.rules import RuleSpec, RuleStatus, SchemeStatus, eval_rule, eval_scheme


def _rule(op: str, val, attr: str = "x", group_no: int = 1) -> RuleSpec:
    return RuleSpec(
        group_no=group_no,
        attribute_code=attr,
        operator=op,
        value=val,
        reason_en=f"{attr} {op} {val}",
        reason_kn=f"KN:{attr} {op} {val}",
    )


@pytest.mark.parametrize(
    ("op", "target", "answer", "expected"),
    [
        ("eq", 10, 10, RuleStatus.PASS),
        ("eq", 10, 11, RuleStatus.FAIL),
        ("eq", True, True, RuleStatus.PASS),
        ("eq", True, False, RuleStatus.FAIL),
        ("eq", True, 1, RuleStatus.FAIL),
        ("eq", 1, True, RuleStatus.FAIL),
        ("neq", "private", "government", RuleStatus.PASS),
        ("neq", "private", "private", RuleStatus.FAIL),
        ("neq", False, True, RuleStatus.PASS),
        ("neq", False, 0, RuleStatus.FAIL),
        ("lt", 100, 99, RuleStatus.PASS),
        ("lt", 100, 100, RuleStatus.FAIL),
        ("lte", 100, 100, RuleStatus.PASS),
        ("lte", 100, 101, RuleStatus.FAIL),
        ("gt", 0, 0.1, RuleStatus.PASS),
        ("gt", 0, 0, RuleStatus.FAIL),
        ("gte", 60, 60, RuleStatus.PASS),
        ("gte", 60, 59, RuleStatus.FAIL),
        ("between", [18, 25], 18, RuleStatus.PASS),
        ("between", [18, 25], 25, RuleStatus.PASS),
        ("between", [18, 25], 17, RuleStatus.FAIL),
        ("between", [18, 25], 26, RuleStatus.FAIL),
        ("in", ["SC", "ST"], "SC", RuleStatus.PASS),
        ("in", ["SC", "ST"], "GEN", RuleStatus.FAIL),
        ("not_in", ["retired", "student"], "employed", RuleStatus.PASS),
        ("not_in", ["retired", "student"], "retired", RuleStatus.FAIL),
        ("lte", 100, True, RuleStatus.FAIL),
        ("lte", 100, "100", RuleStatus.FAIL),
    ],
)
def test_eval_rule_operators_and_boundaries(op, target, answer, expected):
    assert eval_rule(_rule(op, target), {"x": answer}) == expected


def test_eval_rule_unknown_on_missing_or_none():
    rule = _rule("lte", 250000, attr="annual_income")
    assert eval_rule(rule, {}) == RuleStatus.UNKNOWN
    assert eval_rule(rule, {"annual_income": None}) == RuleStatus.UNKNOWN


def test_eval_rule_invalid_inputs_raise():
    with pytest.raises(ValueError):
        eval_rule(_rule("regex", ".*"), {"x": "a"})
    with pytest.raises(ValueError):
        eval_rule(_rule("between", [10]), {"x": 10})
    with pytest.raises(ValueError):
        eval_rule(_rule("between", ["a", "b"]), {"x": 10})
    with pytest.raises(ValueError):
        eval_rule(_rule("lt", "not-a-number"), {"x": 10})
    with pytest.raises(ValueError):
        eval_rule(_rule("in", "not-a-list"), {"x": "a"})


def test_eval_scheme_zero_rules_is_eligible():
    res = eval_scheme([], {})
    assert res.status == SchemeStatus.ELIGIBLE
    assert res.reasons == []
    assert res.missing == []


def test_eval_scheme_and_group_unknown_and_fail_precedence():
    rules = [
        _rule("lte", 250000, attr="annual_income", group_no=1),
        _rule("gte", 75, attr="marks_percent", group_no=1),
    ]
    # One missing, one passing -> NEED_INFO
    res_unknown = eval_scheme(rules, {"annual_income": 200000})
    assert res_unknown.status == SchemeStatus.NEED_INFO
    assert res_unknown.missing == ["marks_percent"]

    # One failing, one missing -> NOT_ELIGIBLE (FAIL short-circuits AND group)
    res_fail = eval_scheme(rules, {"annual_income": 300000})
    assert res_fail.status == SchemeStatus.NOT_ELIGIBLE


def test_eval_scheme_or_groups_and_bilingual_reasons():
    rules = [
        _rule("gte", 60, attr="age", group_no=1),
        _rule("eq", True, attr="is_bpl", group_no=1),
        _rule("gte", 65, attr="age", group_no=2),
        _rule("lte", 120000, attr="annual_income", group_no=2),
    ]
    # Group 1 fails (not BPL), Group 2 passes -> ELIGIBLE with Group 2 Kannada reasons
    res = eval_scheme(
        rules, {"age": 65, "is_bpl": False, "annual_income": 120000}, lang="kn"
    )
    assert res.status == SchemeStatus.ELIGIBLE
    assert res.reasons == ["KN:age gte 65", "KN:annual_income lte 120000"]

    # Group 1 fails, Group 2 missing annual_income -> NEED_INFO
    res_need = eval_scheme(rules, {"age": 65, "is_bpl": False})
    assert res_need.status == SchemeStatus.NEED_INFO
    assert res_need.missing == ["annual_income"]
