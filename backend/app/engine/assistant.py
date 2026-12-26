"""Deterministic Eligibility Assistant for selecting the highest-impact follow-up question."""

from collections import Counter


def select_next_question(
    need_info_missing: list[list[str]],
    display_order_map: dict[str, int] | None = None,
) -> str | None:
    """Return the missing attribute code that appears in the most need_info schemes.

    Prefers attributes in the user's persona question list (`display_order_map`);
    only falls back to attributes from other personas' schemes when persona attributes
    are exhausted. Ties break by lowest display_order, then attribute code ascending.
    """
    if not need_info_missing:
        return None

    counts: Counter[str] = Counter()
    for missing_list in need_info_missing:
        for attr_code in set(missing_list):
            counts[attr_code] += 1

    if not counts:
        return None

    order_map = display_order_map or {}
    return min(
        counts,
        key=lambda code: (
            0 if code in order_map else 1,
            -counts[code],
            order_map.get(code, 999999),
            code,
        ),
    )
