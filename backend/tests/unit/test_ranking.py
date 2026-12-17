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

    # Exact score tie breaks by annual_benefit desc, then id asc
    tie_a = _item(10, "TIE_10", benefit=10000, is_rolling=True, difficulty=3)
    tie_b = _item(5, "TIE_5", benefit=10000, is_rolling=True, difficulty=3)
    tied = rank_schemes([tie_a, tie_b], today=today)
    assert [s.id for s in tied] == [5, 10]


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
