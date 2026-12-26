"""
QUANTFORGE — INTEGRATED MARKET STRUCTURE & CONFIRMATION ENGINE

Integrates:
- Existing hierarchical market structure (#10, #56, #71)
- HTF C2/C3 closure candidates and POI gating (#15, #65)
- Full CISD detection (#3, #15, #38)
- MSS detection, distinct from CISD (#3, #56)
- Protected swings: liquidity sweep and FVG reaction (#16)
- Protected-swing lifecycle and invalidation (#16)
- HTF/LTF confirmation relationships (#15, #65)
- Ideal Formation detection (#65)
- Optional correlated-asset PSP comparison (#98)

All input timestamps represent candle OPEN times.
Events become usable only at their recorded available_at timestamps.

This is a detection and research component, not a trade execution system.
"""

from dataclasses import dataclass
from typing import Optional

import pandas as pd

from fractal_architecture import (
    validate_ohlcv,
    detect_fractal_closures,
)
from market_structure_engine import (
    StructureConfig,
    build_market_structure,
)


# ============================================================
# CONFIGURATION
# ============================================================

@dataclass
class ConfirmationConfig:
    htf_duration: str = "1h"
    ltf_duration: str = "5min"
    cisd_min_series_length: int = 1
    cisd_max_series_length: int = 20
    require_poi_for_ideal_formation: bool = True
    invalidation_mode: str = "wick"  # "wick" or "close"
    fvg_lookback_bars: int = 100
    mss_link_lookback_bars: int = 20
    structure_config: Optional[StructureConfig] = None


def _duration(value):
    duration = pd.Timedelta(value)
    if duration <= pd.Timedelta(0):
        raise ValueError("Timeframe duration must be positive.")
    return duration


def _empty(columns):
    return pd.DataFrame(columns=columns)


# ============================================================
# 1. CISD — CHANGE IN STATE OF DELIVERY
# ============================================================

def detect_cisd(data, config=None):
    """
    Detect CISD using the opening price of the first candle
    in the preceding consecutive directional candle series.

    Bullish CISD:
        Previous down-close series, then close above its first open.

    Bearish CISD:
        Previous up-close series, then close below its first open.

    The event is only available after the confirming candle closes.
    """

    config = config or ConfirmationConfig()
    df = validate_ohlcv(data)

    minimum = config.cisd_min_series_length
    maximum = config.cisd_max_series_length

    if minimum < 1 or maximum < minimum:
        raise ValueError("Invalid CISD series-length settings.")

    duration = _duration(config.ltf_duration)
    records = []

    for i in range(1, len(df)):
        previous_direction = None

        if df["close"].iloc[i - 1] > df["open"].iloc[i - 1]:
            previous_direction = "up"
        elif df["close"].iloc[i - 1] < df["open"].iloc[i - 1]:
            previous_direction = "down"
        else:
            continue

        # Walk backwards through the consecutive candle series.
        start = i - 1
        while start > 0 and (i - start) < maximum:
            o = df["open"].iloc[start - 1]
            c = df["close"].iloc[start - 1]

            if previous_direction == "up" and c > o:
                start -= 1
            elif previous_direction == "down" and c < o:
                start -= 1
            else:
                break

        series_length = i - start
        if series_length < minimum:
            continue

        reference_open = float(df["open"].iloc[start])
        confirming_close = float(df["close"].iloc[i])

        if previous_direction == "down" and confirming_close > reference_open:
            direction = "bullish"
        elif previous_direction == "up" and confirming_close < reference_open:
            direction = "bearish"
        else:
            continue

        records.append({
            "event_time": df.index[i],
            "available_at": df.index[i] + duration,
            "direction": direction,
            "reference_price": reference_open,
            "confirming_close": confirming_close,
            "series_start": df.index[start],
            "series_end": df.index[i - 1],
            "series_length": series_length,
            "source": "cisd",
        })

    return pd.DataFrame(records)


# ============================================================
# 2. FAIR VALUE GAPS — USED FOR PROTECTED-SWING METHOD 2
# ============================================================

def detect_fvgs(data):
    """
    Three-candle imbalance detection.

    Bullish FVG: current low > high two candles earlier.
    Bearish FVG: current high < low two candles earlier.

    FVG detection alone does not make a protected swing.
    A subsequent reaction and CISD are also required.
    """

    df = validate_ohlcv(data)
    records = []

    for i in range(2, len(df)):
        old = df.iloc[i - 2]
        current = df.iloc[i]

        if current["low"] > old["high"]:
            records.append({
                "formed_at": df.index[i],
                "direction": "bullish",
                "lower": float(old["high"]),
                "upper": float(current["low"]),
            })

        if current["high"] < old["low"]:
            records.append({
                "formed_at": df.index[i],
                "direction": "bearish",
                "lower": float(current["high"]),
                "upper": float(old["low"]),
            })

    return pd.DataFrame(
        records,
        columns=["formed_at", "direction", "lower", "upper"],
    )


def _fvg_reaction_exists(ltf, fvgs, direction, start_time, end_time):
    """Check whether price traded into a matching FVG before CISD."""

    if fvgs.empty:
        return False

    relevant = fvgs[
        (fvgs["direction"] == direction)
        & (fvgs["formed_at"] <= end_time)
    ]

    for _, zone in relevant.iterrows():
        candles = ltf.loc[
            (ltf.index >= max(start_time, zone["formed_at"]))
            & (ltf.index <= end_time)
        ]

        if candles.empty:
            continue

        touched = (
            (candles["low"] <= zone["upper"])
            & (candles["high"] >= zone["lower"])
        )

        if touched.any():
            return True

    return False


# ============================================================
# 3. MSS — MARKET STRUCTURE SHIFT
# ============================================================

def detect_mss(data, structure_result, config=None):
    """
    Detect a close beyond the latest confirmed structural swing.

    Bullish MSS: close above a previously confirmed swing high.
    Bearish MSS: close below a previously confirmed swing low.

    MSS and CISD remain separate event types.
    """

    config = config or ConfirmationConfig()
    df = validate_ohlcv(data)
    pivots = structure_result["pivots"]

    if pivots.empty:
        return _empty([
            "event_time", "available_at", "direction",
            "broken_level", "broken_price", "source",
        ])

    duration = _duration(config.ltf_duration)
    records = []

    for i in range(len(df)):
        timestamp = df.index[i]
        close = float(df["close"].iloc[i])

        known = pivots[pivots["confirmed_at"] <= timestamp]
        highs = known[known["type"] == "high"]
        lows = known[known["type"] == "low"]

        if not highs.empty:
            latest_high = highs.sort_values("confirmed_at").iloc[-1]

            previous_close = float(df["close"].iloc[i - 1]) if i > 0 else close
            if previous_close <= float(latest_high["price"]) and close > float(latest_high["price"]):
                records.append({
                    "event_time": timestamp,
                    "available_at": timestamp + duration,
                    "direction": "bullish",
                    "broken_level": latest_high["pivot_time"],
                    "broken_price": float(latest_high["price"]),
                    "source": "mss",
                })

        if not lows.empty:
            latest_low = lows.sort_values("confirmed_at").iloc[-1]

            previous_close = float(df["close"].iloc[i - 1]) if i > 0 else close
            if previous_close >= float(latest_low["price"]) and close < float(latest_low["price"]):
                records.append({
                    "event_time": timestamp,
                    "available_at": timestamp + duration,
                    "direction": "bearish",
                    "broken_level": latest_low["pivot_time"],
                    "broken_price": float(latest_low["price"]),
                    "source": "mss",
                })

    return pd.DataFrame(records)


# ============================================================
# 3B. CISD ↔ MSS RELATIONSHIP
# ============================================================

def link_cisd_to_mss(cisd_events, mss_events, config=None):
    """
    Link a preceding same-direction CISD to an MSS.

    This records event sequence and timing; it does not claim
    that CISD and MSS are interchangeable or that every CISD
    must lead to an MSS.
    """

    config = config or ConfirmationConfig()
    columns = [
        "cisd_time", "mss_time", "direction",
        "cisd_reference_price", "mss_broken_price",
        "time_between", "relationship",
    ]

    if cisd_events.empty or mss_events.empty:
        return _empty(columns)

    lookback = (
        _duration(config.ltf_duration)
        * config.mss_link_lookback_bars
    )
    records = []

    for _, mss in mss_events.iterrows():
        candidates = cisd_events[
            (cisd_events["direction"] == mss["direction"])
            & (cisd_events["available_at"] <= mss["event_time"])
            & (cisd_events["available_at"] >= mss["event_time"] - lookback)
        ]

        if candidates.empty:
            continue

        cisd = candidates.sort_values("available_at").iloc[-1]

        records.append({
            "cisd_time": cisd["event_time"],
            "mss_time": mss["event_time"],
            "direction": mss["direction"],
            "cisd_reference_price": cisd["reference_price"],
            "mss_broken_price": mss["broken_price"],
            "time_between": (
                mss["event_time"] - cisd["available_at"]
            ),
            "relationship": "cisd_preceded_mss",
        })

    return pd.DataFrame(records, columns=columns)


# ============================================================
# 4. HTF CLOSURE + LTF CISD RELATIONSHIP
# ============================================================

def link_htf_closures_to_cisd(
    htf_data,
    ltf_data,
    cisd_events,
    poi_confirmed=None,
    config=None,
):
    """
    Match each HTF C2/C3 closure to same-direction LTF CISD
    occurring inside that HTF candle.

    The relationship becomes available only when BOTH events
    are confirmed. An LTF event after the HTF candle closes
    cannot confirm that HTF candle.
    """

    config = config or ConfirmationConfig()
    htf = validate_ohlcv(htf_data)
    ltf = validate_ohlcv(ltf_data)

    htf_duration = _duration(config.htf_duration)
    ltf_duration = _duration(config.ltf_duration)

    closures = detect_fractal_closures(
        htf,
        poi_confirmed=poi_confirmed,
    )

    records = []

    for timestamp, row in closures.iterrows():
        closure_type = row["closure_type"]

        if closure_type.startswith("BULLISH"):
            direction = "bullish"
        elif closure_type.startswith("BEARISH"):
            direction = "bearish"
        else:
            continue

        htf_close_time = timestamp + htf_duration

        matches = cisd_events[
            (cisd_events["direction"] == direction)
            & (cisd_events["event_time"] >= timestamp)
            & (cisd_events["event_time"] < htf_close_time)
            & (cisd_events["available_at"] <= htf_close_time)
        ]

        # Check the closure candle and up to two preceding HTF
        # candles for the relevant liquidity sweep.
        position = htf.index.get_loc(timestamp)
        sweep_start = max(1, position - 2)
        sweep_rows = htf.iloc[sweep_start:position + 1]
        prior_lows = htf["low"].shift(1).reindex(sweep_rows.index)
        prior_highs = htf["high"].shift(1).reindex(sweep_rows.index)

        if direction == "bullish":
            swept = sweep_rows["low"] < prior_lows
            sweep_present = bool(swept.any())
            sweep_extreme = (
                float(sweep_rows.loc[swept, "low"].min())
                if sweep_present else float("nan")
            )
        else:
            swept = sweep_rows["high"] > prior_highs
            sweep_present = bool(swept.any())
            sweep_extreme = (
                float(sweep_rows.loc[swept, "high"].max())
                if sweep_present else float("nan")
            )

        for _, cisd in matches.iterrows():
            records.append({
                "htf_open": timestamp,
                "htf_close": htf_close_time,
                "direction": direction,
                "closure_type": closure_type,
                "poi_confirmed": bool(row["poi_confirmed"]),
                "sweep_present": sweep_present,
                "sweep_extreme": sweep_extreme,
                "cisd_time": cisd["event_time"],
                "cisd_available_at": cisd["available_at"],
                "cisd_reference_price": cisd["reference_price"],
                "available_at": max(
                    htf_close_time,
                    cisd["available_at"],
                ),
                "confirmation_status": "htf_ltf_confirmed",
            })

    return pd.DataFrame(records)


# ============================================================
# 5. PROTECTED SWINGS — BOTH CONFIRMATION METHODS
# ============================================================

def build_protected_swings(
    htf_data,
    ltf_data,
    confirmations,
    fvgs,
    config=None,
):
    """
    Method 1: liquidity_sweep
        HTF C2 sweep + matching LTF CISD.

    Method 2: fvg_reaction
        Price trades into a directionally matching FVG,
        then matching LTF CISD confirms the reaction.

    The protected level is the HTF extreme associated with
    the closure. Each swing receives a persistent lifecycle.
    """

    config = config or ConfirmationConfig()
    htf = validate_ohlcv(htf_data)
    ltf = validate_ohlcv(ltf_data)
    ltf_duration = _duration(config.ltf_duration)

    records = []

    for _, confirmation in confirmations.iterrows():
        direction = confirmation["direction"]
        htf_open = confirmation["htf_open"]
        cisd_time = confirmation["cisd_time"]

        htf_row = htf.loc[htf_open]

        if direction == "bullish":
            protected_price = (
                float(confirmation["sweep_extreme"])
                if confirmation["sweep_present"]
                else float(htf_row["low"])
            )
        else:
            protected_price = (
                float(confirmation["sweep_extreme"])
                if confirmation["sweep_present"]
                else float(htf_row["high"])
            )

        methods = []

        if confirmation["sweep_present"]:
            methods.append("liquidity_sweep")

        # FVG reaction is independently checked.
        if _fvg_reaction_exists(
            ltf, fvgs, direction, htf_open, cisd_time
        ):
            methods.append("fvg_reaction")

        for method in methods:
            records.append({
                "protected_swing_time": htf_open,
                "confirmation_time": confirmation["available_at"],
                "direction": direction,
                "method": method,
                "protected_price": protected_price,
                "htf_closure_type": confirmation["closure_type"],
                "cisd_time": cisd_time,
                "poi_confirmed": confirmation["poi_confirmed"],
                "status": "active",
                "invalidated_at": pd.NaT,
                "invalidation_price": float("nan"),
                "available_at": confirmation["available_at"],
            })

    protected = pd.DataFrame(records)

    if protected.empty:
        return protected


    # Explicitly preserve UTC-aware invalidation timestamps.
    protected["invalidated_at"] = pd.Series(
        pd.NaT,
        index=protected.index,
        dtype="datetime64[ns, UTC]",
    )
    # Evaluate only candles occurring after confirmation.
    for idx, swing in protected.iterrows():
        later = ltf[
            ltf.index >= swing["confirmation_time"]
        ]

        for candle_time, candle in later.iterrows():
            if swing["direction"] == "bullish":
                breach = (
                    candle["low"] <= swing["protected_price"]
                    if config.invalidation_mode == "wick"
                    else candle["close"] <= swing["protected_price"]
                )
            else:
                breach = (
                    candle["high"] >= swing["protected_price"]
                    if config.invalidation_mode == "wick"
                    else candle["close"] >= swing["protected_price"]
                )

            if breach:
                protected.at[idx, "status"] = "invalidated"
                protected.at[idx, "invalidated_at"] = (
                    candle_time + ltf_duration
                )
                protected.at[idx, "invalidation_price"] = (
                    float(candle["low"])
                    if swing["direction"] == "bullish"
                    else float(candle["high"])
                )
                break

    return protected


# ============================================================
# 6. IDEAL FORMATION
# ============================================================

def detect_ideal_formations(confirmations, protected_swings, config=None):
    """
    Ideal Formation requires:
    - HTF closure candidate
    - matching LTF CISD
    - confirmed protected swing
    - POI when configured as mandatory

    A C3 route is retained as a separate confirmation route.
    It is not silently treated as a C2 sweep.
    """

    config = config or ConfirmationConfig()
    records = []

    if confirmations.empty or protected_swings.empty:
        return _empty([
            "htf_open", "direction", "confirmation_route",
            "cisd_time", "protected_method", "protected_price",
            "available_at", "status",
        ])

    for _, confirmation in confirmations.iterrows():
        if (
            config.require_poi_for_ideal_formation
            and not confirmation["poi_confirmed"]
        ):
            continue

        if not confirmation["sweep_present"]:
            continue

        matches = protected_swings[
            (protected_swings["direction"] == confirmation["direction"])
            & (protected_swings["protected_swing_time"] == confirmation["htf_open"])
            & (protected_swings["cisd_time"] == confirmation["cisd_time"])
        ]

        for _, swing in matches.iterrows():
            records.append({
                "htf_open": confirmation["htf_open"],
                "direction": confirmation["direction"],
                "confirmation_route": confirmation["closure_type"],
                "cisd_time": confirmation["cisd_time"],
                "protected_method": swing["method"],
                "protected_price": swing["protected_price"],
                "available_at": max(
                    confirmation["available_at"],
                    swing["confirmation_time"],
                ),
                "status": "confirmed_ideal_formation",
            })

    return pd.DataFrame(records)


# ============================================================
# 7. PSP — PRECISION SWING POINT / CORRELATED ASSET CLOSURES
# ============================================================

def detect_psp(primary_data, correlated_data, primary_closures):
    """
    PSP compares candle closure direction across correlated assets.

    A PSP is flagged when:
    - A primary HTF C2/C3 closure exists.
    - Both assets have a candle at the same timestamp.
    - Their candle directions differ.

    This is not SMT and is not a standalone trade signal.
    """

    primary = validate_ohlcv(primary_data)
    correlated = validate_ohlcv(correlated_data)

    records = []

    for timestamp, closure in primary_closures.iterrows():
        if closure["closure_type"] == "NONE":
            continue

        if timestamp not in correlated.index:
            continue

        p = primary.loc[timestamp]
        c = correlated.loc[timestamp]

        primary_direction = (
            "bullish" if p["close"] > p["open"]
            else "bearish" if p["close"] < p["open"]
            else "neutral"
        )

        correlated_direction = (
            "bullish" if c["close"] > c["open"]
            else "bearish" if c["close"] < c["open"]
            else "neutral"
        )

        if (
            primary_direction in ("bullish", "bearish")
            and correlated_direction in ("bullish", "bearish")
            and primary_direction != correlated_direction
        ):
            records.append({
                "event_time": timestamp,
                "primary_closure": closure["closure_type"],
                "primary_direction": primary_direction,
                "correlated_direction": correlated_direction,
                "psp_detected": True,
                "source": "psp",
            })

    return pd.DataFrame(records)


# ============================================================
# 8. INTEGRATED PIPELINE
# ============================================================

def build_market_structure_confirmation(
    htf_data,
    ltf_data,
    poi_confirmed=None,
    correlated_data=None,
    config=None,
):
    """
    Run the complete integrated structure and confirmation pipeline.

    Returns all intermediate event tables so that later components
    can inspect provenance and relationships rather than receiving
    only a final buy/sell signal.
    """

    config = config or ConfirmationConfig()

    htf = validate_ohlcv(htf_data)
    ltf = validate_ohlcv(ltf_data)

    # Existing hierarchical structure engine.
    structure = build_market_structure(
        htf,
        config.structure_config,
    )

    # CISD on lower timeframe.
    cisd = detect_cisd(ltf, config)

    # MSS is evaluated against the supplied HTF structure.
    mss_config = ConfirmationConfig(
        ltf_duration=config.htf_duration
    )
    mss = detect_mss(htf, structure, mss_config)

    # Link preceding CISD events to later MSS events.
    mss_cisd_relationships = link_cisd_to_mss(
        cisd, mss, config
    )

    # HTF closure + LTF CISD relationship.
    confirmations = link_htf_closures_to_cisd(
        htf,
        ltf,
        cisd,
        poi_confirmed=poi_confirmed,
        config=config,
    )

    # FVGs and protected-swing lifecycle.
    fvgs = detect_fvgs(ltf)
    protected = build_protected_swings(
        htf,
        ltf,
        confirmations,
        fvgs,
        config,
    )

    # Ideal Formation.
    ideal = detect_ideal_formations(
        confirmations,
        protected,
        config,
    )

    # Optional PSP.
    if correlated_data is not None:
        closures = detect_fractal_closures(
            htf,
            poi_confirmed=poi_confirmed,
        )
        psp = detect_psp(htf, correlated_data, closures)
    else:
        psp = _empty([
            "event_time", "primary_closure",
            "primary_direction", "correlated_direction",
            "psp_detected", "source",
        ])

    return {
        "market_structure": structure,
        "cisd": cisd,
        "mss": mss,
        "mss_cisd_relationships": mss_cisd_relationships,
        "htf_ltf_confirmations": confirmations,
        "fvgs": fvgs,
        "protected_swings": protected,
        "ideal_formations": ideal,
        "psp": psp,
        "summary": {
            "cisd_events": len(cisd),
            "mss_events": len(mss),
            "mss_cisd_relationships": len(mss_cisd_relationships),
            "htf_ltf_confirmations": len(confirmations),
            "protected_swings": len(protected),
            "active_protected_swings": (
                int((protected["status"] == "active").sum())
                if not protected.empty else 0
            ),
            "invalidated_protected_swings": (
                int((protected["status"] == "invalidated").sum())
                if not protected.empty else 0
            ),
            "ideal_formations": len(ideal),
            "psp_events": len(psp),
        },
    }


# ============================================================
# 9. AUTOMATED MECHANICAL CHECKS
# ============================================================

def run_self_checks():
    """Synthetic tests for core event logic; not strategy validation."""

    index = pd.date_range(
        "2026-01-05",
        periods=120,
        freq="5min",
        tz="UTC",
    )

    # Alternating price series creates valid OHLC data.
    close = []
    price = 100.0
    for i in range(len(index)):
        price += 0.4 if (i // 3) % 2 == 0 else -0.4
        close.append(price)

    ltf = pd.DataFrame(index=index)
    ltf["open"] = [x - 0.1 for x in close]
    ltf["close"] = close
    ltf["high"] = [max(o, c) + 0.2 for o, c in zip(ltf["open"], ltf["close"])]
    ltf["low"] = [min(o, c) - 0.2 for o, c in zip(ltf["open"], ltf["close"])]

    # Explicit bearish CISD test:
    # Two up-close candles; final candle closes below the first open.
    cisd_test_index = pd.date_range(
        "2026-01-01", periods=3, freq="5min", tz="UTC"
    )
    cisd_test = pd.DataFrame(
        {
            "open": [100, 101, 102],
            "high": [101.5, 102.5, 103],
            "low": [99.5, 100.5, 98],
            "close": [101, 102, 99],
        },
        index=cisd_test_index,
    )

    events = detect_cisd(cisd_test)
    assert not events.empty
    assert (events["direction"] == "bearish").any()

    # Explicit bullish CISD test:
    # Two down-close candles; final candle closes above the first open.
    bullish_test = pd.DataFrame(
        {
            "open": [102, 101, 100],
            "high": [103, 102, 104],
            "low": [101, 99.5, 99],
            "close": [101, 100, 103],
        },
        index=cisd_test_index,
    )

    bullish_events = detect_cisd(bullish_test)
    assert (bullish_events["direction"] == "bullish").any()

    # Confirm no event is available before its confirming candle closes.
    assert (
        events["available_at"] > events["event_time"]
    ).all()

    # FVG output schema.
    fvgs = detect_fvgs(ltf)
    assert isinstance(fvgs, pd.DataFrame)
    assert {"direction", "lower", "upper"}.issubset(fvgs.columns)

    # Structure engine integration.
    structure = build_market_structure(ltf)
    assert "pivots" in structure

    # Empty inputs must produce correctly shaped output tables.
    empty_confirmations = _empty([
        "htf_open", "direction", "cisd_time",
        "available_at", "closure_type", "poi_confirmed",
    ])
    protected = build_protected_swings(
        ltf, ltf, empty_confirmations, fvgs
    )
    assert isinstance(protected, pd.DataFrame)

    print("QUANTFORGE MARKET STRUCTURE & CONFIRMATION ENGINE")
    print("CORE SELF-CHECKS PASSED")
    print("NOTE: Synthetic checks only; real-feed validation remains required.")


if __name__ == "__main__":
    run_self_checks()
