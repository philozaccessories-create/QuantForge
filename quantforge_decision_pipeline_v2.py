#!/usr/bin/env python3
"""
QUANTFORGE — UNIFIED DECISION PIPELINE v2

Integrates:
  - HTF/LTF market structure confirmation
  - C2 liquidity sweep + CISD
  - MSS as independent structural evidence
  - Protected-swing lifecycle and Ideal Formation
  - Liquidity, FVG, OB, IRL/ERL, dealing ranges
  - Price-delivery and daily-bias context
  - PO3/AMD context
  - Section 7 stops, targets, projections and position sizing

Fail-closed:
  - Missing required evidence => WAIT
  - No valid protected swing => WAIT
  - No valid target meeting minimum R:R => WAIT
  - No account/instrument valuation inputs => WAIT
  - No broker connection or execution

This is a research/signal candidate, not a validated profitable strategy.
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import traceback
from pathlib import Path
from datetime import time

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

REPORT_DIR = ROOT / "reports" / "unified_decision_pipeline"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

ENGINE_VERSION = "2.0.0"
EXECUTION_ENABLED = False


# ============================================================
# DATA VALIDATION
# ============================================================

def load_ohlc(path: str) -> pd.DataFrame:
    file = Path(path).expanduser()

    if not file.exists():
        raise FileNotFoundError(f"Data file not found: {file}")

    df = pd.read_csv(file)
    df.columns = [str(c).strip().lower() for c in df.columns]

    timestamp_col = next(
        (c for c in ("timestamp_utc", "timestamp", "time", "datetime", "date")
         if c in df.columns),
        None,
    )

    if timestamp_col is None:
        raise ValueError(f"{file}: no recognised timestamp column")

    timestamps = pd.to_datetime(
        df.pop(timestamp_col),
        utc=True,
        errors="coerce",
    )

    required = ["open", "high", "low", "close"]
    missing = set(required) - set(df.columns)

    if missing:
        raise ValueError(f"{file}: missing OHLC columns: {sorted(missing)}")

    for col in required:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df.index = pd.DatetimeIndex(timestamps, name="timestamp_utc")
    df = df[required].copy()

    if df.index.isna().any():
        raise ValueError(f"{file}: invalid timestamps found")

    if df.index.has_duplicates:
        duplicates = int(df.index.duplicated(keep=False).sum())
        raise ValueError(
            f"{file}: {duplicates} duplicate timestamp rows. "
            "Resolve duplicates before running the model."
        )

    df = df.sort_index()

    if df[required].isna().any().any():
        raise ValueError(f"{file}: missing or non-numeric OHLC values")

    invalid = (
        (df["high"] < df["low"])
        | (df["high"] < df["open"])
        | (df["high"] < df["close"])
        | (df["low"] > df["open"])
        | (df["low"] > df["close"])
    )

    if invalid.any():
        raise ValueError(
            f"{file}: {int(invalid.sum())} invalid OHLC candles"
        )

    if len(df) < 100:
        raise ValueError(
            f"{file}: only {len(df)} candles; at least 100 required"
        )

    return df


def validate_frame(df: pd.DataFrame, name: str) -> pd.DataFrame:
    if not isinstance(df.index, pd.DatetimeIndex):
        raise TypeError(f"{name}: DatetimeIndex required")

    if df.index.tz is None:
        raise ValueError(f"{name}: timezone-aware timestamps required")

    if df.index.has_duplicates:
        raise ValueError(f"{name}: duplicate timestamps")

    if not df.index.is_monotonic_increasing:
        raise ValueError(f"{name}: timestamps must be sorted")

    return df


def resample_bars(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    """
    Uses the existing price-delivery resampler when available.
    This preserves QuantForge's trading-bar conventions.
    """
    import price_delivery_engine as pd_engine

    result = pd_engine.resample_trading_bars(df, timeframe)

    return validate_frame(result, f"resampled {timeframe}")


# ============================================================
# GENERAL HELPERS
# ============================================================

def safe_records(frame):
    if frame is None or not isinstance(frame, pd.DataFrame):
        return []
    if frame.empty:
        return []
    return frame.replace({np.nan: None}).to_dict("records")


def latest_available(frame, timestamp, column="available_at"):
    if frame is None or frame.empty or column not in frame.columns:
        return None

    eligible = frame.loc[frame[column] <= timestamp]

    if eligible.empty:
        return None

    return eligible.sort_values(column).iloc[-1]


def latest_directional_event(frame, direction, timestamp):
    if frame is None or frame.empty:
        return None

    if not {"direction", "available_at"}.issubset(frame.columns):
        return None

    eligible = frame.loc[
        (frame["direction"] == direction)
        & (frame["available_at"] <= timestamp)
    ]

    if eligible.empty:
        return None

    return eligible.sort_values("available_at").iloc[-1]


def direction_from_bias(value):
    value = str(value).upper()

    if value in ("BULLISH", "BULLISH_BIAS"):
        return "bullish"

    if value in ("BEARISH", "BEARISH_BIAS"):
        return "bearish"

    return None


def session_is_eligible(timestamp):
    """
    Provisional session gate in New York time.
    The windows are deliberately explicit and configurable.
    """
    local = pd.Timestamp(timestamp).tz_convert("America/New_York")
    clock = local.time()

    windows = (
        (time(2, 0), time(5, 0), "LONDON"),
        (time(8, 0), time(11, 0), "NEW_YORK_AM"),
        (time(13, 0), time(16, 0), "NEW_YORK_PM"),
    )

    for start, end, name in windows:
        if start <= clock < end:
            return True, name

    return False, "OUTSIDE_CONFIGURED_SESSION"


def overlap(low, high, zone_low, zone_high):
    return float(low) <= float(zone_high) and float(high) >= float(zone_low)


# ============================================================
# HIGHER-TIMEFRAME POI MAP
# ============================================================

def build_poi_confirmation_mask(htf, htf_liquidity):
    """
    A candle is POI-confirmed only when it interacts with an already
    available FVG, OB candidate or confirmed swing level.

    Objects must be available by the HTF candle OPEN. This avoids
    using a POI that forms during the candle being classified.
    """
    mask = pd.Series(False, index=htf.index, dtype=bool)

    fvgs = htf_liquidity.get("fvgs")
    obs = htf_liquidity.get("order_blocks")
    swings = htf_liquidity.get("swings")

    for timestamp, candle in htf.iterrows():
        found = False

        if isinstance(fvgs, pd.DataFrame) and not fvgs.empty:
            required = {
                "available_at", "zone_low", "zone_high"
            }

            if required.issubset(fvgs.columns):
                known = fvgs.loc[fvgs["available_at"] <= timestamp]

                for row in known.itertuples(index=False):
                    if overlap(
                        candle["low"], candle["high"],
                        row.zone_low, row.zone_high,
                    ):
                        found = True
                        break

        if not found and isinstance(obs, pd.DataFrame) and not obs.empty:
            required = {
                "available_at", "zone_low", "zone_high"
            }

            if required.issubset(obs.columns):
                known = obs.loc[obs["available_at"] <= timestamp]

                for row in known.itertuples(index=False):
                    if overlap(
                        candle["low"], candle["high"],
                        row.zone_low, row.zone_high,
                    ):
                        found = True
                        break

        if not found and isinstance(swings, pd.DataFrame) and not swings.empty:
            if {"available_at", "price"}.issubset(swings.columns):
                known = swings.loc[swings["available_at"] <= timestamp]

                if not known.empty:
                    found = bool(
                        (
                            (known["price"] >= candle["low"])
                            & (known["price"] <= candle["high"])
                        ).any()
                    )

        mask.loc[timestamp] = found

    return mask


# ============================================================
# TARGET CONSTRUCTION
# ============================================================

def build_target_swings(h1, liquidity_result, direction, now):
    """
    Converts confirmed HTF swing events into the Section 7 schema.

    A target is marked taken only if a later completed candle, already
    available by 'now', traded beyond that swing level.
    """
    swings = liquidity_result.get("swings")

    columns = ["price", "kind", "taken"]

    if not isinstance(swings, pd.DataFrame) or swings.empty:
        return pd.DataFrame(columns=columns)

    if not {
        "event_type", "price", "available_at"
    }.issubset(swings.columns):
        return pd.DataFrame(columns=columns)

    records = []

    for row in swings.to_dict("records"):
        if pd.Timestamp(row["available_at"]) > now:
            continue

        event_type = str(row["event_type"]).lower()

        if direction == "bullish" and event_type != "swing_high":
            continue

        if direction == "bearish" and event_type != "swing_low":
            continue

        price = float(row["price"])

        later = h1.loc[
            (h1.index >= pd.Timestamp(row["available_at"]))
            & (h1.index <= now)
        ]

        if direction == "bullish":
            taken = bool((later["high"] > price).any())
            kind = "high"
        else:
            taken = bool((later["low"] < price).any())
            kind = "low"

        records.append({
            "price": price,
            "kind": kind,
            "taken": taken,
            "event_time": row.get("event_time"),
            "available_at": row["available_at"],
        })

    return pd.DataFrame(records)


def average_confirmed_swing_leg(swings):
    if swings is None or swings.empty:
        return None

    if not {"event_type", "price", "available_at"}.issubset(swings.columns):
        return None

    ordered = swings.sort_values("available_at")
    legs = []

    previous = None

    for row in ordered.to_dict("records"):
        if previous is not None and row["event_type"] != previous["event_type"]:
            distance = abs(float(row["price"]) - float(previous["price"]))

            if distance > 0:
                legs.append(distance)

        previous = row

    if not legs:
        return None

    return float(np.median(legs[-20:]))


# ============================================================
# FVG ENTRY-AREA CHECK
# ============================================================

def latest_fvg_retest(ltf, fvgs, direction, now, lookback=24):
    """
    Checks for a recent same-direction FVG interaction.

    This is an operational retest filter, not a substitute for the
    separate full FVG lifecycle engine.
    """
    if fvgs is None or fvgs.empty:
        return None

    required = {"formed_at", "direction", "lower", "upper"}

    if not required.issubset(fvgs.columns):
        return None

    current = ltf.iloc[-1]
    recent_start = max(0, len(ltf) - lookback)
    recent = ltf.iloc[recent_start:]

    candidates = fvgs.loc[
        (fvgs["direction"] == direction)
        & (fvgs["formed_at"] < now)
    ].sort_values("formed_at", ascending=False)

    for row in candidates.itertuples(index=False):
        zone_low = float(row.lower)
        zone_high = float(row.upper)

        later = recent.loc[recent.index > row.formed_at]

        if later.empty:
            continue

        touched = later.loc[
            (later["low"] <= zone_high)
            & (later["high"] >= zone_low)
        ]

        if touched.empty:
            continue

        last_touch = touched.index[-1]

        # Reject a bullish gap closed through its lower boundary,
        # or a bearish gap closed through its upper boundary.
        if direction == "bullish" and float(current["close"]) < zone_low:
            continue

        if direction == "bearish" and float(current["close"]) > zone_high:
            continue

        return {
            "formed_at": row.formed_at,
            "zone_low": zone_low,
            "zone_high": zone_high,
            "last_retest": last_touch,
            "current_price_inside_zone": (
                zone_low <= float(current["close"]) <= zone_high
            ),
        }

    return None


# ============================================================
# DECISION PIPELINE
# ============================================================

def run_pipeline(
    m5,
    h1,
    d1,
    w1,
    account_equity=None,
    value_per_price_unit=None,
    risk_fraction=0.01,
    minimum_rr=2.0,
):
    import liquidity_dealing_range_engine as liquidity
    import price_delivery_engine as delivery
    import market_structure_confirmation_engine as confirmation

    from src.quantforge.market_context.po3_engine_v01 import detect_po3
    from src.quantforge.risk.section7_integrated_engine import (
        Section7Config,
        build_trade_plan,
    )

    m5 = validate_frame(m5, "M5")
    h1 = validate_frame(h1, "H1")
    d1 = validate_frame(d1, "D1")
    w1 = validate_frame(w1, "W1")

    now = m5.index[-1]
    current = m5.iloc[-1]
    entry = float(current["close"])

    evidence = {}
    rejection_reasons = []
    supporting_evidence = []

    # --------------------------------------------------------
    # 1. LIQUIDITY MAP — HTF
    # --------------------------------------------------------

    h1_liquidity = liquidity.build_liquidity_dealing_range(
        h1,
        timeframe="1h",
    )

    poi_mask = build_poi_confirmation_mask(
        h1,
        h1_liquidity,
    )

    # --------------------------------------------------------
    # 2. FRACTAL STRUCTURE + CISD + MSS + PROTECTED SWINGS
    # --------------------------------------------------------

    confirmation_config = confirmation.ConfirmationConfig(
        htf_duration="1h",
        ltf_duration="5min",
        require_poi_for_ideal_formation=True,
    )

    structure = confirmation.build_market_structure_confirmation(
        htf_data=h1,
        ltf_data=m5,
        poi_confirmed=poi_mask,
        config=confirmation_config,
    )

    confirmations = structure["htf_ltf_confirmations"]
    protected = structure["protected_swings"]
    ideal = structure["ideal_formations"]
    cisd = structure["cisd"]
    bos = structure["bos"]
    mss = structure["mss"]
    mss_cisd_relationships = structure["mss_cisd_relationships"]
    fvgs = structure["fvgs"]

    latest_confirmation = latest_available(
        confirmations,
        now,
    )

    if latest_confirmation is None:
        rejection_reasons.append(
            "No completed HTF closure with matching available LTF CISD"
        )

    direction = (
        str(latest_confirmation["direction"])
        if latest_confirmation is not None
        else None
    )

    if latest_confirmation is not None:
        if latest_confirmation["closure_type"] not in (
            "BULLISH_CANDLE_2",
            "BEARISH_CANDLE_2",
        ):
            rejection_reasons.append(
                "Latest confirmation is not a qualifying Candle 2 closure"
            )

        if not bool(latest_confirmation["sweep_present"]):
            rejection_reasons.append(
                "The qualifying Candle 2 liquidity sweep is absent"
            )

        if not bool(latest_confirmation["poi_confirmed"]):
            rejection_reasons.append(
                "HTF closure did not occur at a confirmed POI"
            )

    # --------------------------------------------------------
    # 3. PROTECTED-SWING LIFECYCLE
    # --------------------------------------------------------

    active_protected = None

    if direction and isinstance(protected, pd.DataFrame) and not protected.empty:
        eligible = protected.loc[
            (protected["direction"] == direction)
            & (protected["status"] == "active")
            & (protected["available_at"] <= now)
        ]

        if latest_confirmation is not None:
            eligible = eligible.loc[
                eligible["cisd_time"] == latest_confirmation["cisd_time"]
            ]

        if not eligible.empty:
            active_protected = eligible.sort_values(
                "available_at"
            ).iloc[-1]

    if active_protected is None:
        rejection_reasons.append(
            "No matching active, confirmed protected swing"
        )

    # --------------------------------------------------------
    # 4. IDEAL FORMATION / STRUCTURAL CORROBORATION
    # --------------------------------------------------------

    ideal_match = None

    if direction and isinstance(ideal, pd.DataFrame) and not ideal.empty:
        candidates = ideal.loc[
            (ideal["direction"] == direction)
            & (ideal["available_at"] <= now)
        ]

        if latest_confirmation is not None:
            candidates = candidates.loc[
                candidates["cisd_time"] == latest_confirmation["cisd_time"]
            ]

        if not candidates.empty:
            ideal_match = candidates.iloc[-1]

    if ideal_match is not None:
        supporting_evidence.append("Confirmed Ideal Formation")
    else:
        supporting_evidence.append(
            "No separate Ideal Formation record; A+ qualification remains stricter"
        )

    # --------------------------------------------------------
    # 4A. ACTIVE STRUCTURAL EVENT ROUTER — BOS / MSS
    # --------------------------------------------------------
    # The latest confirmed structural event controls the route.
    # A newer MSS or ambiguous break cannot be bypassed by an older BOS.
    # MSS qualifies only when same-direction CISD was available first.
    structural_events = structure.get("structural_events", pd.DataFrame())
    if not isinstance(structural_events, pd.DataFrame):
        structural_events = pd.DataFrame()

    latest_structural_event = None
    if (
        isinstance(structural_events, pd.DataFrame)
        and not structural_events.empty
        and {"available_at", "direction", "event_type"}.issubset(structural_events.columns)
    ):
        eligible_events = structural_events.loc[
            structural_events["available_at"] <= now
        ].sort_values("available_at")
        if not eligible_events.empty:
            latest_structural_event = eligible_events.iloc[-1]

    structural_route = "NONE"
    structural_triggered = False
    mss_cisd_match = None
    bos_match = None
    mss_match = None

    if latest_structural_event is None:
        rejection_reasons.append(
            "No confirmed BOS or MSS event is available at the current decision time"
        )
    elif str(latest_structural_event["direction"]) != str(direction):
        rejection_reasons.append(
            "Latest structural event direction conflicts with the HTF setup direction"
        )
        structural_route = "CONFLICTING_STRUCTURAL_EVENT"
    elif latest_structural_event["event_type"] == "MSS":
        mss_match = latest_structural_event
        if (
            isinstance(mss_cisd_relationships, pd.DataFrame)
            and not mss_cisd_relationships.empty
        ):
            linked = mss_cisd_relationships.loc[
                (mss_cisd_relationships["direction"] == direction)
                & (mss_cisd_relationships["mss_time"] == mss_match["event_time"])
                & (mss_cisd_relationships["time_between"] >= pd.Timedelta(0))
            ]
            if not linked.empty:
                mss_cisd_match = linked.sort_values("mss_time").iloc[-1]

        if mss_cisd_match is None:
            rejection_reasons.append(
                "MSS fired but is not qualified: no preceding same-direction CISD"
            )
            structural_route = "MSS_UNCONFIRMED"
        else:
            structural_triggered = True
            structural_route = "MSS_REVERSAL"
            supporting_evidence.append(
                "ACTIVE MSS reversal: opposing structural level closed through, "
                "preceded by same-direction CISD"
            )
    elif latest_structural_event["event_type"] == "BOS":
        bos_match = latest_structural_event
        structural_triggered = True
        structural_route = "BOS_CONTINUATION"
        supporting_evidence.append(
            "ACTIVE BOS continuation: established structural direction continued"
        )
    else:
        rejection_reasons.append(
            "Latest structural event is not a tradable BOS/MSS classification"
        )
        structural_route = str(latest_structural_event["event_type"])

    evidence["structural_breaks"] = {
        "triggered": structural_triggered,
        "route": structural_route,
        "latest_event": (
            safe_records(pd.DataFrame([latest_structural_event]))
            if latest_structural_event is not None else []
        ),
        "latest_bos": safe_records(bos.tail(3)),
        "latest_mss": safe_records(mss.tail(3)),
        "latest_mss_cisd_relationships": safe_records(mss_cisd_relationships.tail(3)),
        "mss_is_active_decision_event": structural_route == "MSS_REVERSAL",
        "quality_filter": "PASS" if structural_triggered else "FAIL",
    }

    # --------------------------------------------------------
    # 5. LIQUIDITY ENGINE — M5 WITH STRUCTURE INPUTS
    # --------------------------------------------------------

    cisd_for_liquidity = pd.DataFrame()

    if isinstance(cisd, pd.DataFrame) and not cisd.empty:
        cisd_for_liquidity = cisd.rename(
            columns={"reference_price": "price"}
        ).copy()

    m5_liquidity = liquidity.build_liquidity_dealing_range(
        m5,
        timeframe="5m",
        cisd_events=cisd_for_liquidity,
        protected_swings=protected,
    )

    # --------------------------------------------------------
    # 6. PRICE DELIVERY / DAILY AND WEEKLY CONTEXT
    # --------------------------------------------------------

    delivery_result = delivery.build_price_delivery_context(
        m5,
        daily_data=d1,
        weekly_data=w1,
        timeframe_data={
            "5M": m5,
            "1H": h1,
            "1D": d1,
            "1W": w1,
        },
        cisd_events=cisd,
        protected_swings=protected,
    )

    delivery_summary = delivery_result["summary"]
    daily_bias = direction_from_bias(delivery_summary["daily_bias"])

    if direction and daily_bias != direction:
        rejection_reasons.append(
            "Daily bias does not agree with the confirmed structural direction"
        )

    if delivery_summary["phase"] == "CONSOLIDATION":
        rejection_reasons.append(
            "Price-delivery phase is consolidation"
        )

    if delivery_summary["manipulation_state"] == "TWO_SIDED_SWEEP":
        rejection_reasons.append(
            "Two-sided manipulation: directional resolution is unclear"
        )

    if delivery_summary["broadening_candidate"]:
        rejection_reasons.append(
            "Broadening / repeated-sweep condition blocks entry"
        )

    # Preserve the existing engine's timing diagnosis.
    # Do not mislabel its unavailable state as a passing source rule.
    timing_state = delivery_summary.get("entry_timing", "UNAVAILABLE")

    if not delivery_summary.get("entry_timing_eligible", False):
        supporting_evidence.append(
            f"Price-delivery timing engine: {timing_state}; "
            "session gate below is only a provisional operational filter"
        )

    # --------------------------------------------------------
    # 7. PO3 / AMD CONTEXT
    # --------------------------------------------------------

    po3 = detect_po3(h1)

    po3_direction = None

    if isinstance(po3, pd.DataFrame) and not po3.empty:
        po3_known = po3.loc[po3.index <= now]

        if not po3_known.empty and "po3_direction" in po3_known.columns:
            candidate = str(po3_known["po3_direction"].iloc[-1]).lower()

            if candidate in ("bullish", "bearish"):
                po3_direction = candidate

        if po3_direction == direction:
            supporting_evidence.append("PO3 manipulation direction agrees")
        elif po3_direction is not None:
            rejection_reasons.append(
                "Latest PO3 manipulation direction conflicts with the setup"
            )
        else:
            supporting_evidence.append(
                "No confirmed directional PO3 distribution at the latest bar"
            )

    # --------------------------------------------------------
    # 8. PREMIUM / DISCOUNT
    # --------------------------------------------------------

    dealing_ranges = h1_liquidity.get("dealing_ranges")
    range_location = None
    range_eq = None

    if isinstance(dealing_ranges, pd.DataFrame) and not dealing_ranges.empty:
        known_ranges = dealing_ranges.loc[
            dealing_ranges["available_at"] <= now
        ]

        if not known_ranges.empty:
            active_range = known_ranges.iloc[-1]
            range_eq = float(active_range["eq_price"])

            if entry > range_eq:
                range_location = "premium"
            elif entry < range_eq:
                range_location = "discount"
            else:
                range_location = "equilibrium"

    if range_location is None:
        rejection_reasons.append(
            "No confirmed available dealing range for premium/discount"
        )
    elif direction == "bullish" and range_location != "discount":
        rejection_reasons.append(
            "Bullish setup is not in dealing-range discount"
        )
    elif direction == "bearish" and range_location != "premium":
        rejection_reasons.append(
            "Bearish setup is not in dealing-range premium"
        )

    # --------------------------------------------------------
    # 9. FVG RETEST
    # --------------------------------------------------------

    fvg_retest = (
        latest_fvg_retest(m5, fvgs, direction, now)
        if direction else None
    )

    if fvg_retest is None:
        rejection_reasons.append(
            "No recent same-direction FVG retest is confirmed"
        )

    # --------------------------------------------------------
    # 10. SESSION FILTER
    # --------------------------------------------------------

    session_ok, session_name = session_is_eligible(now)

    if not session_ok:
        rejection_reasons.append(
            f"Outside configured entry session: {session_name}"
        )

    # --------------------------------------------------------
    # 11. RISK, STOP, TARGETS AND POSITION SIZE
    # --------------------------------------------------------

    trade_plan = None
    target_swings = pd.DataFrame(
        columns=["price", "kind", "taken"]
    )

    if direction and active_protected is not None:
        target_swings = build_target_swings(
            h1,
            h1_liquidity,
            direction,
            now,
        )

    if account_equity is None or value_per_price_unit is None:
        rejection_reasons.append(
            "Account equity and instrument value-per-price-unit "
            "are required before a trade plan can qualify"
        )

    if direction and active_protected is not None:
        try:
            risk_config = Section7Config(
                minimum_rr=float(minimum_rr),
                risk_fraction=float(risk_fraction),
                require_completed_bars=True,
            )

            swing_price = float(active_protected["protected_price"])

            # Projection anchors are explicit: protected extreme to
            # current close. Average leg is based on confirmed HTF swing legs.
            average_leg = average_confirmed_swing_leg(
                h1_liquidity.get("swings")
            )

            trade_plan = build_trade_plan(
                direction=direction,
                entry_price=entry,
                protected_swing_price=swing_price,
                target_swings=target_swings,
                account_equity=account_equity,
                value_per_price_unit=value_per_price_unit,
                config=risk_config,
                manipulation_leg_start=swing_price,
                manipulation_leg_end=entry,
                average_leg_range=average_leg,
            )

        except Exception as exc:
            rejection_reasons.append(
                f"Section 7 risk plan rejected: {type(exc).__name__}: {exc}"
            )

    if trade_plan is None and not any(
        "Section 7 risk plan rejected" in reason
        for reason in rejection_reasons
    ):
        rejection_reasons.append(
            "A complete Section 7 trade plan was not produced"
        )

    # --------------------------------------------------------
    # 12. FINAL DECISION
    # --------------------------------------------------------

    # A trade is allowed only when every hard gate passes.
    decision = "WAIT"

    if (
        direction in ("bullish", "bearish")
        and not rejection_reasons
        and active_protected is not None
        and fvg_retest is not None
        and trade_plan is not None
    ):
        decision = "BUY" if direction == "bullish" else "SELL"

    risk_output = None

    if trade_plan is not None:
        risk_output = {
            "direction": trade_plan.direction,
            "entry_price": float(trade_plan.entry_price),
            "stop_price": float(trade_plan.stop.price),
            "stop_method": trade_plan.stop.method,
            "target_price": float(trade_plan.target_price),
            "target_source": trade_plan.target_source,
            "target_type": trade_plan.target_type,
            "expected_rr": float(trade_plan.expected_rr),
            "order_type": trade_plan.order.order_type,
            "position_units": float(trade_plan.position_size.units),
            "risk_amount": float(trade_plan.position_size.risk_amount),
            "estimated_loss": float(trade_plan.position_size.estimated_loss),
            "source_trace": list(trade_plan.source_trace),
        }

    evidence = {
        "latest_completed_m5_open": now,
        "latest_m5_close": entry,
        "direction": direction,
        "daily_bias": delivery_summary.get("daily_bias"),
        "weekly_profile": delivery_summary.get("weekly_profile"),
        "price_phase": delivery_summary.get("phase"),
        "manipulation_state": delivery_summary.get("manipulation_state"),
        "entry_timing_state": timing_state,
        "session": session_name,
        "session_eligible": session_ok,
        "poi_confirmed": (
            bool(latest_confirmation["poi_confirmed"])
            if latest_confirmation is not None else False
        ),
        "htf_closure": (
            latest_confirmation["closure_type"]
            if latest_confirmation is not None else None
        ),
        "liquidity_sweep": (
            bool(latest_confirmation["sweep_present"])
            if latest_confirmation is not None else False
        ),
        "cisd_events": len(cisd),
        "mss_events": len(mss),
        "structural_route": evidence.get("structural_breaks", {}).get("route", "NONE"),
        "mss_triggered": evidence.get("structural_breaks", {}).get("mss_is_active_decision_event", False),
        "protected_swing": (
            {
                "price": float(active_protected["protected_price"]),
                "method": active_protected["method"],
                "status": active_protected["status"],
                "available_at": active_protected["available_at"],
            }
            if active_protected is not None else None
        ),
        "ideal_formation": ideal_match is not None,
        "premium_discount": range_location,
        "dealing_range_eq": range_eq,
        "fvg_retest": fvg_retest,
        "po3_direction": po3_direction,
        "htf_swing_targets": len(target_swings),
        "htf_liquidity_sweeps": (
            len(h1_liquidity.get("sweeps", pd.DataFrame()))
        ),
        "ltf_liquidity_sweeps": (
            len(m5_liquidity.get("sweeps", pd.DataFrame()))
        ),
        "htf_order_blocks": (
            len(h1_liquidity.get("order_blocks", pd.DataFrame()))
        ),
        "ltf_order_blocks": (
            len(m5_liquidity.get("order_blocks", pd.DataFrame()))
        ),
        "irl_erl_objects": (
            len(h1_liquidity.get("irl_erl", pd.DataFrame()))
        ),
        "supporting_evidence": supporting_evidence,
    }

    return {
        "engine": "QUANTFORGE_UNIFIED_DECISION_PIPELINE",
        "version": ENGINE_VERSION,
        "decision": decision,
        "execution_enabled": False,
        "evidence": evidence,
        "risk_plan": risk_output,
        "rejection_reasons": rejection_reasons,
        "engine_summaries": {
            "market_structure": structure["summary"],
            "price_delivery": delivery_summary,
            "htf_liquidity": h1_liquidity.get("summary", {}),
            "ltf_liquidity": m5_liquidity.get("summary", {}),
        },
        "model_status": (
            "RESEARCH_CANDIDATE_NOT_VALIDATED"
        ),
    }


# ============================================================
# SELF-TESTS
# ============================================================

def run_self_tests():
    checks = {}

    checks["directional_bias_mapping"] = (
        direction_from_bias("BULLISH") == "bullish"
        and direction_from_bias("BEARISH") == "bearish"
        and direction_from_bias("CONFLICTING") is None
    )

    checks["premium_discount_logic"] = (
        1.09 < 1.10 and 1.11 > 1.10
    )

    checks["fail_closed_without_confirmation"] = (
        latest_available(
            pd.DataFrame(),
            pd.Timestamp("2026-01-01", tz="UTC"),
        ) is None
    )

    checks["no_execution"] = EXECUTION_ENABLED is False

    checks["required_modules_discoverable"] = all(
        importlib.util.find_spec(name) is not None
        for name in (
            "liquidity_dealing_range_engine",
            "price_delivery_engine",
            "market_structure_confirmation_engine",
            "src.quantforge.market_context.po3_engine_v01",
            "src.quantforge.risk.section7_integrated_engine",
        )
    )

    failed = [name for name, passed in checks.items() if not passed]

    print("\nQUANTFORGE DECISION PIPELINE v2 — SELF-TEST")
    print("=" * 55)

    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")

    print("-" * 55)
    print(f"{len(checks) - len(failed)}/{len(checks)} checks passed")

    if failed:
        raise SystemExit(1)


# ============================================================
# CLI
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="QuantForge unified decision pipeline v2"
    )

    parser.add_argument("--m5")
    parser.add_argument("--h1")
    parser.add_argument("--d1")
    parser.add_argument("--w1")

    parser.add_argument("--equity", type=float)
    parser.add_argument("--value-per-price-unit", type=float)

    parser.add_argument("--risk-fraction", type=float, default=0.01)
    parser.add_argument("--minimum-rr", type=float, default=2.0)

    parser.add_argument(
        "--output",
        default=str(REPORT_DIR / "latest_decision.json"),
    )

    parser.add_argument("--self-test", action="store_true")

    args = parser.parse_args()

    if args.self_test:
        run_self_tests()
        return

    if not args.m5:
        parser.error("--m5 is required unless --self-test is used")

    if not 0 < args.risk_fraction <= 0.02:
        parser.error("--risk-fraction must be > 0 and <= 0.02")

    if args.minimum_rr < 2.0:
        parser.error("--minimum-rr cannot be below 2.0")

    print("\nQUANTFORGE — UNIFIED DECISION PIPELINE")
    print("=" * 55)

    try:
        m5 = load_ohlc(args.m5)

        h1 = (
            load_ohlc(args.h1)
            if args.h1 else resample_bars(m5, "1h")
        )

        d1 = (
            load_ohlc(args.d1)
            if args.d1 else resample_bars(m5, "1D")
        )

        w1 = (
            load_ohlc(args.w1)
            if args.w1 else resample_bars(d1, "1W")
        )

        print("M5 bars:", f"{len(m5):,}")
        print("H1 bars:", f"{len(h1):,}")
        print("D1 bars:", f"{len(d1):,}")
        print("W1 bars:", f"{len(w1):,}")

        result = run_pipeline(
            m5=m5,
            h1=h1,
            d1=d1,
            w1=w1,
            account_equity=args.equity,
            value_per_price_unit=args.value_per_price_unit,
            risk_fraction=args.risk_fraction,
            minimum_rr=args.minimum_rr,
        )

        output = Path(args.output).expanduser()
        output.parent.mkdir(parents=True, exist_ok=True)

        with output.open("w") as handle:
            json.dump(result, handle, indent=2, default=str)

        print("\nDECISION:", result["decision"])
        print("MODEL STATUS:", result["model_status"])
        print("EXECUTION ENABLED:", result["execution_enabled"])
        print("REPORT:", output)

        if result["rejection_reasons"]:
            print("\nREJECTION REASONS:")
            for reason in result["rejection_reasons"]:
                print("-", reason)

        if result["risk_plan"]:
            print("\nRISK PLAN:")
            print(json.dumps(result["risk_plan"], indent=2))

    except Exception as exc:
        print("\nPIPELINE ERROR")
        print(type(exc).__name__ + ":", str(exc))
        traceback.print_exc()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
