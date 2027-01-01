from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Literal, Sequence

import pandas as pd

Polarity = Literal["HIGH", "LOW"]
Tier = Literal["ST", "IT", "LT"]
SwingStatus = Literal["FORMED", "CONFIRMED", "PROMOTED", "BROKEN", "INVALIDATED"]


@dataclass(frozen=True)
class AuthoritativeSwing:
    swing_id: str
    tier: Tier
    polarity: Polarity
    timeframe: str
    pivot_index: int
    pivot_timestamp: pd.Timestamp
    price: float
    confirmed_index: int
    confirmed_timestamp: pd.Timestamp
    available_at_index: int
    left_confirmer_id: str | None = None
    right_confirmer_id: str | None = None
    parent_id: str | None = None
    child_ids: tuple[str, ...] = ()
    status: SwingStatus = "CONFIRMED"
    broken_at_index: int | None = None
    broken_timestamp: pd.Timestamp | None = None


def _make_id(tier: Tier, polarity: Polarity, tf: str, idx: int) -> str:
    return f"{tf}:{tier}:{polarity}:{idx}"


def detect_st_swings(
    df: pd.DataFrame,
    *,
    timeframe: str,
    high_col: str = "high",
    low_col: str = "low",
    ts_col: str = "timestamp_utc",
    left_bars: int = 1,
    right_bars: int = 1,
    strict: bool = True,
) -> tuple[list[AuthoritativeSwing], list[AuthoritativeSwing]]:
    if left_bars < 1 or right_bars < 1:
        raise ValueError("left_bars and right_bars must be >= 1")

    highs = df[high_col].to_numpy(dtype=float)
    lows = df[low_col].to_numpy(dtype=float)
    ts = pd.to_datetime(df[ts_col], utc=True)

    st_highs: list[AuthoritativeSwing] = []
    st_lows: list[AuthoritativeSwing] = []

    n = len(df)
    for i in range(left_bars, n - right_bars):
        h_val = float(highs[i])
        left_h = highs[i - left_bars : i]
        right_h = highs[i + 1 : i + 1 + right_bars]
        h_ok = (
            (h_val > left_h.max() and h_val > right_h.max())
            if strict
            else (h_val >= left_h.max() and h_val >= right_h.max())
        )
        if h_ok:
            conf_idx = i + right_bars
            st_highs.append(
                AuthoritativeSwing(
                    swing_id=_make_id("ST", "HIGH", timeframe, i),
                    tier="ST",
                    polarity="HIGH",
                    timeframe=timeframe,
                    pivot_index=i,
                    pivot_timestamp=ts.iloc[i],
                    price=h_val,
                    confirmed_index=conf_idx,
                    confirmed_timestamp=ts.iloc[conf_idx],
                    available_at_index=conf_idx,
                    status="CONFIRMED",
                )
            )

        l_val = float(lows[i])
        left_l = lows[i - left_bars : i]
        right_l = lows[i + 1 : i + 1 + right_bars]
        l_ok = (
            (l_val < left_l.min() and l_val < right_l.min())
            if strict
            else (l_val <= left_l.min() and l_val <= right_l.min())
        )
        if l_ok:
            conf_idx = i + right_bars
            st_lows.append(
                AuthoritativeSwing(
                    swing_id=_make_id("ST", "LOW", timeframe, i),
                    tier="ST",
                    polarity="LOW",
                    timeframe=timeframe,
                    pivot_index=i,
                    pivot_timestamp=ts.iloc[i],
                    price=l_val,
                    confirmed_index=conf_idx,
                    confirmed_timestamp=ts.iloc[conf_idx],
                    available_at_index=conf_idx,
                    status="CONFIRMED",
                )
            )

    return st_highs, st_lows


def promote_immediate_neighbors(
    lower_swings: Sequence[AuthoritativeSwing],
    *,
    target_tier: Tier,
    strict: bool = True,
) -> tuple[list[AuthoritativeSwing], dict[str, str]]:
    if len(lower_swings) < 3:
        return [], {}

    polarity = lower_swings[0].polarity
    promoted: list[AuthoritativeSwing] = []
    child_to_parent: dict[str, str] = {}

    for i in range(1, len(lower_swings) - 1):
        left, mid, right = lower_swings[i - 1], lower_swings[i], lower_swings[i + 1]

        if polarity == "HIGH":
            valid = (
                (mid.price > left.price and mid.price > right.price)
                if strict
                else (mid.price >= left.price and mid.price >= right.price)
            )
        else:
            valid = (
                (mid.price < left.price and mid.price < right.price)
                if strict
                else (mid.price <= left.price and mid.price <= right.price)
            )

        if not valid:
            continue

        conf_idx = max(left.confirmed_index, right.confirmed_index)
        conf_ts = max(left.confirmed_timestamp, right.confirmed_timestamp)
        parent_id = _make_id(target_tier, polarity, mid.timeframe, mid.pivot_index)

        promoted.append(
            AuthoritativeSwing(
                swing_id=parent_id,
                tier=target_tier,
                polarity=polarity,
                timeframe=mid.timeframe,
                pivot_index=mid.pivot_index,
                pivot_timestamp=mid.pivot_timestamp,
                price=mid.price,
                confirmed_index=conf_idx,
                confirmed_timestamp=conf_ts,
                available_at_index=conf_idx,
                left_confirmer_id=left.swing_id,
                right_confirmer_id=right.swing_id,
                child_ids=(mid.swing_id,),
                status="CONFIRMED",
            )
        )
        child_to_parent[mid.swing_id] = parent_id

    return promoted, child_to_parent


def apply_breaks_no_lookahead(
    swings: Sequence[AuthoritativeSwing],
    df: pd.DataFrame,
    *,
    close_col: str = "close",
    ts_col: str = "timestamp_utc",
    parent_map: dict[str, str] | None = None,
) -> list[AuthoritativeSwing]:
    closes = df[close_col].to_numpy(dtype=float)
    ts = pd.to_datetime(df[ts_col], utc=True)
    parent_map = parent_map or {}
    n = len(df)

    out: list[AuthoritativeSwing] = []
    for s in swings:
        broken_idx: int | None = None
        for j in range(s.confirmed_index + 1, n):
            if s.polarity == "HIGH" and closes[j] > s.price:
                broken_idx = j
                break
            if s.polarity == "LOW" and closes[j] < s.price:
                broken_idx = j
                break

        parent_id = parent_map.get(s.swing_id)
        if broken_idx is not None:
            out.append(
                replace(
                    s,
                    parent_id=parent_id,
                    status="BROKEN",
                    broken_at_index=broken_idx,
                    broken_timestamp=ts.iloc[broken_idx],
                )
            )
        elif parent_id is not None:
            out.append(replace(s, parent_id=parent_id, status="PROMOTED"))
        else:
            out.append(s)
    return out


def build_authoritative_hierarchy(
    df: pd.DataFrame,
    *,
    timeframe: str,
    left_bars: int = 1,
    right_bars: int = 1,
    strict: bool = True,
) -> dict[str, list[AuthoritativeSwing]]:
    st_h, st_l = detect_st_swings(
        df, timeframe=timeframe, left_bars=left_bars, right_bars=right_bars, strict=strict
    )
    it_h, st_h_to_it = promote_immediate_neighbors(st_h, target_tier="IT", strict=strict)
    it_l, st_l_to_it = promote_immediate_neighbors(st_l, target_tier="IT", strict=strict)

    lt_h, it_h_to_lt = promote_immediate_neighbors(it_h, target_tier="LT", strict=strict)
    lt_l, it_l_to_lt = promote_immediate_neighbors(it_l, target_tier="LT", strict=strict)

    return {
        "st_highs": apply_breaks_no_lookahead(st_h, df, parent_map=st_h_to_it),
        "st_lows": apply_breaks_no_lookahead(st_l, df, parent_map=st_l_to_it),
        "it_highs": apply_breaks_no_lookahead(it_h, df, parent_map=it_h_to_lt),
        "it_lows": apply_breaks_no_lookahead(it_l, df, parent_map=it_l_to_lt),
        "lt_highs": apply_breaks_no_lookahead(lt_h, df, parent_map=it_h_to_lt),
        "lt_lows": apply_breaks_no_lookahead(lt_l, df, parent_map=it_l_to_lt),
    }


def swings_available_at(
    swings: Sequence[AuthoritativeSwing], bar_index: int
) -> list[AuthoritativeSwing]:
    return [s for s in swings if s.available_at_index <= bar_index]
