"""Unit tests for pure SAW ranking in app.engine.ranking."""

from datetime import date, timedelta

from app.engine.ranking import RankableScheme, rank_schemes


def _item(
    id_: int,
    code: str,
    *,
    benefit: float = 10000,
    deadline: date | None = None,
    is_rolling: bool = True,
    difficulty: int = 3,
) -> RankableScheme:
    return RankableScheme(
        id=id_,
        code=code,
        name=code,
        level="central",
        benefit_type="cash",
        annual_benefit=benefit,
        deadline=deadline,
        is_rolling=is_rolling,
        difficulty=difficulty,
        reasons=[],
        is_sample=True,
    )


def test_rank_empty_returns_empty():
    assert rank_schemes([]) == []


def test_rank_single_scheme_and_all_equal_benefit_gives_0_5():
    today = date(2026, 12, 17)
    single = rank_schemes(
        [_item(1, "A", benefit=20000, is_rolling=True, difficulty=3)], today=today
    )
    assert len(single) == 1
    assert single[0].score_breakdown["benefit"] == 0.5
    assert single[0].score_breakdown["urgency"] == 0.3
    assert single[0].score_breakdown["ease"] == 0.5
    assert 0.0 <= single[0].score <= 1.0

    equal_pair = rank_schemes(
        [
            _item(1, "A", benefit=10000, is_rolling=True, difficulty=1),
            _item(2, "B", benefit=10000, is_rolling=True, difficulty=5),
        ],
        today=today,
    )
    assert equal_pair[0].score_breakdown["benefit"] == 0.5
    assert equal_pair[1].score_breakdown["benefit"] == 0.5
    assert [s.code for s in equal_pair] == ["A", "B"]


def test_rank_weights_normalization_and_different_weights_change_order():
    today = date(2026, 12, 17)
    high_benefit_hard = _item(
        1, "HIGH_HARD", benefit=50000, is_rolling=True, difficulty=5
    )
    low_benefit_easy = _item(
        2, "LOW_EASY", benefit=10000, is_rolling=True, difficulty=1
    )

    # Benefit-heavy weights (unnormalized 6 / 2 / 2 -> 0.6 / 0.2 / 0.2): HIGH_HARD wins
    res_benefit = rank_schemes(
        [high_benefit_hard, low_benefit_easy],
        w_benefit=6.0,
        w_urgency=2.0,
        w_ease=2.0,
        today=today,
    )
    assert [s.code for s in res_benefit] == ["HIGH_HARD", "LOW_EASY"]
    assert abs(sum(res_benefit[0].score_breakdown["weights"].values()) - 1.0) < 1e-5

    # Ease-heavy weights (0.2 / 0.2 / 0.6): LOW_EASY wins
    res_ease = rank_schemes(
        [high_benefit_hard, low_benefit_easy],
        w_benefit=0.2,
        w_urgency=0.2,
        w_ease=0.6,
        today=today,
    )
    assert [s.code for s in res_ease] == ["LOW_EASY", "HIGH_HARD"]


def test_rank_urgency_deadline_and_deterministic_tie_break():
    today = date(2026, 12, 17)
    urgent = _item(
        1,
        "URGENT",
        benefit=10000,
        deadline=today + timedelta(days=9),
        is_rolling=False,
        difficulty=3,
    )
    rolling = _item(2, "ROLLING", benefit=10000, is_rolling=True, difficulty=3)
    distant = _item(
        3,
        "DISTANT",
        benefit=10000,
        deadline=today + timedelta(days=120),
        is_rolling=False,
        difficulty=3,
    )
    res = rank_schemes([distant, rolling, urgent], today=today)
    assert [s.code for s in res] == ["URGENT", "ROLLING", "DISTANT"]
    assert res[0].score_breakdown["urgency"] == 0.9
    assert res[1].score_breakdown["urgency"] == 0.3
    assert res[2].score_breakdown["urgency"] == 0.0

    # Exact score tie breaks by persona match, level, then name asc
    tie_a = _item(10, "TIE_B", benefit=10000, is_rolling=True, difficulty=3)
    tie_b = _item(5, "TIE_A", benefit=10000, is_rolling=True, difficulty=3)
    tied = rank_schemes([tie_a, tie_b], today=today)
    assert [s.code for s in tied] == ["TIE_A", "TIE_B"]


def test_rank_zero_weights_fallback():
    today = date(2026, 12, 17)
    res = rank_schemes(
        [_item(1, "A", benefit=10000, is_rolling=True, difficulty=1)],
        w_benefit=0.0,
        w_urgency=0.0,
        w_ease=0.0,
        today=today,
    )
    assert abs(sum(res[0].score_breakdown["weights"].values()) - 1.0) < 1e-4


def test_rank_cash_only_normalization_and_null_benefit_scores_half():
    today = date(2026, 12, 17)
    cash_low = _item(1, "CASH_LOW", benefit=1000, is_rolling=True, difficulty=3)
    cash_high = _item(2, "CASH_HIGH", benefit=9000, is_rolling=True, difficulty=3)
    cash_null = RankableScheme(
        id=3,
        code="CASH_NULL",
        name="CASH_NULL",
        level="central",
        benefit_type="cash",
        benefit_kind="cash",
        annual_benefit=None,
        deadline=None,
        is_rolling=True,
        difficulty=3,
        reasons=[],
        is_sample=False,
    )
    cover_huge = RankableScheme(
        id=4,
        code="COVER_HUGE",
        name="COVER_HUGE",
        level="central",
        benefit_type="insurance",
        benefit_kind="cover",
        annual_benefit=500000,
        deadline=None,
        is_rolling=True,
        difficulty=3,
        reasons=[],
        is_sample=False,
    )

    res = rank_schemes([cash_low, cash_high, cash_null, cover_huge], today=today)
    by_code = {r.code: r for r in res}
    # Cover scheme's 500,000 must NOT skew cash min-max (1000..9000)
    assert by_code["CASH_HIGH"].score_breakdown["benefit"] == 1.0
    assert by_code["CASH_LOW"].score_breakdown["benefit"] == 0.0
    assert by_code["CASH_NULL"].score_breakdown["benefit"] == 0.5
    assert by_code["COVER_HUGE"].score_breakdown["benefit"] == 0.5


def test_rank_tie_break_persona_then_state_before_central_then_name():
    today = date(2026, 12, 17)
    s_central_other = RankableScheme(
        id=1,
        code="C_OTHER",
        name="Alpha Central",
        level="central",
        benefit_type="cash",
        benefit_kind="cash",
        annual_benefit=10000,
        deadline=None,
        is_rolling=True,
        difficulty=3,
        reasons=[],
        is_sample=False,
        personas=("general",),
    )
    s_state_other = RankableScheme(
        id=2,
        code="S_OTHER",
        name="Zeta State",
        level="state",
        benefit_type="cash",
        benefit_kind="cash",
        annual_benefit=10000,
        deadline=None,
        is_rolling=True,
        difficulty=3,
        reasons=[],
        is_sample=False,
        personas=("general",),
    )
    s_central_match = RankableScheme(
        id=3,
        code="C_MATCH",
        name="Beta Central",
        level="central",
        benefit_type="cash",
        benefit_kind="cash",
        annual_benefit=10000,
        deadline=None,
        is_rolling=True,
        difficulty=3,
        reasons=[],
        is_sample=False,
        personas=("student",),
    )
    s_state_match = RankableScheme(
        id=4,
        code="S_MATCH",
        name="Gamma State",
        level="state",
        benefit_type="cash",
        benefit_kind="cash",
        annual_benefit=10000,
        deadline=None,
        is_rolling=True,
        difficulty=3,
        reasons=[],
        is_sample=False,
        personas=("student",),
    )

    ranked = rank_schemes(
        [s_central_other, s_state_other, s_central_match, s_state_match],
        today=today,
        user_persona="student",
    )
    assert [r.code for r in ranked] == ["S_MATCH", "C_MATCH", "S_OTHER", "C_OTHER"]
