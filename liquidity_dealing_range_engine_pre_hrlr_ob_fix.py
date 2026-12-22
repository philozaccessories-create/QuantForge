"""
QuantForge — Integrated Liquidity & Dealing Range Engine
========================================================

Source coverage:
#30 IRL / ERL
#34 HRLR / LRLR
#46 BSL / SSL and swing liquidity
#57 POI priority
#63 Candle-specific EQ
#64 PDH / PDL
#76 Structural dealing ranges
#77 IRL / ERL + order-block candidates
#83 Expansion-continuation EQ

Design:
- pandas + numpy only
- timezone-aware DatetimeIndex required
- OHLC data stored in UTC; session calculations use America/New_York
- confirmed pivots are timestamped when they become knowable
- event outputs include source attribution and availability timestamps
- detections are not automatically trade signals

This is a research component. It does not execute trades.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Iterable
import warnings

import numpy as np
import pandas as pd


SOURCE_MAP = {
    "#30": "Internal and external liquidity using the TTrades Fractal Model",
    "#34": "High resistance versus low resistance liquidity",
    "#46": "Buy-side, sell-side liquidity and swing points",
    "#57": "POI priority: FVG, relevant swing, CISD retest",
    "#63": "Candle-specific equilibrium in the TTrades Fractal Model",
    "#64": "Previous day high and low as liquidity objectives",
    "#76": "Structural dealing ranges and risk/reward",
    "#77": "IRL and ERL with order blocks",
    "#83": "Wick-to-wick equilibrium in continuations",
}


@dataclass
class LiquidityConfig:
    timezone: str = "America/New_York"

    # Swing confirmation
    swing_left: int = 2
    swing_right: int = 2

    # Equal highs/lows tolerance
    equal_level_tolerance: float = 0.00015
    equal_min_touches: int = 2

    # FVG
    min_fvg_size: float = 0.0

    # Order-block candidate detection
    atr_period: int = 14
    displacement_atr_multiple: float = 1.0
    order_block_lookback: int = 5

    # Liquidity / dealing-range controls
    max_level_age_bars: Optional[int] = None
    minimum_range_size: float = 0.0

    # Session definitions in New York local time
    sessions: tuple = (
        ("ASIA", "19:00", "00:00"),
        ("LONDON", "02:00", "05:00"),
        ("NEW_YORK_AM", "08:00", "11:00"),
        ("NEW_YORK_PM", "13:00", "16:00"),
    )


def _empty_frame(columns=()):
    return pd.DataFrame(columns=list(columns))


def _time_string(value):
    return pd.Timestamp(value).strftime("%H:%M")


def _normalise_ohlc(data: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame")

    required = {"open", "high", "low", "close"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Missing OHLC columns: {sorted(missing)}")

    df = data.copy()
    df.columns = [str(c).lower() for c in df.columns]

    if not isinstance(df.index, pd.DatetimeIndex):
        raise TypeError("OHLC data must use a DatetimeIndex")

    if df.index.tz is None:
        raise ValueError(
            "DatetimeIndex must be timezone-aware. "
            "Localise the original timestamps before passing data."
        )

    df = df.sort_index()
    df = df[~df.index.duplicated(keep="last")]

    for col in ("open", "high", "low", "close"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["open", "high", "low", "close"])

    invalid = (
        (df["high"] < df["low"])
        | (df["high"] < df["open"])
        | (df["high"] < df["close"])
        | (df["low"] > df["open"])
        | (df["low"] > df["close"])
    )
    if invalid.any():
        raise ValueError(f"Invalid OHLC candles detected: {int(invalid.sum())}")

    return df


def _event_record(
    *,
    event_type,
    direction,
    price,
    event_time,
    available_at,
    timeframe=None,
    source_ids=(),
    **extra,
):
    record = {
        "event_type": event_type,
        "direction": direction,
        "price": float(price) if pd.notna(price) else np.nan,
        "event_time": event_time,
        "available_at": available_at,
        "timeframe": timeframe,
        "source_ids": "|".join(source_ids),
    }
    record.update(extra)
    return record


def _atr(df: pd.DataFrame, period: int) -> pd.Series:
    previous_close = df["close"].shift(1)
    tr = pd.concat(
        [
            df["high"] - df["low"],
            (df["high"] - previous_close).abs(),
            (df["low"] - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return tr.rolling(period, min_periods=period).mean()


def detect_confirmed_swings(
    df: pd.DataFrame,
    left: int = 2,
    right: int = 2,
    timeframe: Optional[str] = None,
) -> pd.DataFrame:
    """
    Detect confirmed pivot highs/lows.

    A pivot at index i is only available after `right` subsequent candles
    have closed. The event_time is the pivot candle; available_at is the
    confirmation candle close timestamp.

    This avoids treating an unconfirmed pivot as known in real time.
    """
    records = []
    highs = df["high"].to_numpy()
    lows = df["low"].to_numpy()
    idx = df.index

    for i in range(left, len(df) - right):
        high_window = highs[i - left:i + right + 1]
        low_window = lows[i - left:i + right + 1]

        is_high = highs[i] == np.max(high_window)
        is_low = lows[i] == np.min(low_window)

        # Avoid ambiguous plateaus: require the pivot to be the final
        # occurrence of the extreme inside its confirmation window.
        if is_high and np.sum(high_window == highs[i]) == 1:
            available = idx[i + right]
            records.append(
                _event_record(
                    event_type="swing_high",
                    direction="bearish",
                    price=highs[i],
                    event_time=idx[i],
                    available_at=available,
                    timeframe=timeframe,
                    source_ids=("#10", "#46", "#71"),
                    pivot_index=i,
                    confirmation_bars=right,
                    status="confirmed",
                )
            )

        if is_low and np.sum(low_window == lows[i]) == 1:
            available = idx[i + right]
            records.append(
                _event_record(
                    event_type="swing_low",
                    direction="bullish",
                    price=lows[i],
                    event_time=idx[i],
                    available_at=available,
                    timeframe=timeframe,
                    source_ids=("#10", "#46", "#71"),
                    pivot_index=i,
                    confirmation_bars=right,
                    status="confirmed",
                )
            )

    return pd.DataFrame(records)


def detect_fvgs(
    df: pd.DataFrame,
    min_size: float = 0.0,
    timeframe: Optional[str] = None,
) -> pd.DataFrame:
    """
    Three-candle FVG detection.

    Bullish FVG: current low > high two candles earlier.
    Bearish FVG: current high < low two candles earlier.

    FVG is only available after the third candle closes.
    """
    records = []

    for i in range(2, len(df)):
        first = df.iloc[i - 2]
        third = df.iloc[i]
        available = df.index[i]

        bull_size = float(third["low"] - first["high"])
        if bull_size > min_size:
            records.append(
                _event_record(
                    event_type="fvg",
                    direction="bullish",
                    price=(third["low"] + first["high"]) / 2,
                    event_time=available,
                    available_at=available,
                    timeframe=timeframe,
                    source_ids=("#30", "#57", "#77"),
                    zone_low=float(first["high"]),
                    zone_high=float(third["low"]),
                    zone_size=bull_size,
                    first_candle_time=df.index[i - 2],
                    third_candle_time=available,
                    status="open",
                    liquidity_class="IRL",
                )
            )

        bear_size = float(first["low"] - third["high"])
        if bear_size > min_size:
            records.append(
                _event_record(
                    event_type="fvg",
                    direction="bearish",
                    price=(third["high"] + first["low"]) / 2,
                    event_time=available,
                    available_at=available,
                    timeframe=timeframe,
                    source_ids=("#30", "#57", "#77"),
                    zone_low=float(third["high"]),
                    zone_high=float(first["low"]),
                    zone_size=bear_size,
                    first_candle_time=df.index[i - 2],
                    third_candle_time=available,
                    status="open",
                    liquidity_class="IRL",
                )
            )

    return pd.DataFrame(records)


def detect_liquidity_sweeps(
    df: pd.DataFrame,
    swings: pd.DataFrame,
) -> pd.DataFrame:
    """
    Detect price trading beyond a previously confirmed swing and closing
    back on the original side.

    A sweep is only assessed after the swing has become available.
    """
    if swings.empty:
        return _empty_frame()

    records = []

    for swing in swings.itertuples(index=False):
        later = df.loc[df.index > swing.available_at]
        if later.empty:
            continue

        for timestamp, candle in later.iterrows():
            if swing.event_type == "swing_high":
                swept = (
                    candle["high"] > swing.price
                    and candle["close"] < swing.price
                )
                direction = "bearish"
                liquidity = "BSL"
            else:
                swept = (
                    candle["low"] < swing.price
                    and candle["close"] > swing.price
                )
                direction = "bullish"
                liquidity = "SSL"

            if swept:
                records.append(
                    _event_record(
                        event_type="liquidity_sweep",
                        direction=direction,
                        price=swing.price,
                        event_time=timestamp,
                        available_at=timestamp,
                        source_ids=("#34", "#46", "#64"),
                        liquidity_type=liquidity,
                        swept_extreme=(
                            float(candle["high"])
                            if liquidity == "BSL"
                            else float(candle["low"])
                        ),
                        origin_swing_time=swing.event_time,
                        origin_swing_available_at=swing.available_at,
                        status="swept",
                    )
                )
                break

    return pd.DataFrame(records)


def classify_liquidity_resistance(
    swings: pd.DataFrame,
    sweeps: pd.DataFrame,
) -> pd.DataFrame:
    """
    Source #34 classification.

    LRLR: a failure swing whose originating liquidity has not been swept.
    HRLR: a level already swept.

    This is an operational interpretation of the source's examples.
    It is not a universal market-microstructure law.
    """
    if swings.empty:
        return _empty_frame()

    records = []
    ordered = swings.sort_values("available_at").reset_index(drop=True)

    for i, swing in ordered.iterrows():
        later_same_type = ordered.iloc[i + 1:]
        failure_swing = False

        if not later_same_type.empty:
            if swing.event_type == "swing_high":
                candidates = later_same_type[
                    later_same_type["event_type"] == "swing_high"
                ]
                failure_swing = bool(
                    len(candidates)
                    and candidates.iloc[0]["price"] < swing.price
                )
            else:
                candidates = later_same_type[
                    later_same_type["event_type"] == "swing_low"
                ]
                failure_swing = bool(
                    len(candidates)
                    and candidates.iloc[0]["price"] > swing.price
                )

        swept = False
        sweep_time = pd.NaT

        if not sweeps.empty:
            matched = sweeps[
                sweeps["origin_swing_time"] == swing.event_time
            ]
            if not matched.empty:
                swept = True
                sweep_time = matched.iloc[0]["event_time"]

        if swept:
            resistance = "HRLR"
        elif failure_swing:
            resistance = "LRLR"
        else:
            resistance = "unclassified"

        records.append(
            {
                "event_type": "liquidity_classification",
                "swing_type": swing.event_type,
                "price": swing.price,
                "event_time": swing.event_time,
                "available_at": swing.available_at,
                "liquidity_type": (
                    "BSL" if swing.event_type == "swing_high" else "SSL"
                ),
                "failure_swing": failure_swing,
                "swept": swept,
                "sweep_time": sweep_time,
                "resistance_class": resistance,
                "source_ids": "#34|#46",
            }
        )

    return pd.DataFrame(records)


def detect_equal_highs_lows(
    swings: pd.DataFrame,
    tolerance: float,
    min_touches: int = 2,
) -> pd.DataFrame:
    """
    Cluster confirmed swing prices into approximate equal-high/equal-low
    liquidity pools. Clusters are based on a fixed price tolerance.
    """
    if swings.empty:
        return _empty_frame()

    records = []

    for swing_type, liquidity_type in (
        ("swing_high", "BSL"),
        ("swing_low", "SSL"),
    ):
        subset = swings[swings["event_type"] == swing_type].sort_values(
            "available_at"
        )
        clusters = []

        for swing in subset.itertuples(index=False):
            matched = None

            for cluster in clusters:
                if abs(swing.price - cluster["mean_price"]) <= tolerance:
                    matched = cluster
                    break

            if matched is None:
                clusters.append(
                    {
                        "prices": [float(swing.price)],
                        "times": [swing.event_time],
                        "available": [swing.available_at],
                        "mean_price": float(swing.price),
                    }
                )
            else:
                matched["prices"].append(float(swing.price))
                matched["times"].append(swing.event_time)
                matched["available"].append(swing.available_at)
                matched["mean_price"] = float(np.mean(matched["prices"]))

        for cluster in clusters:
            if len(cluster["prices"]) < min_touches:
                continue

            records.append(
                {
                    "event_type": "equal_liquidity",
                    "direction": "bearish" if liquidity_type == "BSL" else "bullish",
                    "liquidity_type": liquidity_type,
                    "price": cluster["mean_price"],
                    "touch_count": len(cluster["prices"]),
                    "first_touch": min(cluster["times"]),
                    "last_touch": max(cluster["times"]),
                    "available_at": max(cluster["available"]),
                    "tolerance": tolerance,
                    "source_ids": "#46",
                }
            )

    return pd.DataFrame(records)


def build_time_based_liquidity(
    df: pd.DataFrame,
    timezone: str,
    sessions: Iterable,
) -> pd.DataFrame:
    """
    Create previous-day, previous-week and session high/low levels.

    All source timestamps remain timezone-aware. Calendar grouping uses
    the configured local timezone.

    Session windows crossing midnight are supported.
    """
    local = df.copy()
    local.index = local.index.tz_convert(timezone)

    records = []

    # Daily levels: each completed day's high/low becomes available
    # at the end of that local calendar day.
    daily = local.resample("1D").agg(
        high=("high", "max"),
        low=("low", "min"),
    ).dropna()

    for i in range(1, len(daily)):
        previous = daily.iloc[i - 1]
        current_day = daily.index[i]
        day_end = current_day + pd.Timedelta(days=1)

        for level_name, price, direction in (
            ("PDH", previous["high"], "bearish"),
            ("PDL", previous["low"], "bullish"),
        ):
            records.append(
                {
                    "event_type": "time_liquidity",
                    "level_type": level_name,
                    "price": float(price),
                    "direction": direction,
                    "event_time": current_day,
                    "available_at": current_day,
                    "valid_from": current_day,
                    "valid_until": day_end,
                    "source_ids": "#46|#64",
                }
            )

    # Previous week levels
    weekly = local.resample("W-SUN").agg(
        high=("high", "max"),
        low=("low", "min"),
    ).dropna()

    for i in range(1, len(weekly)):
        previous = weekly.iloc[i - 1]
        week_start = weekly.index[i - 1] + pd.Timedelta(days=1)
        week_end = weekly.index[i]

        for level_name, price, direction in (
            ("PWH", previous["high"], "bearish"),
            ("PWL", previous["low"], "bullish"),
        ):
            records.append(
                {
                    "event_type": "time_liquidity",
                    "level_type": level_name,
                    "price": float(price),
                    "direction": direction,
                    "event_time": week_start,
                    "available_at": week_end,
                    "valid_from": week_end,
                    "valid_until": week_end + pd.Timedelta(days=7),
                    "source_ids": "#46",
                }
            )

    # Session levels. A session's high/low is only available at its close.
    for session_name, start_str, end_str in sessions:
        start_time = pd.Timestamp(start_str).time()
        end_time = pd.Timestamp(end_str).time()

        dates = pd.Index(local.index.date).unique()

        for date in dates:
            day_data = local.loc[str(date)]
            if day_data.empty:
                continue

            if start_time < end_time:
                mask = (
                    (day_data.index.time >= start_time)
                    & (day_data.index.time < end_time)
                )
            else:
                # Session crosses midnight: evening portion belongs to
                # the labelled session date; early-morning portion is
                # included from the following local calendar date.
                next_date = pd.Timestamp(date) + pd.Timedelta(days=1)
                next_data = local.loc[
                    (local.index.date == date)
                    & (local.index.time >= start_time)
                ]
                early_data = local.loc[
                    (local.index.date == next_date.date())
                    & (local.index.time < end_time)
                ]
                day_data = pd.concat([next_data, early_data])
                mask = np.ones(len(day_data), dtype=bool)

            session_data = day_data.loc[mask]
            if session_data.empty:
                continue

            session_end = session_data.index.max()

            for level_name, price, direction in (
                (f"{session_name}_HIGH", session_data["high"].max(), "bearish"),
                (f"{session_name}_LOW", session_data["low"].min(), "bullish"),
            ):
                records.append(
                    {
                        "event_type": "session_liquidity",
                        "level_type": level_name,
                        "price": float(price),
                        "direction": direction,
                        "event_time": session_data.index.min(),
                        "available_at": session_end,
                        "valid_from": session_end,
                        "valid_until": session_end + pd.Timedelta(days=1),
                        "source_ids": "#46",
                    }
                )

    return pd.DataFrame(records)


def calculate_candle_equilibrium(
    candle: pd.Series,
    swing_direction: str,
    candle_number: int,
) -> dict:
    """
    Source #63.

    C2:
      - closes with swing direction: entire candle range
      - closes against swing direction: close-to-extreme range

    C3:
      - entire candle range

    Returns an EQ record, not an entry signal.
    """
    o = float(candle["open"])
    h = float(candle["high"])
    l = float(candle["low"])
    c = float(candle["close"])

    if candle_number == 3:
        range_high, range_low = h, l
        method = "C3_full_candle"
    elif candle_number == 2:
        bullish_candle = c > o
        bearish_candle = c < o

        closes_with_swing = (
            (swing_direction == "bullish" and bullish_candle)
            or (swing_direction == "bearish" and bearish_candle)
        )

        if closes_with_swing:
            range_high, range_low = h, l
            method = "C2_full_candle"
        elif swing_direction == "bullish":
            range_high, range_low = c, l
            method = "C2_close_to_low"
        else:
            range_high, range_low = h, c
            method = "C2_close_to_high"
    else:
        raise ValueError("candle_number must be 2 or 3")

    eq = (range_high + range_low) / 2

    return {
        "event_type": "equilibrium",
        "method": method,
        "range_high": range_high,
        "range_low": range_low,
        "eq_price": eq,
        "swing_direction": swing_direction,
        "candle_number": candle_number,
        "source_ids": "#63",
    }


def calculate_expansion_equilibrium(
    candle: pd.Series,
) -> dict:
    """
    Source #83.

    Uses the full wick-to-wick range, independent of candle body.
    """
    high = float(candle["high"])
    low = float(candle["low"])

    return {
        "event_type": "equilibrium",
        "method": "expansion_wick_to_wick",
        "range_high": high,
        "range_low": low,
        "eq_price": (high + low) / 2,
        "source_ids": "#83",
    }


def calculate_structural_dealing_range(
    origin_price: float,
    destination_price: float,
    direction: str,
) -> dict:
    """
    Source #76.

    The range connects the structural origin and destination swings.
    """
    high = max(float(origin_price), float(destination_price))
    low = min(float(origin_price), float(destination_price))

    if high - low <= 0:
        raise ValueError("Dealing range must have positive size")

    return {
        "event_type": "dealing_range",
        "direction": direction,
        "range_high": high,
        "range_low": low,
        "eq_price": (high + low) / 2,
        "range_size": high - low,
        "source_ids": "#76",
    }


def classify_range_location(price: float, range_data: dict) -> str:
    eq = float(range_data["eq_price"])
    return "premium" if price > eq else "discount" if price < eq else "equilibrium"


def detect_order_block_candidates(
    df: pd.DataFrame,
    atr_period: int = 14,
    displacement_multiple: float = 1.0,
    lookback: int = 5,
) -> pd.DataFrame:
    """
    Candidate order-block zones for #77.

    Bullish candidate:
      A bearish candle occurs before a bullish displacement candle
      that closes above the preceding candle high.

    Bearish candidate:
      A bullish candle occurs before a bearish displacement candle
      that closes below the preceding candle low.

    These are candidates, not fully validated order blocks. The source
    batch does not provide one universal mechanical OB definition.
    """
    records = []
    atr = _atr(df, atr_period)

    for i in range(max(atr_period, lookback), len(df)):
        candle = df.iloc[i]
        prior = df.iloc[i - 1]
        current_atr = atr.iloc[i]

        if pd.isna(current_atr) or current_atr <= 0:
            continue

        body = abs(float(candle["close"] - candle["open"]))
        displacement = body >= displacement_multiple * current_atr

        if not displacement:
            continue

        bullish = (
            candle["close"] > candle["open"]
            and candle["close"] > prior["high"]
        )
        bearish = (
            candle["close"] < candle["open"]
            and candle["close"] < prior["low"]
        )

        if not bullish and not bearish:
            continue

        start = max(0, i - lookback)
        search = df.iloc[start:i]

        if bullish:
            opposing = search[search["close"] < search["open"]]
            direction = "bullish"
        else:
            opposing = search[search["close"] > search["open"]]
            direction = "bearish"

        if opposing.empty:
            continue

        ob = opposing.iloc[-1]
        ob_time = opposing.index[-1]

        records.append(
            {
                "event_type": "order_block_candidate",
                "direction": direction,
                "event_time": ob_time,
                "available_at": df.index[i],
                "zone_high": float(ob["high"]),
                "zone_low": float(ob["low"]),
                "confirmation_candle": df.index[i],
                "displacement_body": body,
                "atr": float(current_atr),
                "status": "candidate",
                "source_ids": "#77",
            }
        )

    return pd.DataFrame(records)


def build_irl_erl_relationships(
    fvgs: pd.DataFrame,
    swings: pd.DataFrame,
) -> pd.DataFrame:
    """
    #30 and #77:
      IRL = FVG zones
      ERL = relevant swing highs/lows

    This table registers the objects. It does not assume every FVG
    must lead to an ERL or that every ERL must be reached.
    """
    records = []

    if not fvgs.empty:
        for row in fvgs.itertuples(index=False):
            records.append(
                {
                    "liquidity_class": "IRL",
                    "object_type": "FVG",
                    "direction": row.direction,
                    "zone_low": row.zone_low,
                    "zone_high": row.zone_high,
                    "price": row.price,
                    "event_time": row.event_time,
                    "available_at": row.available_at,
                    "source_ids": "#30|#77",
                }
            )

    if not swings.empty:
        for row in swings.itertuples(index=False):
            records.append(
                {
                    "liquidity_class": "ERL",
                    "object_type": row.event_type,
                    "direction": row.direction,
                    "zone_low": row.price,
                    "zone_high": row.price,
                    "price": row.price,
                    "event_time": row.event_time,
                    "available_at": row.available_at,
                    "source_ids": "#10|#30|#46",
                }
            )

    return pd.DataFrame(records)


def select_priority_poi(
    current_price: float,
    current_time,
    protected_swing_price: float,
    protected_swing_direction: str,
    fvgs: pd.DataFrame,
    swings: pd.DataFrame,
    cisd_events: Optional[pd.DataFrame] = None,
) -> Optional[dict]:
    """
    Source #57 POI selection.

    Search between the protected swing and current price.

    Priority:
      1. FVG
      2. Relevant swing
      3. CISD retest

    Only objects already available by current_time are eligible.
    The nearest eligible object in the direction of current price is
    selected within each priority class.
    """
    current_time = pd.Timestamp(current_time)
    direction = protected_swing_direction

    low = min(float(current_price), float(protected_swing_price))
    high = max(float(current_price), float(protected_swing_price))

    def eligible_price(price):
        return low <= float(price) <= high

    # Priority 1: FVG
    if fvgs is not None and not fvgs.empty:
        candidates = fvgs[
            (fvgs["available_at"] <= current_time)
            & (fvgs["direction"] == direction)
            & fvgs["price"].apply(eligible_price)
        ].copy()

        if not candidates.empty:
            candidates["distance"] = (
                candidates["price"] - current_price
            ).abs()
            selected = candidates.sort_values("distance").iloc[0]
            return {
                "poi_type": "FVG",
                "priority": 1,
                "price": float(selected["price"]),
                "zone_low": float(selected["zone_low"]),
                "zone_high": float(selected["zone_high"]),
                "available_at": selected["available_at"],
                "source_ids": "#30|#57|#77",
            }

    # Priority 2: relevant swing
    if swings is not None and not swings.empty:
        wanted = "swing_low" if direction == "bullish" else "swing_high"
        candidates = swings[
            (swings["event_type"] == wanted)
            & (swings["available_at"] <= current_time)
            & swings["price"].apply(eligible_price)
        ].copy()

        if not candidates.empty:
            candidates["distance"] = (
                candidates["price"] - current_price
            ).abs()
            selected = candidates.sort_values("distance").iloc[0]
            return {
                "poi_type": "relevant_swing",
                "priority": 2,
                "price": float(selected["price"]),
                "zone_low": float(selected["price"]),
                "zone_high": float(selected["price"]),
                "available_at": selected["available_at"],
                "source_ids": "#10|#57",
            }

    # Priority 3: CISD retest
    if cisd_events is not None and not cisd_events.empty:
        candidates = cisd_events[
            (cisd_events["available_at"] <= current_time)
            & (cisd_events["direction"] == direction)
            & cisd_events["price"].apply(eligible_price)
        ].copy()

        if not candidates.empty:
            candidates["distance"] = (
                candidates["price"] - current_price
            ).abs()
            selected = candidates.sort_values("distance").iloc[0]
            return {
                "poi_type": "CISD_retest",
                "priority": 3,
                "price": float(selected["price"]),
                "zone_low": float(selected["price"]),
                "zone_high": float(selected["price"]),
                "available_at": selected["available_at"],
                "source_ids": "#38|#57",
            }

    return None


def evaluate_dealing_range_reward(
    entry_price: float,
    stop_price: float,
    target_price: float,
    direction: str,
) -> dict:
    """
    Calculate geometric risk/reward and directional validity.

    This is a measurement, not a recommendation to enter.
    """
    entry = float(entry_price)
    stop = float(stop_price)
    target = float(target_price)

    if direction == "bullish":
        risk = entry - stop
        reward = target - entry
    elif direction == "bearish":
        risk = stop - entry
        reward = entry - target
    else:
        raise ValueError("direction must be bullish or bearish")

    valid = risk > 0 and reward > 0
    rr = reward / risk if valid else np.nan

    return {
        "entry": entry,
        "stop": stop,
        "target": target,
        "risk_distance": risk,
        "reward_distance": reward,
        "risk_reward": rr,
        "directionally_valid": valid,
        "source_ids": "#34|#76|#77",
    }


def build_liquidity_dealing_range(
    data: pd.DataFrame,
    config: Optional[LiquidityConfig] = None,
    timeframe: Optional[str] = None,
    cisd_events: Optional[pd.DataFrame] = None,
    protected_swings: Optional[pd.DataFrame] = None,
) -> dict:
    """
    Main integrated pipeline.

    Returns all component outputs plus a summary.

    Parameters
    ----------
    data:
        OHLC DataFrame with timezone-aware DatetimeIndex.
        UTC is recommended.
    config:
        LiquidityConfig.
    timeframe:
        Informational timeframe label, e.g. "5m", "1h", "4h".
    cisd_events:
        Optional output from market_structure_confirmation_engine.
        Must include direction, price, available_at.
    protected_swings:
        Optional protected-swing output from the existing confirmation
        engine. It is retained as an input for POI/dealing-range integration.
    """
    cfg = config or LiquidityConfig()
    df = _normalise_ohlc(data)

    swings = detect_confirmed_swings(
        df,
        left=cfg.swing_left,
        right=cfg.swing_right,
        timeframe=timeframe,
    )

    fvgs = detect_fvgs(
        df,
        min_size=cfg.min_fvg_size,
        timeframe=timeframe,
    )

    sweeps = detect_liquidity_sweeps(df, swings)
    resistance = classify_liquidity_resistance(swings, sweeps)

    equal_levels = detect_equal_highs_lows(
        swings,
        tolerance=cfg.equal_level_tolerance,
        min_touches=cfg.equal_min_touches,
    )

    time_levels = build_time_based_liquidity(
        df,
        timezone=cfg.timezone,
        sessions=cfg.sessions,
    )

    order_blocks = detect_order_block_candidates(
        df,
        atr_period=cfg.atr_period,
        displacement_multiple=cfg.displacement_atr_multiple,
        lookback=cfg.order_block_lookback,
    )

    irl_erl = build_irl_erl_relationships(fvgs, swings)

    # Structural dealing ranges from consecutive confirmed same-direction
    # swing points. These are candidate ranges, not automatically active
    # trade ranges. More specific origin/destination logic can be supplied
    # by the higher-timeframe structure engine.
    ranges = []

    if not swings.empty:
        ordered = swings.sort_values("available_at").reset_index(drop=True)

        for i in range(1, len(ordered)):
            previous = ordered.iloc[i - 1]
            current = ordered.iloc[i]

            if previous["event_type"] == current["event_type"]:
                continue

            if previous["event_type"] == "swing_low":
                direction = "bullish"
                origin = previous["price"]
                destination = current["price"]
            else:
                direction = "bearish"
                origin = previous["price"]
                destination = current["price"]

            high = max(float(origin), float(destination))
            low = min(float(origin), float(destination))
            size = high - low

            if size <= cfg.minimum_range_size:
                continue

            ranges.append(
                {
                    "event_type": "dealing_range_candidate",
                    "direction": direction,
                    "origin_price": float(origin),
                    "destination_price": float(destination),
                    "range_high": high,
                    "range_low": low,
                    "eq_price": (high + low) / 2,
                    "range_size": size,
                    "origin_time": previous["event_time"],
                    "destination_time": current["event_time"],
                    "available_at": max(
                        previous["available_at"],
                        current["available_at"],
                    ),
                    "source_ids": "#71|#76",
                }
            )

    dealing_ranges = pd.DataFrame(ranges)

    # Current price and latest available POI selection.
    current_time = df.index[-1]
    current_price = float(df["close"].iloc[-1])

    latest_protected = None
    if protected_swings is not None and not protected_swings.empty:
        ps = protected_swings.copy()
        if "available_at" in ps.columns:
            ps = ps[ps["available_at"] <= current_time]
        if not ps.empty:
            latest_protected = ps.sort_values("available_at").iloc[-1]

    poi = None
    if latest_protected is not None:
        protected_price = float(
            latest_protected.get(
                "price",
                latest_protected.get("protected_price", np.nan),
            )
        )
        protected_direction = str(
            latest_protected.get("direction", "bullish")
        )

        if np.isfinite(protected_price):
            poi = select_priority_poi(
                current_price=current_price,
                current_time=current_time,
                protected_swing_price=protected_price,
                protected_swing_direction=protected_direction,
                fvgs=fvgs,
                swings=swings,
                cisd_events=cisd_events,
            )

    # Latest structural range location
    latest_range = None
    if not dealing_ranges.empty:
        eligible_ranges = dealing_ranges[
            dealing_ranges["available_at"] <= current_time
        ]
        if not eligible_ranges.empty:
            latest_range = eligible_ranges.iloc[-1].to_dict()
            latest_range["current_price_location"] = classify_range_location(
                current_price, latest_range
            )

    # #83 expansion EQ: latest completed candle is a candidate reference.
    expansion_eq = calculate_expansion_equilibrium(df.iloc[-1])
    expansion_eq.update(
        {
            "event_time": df.index[-1],
            "available_at": df.index[-1],
        }
    )

    # #63 candle-specific EQ requires a validated swing direction and
    # C2/C3 identification. Do not guess either from the latest candle.
    # This pipeline exposes the calculation function separately.

    summary = {
        "timeframe": timeframe,
        "bars_processed": len(df),
        "first_timestamp": df.index[0],
        "last_timestamp": df.index[-1],
        "current_price": current_price,
        "confirmed_swings": len(swings),
        "fvgs": len(fvgs),
        "liquidity_sweeps": len(sweeps),
        "equal_liquidity_pools": len(equal_levels),
        "time_based_levels": len(time_levels),
        "order_block_candidates": len(order_blocks),
        "dealing_range_candidates": len(dealing_ranges),
        "latest_poi": poi,
        "latest_dealing_range": latest_range,
        "expansion_eq": expansion_eq,
        "source_ids": "|".join(SOURCE_MAP.keys()),
        "status": "research_output_not_trade_signal",
    }

    return {
        "summary": summary,
        "swings": swings,
        "fvgs": fvgs,
        "sweeps": sweeps,
        "liquidity_resistance": resistance,
        "equal_liquidity": equal_levels,
        "time_liquidity": time_levels,
        "order_blocks": order_blocks,
        "irl_erl": irl_erl,
        "dealing_ranges": dealing_ranges,
        "latest_poi": poi,
        "latest_dealing_range": latest_range,
        "expansion_eq": expansion_eq,
        "source_map": SOURCE_MAP.copy(),
    }


def run_self_checks():
    """Synthetic structural tests. Not market-performance validation."""
    index = pd.date_range(
        "2026-01-05 00:00",
        periods=160,
        freq="5min",
        tz="UTC",
    )

    x = np.arange(len(index))
    close = 1.1000 + 0.0010 * np.sin(x / 5.0) + 0.000002 * x
    open_ = np.roll(close, 1)
    open_[0] = close[0]

    high = np.maximum(open_, close) + 0.0002
    low = np.minimum(open_, close) - 0.0002

    sample = pd.DataFrame(
        {
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
            "volume": np.ones(len(index)),
        },
        index=index,
    )

    df = _normalise_ohlc(sample)

    swings = detect_confirmed_swings(df)
    fvgs = detect_fvgs(df)
    sweeps = detect_liquidity_sweeps(df, swings)
    equal = detect_equal_highs_lows(
        swings,
        tolerance=0.0003,
        min_touches=2,
    )

    # EQ calculations
    candle = pd.Series(
        {"open": 10.0, "high": 12.0, "low": 8.0, "close": 9.0}
    )
    c2 = calculate_candle_equilibrium(
        candle,
        swing_direction="bullish",
        candle_number=2,
    )
    assert c2["method"] == "C2_close_to_low"
    assert c2["eq_price"] == 8.5

    c3 = calculate_candle_equilibrium(
        candle,
        swing_direction="bullish",
        candle_number=3,
    )
    assert c3["method"] == "C3_full_candle"
    assert c3["eq_price"] == 10.0

    expansion = calculate_expansion_equilibrium(candle)
    assert expansion["eq_price"] == 10.0

    dr = calculate_structural_dealing_range(
        10.0, 20.0, "bullish"
    )
    assert dr["eq_price"] == 15.0
    assert classify_range_location(17.0, dr) == "premium"
    assert classify_range_location(13.0, dr) == "discount"

    rr = evaluate_dealing_range_reward(
        entry_price=100,
        stop_price=99,
        target_price=102,
        direction="bullish",
    )
    assert rr["directionally_valid"]
    assert rr["risk_reward"] == 2.0

    output = build_liquidity_dealing_range(
        sample,
        config=LiquidityConfig(),
        timeframe="5m",
    )

    assert "summary" in output
    assert "swings" in output
    assert "fvgs" in output
    assert "time_liquidity" in output
    assert output["summary"]["bars_processed"] == len(sample)

    print("Liquidity/dealing-range self-checks passed.")
    print("Synthetic swings:", len(swings))
    print("Synthetic FVGs:", len(fvgs))
    print("Synthetic sweeps:", len(sweeps))
    print("Synthetic equal-liquidity pools:", len(equal))
    print("Pipeline status:", output["summary"]["status"])


if __name__ == "__main__":
    run_self_checks()
