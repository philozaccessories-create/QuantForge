from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Sequence

import pandas as pd

Polarity = Literal["HIGH", "LOW"]
Tier = Literal["ST", "IT", "LT"]


@dataclass(frozen=True)
class SwingNode:
    tier: Tier
    polarity: Polarity
    index: int
    timestamp: pd.Timestamp
    price: float
    confirmed_index: int
    confirmed_timestamp: pd.Timestamp
    children: tuple["SwingNode", ...] = ()
    flank_left: tuple["SwingNode", ...] = ()
    flank_right: tuple["SwingNode", ...] = ()


def detect_short_term_swings_structural(
    df: pd.DataFrame,
    *,
    high_col: str = "high",
    low_col: str = "low",
    ts_col: str = "timestamp_utc",
    min_reversal_bars: int = 1,
    min_reversal_delta: float = 0.0,
    strict: bool = True,
) -> tuple[list[SwingNode], list[SwingNode]]:
    if min_reversal_bars < 1:
        raise ValueError("min_reversal_bars must be >= 1")

    highs = df[high_col].to_numpy(dtype=float)
    lows = df[low_col].to_numpy(dtype=float)
    timestamps = pd.to_datetime(df[ts_col], utc=True)

    n = len(df)
    if n == 0:
        return [], []

    st_highs: list[SwingNode] = []
    st_lows: list[SwingNode] = []

    state: Literal["SEEK_HIGH", "SEEK_LOW"] | None = None
    cand_idx = 0
    cand_high = highs[0]
    cand_low = lows[0]
    run_down = 0
    run_up = 0

    def _better_high(new_h: float, old_h: float) -> bool:
        return new_h > old_h if strict else new_h >= old_h

    def _better_low(new_l: float, old_l: float) -> bool:
        return new_l < old_l if strict else new_l <= old_l

    def _turned_down(i: int) -> bool:
        if i == 0:
            return False
        delta_ok = (cand_high - lows[i]) >= min_reversal_delta
        return run_down >= min_reversal_bars and delta_ok

    def _turned_up(i: int) -> bool:
        if i == 0:
            return False
        delta_ok = (highs[i] - cand_low) >= min_reversal_delta
        return run_up >= min_reversal_bars and delta_ok

    for i in range(1, n):
        h, l = highs[i], lows[i]

        if state is None:
            if _better_high(h, cand_high):
                cand_high, cand_idx = h, i
                run_down = 0
            else:
                run_down += 1

            if _better_low(l, cand_low):
                cand_low, cand_idx = l, i
                run_up = 0
            else:
                run_up += 1

            if _turned_down(i) and (cand_idx <= i - min_reversal_bars):
                st_highs.append(
                    SwingNode(
                        tier="ST",
                        polarity="HIGH",
                        index=cand_idx,
                        timestamp=timestamps.iloc[cand_idx],
                        price=float(cand_high),
                        confirmed_index=i,
                        confirmed_timestamp=timestamps.iloc[i],
                    )
                )
                state = "SEEK_LOW"
                cand_low, cand_idx = l, i
                run_up = 0
            elif _turned_up(i) and (cand_idx <= i - min_reversal_bars):
                st_lows.append(
                    SwingNode(
                        tier="ST",
                        polarity="LOW",
                        index=cand_idx,
                        timestamp=timestamps.iloc[cand_idx],
                        price=float(cand_low),
                        confirmed_index=i,
                        confirmed_timestamp=timestamps.iloc[i],
                    )
                )
                state = "SEEK_HIGH"
                cand_high, cand_idx = h, i
                run_down = 0
            continue

        if state == "SEEK_HIGH":
            if _better_high(h, cand_high):
                cand_high, cand_idx = h, i
                run_down = 0
            else:
                run_down += 1 if l <= lows[i - 1] else 0
                if _turned_down(i):
                    st_highs.append(
                        SwingNode(
                            tier="ST",
                            polarity="HIGH",
                            index=cand_idx,
                            timestamp=timestamps.iloc[cand_idx],
                            price=float(cand_high),
                            confirmed_index=i,
                            confirmed_timestamp=timestamps.iloc[i],
                        )
                    )
                    state = "SEEK_LOW"
                    cand_low, cand_idx = l, i
                    run_up = 0

        else:
            if _better_low(l, cand_low):
                cand_low, cand_idx = l, i
                run_up = 0
            else:
                run_up += 1 if h >= highs[i - 1] else 0
                if _turned_up(i):
                    st_lows.append(
                        SwingNode(
                            tier="ST",
                            polarity="LOW",
                            index=cand_idx,
                            timestamp=timestamps.iloc[cand_idx],
                            price=float(cand_low),
                            confirmed_index=i,
                            confirmed_timestamp=timestamps.iloc[i],
                        )
                    )
                    state = "SEEK_HIGH"
                    cand_high, cand_idx = h, i
                    run_down = 0

    return st_highs, st_lows


def _promote_around_center(
    constituents: Sequence[SwingNode],
    *,
    target_tier: Tier,
    strict: bool = True,
    max_flank_span: int | None = None,
) -> list[SwingNode]:
    m = len(constituents)
    if m < 3:
        return []

    polarity = constituents[0].polarity
    promoted: list[SwingNode] = []

    for mid_pos in range(1, m - 1):
        mid = constituents[mid_pos]

        left_start = 0 if max_flank_span is None else max(0, mid_pos - max_flank_span)
        right_end = m if max_flank_span is None else min(m, mid_pos + 1 + max_flank_span)

        left_flank = tuple(constituents[left_start:mid_pos])
        right_flank = tuple(constituents[mid_pos + 1 : right_end])
        if not left_flank or not right_flank:
            continue

        if polarity == "HIGH":
            left_ok = all(
                (x.price < mid.price if strict else x.price <= mid.price) for x in left_flank
            )
            right_ok = all(
                (x.price < mid.price if strict else x.price <= mid.price) for x in right_flank
            )
        else:
            left_ok = all(
                (x.price > mid.price if strict else x.price >= mid.price) for x in left_flank
            )
            right_ok = all(
                (x.price > mid.price if strict else x.price >= mid.price) for x in right_flank
            )

        if left_ok and right_ok:
            last_left = left_flank[-1]
            first_right = right_flank[0]
            conf_node = max(
                (last_left, first_right),
                key=lambda s: s.confirmed_index,
            )
            promoted.append(
                SwingNode(
                    tier=target_tier,
                    polarity=polarity,
                    index=mid.index,
                    timestamp=mid.timestamp,
                    price=mid.price,
                    confirmed_index=conf_node.confirmed_index,
                    confirmed_timestamp=conf_node.confirmed_timestamp,
                    children=(last_left, mid, first_right),
                    flank_left=left_flank,
                    flank_right=right_flank,
                )
            )

    return promoted


def build_nested_swings(
    df: pd.DataFrame,
    *,
    min_reversal_bars: int = 1,
    min_reversal_delta: float = 0.0,
    strict: bool = True,
    max_flank_span: int | None = None,
) -> dict[str, list[SwingNode]]:
    st_highs, st_lows = detect_short_term_swings_structural(
        df,
        min_reversal_bars=min_reversal_bars,
        min_reversal_delta=min_reversal_delta,
        strict=strict,
    )

    it_highs = _promote_around_center(
        st_highs, target_tier="IT", strict=strict, max_flank_span=max_flank_span
    )
    it_lows = _promote_around_center(
        st_lows, target_tier="IT", strict=strict, max_flank_span=max_flank_span
    )

    lt_highs = _promote_around_center(
        it_highs, target_tier="LT", strict=strict, max_flank_span=max_flank_span
    )
    lt_lows = _promote_around_center(
        it_lows, target_tier="LT", strict=strict, max_flank_span=max_flank_span
    )

    return {
        "st_highs": st_highs,
        "st_lows": st_lows,
        "it_highs": it_highs,
        "it_lows": it_lows,
        "lt_highs": lt_highs,
        "lt_lows": lt_lows,
    }


def confirmed_swings_as_of(swings: Sequence[SwingNode], bar_index: int) -> list[SwingNode]:
    return [s for s in swings if s.confirmed_index <= bar_index]
