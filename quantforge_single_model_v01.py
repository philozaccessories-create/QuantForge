#!/usr/bin/env python3
"""
QUANTFORGE SINGLE MODEL v0.1
Rulebook-driven, causal research orchestrator.

Primary route implemented here:
Daily bias -> HTF liquidity sweep + HTF FVG POI ->
entry-timeframe Candle 2 -> Candle 3 + CISD ->
protected-swing stop -> nearest untaken HTF swing target >= 2R.

This is a research/signal model. It does not submit broker orders.
It deliberately does not invent Fibonacci anchors or use ML to override rules.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from fractal_architecture import (
    TIMEFRAME_PROFILES,
    build_timeframe_architecture,
    validate_ohlcv,
)
from price_delivery_engine import (
    classify_daily_bias,
    classify_price_phases,
)
from liquidity_dealing_range_engine import (
    build_liquidity_dealing_range,
)
from quantforge_integrated_pd_array_engine import (
    build_pd_array_suite,
    detect_cisd_events,
)
from src.quantforge.risk.section7_integrated_engine import (
    Section7Config,
    calculate_position_size,
)


MODEL_NAME = "QuantForge Single Fractal Model"
MODEL_VERSION = "0.1.0"
MINIMUM_RR = 2.0


def load_market_data(path: str, timestamp_column: Optional[str],
                     assume_timezone: Optional[str]) -> pd.DataFrame:
    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"Market data file not found: {source}")

    raw = pd.read_csv(source, on_bad_lines="warn", engine="python")
    raw.columns = [str(c).strip().lower() for c in raw.columns]

    if timestamp_column:
        ts_col = timestamp_column.strip().lower()
    else:
        candidates = [
            "timestamp_utc", "timestamp", "datetime", "time", "date",
            "gmt time", "datetime_utc",
        ]
        ts_col = next((c for c in candidates if c in raw.columns), None)

    if not ts_col or ts_col not in raw.columns:
        raise ValueError(
            "Could not identify timestamp column. Supply --timestamp-column."
        )

    aliases = {
        "tickvol": "volume", "tick_volume": "volume",
        "vol": "volume", "real_volume": "volume",
    }
    raw = raw.rename(columns=aliases)

    for required in ("open", "high", "low", "close"):
        if required not in raw.columns:
            raise ValueError(f"Missing required column: {required}")

    timestamps = pd.to_datetime(raw.pop(ts_col), errors="coerce")
    if timestamps.isna().any():
        raise ValueError(
            f"{int(timestamps.isna().sum())} invalid timestamps in {ts_col}."
        )

    if timestamps.dt.tz is None:
        if not assume_timezone:
            raise ValueError(
                "Timestamps are timezone-naive. Pass --assume-timezone "
                "with the actual source timezone; do not guess."
            )
        timestamps = timestamps.dt.tz_localize(
            assume_timezone, ambiguous="raise", nonexistent="raise"
        )

    raw.index = pd.DatetimeIndex(timestamps).tz_convert("UTC")
    raw.index.name = "timestamp_utc"

    keep = ["open", "high", "low", "close"]
    if "volume" in raw.columns:
        keep.append("volume")

    cleaned = raw[keep].sort_index()

    # Remove only completely identical candle records.
    before = len(cleaned)
    cleaned = cleaned.loc[~cleaned.reset_index().duplicated().to_numpy()]
    exact_duplicates_removed = before - len(cleaned)

    # Conflicting records at the same timestamp must never be silently merged.
    duplicate_mask = cleaned.index.duplicated(keep=False)
    conflicting_count = int(duplicate_mask.sum())

    print(f"Exact duplicate rows removed: {exact_duplicates_removed}")
    print(f"Rows involved in conflicting timestamps: {conflicting_count}")

    if conflicting_count:
        examples = cleaned.loc[duplicate_mask].head(10)
        raise ValueError(
            "Conflicting candles share timestamps. "
            "Resolve the source records before backtesting. Examples:\\n"
            + examples.to_string()
        )

    return validate_ohlcv(cleaned)


def _bar_interval(frame: pd.DataFrame) -> pd.Timedelta:
    diffs = frame.index.to_series().diff().dropna()
    if diffs.empty:
        raise ValueError("Not enough candles to infer timeframe duration.")
    interval = diffs.median()
    if interval <= pd.Timedelta(0):
        raise ValueError("Could not infer a positive candle interval.")
    return interval


def _bool_sweep_c2(previous: pd.Series, current: pd.Series,
                   direction: str) -> bool:
    swept_high = current.high > previous.high
    swept_low = current.low < previous.low
    if swept_high and swept_low:
        return False
    inside = current.close <= previous.high and current.close >= previous.low
    if not inside:
        return False
    return bool(swept_low if direction == "bullish" else swept_high)


def _valid_c3(previous: pd.Series, current: pd.Series,
              direction: str) -> bool:
    swept_high = current.high > previous.high
    swept_low = current.low < previous.low
    if swept_high or swept_low:
        return False
    previous_body_high = max(float(previous.open), float(previous.close))
    previous_body_low = min(float(previous.open), float(previous.close))
    if direction == "bullish":
        return bool(current.close > previous_body_high)
    return bool(current.close < previous_body_low)


def _poi_touched_at_c2(fvgs: pd.DataFrame, direction: str,
                       c2: pd.Series, c2_open: pd.Timestamp,
                       c2_close: pd.Timestamp) -> Optional[dict]:
    if fvgs is None or fvgs.empty:
        return None

    zones = fvgs.copy()
    if "direction" not in zones.columns:
        return None
    zones = zones[zones.direction.astype(str).str.lower() == direction]

    lower_col = "lower" if "lower" in zones.columns else "zone_low"
    upper_col = "upper" if "upper" in zones.columns else "zone_high"
    if lower_col not in zones or upper_col not in zones:
        return None

    if "available_at" in zones.columns:
        zones = zones[pd.to_datetime(zones.available_at, utc=True) <= c2_close]

    touched = zones[
        (zones[lower_col].astype(float) <= float(c2.high))
        & (zones[upper_col].astype(float) >= float(c2.low))
    ]
    if touched.empty:
        return None

    # Prefer the most recently available eligible HTF zone.
    if "available_at" in touched.columns:
        touched = touched.sort_values("available_at")
    row = touched.iloc[-1]
    return {
        "type": "HTF_FVG",
        "direction": direction,
        "lower": float(row[lower_col]),
        "upper": float(row[upper_col]),
        "available_at": str(row.get("available_at", "")),
        "source_ids": str(row.get("source_ids", "#49")),
    }


def _recent_htf_sweep(sweeps: pd.DataFrame, direction: str,
                     c2_close: pd.Timestamp,
                     structure_interval: pd.Timedelta) -> Optional[dict]:
    if sweeps is None or sweeps.empty:
        return None
    required = {"direction", "available_at"}
    if not required.issubset(sweeps.columns):
        return None

    events = sweeps.copy()
    events["available_at"] = (
        pd.to_datetime(events.available_at, utc=True) + structure_interval
    )
    events = events[
        (events.direction.astype(str).str.lower() == direction)
        & (events.available_at <= c2_close)
        & (events.available_at >= c2_close - 3 * structure_interval)
    ]
    if events.empty:
        return None
    row = events.sort_values("available_at").iloc[-1]
    return {
        "direction": direction,
        "level": float(row.get("price", np.nan)),
        "swept_extreme": float(row.get("swept_extreme", np.nan)),
        "available_at": str(row.available_at),
        "source_ids": str(row.get("source_ids", "")),
    }


def _cisd_confirmed(cisd: pd.DataFrame, direction: str,
                    c2_open: pd.Timestamp, c3_close: pd.Timestamp) -> Optional[dict]:
    if cisd is None or cisd.empty:
        return None
    events = cisd.copy()
    events["available_at"] = pd.to_datetime(events.available_at, utc=True)
    events["event_time"] = pd.to_datetime(events.event_time, utc=True)
    events = events[
        (events.direction.astype(str).str.lower() == direction)
        & (events.event_time >= c2_open)
        & (events.available_at <= c3_close)
    ]
    if events.empty:
        return None
    row = events.sort_values("available_at").iloc[-1]
    return {
        "direction": direction,
        "reference_price": float(row.reference_price),
        "event_time": str(row.event_time),
        "available_at": str(row.available_at),
        "source_ids": str(row.get("source_ids", "#81|#104")),
    }


def _daily_bias_asof(daily_bias: pd.DataFrame,
                     decision_time: pd.Timestamp) -> str:
    if daily_bias.empty:
        return "UNAVAILABLE"
    # Daily candle timestamps mark opens. A daily vote is only available
    # after the daily candle has completed.
    # The next daily candle's open marks completion of the preceding
    # daily candle. This also respects 23/25-hour DST transition days.
    if len(daily_bias) < 2:
        return "UNAVAILABLE"
    close_times = daily_bias.index[1:]
    completed = daily_bias.iloc[:-1].loc[close_times <= decision_time]
    if completed.empty:
        return "UNAVAILABLE"
    return str(completed.daily_bias.iloc[-1]).upper()


def _untaken_htf_targets(swings: pd.DataFrame, structure: pd.DataFrame,
                         direction: str, entry: float,
                         decision_time: pd.Timestamp) -> list[dict]:
    if swings is None or swings.empty:
        return []

    targets = []
    for row in swings.itertuples(index=False):
        kind = str(getattr(row, "event_type", "")).lower()
        price = float(getattr(row, "price", np.nan))
        available_at = pd.Timestamp(getattr(row, "available_at"))
        if available_at.tzinfo is None:
            available_at = available_at.tz_localize("UTC")
        else:
            available_at = available_at.tz_convert("UTC")
        # Liquidity engine records the confirmation candle's OPEN timestamp;
        # make the pivot usable only after that candle has closed.
        available_at = available_at + _bar_interval(structure)
        if available_at > decision_time or not np.isfinite(price):
            continue

        if direction == "bullish" and kind != "swing_high":
            continue
        if direction == "bearish" and kind != "swing_low":
            continue
        if direction == "bullish" and price <= entry:
            continue
        if direction == "bearish" and price >= entry:
            continue

        after_confirmation = structure.loc[
            (structure.index > available_at)
            & (structure.index <= decision_time)
        ]
        if not after_confirmation.empty:
            taken = (
                (after_confirmation.high >= price).any()
                if direction == "bullish"
                else (after_confirmation.low <= price).any()
            )
            if taken:
                continue

        targets.append({
            "price": price,
            "type": "HTF_UNTAKEN_SWING",
            "available_at": str(available_at),
            "source_ids": str(getattr(row, "source_ids", "#10|#46|#71")),
        })

    targets.sort(key=lambda x: abs(x["price"] - entry))
    return targets


def build_model(data: pd.DataFrame, symbol: str,
                profile_name: str = "standard_intraday",
                account_equity: Optional[float] = None,
                value_per_price_unit: Optional[float] = None,
                remaining_drawdown: Optional[float] = None) -> tuple[pd.DataFrame, dict]:
    if profile_name not in TIMEFRAME_PROFILES:
        raise ValueError(f"Unknown profile {profile_name}; choose {list(TIMEFRAME_PROFILES)}")

    architecture = build_timeframe_architecture(data, profile_name)
    daily = architecture["bias"]
    structure = architecture["structure"]
    entry_bars = architecture["entry"]

    if len(entry_bars) < 5 or len(structure) < 5 or len(daily) < 3:
        raise ValueError("Insufficient completed candles for this timeframe profile.")

    daily_bias_frame = classify_daily_bias(daily)
    structure_phases = classify_price_phases(structure)

    # Higher-timeframe liquidity and POI.
    liquidity = build_liquidity_dealing_range(
        structure, timeframe=TIMEFRAME_PROFILES[profile_name].structure
    )
    htf_swings = liquidity.get("swings", pd.DataFrame())
    htf_sweeps = liquidity.get("sweeps", pd.DataFrame())

    # FVGs are obtained from the PD-array engine, which records availability.
    htf_pd = build_pd_array_suite(structure)
    htf_fvgs = htf_pd.get("fvgs", pd.DataFrame())

    # Lower-timeframe confirmation.
    entry_pd = build_pd_array_suite(entry_bars)
    entry_cisd = detect_cisd_events(
        entry_bars,
        timeframe=TIMEFRAME_PROFILES[profile_name].entry,
    )

    entry_interval = _bar_interval(entry_bars)
    structure_interval = _bar_interval(structure)

    records = []
    # Need C2, C3 and the next bar's open for a causal market-entry reference.
    for i in range(1, len(entry_bars) - 2):
        previous = entry_bars.iloc[i - 1]
        c2 = entry_bars.iloc[i]
        c3 = entry_bars.iloc[i + 1]
        next_bar = entry_bars.iloc[i + 2]

        c2_open = entry_bars.index[i]
        c3_open = entry_bars.index[i + 1]
        c2_close = c2_open + entry_interval
        c3_close = c3_open + entry_interval
        entry_time = c3_close
        entry_price = float(next_bar.open)

        for direction in ("bullish", "bearish"):
            if not _bool_sweep_c2(previous, c2, direction):
                continue
            if not _valid_c3(c2, c3, direction):
                continue

            bias = _daily_bias_asof(daily_bias_frame, c3_close)
            if bias != direction.upper():
                continue

            poi = _poi_touched_at_c2(
                htf_fvgs, direction, c2, c2_open, c2_close
            )
            if poi is None:
                continue

            htf_sweep = _recent_htf_sweep(
                htf_sweeps, direction, c2_close, structure_interval
            )
            if htf_sweep is None:
                continue

            cisd = _cisd_confirmed(
                entry_cisd, direction, c2_open, c3_close
            )
            if cisd is None:
                continue

            protected_swing = (
                float(c2.low) if direction == "bullish" else float(c2.high)
            )
            stop = (
                protected_swing
                if direction == "bullish"
                else protected_swing
            )
            risk_distance = (
                entry_price - stop if direction == "bullish"
                else stop - entry_price
            )
            if risk_distance <= 0:
                continue

            targets = _untaken_htf_targets(
                htf_swings, structure, direction, entry_price, c3_close
            )
            valid_targets = []
            for target in targets:
                reward = (
                    target["price"] - entry_price if direction == "bullish"
                    else entry_price - target["price"]
                )
                rr = reward / risk_distance if risk_distance > 0 else 0.0
                if rr >= MINIMUM_RR:
                    valid_targets.append({**target, "rr": float(rr)})

            if not valid_targets:
                continue

            target = valid_targets[0]
            phase = (
                str(structure_phases.phase.iloc[-1])
                if not structure_phases.empty else "UNAVAILABLE"
            )

            record = {
                "symbol": symbol,
                "model": MODEL_NAME,
                "version": MODEL_VERSION,
                "profile": profile_name,
                "direction": direction.upper(),
                "status": "RESEARCH_SETUP_NOT_EXECUTED",
                "daily_bias": bias,
                "market_phase_latest": phase,
                "c2_time_utc": str(c2_open),
                "c3_time_utc": str(c3_open),
                "decision_time_utc": str(c3_close),
                "reference_entry_time_utc": str(entry_time),
                "reference_entry_price": entry_price,
                "protected_swing": protected_swing,
                "stop_price": stop,
                "target_price": target["price"],
                "target_type": target["type"],
                "expected_rr": target["rr"],
                "poi": poi,
                "htf_sweep": htf_sweep,
                "cisd": cisd,
                "source_trace": [
                    "#21", "#49", "#34", "#46", "#81", "#88", "#14"
                ],
                "execution_enabled": False,
            }

            if account_equity is not None and value_per_price_unit is not None:
                sizing = calculate_position_size(
                    account_equity=float(account_equity),
                    risk_fraction=0.01,
                    entry_price=entry_price,
                    stop_price=stop,
                    value_per_price_unit=float(value_per_price_unit),
                    remaining_drawdown=remaining_drawdown,
                    max_drawdown_risk_fraction=0.10,
                )
                record["position_size"] = {
                    "units": float(sizing.units),
                    "risk_amount": float(sizing.risk_amount),
                    "estimated_loss": float(sizing.estimated_loss),
                    "valid": bool(sizing.valid),
                    "reason": str(sizing.reason),
                }
                if not sizing.valid:
                    record["status"] = "REJECTED_RISK_SIZE"
            else:
                record["position_size"] = "NOT_CALCULATED_ACCOUNT_INPUTS_REQUIRED"

            records.append(record)

    # Keep records as structured JSON strings in CSV-friendly columns.
    flat = []
    for r in records:
        row = {k: v for k, v in r.items() if k not in
               ("poi", "htf_sweep", "cisd", "source_trace", "position_size")}
        for key in ("poi", "htf_sweep", "cisd", "source_trace", "position_size"):
            row[key] = json.dumps(r[key], default=str)
        flat.append(row)

    result = pd.DataFrame(flat)
    diagnostics = {
        "model": MODEL_NAME,
        "version": MODEL_VERSION,
        "symbol": symbol,
        "profile": profile_name,
        "input_candles": int(len(data)),
        "daily_candles": int(len(daily)),
        "structure_candles": int(len(structure)),
        "entry_candles": int(len(entry_bars)),
        "htf_swings": int(len(htf_swings)),
        "htf_sweeps": int(len(htf_sweeps)),
        "htf_fvgs": int(len(htf_fvgs)),
        "entry_cisds": int(len(entry_cisd)),
        "candidate_setups": int(len(result)),
        "execution_enabled": False,
        "limitations": [
            "Primary A+ continuation route only; other entry routes remain separate.",
            "Fibonacci projection targets are excluded until source anchors are verified.",
            "No spread, commission or slippage model is applied.",
            "Section 6 SMT/relative-strength confluence requires multi-symbol input and is not inferred from one pair.",
            "This script produces research setups, not broker orders.",
        ],
    }
    return result, diagnostics


def main() -> int:
    parser = argparse.ArgumentParser(description=MODEL_NAME)
    parser.add_argument("--data", required=True, help="CSV containing OHLC market data")
    parser.add_argument("--symbol", default="UNKNOWN")
    parser.add_argument("--profile", default="standard_intraday",
                        choices=list(TIMEFRAME_PROFILES))
    parser.add_argument("--timestamp-column", default=None)
    parser.add_argument("--assume-timezone", default=None,
                        help="Required only if timestamps are naive, e.g. UTC")
    parser.add_argument("--account-equity", type=float, default=None)
    parser.add_argument("--value-per-price-unit", type=float, default=None,
                        help="Cash value per one price-unit move per position unit")
    parser.add_argument("--remaining-drawdown", type=float, default=None)
    parser.add_argument("--output-dir", default="reports/single_model_v01")
    args = parser.parse_args()

    data = load_market_data(
        args.data, args.timestamp_column, args.assume_timezone
    )
    setups, diagnostics = build_model(
        data=data,
        symbol=args.symbol,
        profile_name=args.profile,
        account_equity=args.account_equity,
        value_per_price_unit=args.value_per_price_unit,
        remaining_drawdown=args.remaining_drawdown,
    )

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    setups_path = output / f"{args.symbol}_{args.profile}_setups.csv"
    diagnostics_path = output / f"{args.symbol}_{args.profile}_diagnostics.json"

    setups.to_csv(setups_path, index=False)
    diagnostics_path.write_text(
        json.dumps(diagnostics, indent=2, default=str),
        encoding="utf-8",
    )

    print(json.dumps(diagnostics, indent=2, default=str))
    print(f"\nSetups: {setups_path}")
    print(f"Diagnostics: {diagnostics_path}")
    if setups.empty:
        print("\nNo setups passed every required gate. This is a valid model outcome.")
    else:
        print("\nLatest setups:")
        print(setups.tail(10).to_string(index=False))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"QUANTFORGE MODEL ERROR: {exc}", file=sys.stderr)
        raise
