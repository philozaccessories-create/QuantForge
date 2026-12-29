from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import pandas as pd


@dataclass(frozen=True)
class StructureConfig:
    require_ideal_formation: bool = False
    require_c2_or_c3_closure: bool = True
    max_wick_to_range: float = 0.65
    eq_tolerance: float = 0.0
    opposing_lookback: int = 3


def _sign(direction: str) -> int:
    d = direction.lower()
    if d in {"bullish", "long", "buy", "up"}:
        return 1
    if d in {"bearish", "short", "sell", "down"}:
        return -1
    return 0


def classify_candle_closure(df: pd.DataFrame, idx: int, sign: int) -> str:
    """
    Drive evidence:
    - C2 closure (Understanding Candle 2 Closures): sweeps C1 high/low, closes back inside C1 range.
    - C3 closure (Candle 3 Closure Guide): closes over/below C2 body without sweeping C2 high/low.
    """
    if idx < 2 or idx >= len(df) or sign == 0:
        return "neutral"

    c1 = df.iloc[idx - 2]
    c2 = df.iloc[idx - 1]
    cur = df.iloc[idx]

    c1_hi, c1_lo = float(c1["high"]), float(c1["low"])
    c2_hi, c2_lo = float(c2["high"]), float(c2["low"])
    c2_open, c2_close = float(c2["open"]), float(c2["close"])
    cur_close = float(cur["close"])

    if sign > 0:
        swept_c1 = float(cur["low"]) < c1_lo
        inside_c1 = c1_lo <= cur_close <= c1_hi
        if swept_c1 and inside_c1:
            return "c2_reversal"
        c2_body_top = max(c2_open, c2_close)
        if cur_close > c2_body_top and float(cur["low"]) >= c2_lo:
            return "c3_continuation"
    else:
        swept_c1 = float(cur["high"]) > c1_hi
        inside_c1 = c1_lo <= cur_close <= c1_hi
        if swept_c1 and inside_c1:
            return "c2_reversal"
        c2_body_bot = min(c2_open, c2_close)
        if cur_close < c2_body_bot and float(cur["high"]) <= c2_hi:
            return "c3_continuation"

    return "neutral"


def opposing_series_open(df: pd.DataFrame, idx: int, sign: int, lookback: int = 3) -> float | None:
    """Opening price of the opposing candle series that created the swing extreme (Ideal Formation)."""
    if idx <= 0 or idx >= len(df) or sign == 0:
        return None
    start = max(0, idx - lookback)
    prior = df.iloc[start:idx]
    if sign > 0:
        opp = prior[prior["close"] < prior["open"]]
    else:
        opp = prior[prior["close"] > prior["open"]]
    if opp.empty:
        return float(prior["open"].iloc[0])
    return float(opp["open"].iloc[0])


def has_protected_swing_break(df: pd.DataFrame, idx: int, sign: int, lookback: int = 3) -> bool:
    """
    Drive evidence (Protected Swings / Ideal Formation):
    Close must break through the series of opposing candles that created the swing point.
    """
    if idx <= lookback or idx >= len(df) or sign == 0:
        return False
    prior = df.iloc[idx - lookback : idx]
    close_now = float(df["close"].iloc[idx])
    if sign > 0:
        opp = prior[prior["close"] < prior["open"]]
        lvl = float(opp["high"].max()) if not opp.empty else float(prior["high"].max())
        return close_now > lvl
    opp = prior[prior["close"] > prior["open"]]
    lvl = float(opp["low"].min()) if not opp.empty else float(prior["low"].min())
    return close_now < lvl


def wick_ratio_ok(row: pd.Series, sign: int, max_ratio: float = 0.65) -> tuple[bool, float]:
    """
    Drive evidence (How to Trade Candle 2 / How to Trade Candle 3):
    Small opposing wick supports direct expansion; large wick signals exhausted range (wait for C3).
    """
    hi, lo = float(row["high"]), float(row["low"])
    rng = hi - lo
    if rng <= 1e-12:
        return False, 1.0
    body_top = max(float(row["open"]), float(row["close"]))
    body_bot = min(float(row["open"]), float(row["close"]))
    wick = (body_bot - lo) if sign > 0 else (hi - body_top)
    ratio = max(0.0, wick / rng)
    return ratio <= max_ratio, round(ratio, 3)


def eq_half_respected(df: pd.DataFrame, conf_idx: int, sign: int, tol: float = 0.0) -> tuple[bool, float]:
    """
    Drive evidence (Candle 3 Closure Guide / Candle 4):
    Mark the 50% EQ of the confirmation candle (C2 or C3).
    Bullish: price stays in upper half (>= EQ). Bearish: lower half (<= EQ).
    """
    if conf_idx < 0 or conf_idx >= len(df) or sign == 0:
        return False, 0.0
    c_row = df.iloc[conf_idx]
    eq = 0.5 * (float(c_row["high"]) + float(c_row["low"]))
    close_now = float(df["close"].iloc[conf_idx])
    if sign > 0:
        return close_now >= eq * (1.0 - tol), eq
    return close_now <= eq * (1.0 + tol), eq



def _closed_mid_pos(mid_df: pd.DataFrame, ts: pd.Timestamp, tf: str = "1h") -> int:
    if mid_df.empty:
        return -1
    offset = pd.tseries.frequencies.to_offset(tf)
    close_ts = mid_df.index + offset
    valid = int(close_ts.searchsorted(ts, side="right")) - 1
    return valid


def evaluate_structure(
    mid_df: pd.DataFrame,
    entry_df: pd.DataFrame,
    ts: pd.Timestamp,
    entry_idx: int,
    direction: str,
    cfg: StructureConfig = StructureConfig(),
) -> dict[str, Any]:
    sign = _sign(direction)
    if sign == 0 or mid_df.empty or entry_df.empty:
        return {"valid": False, "reason": "invalid_direction_or_empty"}

    mid_pos = _closed_mid_pos(mid_df, ts, getattr(cfg, "mid_tf", "1h"))
    if mid_pos < 2:
        return {"valid": False, "reason": "insufficient_mid_history"}

    closure_type = classify_candle_closure(mid_df, mid_pos, sign)
    protected_swing = has_protected_swing_break(mid_df, mid_pos, sign, lookback=cfg.opposing_lookback)
    ideal_formation = (closure_type in {"c2_reversal", "c3_continuation"}) and protected_swing
    opp_open = opposing_series_open(mid_df, mid_pos, sign, lookback=cfg.opposing_lookback)

    eq_ok, conf_eq = eq_half_respected(mid_df, mid_pos, sign, tol=cfg.eq_tolerance)
    wick_ok, wick_ratio = wick_ratio_ok(entry_df.iloc[entry_idx], sign, max_ratio=cfg.max_wick_to_range)

    if cfg.require_c2_or_c3_closure and closure_type == "neutral":
        return {"valid": False, "reason": "no_c2_or_c3_closure", "closure_type": closure_type}
    if cfg.require_ideal_formation and not ideal_formation:
        return {"valid": False, "reason": "not_ideal_formation", "closure_type": closure_type}
    if not wick_ok:
        return {"valid": False, "reason": "large_wick_exhaustion", "wick_ratio": wick_ratio}
    if not eq_ok:
        return {"valid": False, "reason": "eq_half_violated", "conf_eq": conf_eq}

    return {
        "valid": True,
        "reason": "ok",
        "closure_type": closure_type,
        "protected_swing": protected_swing,
        "ideal_formation": ideal_formation,
        "opposing_open": opp_open,
        "conf_eq": conf_eq,
        "wick_ratio": wick_ratio,
        "eq_ok": eq_ok,
    }
