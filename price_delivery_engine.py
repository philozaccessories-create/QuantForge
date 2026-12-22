"""
QUANTFORGE — INTEGRATED PRICE DELIVERY ENGINE
Version: 0.1.0

Purpose
-------
Integrates TTrades price-delivery research into one deterministic context
engine. It does not place orders or claim a profitable strategy.

Input contract
--------------
- OHLC data in a pandas DataFrame.
- DatetimeIndex must be timezone-aware.
- Index timestamps represent candle OPEN times.
- Historical candles supplied to this engine are assumed completed.
- All internal timestamps are converted to UTC.
- New York session calculations use America/New_York (DST-aware).

Primary source groups
--------------------
Price phases:       #2, #7, #17, #26, #79
Daily bias:         #21, #23, #105
Candle anatomy:     #24, #43, #66, #80, #95
Time/session:       #9, #11, #35, #61, #62, #97
Weekly profiles:    #27, #41, #44, #69, #108
Manipulation:       #52, #59, #89
Continuation:       #7, #88, #90, #110
Framework:          #85

All thresholds are configurable. Source concepts are not treated as
statistically validated trading edges.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any, Iterable
import math

import numpy as np
import pandas as pd


ENGINE_NAME = "QuantForge Price Delivery Engine"
ENGINE_VERSION = "0.1.0"
UTC = "UTC"
NY = "America/New_York"

OHLC = ["open", "high", "low", "close"]


# ---------------------------------------------------------------------
# 1. SOURCE REGISTER
# ---------------------------------------------------------------------

SOURCE_REGISTER = {
    "#2": {
        "title": "Phases of Price: Putting it all Together",
        "concepts": ["integrated_phases", "phase_transitions", "bias_context"],
    },
    "#7": {
        "title": "Phases of Price – Part 2: Expansion",
        "concepts": ["expansion", "protected_swings", "continuation"],
    },
    "#9": {
        "title": "When To Take Entries For Trading Expansions (Time & Range)",
        "concepts": ["entry_timing", "remaining_time", "remaining_range"],
    },
    "#11": {
        "title": "ICT London Reversal & New York Continuation Explained",
        "concepts": ["london_reversal", "new_york_continuation"],
    },
    "#17": {
        "title": "Mastering Price Reversals: Expansion Met with Expansion",
        "concepts": ["opposing_expansion", "reversal"],
    },
    "#21": {
        "title": "Easy Daily Bias Using a Mechanical Trading Framework",
        "concepts": ["daily_bias", "previous_day", "equilibrium"],
    },
    "#23": {
        "title": "How to Use Average Daily Range (ADR) with PDH / PDL",
        "concepts": ["adr", "range_budget", "previous_day_levels"],
    },
    "#24": {
        "title": "Understanding Candles in Trading: OHLC",
        "concepts": ["ohlc", "candle_anatomy"],
    },
    "#26": {
        "title": "Phases of Price – Part 1: Consolidation",
        "concepts": ["consolidation", "range_boundaries", "breakout"],
    },
    "#27": {
        "title": "Weekly Profile – TGIF Setup",
        "concepts": ["weekly_tgif", "friday_retracement"],
    },
    "#35": {
        "title": "Important Time Levels: Key Areas for Trading",
        "concepts": ["time_levels", "session_windows"],
    },
    "#41": {
        "title": "Weekly Profile for Daily Bias – Consolidation Reversal",
        "concepts": ["weekly_consolidation_reversal"],
    },
    "#43": {
        "title": "Master Candlestick Wicks for Reversal Trading Success",
        "concepts": ["wick_midpoint", "wick_respect"],
    },
    "#44": {
        "title": "Weekly Profile for Daily Bias – Midweek Reversal",
        "concepts": ["weekly_midweek_reversal"],
    },
    "#52": {
        "title": "Seek and Destroy Daily Profile in Trading",
        "concepts": ["seek_and_destroy", "two_sided_sweeps", "no_trade"],
    },
    "#59": {
        "title": "How to Trade Breakouts (Failure to Manipulate)",
        "concepts": ["failed_manipulation", "breakout_continuation"],
    },
    "#61": {
        "title": "New York Reversal Explained: Daily Profile Strategy",
        "concepts": ["new_york_reversal", "unfinished_htf_objective"],
    },
    "#62": {
        "title": "Intraday Reversals: How to Confirm High or Low of Day",
        "concepts": ["daily_extreme_confirmation", "session_confirmation"],
    },
    "#66": {
        "title": "Wick Size and Candle Reversals",
        "concepts": ["wick_efficiency", "range_consumption"],
    },
    "#69": {
        "title": "Weekly Profile for Daily Bias – Classic Expansion",
        "concepts": ["weekly_classic_expansion"],
    },
    "#79": {
        "title": "Phases of Price – Part 3: Retracements",
        "concepts": ["retracement", "pullback"],
    },
    "#80": {
        "title": "Trading Reversals",
        "concepts": ["reversal_confirmation", "continuation_after_reversal"],
    },
    "#85": {
        "title": "A Simple 3-Step Trading Model",
        "concepts": ["three_step_framework", "profile_timing"],
    },
    "#88": {
        "title": "Continuation",
        "concepts": ["continuation_sequence", "candle_2_3_4"],
    },
    "#89": {
        "title": "Broadening Formations: Liquidity, Power of Three & Daily Profiles",
        "concepts": ["broadening_range", "repeated_sweeps", "seek_and_destroy"],
    },
    "#90": {
        "title": "Stop Trading Reversals: Continuation Trading Strategy",
        "concepts": ["continuation_entry", "reversal_execution_separation"],
    },
    "#95": {
        "title": "Let The Wick Form, Trade The Body",
        "concepts": ["protected_wick", "cisd_confirmation", "invalidation"],
    },
    "#97": {
        "title": "New York Manipulation Daily Profile",
        "concepts": ["new_york_manipulation", "london_consolidation"],
    },
    "#105": {
        "title": "ICT Daily Bias: Most Simple Mechanical Framework",
        "concepts": ["liquidity_daily_bias", "pdh_pdl_pwh_pwl"],
    },
    "#108": {
        "title": "Weekly Profile for Daily Bias – Intraweek Reversal",
        "concepts": ["weekly_intraweek_reversal"],
    },
    "#109": {
        "title": "Why Most Traders Fail with ICT",
        "concepts": ["process_discipline", "confluence_overload", "execution_errors"],
    },
    "#110": {
        "title": "Aligning Expansion Candles for Strong Trends",
        "concepts": ["multi_timeframe_alignment", "expansion_alignment"],
    },
}


# ---------------------------------------------------------------------
# 2. CONFIGURATION
# ---------------------------------------------------------------------

@dataclass
class PriceDeliveryConfig:
    timezone: str = NY

    # Candle anatomy
    expansion_body_ratio: float = 0.60
    expansion_close_location: float = 0.75
    small_opposing_wick_ratio: float = 0.20
    large_wick_ratio: float = 0.45

    # Range / consolidation
    consolidation_lookback: int = 12
    consolidation_max_range_atr: float = 2.5
    breakout_buffer_atr: float = 0.05

    # Volatility
    atr_period: int = 14
    adr_period: int = 20

    # Daily / weekly bias
    bias_minimum_body_ratio: float = 0.35
    equilibrium_tolerance_atr: float = 0.10

    # Time / range filters
    preferred_entry_elapsed_max: float = 0.50
    late_entry_elapsed_min: float = 0.75
    minimum_remaining_range_ratio: float = 0.15

    # Wick midpoint rule from #43
    wick_midpoint_confirmation: bool = True

    # Session windows in New York local time.
    # Source time labels are preserved as local wall-clock times.
    asia_start: str = "20:00"
    asia_end: str = "00:00"
    london_start: str = "02:00"
    london_end: str = "05:00"
    ny_start: str = "08:30"
    ny_end: str = "12:00"

    # Profiles / classification
    two_sided_sweep_lookback: int = 12
    weekly_early_days: int = 2
    weekly_expansion_min_days: int = 2

    # Data quality
    require_ohlc_validity: bool = True


# ---------------------------------------------------------------------
# 3. VALIDATION AND TIME UTILITIES
# ---------------------------------------------------------------------

def validate_ohlc(data: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame")

    if not isinstance(data.index, pd.DatetimeIndex):
        raise TypeError("data must have a DatetimeIndex")

    if data.index.tz is None:
        raise ValueError("DatetimeIndex must be timezone-aware")

    missing = [c for c in OHLC if c not in data.columns]
    if missing:
        raise ValueError(f"Missing required OHLC columns: {missing}")

    df = data.copy()
    df.index = df.index.tz_convert(UTC)
    df = df.sort_index()

    if df.index.has_duplicates:
        raise ValueError("Duplicate timestamps are not allowed")

    for col in OHLC:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if df[OHLC].isna().any().any():
        raise ValueError("OHLC contains missing or non-numeric values")

    invalid = (
        (df["high"] < df[["open", "close", "low"]].max(axis=1))
        | (df["low"] > df[["open", "close", "high"]].min(axis=1))
        | (df["high"] < df["low"])
    )

    if invalid.any():
        raise ValueError(f"Invalid OHLC rows: {int(invalid.sum())}")

    if "volume" in df.columns:
        df["volume"] = pd.to_numeric(df["volume"], errors="coerce")
        if df["volume"].isna().any() or (df["volume"] < 0).any():
            raise ValueError("Invalid volume values")

    return df


def infer_interval(data: pd.DataFrame) -> pd.Timedelta:
    diffs = data.index.to_series().diff().dropna()
    if diffs.empty:
        raise ValueError("At least two candles are required")
    return diffs.median()


def bar_availability_times(data: pd.DataFrame) -> pd.Series:
    """
    Index is candle-open time. A completed candle becomes available
    one inferred base interval after its open.
    """
    interval = infer_interval(data)
    return pd.Series(data.index + interval, index=data.index)


def _time_minutes(value: str) -> int:
    h, m = value.split(":")
    return int(h) * 60 + int(m)


def _in_clock_window(index: pd.DatetimeIndex, start: str, end: str):
    local = index.tz_convert(NY)
    minute = local.hour * 60 + local.minute
    a, b = _time_minutes(start), _time_minutes(end)

    if a <= b:
        return (minute >= a) & (minute < b)

    return (minute >= a) | (minute < b)


def _session_day(index: pd.DatetimeIndex):
    """Return the FX trading-date label for the 17:00 New York rollover.

    Bars before 17:00 carry the current New York date; bars at/after
    17:00 carry the next date. Conversion through the NY timezone keeps
    the rule correct across daylight-saving changes.
    """
    local = index.tz_convert(NY)
    labels = []
    for ts in local:
        day = pd.Timestamp(ts.date())
        if ts.hour >= 17:
            day += pd.Timedelta(days=1)
        labels.append(day.date())
    return pd.Index(labels, name="trading_day")

def _safe_ratio(numerator, denominator):
    if denominator is None or not np.isfinite(denominator) or denominator == 0:
        return np.nan
    return numerator / denominator


# ---------------------------------------------------------------------
# 4. CANDLE ANATOMY — #24, #43, #66, #80, #95
# ---------------------------------------------------------------------

def calculate_candle_features(data: pd.DataFrame) -> pd.DataFrame:
    df = validate_ohlc(data)
    out = pd.DataFrame(index=df.index)

    candle_range = (df["high"] - df["low"]).clip(lower=0)
    body_high = df[["open", "close"]].max(axis=1)
    body_low = df[["open", "close"]].min(axis=1)
    body = (df["close"] - df["open"]).abs()

    upper_wick = (df["high"] - body_high).clip(lower=0)
    lower_wick = (body_low - df["low"]).clip(lower=0)

    out["candle_range"] = candle_range
    out["body"] = body
    out["body_ratio"] = body / candle_range.replace(0, np.nan)
    out["upper_wick"] = upper_wick
    out["lower_wick"] = lower_wick
    out["upper_wick_ratio"] = upper_wick / candle_range.replace(0, np.nan)
    out["lower_wick_ratio"] = lower_wick / candle_range.replace(0, np.nan)
    out["close_location"] = (
        (df["close"] - df["low"]) / candle_range.replace(0, np.nan)
    )
    out["direction"] = np.select(
        [df["close"] > df["open"], df["close"] < df["open"]],
        ["bullish", "bearish"],
        default="neutral",
    )

    out["dominant_wick"] = np.select(
        [
            out["upper_wick_ratio"] > out["lower_wick_ratio"],
            out["lower_wick_ratio"] > out["upper_wick_ratio"],
        ],
        ["upper", "lower"],
        default="balanced",
    )

    out["is_doji_like"] = out["body_ratio"].fillna(0) <= 0.15
    out["is_large_upper_wick"] = out["upper_wick_ratio"] >= 0.45
    out["is_large_lower_wick"] = out["lower_wick_ratio"] >= 0.45

    out["bullish_expansion_candle"] = (
        (out["direction"] == "bullish")
        & (out["body_ratio"] >= 0.60)
        & (out["close_location"] >= 0.75)
        & (out["upper_wick_ratio"] <= 0.20)
    )

    out["bearish_expansion_candle"] = (
        (out["direction"] == "bearish")
        & (out["body_ratio"] >= 0.60)
        & (out["close_location"] <= 0.25)
        & (out["lower_wick_ratio"] <= 0.20)
    )

    out["bullish_rejection_candidate"] = (
        (out["lower_wick_ratio"] >= 0.45)
        & (out["close_location"] > 0.50)
    )

    out["bearish_rejection_candidate"] = (
        (out["upper_wick_ratio"] >= 0.45)
        & (out["close_location"] < 0.50)
    )

    # Wick midpoint is a reference, not automatic proof of reversal.
    out["upper_wick_midpoint"] = (
        df["high"] + body_high
    ) / 2

    out["lower_wick_midpoint"] = (
        df["low"] + body_low
    ) / 2

    return out


def calculate_atr(data: pd.DataFrame, period: int = 14) -> pd.Series:
    df = validate_ohlc(data)
    previous_close = df["close"].shift(1)

    tr = pd.concat(
        [
            df["high"] - df["low"],
            (df["high"] - previous_close).abs(),
            (df["low"] - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)

    return tr.rolling(period, min_periods=period).mean().rename("atr")


# ---------------------------------------------------------------------
# 5. DAILY / WEEKLY BAR CONSTRUCTION — #21, #23, #27, #41, #44, #69, #108
# ---------------------------------------------------------------------

def resample_trading_bars(
    data: pd.DataFrame,
    timeframe: str = "1D",
) -> pd.DataFrame:
    """
    Resample using New York local time.

    Daily bars are aligned to the 17:00 New York FX rollover.
    Weekly bars use Sunday 17:00 New York as the trading-week boundary.
    """
    df = validate_ohlc(data)
    local = df.tz_convert(NY)

    agg = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }
    if "volume" in local.columns:
        agg["volume"] = "sum"

    # Shift wall-clock labels so resampling boundaries line up at 17:00.
    shifted = local.copy()
    shifted.index = shifted.index - pd.Timedelta(hours=17)

    if timeframe == "1D":
        result = shifted.resample(
            "1D", label="left", closed="left"
        ).agg(agg)
    elif timeframe == "1W":
        result = shifted.resample(
            "W-SUN", label="left", closed="left"
        ).agg(agg)
    else:
        raise ValueError("timeframe must be '1D' or '1W'")

    result = result.dropna(subset=OHLC)
    result.index = result.index + pd.Timedelta(hours=17)
    result.index = result.index.tz_convert(UTC)
    result.index.name = "timestamp_utc"
    return result


def calculate_adr(daily: pd.DataFrame, period: int = 20) -> pd.DataFrame:
    df = validate_ohlc(daily)
    out = pd.DataFrame(index=df.index)

    out["daily_range"] = df["high"] - df["low"]
    out["adr"] = out["daily_range"].shift(1).rolling(
        period, min_periods=max(3, period // 2)
    ).mean()

    out["adr_consumed"] = (
        out["daily_range"] / out["adr"].replace(0, np.nan)
    )

    out["adr_remaining"] = (
        out["adr"] - out["daily_range"]
    ).clip(lower=0)

    out["adr_remaining_ratio"] = (
        out["adr_remaining"] / out["adr"].replace(0, np.nan)
    )

    return out


def add_previous_period_levels(data: pd.DataFrame, period: str) -> pd.DataFrame:
    """
    Add previous completed daily or weekly high/low/equilibrium.
    The reference values are shifted, so current-period data is not used
    as its own previous-period level.
    """
    df = validate_ohlc(data)
    out = df.copy()

    out["previous_high"] = df["high"].shift(1)
    out["previous_low"] = df["low"].shift(1)
    out["previous_eq"] = (
        out["previous_high"] + out["previous_low"]
    ) / 2

    out["previous_period_name"] = period
    return out


# ---------------------------------------------------------------------
# 6. PHASE CLASSIFICATION — #2, #7, #17, #26, #79
# ---------------------------------------------------------------------

def classify_price_phases(
    data: pd.DataFrame,
    config: Optional[PriceDeliveryConfig] = None,
) -> pd.DataFrame:
    cfg = config or PriceDeliveryConfig()
    df = validate_ohlc(data)
    candles = calculate_candle_features(df)
    atr = calculate_atr(df, cfg.atr_period)

    out = candles.copy()
    out["atr"] = atr
    out["range_atr"] = out["candle_range"] / atr.replace(0, np.nan)

    lookback = cfg.consolidation_lookback
    rolling_high = df["high"].rolling(lookback).max()
    rolling_low = df["low"].rolling(lookback).min()
    rolling_range = rolling_high - rolling_low

    out["range_high"] = rolling_high
    out["range_low"] = rolling_low
    out["range_width"] = rolling_range
    out["range_width_atr"] = rolling_range / atr.replace(0, np.nan)

    expansion = (
        out["bullish_expansion_candle"]
        | out["bearish_expansion_candle"]
    )

    consolidation = (
        (out["range_width_atr"] <= cfg.consolidation_max_range_atr)
        & (out["body_ratio"].rolling(lookback).mean() < 0.50)
    )

    out["phase"] = "TRANSITION_UNCONFIRMED"
    out.loc[consolidation, "phase"] = "CONSOLIDATION"
    out.loc[expansion, "phase"] = "EXPANSION"

    # Retracement: current candle opposes the recent directional impulse,
    # while remaining inside the recent range.
    direction_numeric = out["direction"].map({
        "bullish": 1,
        "bearish": -1,
        "neutral": 0,
    }).astype(float)

    recent_direction = direction_numeric.shift(1).rolling(3).apply(
        lambda x: 1 if np.sum(x == 1) >= 2
        else (-1 if np.sum(x == -1) >= 2 else 0),
        raw=True,
    )

    bullish_pullback = (
        (recent_direction == 1)
        & (out["direction"] == "bearish")
        & (df["close"] > rolling_low)
    )

    bearish_pullback = (
        (recent_direction == -1)
        & (out["direction"] == "bullish")
        & (df["close"] < rolling_high)
    )

    out.loc[
        bullish_pullback | bearish_pullback,
        "phase"
    ] = "RETRACEMENT"

    # A reversal candidate requires opposing expansion, not just a wick.
    prior_direction = out["direction"].shift(1)
    out["opposing_expansion"] = (
        (
            (prior_direction == "bearish")
            & out["bullish_expansion_candle"]
        )
        | (
            (prior_direction == "bullish")
            & out["bearish_expansion_candle"]
        )
    )

    out.loc[
        out["opposing_expansion"],
        "phase"
    ] = "REVERSAL_CANDIDATE"

    out["phase_source_ids"] = "#2|#7|#17|#26|#79"
    return out


# ---------------------------------------------------------------------
# 7. WICK LIFECYCLE — #43, #62, #95
# ---------------------------------------------------------------------

def classify_wick_lifecycle(data: pd.DataFrame) -> pd.DataFrame:
    df = validate_ohlc(data)
    candles = calculate_candle_features(df)

    out = candles[
        [
            "upper_wick",
            "lower_wick",
            "upper_wick_midpoint",
            "lower_wick_midpoint",
            "bullish_rejection_candidate",
            "bearish_rejection_candidate",
        ]
    ].copy()

    out["upper_wick_state"] = "NOT_APPLICABLE"
    out["lower_wick_state"] = "NOT_APPLICABLE"

    for i in range(1, len(df)):
        previous = df.iloc[i - 1]
        current = df.iloc[i]

        prev_upper_mid = out["upper_wick_midpoint"].iloc[i - 1]
        prev_lower_mid = out["lower_wick_midpoint"].iloc[i - 1]

        if candles["bearish_rejection_candidate"].iloc[i - 1]:
            if current["close"] < prev_upper_mid:
                out.iloc[i, out.columns.get_loc("upper_wick_state")] = "RESPECTED"
            elif current["close"] > previous["high"]:
                out.iloc[i, out.columns.get_loc("upper_wick_state")] = "DISRESPECTED"
            else:
                out.iloc[i, out.columns.get_loc("upper_wick_state")] = "PENDING"

        if candles["bullish_rejection_candidate"].iloc[i - 1]:
            if current["close"] > prev_lower_mid:
                out.iloc[i, out.columns.get_loc("lower_wick_state")] = "RESPECTED"
            elif current["close"] < previous["low"]:
                out.iloc[i, out.columns.get_loc("lower_wick_state")] = "DISRESPECTED"
            else:
                out.iloc[i, out.columns.get_loc("lower_wick_state")] = "PENDING"

    out["source_ids"] = "#43|#62|#95"
    return out


# ---------------------------------------------------------------------
# 8. LIQUIDITY SWEEP / FAILED MANIPULATION — #52, #59, #89, #105
# ---------------------------------------------------------------------

def detect_range_manipulation(
    data: pd.DataFrame,
    lookback: int = 12,
    config: Optional[PriceDeliveryConfig] = None,
) -> pd.DataFrame:
    cfg = config or PriceDeliveryConfig()
    df = validate_ohlc(data)
    atr = calculate_atr(df, cfg.atr_period)

    prior_high = df["high"].shift(1).rolling(
        lookback, min_periods=lookback
    ).max()

    prior_low = df["low"].shift(1).rolling(
        lookback, min_periods=lookback
    ).min()

    swept_high = df["high"] > prior_high
    swept_low = df["low"] < prior_low

    close_back_inside_high = df["close"] < prior_high
    close_back_inside_low = df["close"] > prior_low

    two_sided = swept_high & swept_low

    out = pd.DataFrame(index=df.index)
    out["reference_high"] = prior_high
    out["reference_low"] = prior_low
    out["swept_high"] = swept_high
    out["swept_low"] = swept_low
    out["two_sided_sweep"] = two_sided

    out["bearish_manipulation_candidate"] = (
        swept_high & close_back_inside_high & ~two_sided
    )
    out["bullish_manipulation_candidate"] = (
        swept_low & close_back_inside_low & ~two_sided
    )

    # A close beyond the reference boundary is a breakout candidate.
    out["bullish_breakout_candidate"] = (
        (df["close"] > prior_high + cfg.breakout_buffer_atr * atr)
        & ~swept_low
    )
    out["bearish_breakout_candidate"] = (
        (df["close"] < prior_low - cfg.breakout_buffer_atr * atr)
        & ~swept_high
    )

    out["manipulation_state"] = "NONE"
    out.loc[two_sided, "manipulation_state"] = "TWO_SIDED_SWEEP"
    out.loc[
        out["bearish_manipulation_candidate"],
        "manipulation_state"
    ] = "BEARISH_REVERSAL_EXPECTED"
    out.loc[
        out["bullish_manipulation_candidate"],
        "manipulation_state"
    ] = "BULLISH_REVERSAL_EXPECTED"

    out.loc[
        out["bullish_breakout_candidate"],
        "manipulation_state"
    ] = "BULLISH_BREAKOUT_CANDIDATE"
    out.loc[
        out["bearish_breakout_candidate"],
        "manipulation_state"
    ] = "BEARISH_BREAKOUT_CANDIDATE"

    out["source_ids"] = "#52|#59|#89|#105"
    return out


def add_confirmation_evidence(
    manipulation: pd.DataFrame,
    cisd_events: Optional[pd.DataFrame] = None,
    protected_swings: Optional[pd.DataFrame] = None,
) -> pd.DataFrame:
    """Attach only direction-matched confirmation events available by bar close.

    Event directions from the confirmation engine are lower-case
    ("bullish" / "bearish"); manipulation states are mapped explicitly.
    """
    out = manipulation.copy()
    out["cisd_confirmed"] = False
    out["protected_swing_confirmed"] = False

    if out.empty:
        out["manipulation_outcome"] = pd.Series(dtype="object")
        return out

    interval = infer_interval_from_index(out.index)
    if interval <= pd.Timedelta(0):
        raise ValueError("Cannot determine a positive bar interval for confirmation timing.")

    state_to_direction = {
        "BULLISH_REVERSAL_EXPECTED": "bullish",
        "BEARISH_REVERSAL_EXPECTED": "bearish",
    }

    def prepare_events(events, required, name):
        if events is None or events.empty:
            return None
        missing = required.difference(events.columns)
        if missing:
            raise ValueError(f"{name} must contain {sorted(required)}")
        prepared = events.copy()
        prepared["available_at"] = pd.to_datetime(prepared["available_at"], utc=True)
        prepared["direction"] = prepared["direction"].astype(str).str.lower()
        return prepared

    cisd = prepare_events(cisd_events, {"direction", "available_at"}, "cisd_events")
    protected = prepare_events(
        protected_swings, {"direction", "available_at"}, "protected_swings"
    )

    for ts, row in out.iterrows():
        direction = state_to_direction.get(row.get("manipulation_state"))
        if direction is None:
            continue
        available_by = ts + interval
        if cisd is not None:
            out.at[ts, "cisd_confirmed"] = bool(
                ((cisd["direction"] == direction)
                 & (cisd["available_at"] <= available_by)).any()
            )
        if protected is not None:
            out.at[ts, "protected_swing_confirmed"] = bool(
                ((protected["direction"] == direction)
                 & (protected["available_at"] <= available_by)).any()
            )

    out["manipulation_outcome"] = "UNCONFIRMED"
    expected = out["manipulation_state"].isin(
        ["BULLISH_REVERSAL_EXPECTED", "BEARISH_REVERSAL_EXPECTED"]
    )
    confirmed = expected & out["cisd_confirmed"]
    out.loc[confirmed, "manipulation_outcome"] = "REVERSAL_CONFIRMATION_AVAILABLE"
    out.loc[
        expected & ~out["cisd_confirmed"]
        & out.get("bullish_breakout_candidate", pd.Series(False, index=out.index)).astype(bool),
        "manipulation_outcome",
    ] = "REVERSAL_NOT_CONFIRMED_BREAKOUT_CANDIDATE"
    out["source_ids"] = "#59|#62|#95"
    return out

def infer_interval_from_index(index: pd.DatetimeIndex) -> pd.Timedelta:
    diffs = index.to_series().diff().dropna()
    if diffs.empty:
        return pd.Timedelta(0)
    return diffs.median()


# ---------------------------------------------------------------------
# 9. DAILY BIAS — #21, #23, #105
# ---------------------------------------------------------------------

def classify_daily_bias(
    daily: pd.DataFrame,
    adr: Optional[pd.DataFrame] = None,
) -> pd.DataFrame:
    df = validate_ohlc(daily)
    candles = calculate_candle_features(df)

    out = pd.DataFrame(index=df.index)
    out["daily_direction"] = candles["direction"]
    out["body_ratio"] = candles["body_ratio"]
    out["previous_high"] = df["high"].shift(1)
    out["previous_low"] = df["low"].shift(1)
    out["previous_eq"] = (
        out["previous_high"] + out["previous_low"]
    ) / 2

    out["swept_previous_high"] = df["high"] > out["previous_high"]
    out["swept_previous_low"] = df["low"] < out["previous_low"]

    out["closed_back_below_previous_high"] = (
        out["swept_previous_high"] & (df["close"] < out["previous_high"])
    )
    out["closed_back_above_previous_low"] = (
        out["swept_previous_low"] & (df["close"] > out["previous_low"])
    )

    out["bias_from_liquidity"] = "NEUTRAL"
    out.loc[
        out["closed_back_below_previous_high"],
        "bias_from_liquidity"
    ] = "BEARISH"
    out.loc[
        out["closed_back_above_previous_low"],
        "bias_from_liquidity"
    ] = "BULLISH"

    out["bias_from_candle"] = "NEUTRAL"
    out.loc[
        (candles["direction"] == "bullish")
        & (candles["body_ratio"] >= 0.35),
        "bias_from_candle"
    ] = "BULLISH"
    out.loc[
        (candles["direction"] == "bearish")
        & (candles["body_ratio"] >= 0.35),
        "bias_from_candle"
    ] = "BEARISH"

    out["bias_from_equilibrium"] = "UNKNOWN"
    out.loc[
        df["close"] > out["previous_eq"],
        "bias_from_equilibrium"
    ] = "PREMIUM"
    out.loc[
        df["close"] < out["previous_eq"],
        "bias_from_equilibrium"
    ] = "DISCOUNT"

    if adr is not None and not adr.empty:
        out = out.join(adr[["adr", "adr_consumed", "adr_remaining_ratio"]])

    def combine(row):
        votes = [
            row["bias_from_liquidity"],
            row["bias_from_candle"],
        ]
        bullish = votes.count("BULLISH")
        bearish = votes.count("BEARISH")

        if bullish > bearish:
            return "BULLISH"
        if bearish > bullish:
            return "BEARISH"
        if bullish == 1 and bearish == 1:
            return "CONFLICTING"
        return "NEUTRAL"

    out["daily_bias"] = out.apply(combine, axis=1)
    out["source_ids"] = "#21|#23|#105"
    return out


# ---------------------------------------------------------------------
# 10. DAILY SESSION PROFILES — #11, #35, #52, #61, #62, #97
# ---------------------------------------------------------------------

def build_session_ranges(
    data: pd.DataFrame,
    config: Optional[PriceDeliveryConfig] = None,
) -> pd.DataFrame:
    cfg = config or PriceDeliveryConfig()
    df = validate_ohlc(data)
    local = df.tz_convert(NY)

    out = pd.DataFrame(index=df.index)
    out["session"] = "OTHER"

    windows = [
        ("ASIA", cfg.asia_start, cfg.asia_end),
        ("LONDON", cfg.london_start, cfg.london_end),
        ("NEW_YORK", cfg.ny_start, cfg.ny_end),
    ]

    for name, start, end in windows:
        mask = _in_clock_window(df.index, start, end)
        out.loc[mask, "session"] = name

    out["trading_day"] = _session_day(df.index)

    # Session high/low are cumulative within each session/day.
    out["session_high"] = np.nan
    out["session_low"] = np.nan

    for (day, session), positions in out.groupby(
        ["trading_day", "session"], sort=False
    ).groups.items():
        if session == "OTHER":
            continue
        subset = df.loc[positions]
        out.loc[positions, "session_high"] = subset["high"].cummax()
        out.loc[positions, "session_low"] = subset["low"].cummin()

    out["source_ids"] = "#11|#35|#61|#62|#97"
    return out


def classify_daily_session_profiles(
    data: pd.DataFrame,
    config: Optional[PriceDeliveryConfig] = None,
) -> pd.DataFrame:
    """Build session-profile candidates without using future NY candles.

    Asia and London ranges are used only after the NY session begins, when
    those sessions are complete. NY candidates are evaluated one candle at
    a time and are never backfilled onto earlier candles.
    """
    cfg = config or PriceDeliveryConfig()
    df = validate_ohlc(data)
    sessions = build_session_ranges(df, cfg)
    local = df.index.tz_convert(NY)

    out = pd.DataFrame(index=df.index)
    out["profile_candidate"] = "NONE"
    out["profile_status"] = "UNCONFIRMED"

    for day in pd.unique(sessions["trading_day"]):
        day_mask = sessions["trading_day"] == day
        day_index = sessions.index[day_mask]
        day_sessions = sessions.loc[day_index]
        day_data = df.loc[day_index]

        asia = day_sessions[day_sessions["session"] == "ASIA"]
        london = day_sessions[day_sessions["session"] == "LONDON"]
        ny = day_sessions[day_sessions["session"] == "NEW_YORK"]
        if asia.empty or london.empty or ny.empty:
            continue

        # Both reference sessions are complete before the first NY bar.
        asia_high = float(day_data.loc[asia.index, "high"].max())
        asia_low = float(day_data.loc[asia.index, "low"].min())
        london_high = float(day_data.loc[london.index, "high"].max())
        london_low = float(day_data.loc[london.index, "low"].min())
        london_close = float(day_data.loc[london.index[-1], "close"])

        london_swept_asia_high = london_high > asia_high
        london_swept_asia_low = london_low < asia_low
        london_both_sides = london_swept_asia_high and london_swept_asia_low
        london_inside_asia = (
            london_high <= asia_high and london_low >= asia_low
        )
        london_close_inside_asia = asia_low <= london_close <= asia_high

        for ts in ny.index:
            candle = day_data.loc[ts]
            candidate = "NONE"

            # Seek-and-destroy is known only after London has completed.
            if london_both_sides and london_close_inside_asia:
                candidate = "SEEK_AND_DESTROY_CANDIDATE"
            elif london_swept_asia_low and london_close > asia_low:
                candidate = "LONDON_REVERSAL_NY_CONTINUATION_BULLISH"
            elif london_swept_asia_high and london_close < asia_high:
                candidate = "LONDON_REVERSAL_NY_CONTINUATION_BEARISH"
            else:
                # A NY sweep is recorded only on the candle that sweeps and
                # closes back inside the London range.
                close_inside_london = london_low <= float(candle["close"]) <= london_high
                if london_inside_asia and close_inside_london:
                    if float(candle["low"]) < london_low:
                        candidate = "NY_MANIPULATION_BULLISH_CANDIDATE"
                    elif float(candle["high"]) > london_high:
                        candidate = "NY_MANIPULATION_BEARISH_CANDIDATE"

                # Reversal candidate: extend beyond London, then close back
                # across its boundary; it is emitted only at this candle.
                if candidate == "NONE":
                    if (not london_swept_asia_high
                            and float(candle["high"]) > london_high
                            and float(candle["close"]) < london_high):
                        candidate = "NY_REVERSAL_BEARISH_CANDIDATE"
                    elif (not london_swept_asia_low
                            and float(candle["low"]) < london_low
                            and float(candle["close"]) > london_low):
                        candidate = "NY_REVERSAL_BULLISH_CANDIDATE"

            if candidate != "NONE":
                out.at[ts, "profile_candidate"] = candidate

    out["source_ids"] = "#11|#52|#61|#97"
    return out



# ---------------------------------------------------------------------
# 11. WEEKLY PROFILE RECOGNITION — #27, #41, #44, #69, #108
# ---------------------------------------------------------------------

def classify_weekly_profiles(weekly: pd.DataFrame) -> pd.DataFrame:
    """
    Classifies weekly profile candidates from completed weekly OHLC bars.

    These are rule-based candidate labels, not guaranteed outcomes.
    """
    df = validate_ohlc(weekly)
    candles = calculate_candle_features(df)

    out = pd.DataFrame(index=df.index)
    out["weekly_direction"] = candles["direction"]
    out["weekly_range"] = df["high"] - df["low"]
    out["weekly_eq"] = (df["high"] + df["low"]) / 2
    out["weekly_profile"] = "UNCLASSIFIED"

    if len(df) < 4:
        out["source_ids"] = "#27|#41|#44|#69|#108"
        return out

    for i in range(3, len(df)):
        current = df.iloc[i]
        previous = df.iloc[i - 1]
        prior2 = df.iloc[i - 2]
        prior3 = df.iloc[i - 3]

        # Broad profile: weekly candle reverses prior-week direction.
        if (
            prior3["close"] > prior3["open"]
            and current["close"] < current["open"]
        ):
            out.iloc[i, out.columns.get_loc("weekly_profile")] = (
                "BEARISH_WEEKLY_REVERSAL_CANDIDATE"
            )
        elif (
            prior3["close"] < prior3["open"]
            and current["close"] > current["open"]
        ):
            out.iloc[i, out.columns.get_loc("weekly_profile")] = (
                "BULLISH_WEEKLY_REVERSAL_CANDIDATE"
            )

        # Classic expansion: multiple aligned directional weekly bars.
        if (
            previous["close"] > previous["open"]
            and current["close"] > current["open"]
            and current["close"] > previous["close"]
        ):
            out.iloc[i, out.columns.get_loc("weekly_profile")] = (
                "CLASSIC_BULLISH_EXPANSION_CANDIDATE"
            )
        elif (
            previous["close"] < previous["open"]
            and current["close"] < current["open"]
            and current["close"] < previous["close"]
        ):
            out.iloc[i, out.columns.get_loc("weekly_profile")] = (
                "CLASSIC_BEARISH_EXPANSION_CANDIDATE"
            )

        # Consolidation followed by range sweep and close back inside.
        early_high = max(prior3["high"], prior2["high"], previous["high"])
        early_low = min(prior3["low"], prior2["low"], previous["low"])

        if (
            current["high"] > early_high
            and current["close"] < early_high
        ):
            out.iloc[i, out.columns.get_loc("weekly_profile")] = (
                "CONSOLIDATION_REVERSAL_BEARISH_CANDIDATE"
            )
        elif (
            current["low"] < early_low
            and current["close"] > early_low
        ):
            out.iloc[i, out.columns.get_loc("weekly_profile")] = (
                "CONSOLIDATION_REVERSAL_BULLISH_CANDIDATE"
            )

    out["source_ids"] = "#27|#41|#44|#69|#108"
    return out


# ---------------------------------------------------------------------
# 12. MULTI-TIMEFRAME ALIGNMENT — #7, #66, #110
# ---------------------------------------------------------------------

def evaluate_timeframe_alignment(
    timeframe_data: Dict[str, pd.DataFrame],
    config: Optional[PriceDeliveryConfig] = None,
) -> dict:
    cfg = config or PriceDeliveryConfig()
    results = {}

    for name, data in timeframe_data.items():
        df = validate_ohlc(data)
        if len(df) < 2:
            results[name] = {
                "direction": "UNKNOWN",
                "expansion": False,
            }
            continue

        candle = calculate_candle_features(df).iloc[-1]
        direction = candle["direction"]

        expansion = bool(
            candle["bullish_expansion_candle"]
            or candle["bearish_expansion_candle"]
        )

        results[name] = {
            "direction": direction.upper(),
            "expansion": expansion,
            "body_ratio": float(candle["body_ratio"])
                if pd.notna(candle["body_ratio"]) else None,
            "upper_wick_ratio": float(candle["upper_wick_ratio"])
                if pd.notna(candle["upper_wick_ratio"]) else None,
            "lower_wick_ratio": float(candle["lower_wick_ratio"])
                if pd.notna(candle["lower_wick_ratio"]) else None,
        }

    bullish = sum(
        x["direction"] == "BULLISH" and x["expansion"]
        for x in results.values()
    )
    bearish = sum(
        x["direction"] == "BEARISH" and x["expansion"]
        for x in results.values()
    )

    if bullish >= 2 and bullish > bearish:
        state = "BULLISH_ALIGNED"
    elif bearish >= 2 and bearish > bullish:
        state = "BEARISH_ALIGNED"
    elif bullish or bearish:
        state = "PARTIALLY_ALIGNED"
    else:
        state = "NO_EXPANSION_ALIGNMENT"

    return {
        "timeframes": results,
        "bullish_expansion_count": int(bullish),
        "bearish_expansion_count": int(bearish),
        "alignment": state,
        "source_ids": "#7|#66|#110",
    }


# ---------------------------------------------------------------------
# 13. ENTRY TIME / RANGE QUALIFICATION — #9, #23, #66, #90, #110
# ---------------------------------------------------------------------

def evaluate_entry_timing(
    data: pd.DataFrame,
    adr_row: Optional[pd.Series] = None,
    config: Optional[PriceDeliveryConfig] = None,
    candle_duration: Optional[pd.Timedelta] = None,
) -> dict:
    """Evaluate the range budget; do not invent an elapsed-time measure.

    The previous implementation divided a completed candle's full duration
    by that same duration, making every completed bar appear 100% elapsed and
    therefore late. The source-specific expansion/session timing basis has
    not yet been encoded, so time qualification is deliberately unavailable.
    """
    cfg = config or PriceDeliveryConfig()
    df = validate_ohlc(data)
    if df.empty:
        raise ValueError("No candles supplied")

    interval = candle_duration or infer_interval(df)
    if interval <= pd.Timedelta(0):
        raise ValueError("candle_duration must be positive")

    latest = df.iloc[-1]
    evaluated_at = df.index[-1] + interval
    local_open = df.index[-1].tz_convert(NY)
    adr_value = None
    remaining = None
    remaining_ratio = None

    if adr_row is not None:
        raw_adr = adr_row.get("adr", np.nan)
        adr_value = float(raw_adr) if pd.notna(raw_adr) else None
        consumed = adr_row.get("daily_range", np.nan)
        if pd.notna(consumed) and adr_value is not None and adr_value > 0:
            remaining = max(adr_value - float(consumed), 0.0)
            remaining_ratio = remaining / adr_value

    if remaining_ratio is not None and remaining_ratio < cfg.minimum_remaining_range_ratio:
        range_state = "RANGE_EXHAUSTED_OR_LOW_REMAINING"
    elif remaining_ratio is None:
        range_state = "RANGE_BUDGET_UNKNOWN"
    else:
        range_state = "RANGE_REMAINS"

    return {
        "candle_open_utc": df.index[-1],
        "evaluated_at_utc": evaluated_at,
        "new_york_time": local_open.isoformat(),
        "elapsed_fraction": None,
        "remaining_time_fraction": None,
        "timing_state": "TIMING_BASIS_UNAVAILABLE",
        "adr": adr_value,
        "estimated_remaining_range": remaining,
        "remaining_range_ratio": remaining_ratio,
        "range_state": range_state,
        "entry_timing_eligible": False,
        "source_ids": "#9|#23|#66|#90|#110",
    }



# ---------------------------------------------------------------------
# 14. BROADENING / SEEK-AND-DESTROY CONTEXT — #52, #89
# ---------------------------------------------------------------------

def detect_broadening_conditions(
    data: pd.DataFrame,
    lookback: int = 20,
) -> pd.DataFrame:
    df = validate_ohlc(data)

    prior_high = df["high"].shift(1).rolling(
        lookback, min_periods=lookback
    ).max()
    prior_low = df["low"].shift(1).rolling(
        lookback, min_periods=lookback
    ).min()

    new_high = df["high"] > prior_high
    new_low = df["low"] < prior_low

    high_count = new_high.rolling(lookback).sum()
    low_count = new_low.rolling(lookback).sum()

    out = pd.DataFrame(index=df.index)
    out["rolling_reference_high"] = prior_high
    out["rolling_reference_low"] = prior_low
    out["new_high_sweep"] = new_high
    out["new_low_sweep"] = new_low
    out["high_sweep_count"] = high_count
    out["low_sweep_count"] = low_count

    out["broadening_candidate"] = (
        (high_count >= 2) & (low_count >= 2)
    )

    out["condition"] = "NORMAL"
    out.loc[
        out["broadening_candidate"],
        "condition"
    ] = "BROADENING_OR_SEEK_AND_DESTROY_CANDIDATE"

    out["source_ids"] = "#52|#89"
    return out


# ---------------------------------------------------------------------
# 15. FINAL CONTEXT AND ENTRY GATE
# ---------------------------------------------------------------------

def build_price_delivery_context(
    data: pd.DataFrame,
    config: Optional[PriceDeliveryConfig] = None,
    daily_data: Optional[pd.DataFrame] = None,
    weekly_data: Optional[pd.DataFrame] = None,
    timeframe_data: Optional[Dict[str, pd.DataFrame]] = None,
    cisd_events: Optional[pd.DataFrame] = None,
    protected_swings: Optional[pd.DataFrame] = None,
) -> dict:
    """
    Main public interface.

    Inputs:
      data:
        Primary execution/analysis timeframe OHLC.
      daily_data:
        Optional completed daily OHLC. If absent, derived from data.
      weekly_data:
        Optional completed weekly OHLC. If absent, derived from daily.
      timeframe_data:
        Optional dict, e.g. {"1D": daily, "4H": h4, "15M": m15}.
      cisd_events:
        Optional existing QuantForge confirmation-engine output.
      protected_swings:
        Optional existing protected-swing output.

    Output is research context, not an order instruction.
    """
    cfg = config or PriceDeliveryConfig()
    df = validate_ohlc(data)

    if len(df) < max(cfg.atr_period, cfg.consolidation_lookback) + 2:
        raise ValueError(
            "Insufficient data. Supply at least "
            f"{max(cfg.atr_period, cfg.consolidation_lookback) + 2} candles."
        )

    daily = (
        validate_ohlc(daily_data)
        if daily_data is not None
        else resample_trading_bars(df, "1D")
    )

    if daily.empty:
        raise ValueError(
            "Daily bars unavailable. Supply daily_data or more intraday data."
        )

    weekly = (
        validate_ohlc(weekly_data)
        if weekly_data is not None
        else resample_trading_bars(daily, "1W")
    )

    candles = calculate_candle_features(df)
    phases = classify_price_phases(df, cfg)
    wick_lifecycle = classify_wick_lifecycle(df)
    manipulation = detect_range_manipulation(
        df, cfg.two_sided_sweep_lookback, cfg
    )
    manipulation = add_confirmation_evidence(
        manipulation,
        cisd_events=cisd_events,
        protected_swings=protected_swings,
    )

    adr = calculate_adr(daily, cfg.adr_period)
    daily_bias = classify_daily_bias(daily, adr)
    daily_profiles = classify_daily_session_profiles(df, cfg)
    weekly_profiles = classify_weekly_profiles(weekly)
    broadening = detect_broadening_conditions(
        df, cfg.consolidation_lookback
    )

    alignment = (
        evaluate_timeframe_alignment(timeframe_data, cfg)
        if timeframe_data
        else {
            "timeframes": {},
            "alignment": "NOT_SUPPLIED",
            "source_ids": "#7|#66|#110",
        }
    )

    latest_phase = str(phases["phase"].iloc[-1])
    latest_manipulation = str(
        manipulation["manipulation_state"].iloc[-1]
    )
    latest_profile = str(
        daily_profiles["profile_candidate"].iloc[-1]
    )
    latest_broadening = bool(
        broadening["broadening_candidate"].iloc[-1]
    )

    latest_bias = str(daily_bias["daily_bias"].iloc[-1])
    latest_weekly_profile = (
        str(weekly_profiles["weekly_profile"].iloc[-1])
        if not weekly_profiles.empty
        else "UNAVAILABLE"
    )

    # Use the prior-completed-day ADR baseline with the current intraday
    # trading-day range-to-date. This works whether daily_data is supplied
    # as completed bars or derived from the intraday input.
    if not adr.empty:
        latest_adr = adr["adr"].iloc[-1]
        trading_days = _session_day(df.index)
        current_day = trading_days[-1]
        current_day_data = df.loc[trading_days == current_day]
        current_day_range = float(
            current_day_data["high"].max() - current_day_data["low"].min()
        )
        adr_row = pd.Series({"adr": latest_adr, "daily_range": current_day_range})
    else:
        adr_row = None

    timing = evaluate_entry_timing(
        df,
        adr_row=adr_row,
        config=cfg,
    )

    reasons = []
    direction = "NEUTRAL"

    if latest_bias in ("BULLISH", "BEARISH"):
        direction = latest_bias

    if latest_phase == "CONSOLIDATION":
        reasons.append("Current phase classified as consolidation")

    if latest_phase == "RETRACEMENT":
        reasons.append("Current phase classified as retracement")

    if latest_phase == "REVERSAL_CANDIDATE":
        reasons.append("Opposing expansion detected; reversal still needs confirmation")

    if latest_manipulation in (
        "BULLISH_REVERSAL_EXPECTED",
        "BEARISH_REVERSAL_EXPECTED",
    ):
        reasons.append("Liquidity manipulation candidate detected")

    if latest_manipulation == "TWO_SIDED_SWEEP":
        reasons.append("Both sides swept; directional resolution is unclear")

    if latest_broadening:
        reasons.append("Broadening / repeated-sweep condition detected")

    if latest_profile == "SEEK_AND_DESTROY_CANDIDATE":
        reasons.append("Seek-and-destroy profile candidate")

    if latest_bias == "CONFLICTING":
        reasons.append("Daily candle and liquidity bias conflict")

    if not timing["entry_timing_eligible"]:
        reasons.append("Time/range gate is not eligible")

    # Conservative gate. No automatic trade signal from a profile label.
    no_trade_conditions = (
        latest_bias in ("NEUTRAL", "CONFLICTING")
        or latest_phase == "CONSOLIDATION"
        or latest_manipulation == "TWO_SIDED_SWEEP"
        or latest_profile == "SEEK_AND_DESTROY_CANDIDATE"
        or latest_broadening
        or not timing["entry_timing_eligible"]
    )

    if no_trade_conditions:
        assessment = "NO_TRADE"
    elif latest_phase in ("EXPANSION", "RETRACEMENT", "REVERSAL_CANDIDATE"):
        assessment = "CONTEXT_ONLY"
        reasons.append(
            "No complete entry rule is established by this context engine"
        )
    else:
        assessment = "CONTEXT_ONLY"

    summary = {
        "engine": ENGINE_NAME,
        "version": ENGINE_VERSION,
        "bars_processed": len(df),
        "latest_candle_open_utc": df.index[-1],
        "latest_candle_available_at_utc": (
            df.index[-1] + infer_interval(df)
        ),
        "latest_close": float(df["close"].iloc[-1]),
        "phase": latest_phase,
        "daily_bias": latest_bias,
        "weekly_profile": latest_weekly_profile,
        "daily_profile_candidate": latest_profile,
        "manipulation_state": latest_manipulation,
        "broadening_candidate": latest_broadening,
        "timeframe_alignment": alignment["alignment"],
        "entry_timing": timing["timing_state"],
        "entry_timing_eligible": timing["entry_timing_eligible"],
        "assessment": assessment,
        "directional_context": direction,
        "reasons": reasons,
        "status": "RESEARCH_CONTEXT_NOT_TRADE_SIGNAL",
    }

    return {
        "summary": summary,
        "candles": candles,
        "phases": phases,
        "wick_lifecycle": wick_lifecycle,
        "manipulation": manipulation,
        "daily_adr": adr,
        "daily_bias": daily_bias,
        "daily_profiles": daily_profiles,
        "weekly_profiles": weekly_profiles,
        "broadening": broadening,
        "timeframe_alignment": alignment,
        "entry_timing": timing,
        "source_register": SOURCE_REGISTER.copy(),
        "config": asdict(cfg),
    }


# ---------------------------------------------------------------------
# 16. MACHINE-LEARNING FEATURE EXPORT
# ---------------------------------------------------------------------

def build_ml_feature_frame(
    data: pd.DataFrame,
    config: Optional[PriceDeliveryConfig] = None,
) -> pd.DataFrame:
    """
    Creates a feature frame for later supervised/unsupervised research.

    This function does NOT create labels or train a model.
    Features are based on current/past candles only.
    """
    cfg = config or PriceDeliveryConfig()
    df = validate_ohlc(data)

    candle = calculate_candle_features(df)
    phase = classify_price_phases(df, cfg)
    manipulation = detect_range_manipulation(
        df, cfg.two_sided_sweep_lookback, cfg
    )
    broadening = detect_broadening_conditions(
        df, cfg.consolidation_lookback
    )
    atr = calculate_atr(df, cfg.atr_period)

    features = pd.DataFrame(index=df.index)
    features["return_1"] = df["close"].pct_change()
    features["return_3"] = df["close"].pct_change(3)
    features["return_6"] = df["close"].pct_change(6)
    features["atr"] = atr
    features["range_atr"] = (
        (df["high"] - df["low"]) / atr.replace(0, np.nan)
    )

    for col in [
        "body_ratio",
        "upper_wick_ratio",
        "lower_wick_ratio",
        "close_location",
        "is_doji_like",
        "bullish_expansion_candle",
        "bearish_expansion_candle",
        "bullish_rejection_candidate",
        "bearish_rejection_candidate",
    ]:
        features[col] = candle[col]

    features["phase_expansion"] = (
        phase["phase"] == "EXPANSION"
    ).astype(int)
    features["phase_retracement"] = (
        phase["phase"] == "RETRACEMENT"
    ).astype(int)
    features["phase_consolidation"] = (
        phase["phase"] == "CONSOLIDATION"
    ).astype(int)
    features["phase_reversal_candidate"] = (
        phase["phase"] == "REVERSAL_CANDIDATE"
    ).astype(int)

    features["swept_high"] = manipulation["swept_high"].astype(int)
    features["swept_low"] = manipulation["swept_low"].astype(int)
    features["two_sided_sweep"] = (
        manipulation["two_sided_sweep"].astype(int)
    )
    features["broadening_candidate"] = (
        broadening["broadening_candidate"].astype(int)
    )

    features["hour_ny"] = df.index.tz_convert(NY).hour
    features["weekday_ny"] = df.index.tz_convert(NY).day_of_week

    return features.replace([np.inf, -np.inf], np.nan)


# ---------------------------------------------------------------------
# 17. DETERMINISTIC SELF-CHECKS
# ---------------------------------------------------------------------

def run_self_checks():
    """
    Deterministic functional checks only.
    These are not backtests and do not validate profitability.
    """
    idx = pd.date_range(
        "2026-01-05 00:00",
        periods=500,
        freq="15min",
        tz="UTC",
    )

    x = np.arange(len(idx))
    close = 1.1000 + 0.00015 * np.sin(x / 7) + 0.0000008 * x
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) + 0.00008
    low = np.minimum(open_, close) - 0.00008

    sample = pd.DataFrame(
        {
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
            "volume": 100,
        },
        index=idx,
    )

    validated = validate_ohlc(sample)
    assert validated.index.tz is not None
    assert str(validated.index.tz) == "UTC"

    candles = calculate_candle_features(sample)
    assert "body_ratio" in candles
    assert "upper_wick_ratio" in candles

    phases = classify_price_phases(sample)
    assert "phase" in phases
    assert phases["phase"].notna().all()

    wick = classify_wick_lifecycle(sample)
    assert "upper_wick_state" in wick

    manipulation = detect_range_manipulation(sample)
    assert "manipulation_state" in manipulation

    daily = resample_trading_bars(sample, "1D")
    assert not daily.empty

    adr = calculate_adr(daily)
    assert "adr" in adr

    bias = classify_daily_bias(daily, adr)
    assert "daily_bias" in bias

    weekly = resample_trading_bars(daily, "1W")
    assert not weekly.empty

    weekly_profiles = classify_weekly_profiles(weekly)
    assert "weekly_profile" in weekly_profiles

    sessions = build_session_ranges(sample)
    assert "session" in sessions

    daily_profiles = classify_daily_session_profiles(sample)
    assert "profile_candidate" in daily_profiles

    broadening = detect_broadening_conditions(sample)
    assert "broadening_candidate" in broadening

    features = build_ml_feature_frame(sample)
    assert len(features) == len(sample)

    # Invalid OHLC must fail.
    bad = sample.iloc[:10].copy()
    bad.iloc[0, bad.columns.get_loc("high")] = 0.5

    failed = False
    try:
        validate_ohlc(bad)
    except ValueError:
        failed = True

    assert failed

    print("QUANTFORGE PRICE DELIVERY ENGINE: SELF-CHECKS PASSED")
    print("Bars:", len(sample))
    print("Daily bars:", len(daily))
    print("Weekly bars:", len(weekly))
    print("Source records:", len(SOURCE_REGISTER))
    print("ML features:", len(features.columns))
    print("Status: research context only; no trade execution")


if __name__ == "__main__":
    run_self_checks()
