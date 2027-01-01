from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd

TRANSCRIPT_DR_COLUMNS = [
    "event_type",
    "direction",
    "htf_bias",
    "bias_alignment",
    "range_high",
    "range_low",
    "eq_price",
    "range_size",
    "first_liquidity_taken",
    "second_liquidity_taken",
    "first_sweep_time",
    "second_sweep_time",
    "first_swept_extreme",
    "second_swept_extreme",
    "displacement_time",
    "displacement_size",
    "displacement_atr_multiple",
    "available_at",
    "status",
    "is_proxy",
    "source_ids",
]


@dataclass(frozen=True)
class TranscriptRangeConfig:
    energy_atr_multiple: float = 1.25
    atr_period: int = 14
    refine_to_displacement_edge: bool = False


def normalise_ohlc(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [str(c).strip().lower() for c in out.columns]
    required = {"open", "high", "low", "close"}
    missing = sorted(required - set(out.columns))
    if missing:
        raise ValueError(f"OHLC DataFrame missing columns: {missing}")
    if not isinstance(out.index, pd.DatetimeIndex):
        raise ValueError("OHLC DataFrame requires a DatetimeIndex")
    out = out.sort_index()
    for col in required:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    return out.dropna(subset=list(required))


def compute_atr(market: pd.DataFrame, period: int = 14) -> pd.Series:
    prev_close = market["close"].shift(1)
    tr = pd.concat(
        [
            market["high"] - market["low"],
            (market["high"] - prev_close).abs(),
            (market["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return tr.rolling(period, min_periods=max(2, period // 2)).mean()


def build_transcript_dealing_ranges(
    df: pd.DataFrame,
    sweeps: pd.DataFrame,
    htf_bias: Optional[str] = None,
    config: TranscriptRangeConfig = TranscriptRangeConfig(),
    atr_series: Optional[pd.Series] = None,
) -> pd.DataFrame:
    """
    Build causal ICT-style dealing ranges from opposing liquidity sweeps
    and post-sweep displacement (research proxy; not full lecture fidelity).
    """
    if df is None or df.empty or sweeps is None or sweeps.empty:
        return pd.DataFrame(columns=TRANSCRIPT_DR_COLUMNS)

    required = {
        "event_time",
        "available_at",
        "liquidity_type",
        "direction",
        "swept_extreme",
    }
    missing = sorted(required - set(sweeps.columns))
    if missing:
        raise ValueError(f"Sweep data missing columns: {missing}")

    market = normalise_ohlc(df)
    if market.empty:
        return pd.DataFrame(columns=TRANSCRIPT_DR_COLUMNS)

    now = pd.Timestamp(market.index[-1])
    events = sweeps.copy()
    events["event_time"] = pd.to_datetime(events["event_time"])
    events["available_at"] = pd.to_datetime(events["available_at"])
    events = (
        events[events["available_at"] <= now]
        .sort_values(["available_at", "event_time"])
        .reset_index(drop=True)
    )
    if len(events) < 2:
        return pd.DataFrame(columns=TRANSCRIPT_DR_COLUMNS)

    atr = atr_series if atr_series is not None else compute_atr(market, config.atr_period)
    bias = str(htf_bias).lower() if htf_bias is not None else "unavailable"
    if bias not in ("bullish", "bearish"):
        bias = "unavailable"

    records = []
    for i in range(len(events) - 1):
        first = events.iloc[i]
        opposite = events.iloc[i + 1 :]
        opposite = opposite[opposite["liquidity_type"] != first["liquidity_type"]]
        if opposite.empty:
            continue

        second = opposite.iloc[0]
        t1 = pd.Timestamp(first["event_time"])
        t2 = pd.Timestamp(second["event_time"])
        if t2 <= t1:
            continue

        direction = str(second["direction"]).lower()
        if direction not in ("bullish", "bearish"):
            continue

        first_extreme = float(first["swept_extreme"])
        second_extreme = float(second["swept_extreme"])
        range_high = max(first_extreme, second_extreme)
        range_low = min(first_extreme, second_extreme)
        if range_high <= range_low:
            continue

        after = market.loc[market.index > t2]
        if after.empty:
            continue

        best = None
        for ts, candle in after.iterrows():
            scale = atr.loc[ts] if ts in atr.index else np.nan
            if pd.isna(scale) or float(scale) <= 0:
                continue
            body = float(candle["close"] - candle["open"])
            directional_body = body if direction == "bullish" else -body
            if directional_body <= 0:
                continue
            strength = directional_body / float(scale)
            if strength >= config.energy_atr_multiple:
                cand = (
                    strength,
                    directional_body,
                    pd.Timestamp(ts),
                    float(candle["high"]),
                    float(candle["low"]),
                )
                if best is None or cand[0] > best[0]:
                    best = cand

        if best is None:
            status = "liquidity_sequence_without_displacement"
            disp_time = pd.NaT
            disp_size = np.nan
            disp_mult = np.nan
            available_at = pd.Timestamp(second["available_at"])
        else:
            disp_mult, disp_size, disp_time, c_high, c_low = best
            available_at = disp_time
            status = "ict_range_validated"
            if config.refine_to_displacement_edge:
                if direction == "bullish":
                    range_low = max(range_low, c_low)
                else:
                    range_high = min(range_high, c_high)

        if bias == "unavailable":
            alignment = "bias_unavailable"
        elif bias == direction:
            alignment = "htf_aligned"
        else:
            alignment = "countertrend"

        if status == "ict_range_validated":
            if alignment == "countertrend":
                status = "countertrend_candidate"
            elif alignment == "bias_unavailable":
                status = "validated_bias_unavailable"
            else:
                status = "active_ict_candidate"

        records.append(
            {
                "event_type": "ict_dealing_range",
                "direction": direction,
                "htf_bias": bias,
                "bias_alignment": alignment,
                "range_high": range_high,
                "range_low": range_low,
                "eq_price": (range_high + range_low) / 2.0,
                "range_size": range_high - range_low,
                "first_liquidity_taken": first["liquidity_type"],
                "second_liquidity_taken": second["liquidity_type"],
                "first_sweep_time": t1,
                "second_sweep_time": t2,
                "first_swept_extreme": first_extreme,
                "second_swept_extreme": second_extreme,
                "displacement_time": disp_time,
                "displacement_size": disp_size,
                "displacement_atr_multiple": disp_mult,
                "available_at": available_at,
                "status": status,
                "is_proxy": True,
                "source_ids": "transcript_dr_v01",
            }
        )

    if not records:
        return pd.DataFrame(columns=TRANSCRIPT_DR_COLUMNS)

    return pd.DataFrame(records, columns=TRANSCRIPT_DR_COLUMNS).sort_values(
        "available_at"
    ).reset_index(drop=True)
