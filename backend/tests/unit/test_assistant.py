"""Unit tests for pure Eligibility Assistant in app.engine.assistant."""

from app.engine.assistant import select_next_question


def test_select_next_question_empty_returns_none():
    assert select_next_question([]) is None
    assert select_next_question([[], []]) is None


def test_select_next_question_picks_highest_impact_attribute():
    missing = [
        ["annual_income", "marks_percent"],
        ["annual_income", "category"],
        ["course_type"],
    ]
    assert select_next_question(missing) == "annual_income"


def test_select_next_question_deduplicates_within_single_scheme():
    # Two OR-groups in scheme 1 both missing 'age' -> counts once for scheme 1
    missing = [
        ["age", "age"],
        ["annual_income"],
        ["annual_income"],
    ]
    assert select_next_question(missing) == "annual_income"


def test_select_next_question_tie_breaks_by_display_order_then_code():
    missing = [
        ["marks_percent"],
        ["category"],
    ]
    order_map = {"category": 5, "marks_percent": 7}
    assert select_next_question(missing, display_order_map=order_map) == "category"

    # Same display_order -> code ascending
    same_order = {"zeta": 1, "alpha": 1}
    assert (
        select_next_question([["zeta"], ["alpha"]], display_order_map=same_order)
        == "alpha"
    )
