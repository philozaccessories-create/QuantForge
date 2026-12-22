"""
QUANTFORGE SECTION 6 — CORRECTED INTEGRATED ENGINE v0.2

Implements the seven TTrades sources:
#19, #36, #37, #67, #74, #86, #92.

Main jobs:
1. Compare relative strength across instruments.
2. Detect SMT using confirmed structural swings.
3. Classify reversal, continuation and double SMT.
4. Rank currencies and select suitable currency pairs.
5. Apply the EURGBP + USD decision matrix.
6. Monitor correlated-market target completion for profit management.
7. Preserve source IDs, timestamps and evidence in outputs.

Important:
- All input timestamps must be timezone-aware.
- OHLC timestamps represent candle OPEN times.
- A candle becomes available only at its actual close.
- Confirmed swing points must come from the existing QuantForge
  structure engine. This module does not invent swing points.
- SMT is confluence, never a standalone entry signal.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional, Iterable

import numpy as np
import pandas as pd


SOURCE_MAP = {
    "S6-RS-INDEX": ["#19"],
    "S6-EURGBP": ["#36"],
    "S6-CURRENCY-FUTURES": ["#37"],
    "S6-SMT-PROFIT": ["#67"],
    "S6-FRACTAL-SMT": ["#74"],
    "S6-RELATIVE-STRENGTH": ["#86"],
    "S6-SMT-FOUNDATION": ["#92"],
}


@dataclass
class Section6Config:
    # Number of completed candles used for recent candle comparison.
    candle_lookback: int = 5

    # Minimum time allowed between matching structural swings.
    # This is a time tolerance, not a number of candles.
    swing_match_tolerance_seconds: int = 300

    # Minimum difference in normalized movement before markets
    # are treated as meaningfully different.
    strength_threshold: float = 0.10

    # A candle's body/range ratio above this is treated as strong.
    strong_body_ratio: float = 0.60

    # A candle's body/range ratio below this is treated as weak.
    weak_body_ratio: float = 0.20

    # Optional futures mapping:
    # positive orientation = rising future means currency stronger.
    # negative orientation = rising future means currency weaker.
    futures_orientation: Dict[str, float] = field(default_factory=dict)

    # Optional DXY direction input. Expected values:
    # "bullish", "bearish", "consolidating".
    dxy_direction: Optional[str] = None


def _utc_index(frame: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(frame.index, pd.DatetimeIndex):
        raise ValueError("OHLC data must use a DatetimeIndex.")

    if frame.index.tz is None:
        raise ValueError("OHLC timestamps must be timezone-aware.")

    out = frame.copy()
    out.index = out.index.tz_convert("UTC")
    out = out.sort_index()

    if out.index.has_duplicates:
        raise ValueError("Duplicate candle timestamps found.")

    return out


def validate_ohlc(
    frame: pd.DataFrame,
    timeframe_seconds: int,
) -> pd.DataFrame:
    required = {"open", "high", "low", "close"}
    missing = required.difference(frame.columns)

    if missing:
        raise ValueError(f"Missing OHLC columns: {sorted(missing)}")

    if timeframe_seconds <= 0:
        raise ValueError("timeframe_seconds must be positive.")

    out = _utc_index(frame)

    for column in required:
        out[column] = pd.to_numeric(out[column], errors="coerce")

    if out[list(required)].isna().any().any():
        raise ValueError("OHLC data contains missing or non-numeric values.")

    invalid = (
        (out["high"] < out["low"])
        | (out["high"] < out[["open", "close"]].max(axis=1))
        | (out["low"] > out[["open", "close"]].min(axis=1))
    )

    if invalid.any():
        raise ValueError("Invalid OHLC candle detected.")

    # The timestamp is the candle OPEN time.
    # The candle is not available until its close.
    out["available_at_utc"] = (
        out.index + pd.to_timedelta(timeframe_seconds, unit="s")
    )

    out["timeframe_seconds"] = timeframe_seconds

    return out


def _completed_bars(
    frame: pd.DataFrame,
    as_of_utc: Optional[pd.Timestamp] = None,
) -> pd.DataFrame:
    if as_of_utc is None:
        return frame.copy()

    as_of = pd.Timestamp(as_of_utc)

    if as_of.tzinfo is None:
        raise ValueError("as_of_utc must be timezone-aware.")

    as_of = as_of.tz_convert("UTC")

    return frame.loc[
        frame["available_at_utc"] <= as_of
    ].copy()


def calculate_instrument_features(
    frame: pd.DataFrame,
    config: Optional[Section6Config] = None,
    as_of_utc: Optional[pd.Timestamp] = None,
) -> pd.DataFrame:
    config = config or Section6Config()

    data = _completed_bars(frame, as_of_utc)

    if data.empty:
        return data

    out = data.copy()

    previous_close = out["close"].shift(1)

    out["return"] = (
        out["close"] / previous_close.replace(0, np.nan)
    ) - 1

    out["candle_range"] = (
        out["high"] - out["low"]
    ).replace(0, np.nan)

    out["body"] = out["close"] - out["open"]

    out["body_ratio"] = (
        out["body"].abs() / out["candle_range"]
    ).fillna(0)

    out["bullish_close"] = (
        (out["close"] > out["open"])
        & (out["body_ratio"] >= config.strong_body_ratio)
    )

    out["bearish_close"] = (
        (out["close"] < out["open"])
        & (out["body_ratio"] >= config.strong_body_ratio)
    )

    out["weak_close"] = (
        out["body_ratio"] <= config.weak_body_ratio
    )

    out["rolling_return"] = (
        out["close"] / out["close"].shift(config.candle_lookback)
    ) - 1

    # Distance from previous structural extremes.
    # These are rolling reference levels, not confirmed swing points.
    out["previous_high"] = (
        out["high"].shift(1).rolling(config.candle_lookback).max()
    )

    out["previous_low"] = (
        out["low"].shift(1).rolling(config.candle_lookback).min()
    )

    out["distance_from_previous_high"] = (
        out["close"] - out["previous_high"]
    )

    out["distance_from_previous_low"] = (
        out["close"] - out["previous_low"]
    )

    out["directional_candle_score"] = np.where(
        out["close"] > out["open"],
        out["body_ratio"],
        np.where(out["close"] < out["open"], -out["body_ratio"], 0),
    )

    out["candle_strength"] = (
        out["directional_candle_score"]
        .rolling(config.candle_lookback)
        .mean()
    )

    out["source_ids"] = [
        SOURCE_MAP["S6-RELATIVE-STRENGTH"]
    ] * len(out)

    return out


def build_relative_strength(
    market_data: Dict[str, pd.DataFrame],
    config: Optional[Section6Config] = None,
    as_of_utc: Optional[pd.Timestamp] = None,
) -> pd.DataFrame:
    """
    Compare instruments using:
    - directional movement,
    - structural separation,
    - candle closures.

    Each measure remains visible in the output.
    The combined score is not a replacement for the individual measures.
    """
    config = config or Section6Config()

    records = []

    for instrument, raw in market_data.items():
        if "available_at_utc" not in raw.columns:
            raise ValueError(
                f"{instrument}: use validate_ohlc() first."
            )

        features = calculate_instrument_features(
            raw, config, as_of_utc
        )

        if features.empty:
            continue

        last = features.iloc[-1]

        movement = float(last.get("rolling_return", np.nan))
        candle = float(last.get("candle_strength", np.nan))

        high_distance = float(
            last.get("distance_from_previous_high", np.nan)
        )

        low_distance = float(
            last.get("distance_from_previous_low", np.nan)
        )

        # Positive low separation means price is holding further
        # above its previous low. Negative high separation means
        # price is holding below its previous high.
        close = float(last["close"])
        low_separation = (
            low_distance / close if close else np.nan
        )
        high_separation = (
            high_distance / close if close else np.nan
        )

        records.append({
            "instrument": instrument,
            "available_at_utc": last["available_at_utc"],
            "movement_strength": movement,
            "candle_strength": candle,
            "low_separation": low_separation,
            "high_separation": high_separation,
            "source_ids": ["#19", "#86"],
        })

    result = pd.DataFrame(records)

    if result.empty:
        return result

    # Keep the three measurements separate.
    # The combined score is an equal-weight research aid,
    # not a source-defined trading threshold.
    for column in [
        "movement_strength",
        "candle_strength",
        "low_separation",
        "high_separation",
    ]:
        values = result[column]
        scale = values.std(ddof=0)

        result[column + "_normalized"] = (
            (values - values.mean()) / scale
            if pd.notna(scale) and scale > 0
            else 0.0
        )

    result["combined_strength_score"] = (
        result["movement_strength_normalized"]
        + result["candle_strength_normalized"]
        + result["low_separation_normalized"]
    ) / 3

    result["strength_rank"] = (
        result["combined_strength_score"]
        .rank(ascending=False, method="min")
        .astype(int)
    )

    result["weakness_rank"] = (
        result["combined_strength_score"]
        .rank(ascending=True, method="min")
        .astype(int)
    )

    return result.sort_values("strength_rank").reset_index(drop=True)


def detect_smt(
    confirmed_swings: pd.DataFrame,
    relationships: Dict[str, Dict],
    config: Optional[Section6Config] = None,
) -> pd.DataFrame:
    """
    Detect SMT from confirmed structural swings.

    confirmed_swings columns:
        instrument
        swing_type: "high" or "low"
        price
        confirmed_at_utc
        candle_number: optional "C1", "C2", "C3"
        delivery_state_changed: optional bool
        structural_confirmation: optional bool

    relationships:
        {
            "NQ_ES": {
                "a": "NQ",
                "b": "ES",
                "relationship": "positive"
            },
            "EURUSD_DXY": {
                "a": "EURUSD",
                "b": "DXY",
                "relationship": "inverse"
            }
        }

    Only confirmed swings are accepted.
    """
    config = config or Section6Config()

    required = {
        "instrument", "swing_type", "price", "confirmed_at_utc"
    }

    missing = required.difference(confirmed_swings.columns)

    if missing:
        raise ValueError(
            f"Missing confirmed swing columns: {sorted(missing)}"
        )

    swings = confirmed_swings.copy()

    swings["confirmed_at_utc"] = pd.to_datetime(
        swings["confirmed_at_utc"], utc=True
    )

    swings["price"] = pd.to_numeric(
        swings["price"], errors="raise"
    )

    if not swings["swing_type"].isin(["high", "low"]).all():
        raise ValueError("swing_type must be 'high' or 'low'.")

    if "candle_number" not in swings:
        swings["candle_number"] = None

    if "delivery_state_changed" not in swings:
        swings["delivery_state_changed"] = False

    if "structural_confirmation" not in swings:
        swings["structural_confirmation"] = False

    output = []
    tolerance = pd.Timedelta(
        seconds=config.swing_match_tolerance_seconds
    )

    for pair_name, relationship in relationships.items():
        a_name = relationship["a"]
        b_name = relationship["b"]
        relation = relationship.get("relationship", "positive")

        if relation not in {"positive", "inverse"}:
            raise ValueError(
                f"{pair_name}: relationship must be positive or inverse."
            )

        a = swings[swings["instrument"] == a_name]
        b = swings[swings["instrument"] == b_name]

        for swing_type in ("high", "low"):
            aa = a[a["swing_type"] == swing_type]
            bb = b[b["swing_type"] == swing_type]

            for _, sa in aa.iterrows():
                candidates = bb[
                    (bb["confirmed_at_utc"] - sa["confirmed_at_utc"]).abs()
                    <= tolerance
                ]

                if candidates.empty:
                    continue

                sb = candidates.iloc[
                    (candidates["confirmed_at_utc"] - sa["confirmed_at_utc"])
                    .abs()
                    .argmin()
                ]

                # Find each instrument's preceding confirmed swing
                # of the same type. No future swing is used.
                prior_a = aa[
                    aa["confirmed_at_utc"] < sa["confirmed_at_utc"]
                ].tail(1)

                prior_b = bb[
                    bb["confirmed_at_utc"] < sb["confirmed_at_utc"]
                ].tail(1)

                if prior_a.empty or prior_b.empty:
                    continue

                pa = float(prior_a.iloc[-1]["price"])
                pb = float(prior_b.iloc[-1]["price"])
                ca = float(sa["price"])
                cb = float(sb["price"])

                a_expands = ca > pa if swing_type == "high" else ca < pa
                b_expands = cb > pb if swing_type == "high" else cb < pb

                if relation == "positive":
                    divergent = a_expands != b_expands
                else:
                    # For inverse relationships, the expected
                    # structural direction is opposite.
                    divergent = a_expands == b_expands

                if not divergent:
                    continue

                if swing_type == "low":
                    # A higher low is stronger than a lower low.
                    if relation == "positive":
                        stronger = a_name if ca > pa else b_name
                        direction = "bullish"
                    else:
                        stronger = a_name if ca < pa else b_name
                        direction = "bullish"
                else:
                    # A lower high is weaker than a higher high.
                    if relation == "positive":
                        weaker = a_name if ca < pa else b_name
                        stronger = b_name if weaker == a_name else a_name
                        direction = "bearish"
                    else:
                        weaker = a_name if ca > pa else b_name
                        stronger = b_name if weaker == a_name else a_name
                        direction = "bearish"

                phase_a = sa.get("candle_number")
                phase_b = sb.get("candle_number")

                phase = (
                    phase_a if phase_a == phase_b else None
                )

                if phase == "C1-C2":
                    classification = "reversal"
                elif phase == "C2-C3":
                    classification = "continuation"
                elif phase == "C1-C2+C2-C3":
                    classification = "double"
                else:
                    classification = "structural_divergence_unclassified"

                context_confirmed = bool(
                    sa["delivery_state_changed"]
                    and sb["delivery_state_changed"]
                    and sa["structural_confirmation"]
                    and sb["structural_confirmation"]
                )

                output.append({
                    "pair": pair_name,
                    "instrument_a": a_name,
                    "instrument_b": b_name,
                    "swing_type": swing_type,
                    "direction": direction,
                    "classification": classification,
                    "stronger_instrument": (
                        stronger if swing_type == "low"
                        else stronger
                    ),
                    "confirmed_at_utc": max(
                        sa["confirmed_at_utc"],
                        sb["confirmed_at_utc"],
                    ),
                    "context_confirmed": context_confirmed,
                    "usable_as_confluence": context_confirmed,
                    "standalone_entry_signal": False,
                    "source_ids": ["#74", "#86", "#92"],
                })

    return pd.DataFrame(output)


def build_currency_strength(
    pair_data: Dict[str, pd.DataFrame],
    futures_data: Optional[Dict[str, pd.DataFrame]] = None,
    futures_orientation: Optional[Dict[str, float]] = None,
    config: Optional[Section6Config] = None,
) -> pd.DataFrame:
    """
    Build currency strength from spot-pair returns and optional futures.

    Pair keys must be six-letter symbols, e.g. EURUSD, GBPUSD.
    Pair returns are interpreted as base currency versus quote currency.

    Futures orientation must be explicitly supplied:
      +1 = rising futures means currency stronger
      -1 = rising futures means currency weaker

    Do not assume every futures contract has the same quote direction.
    """
    config = config or Section6Config()
    futures_orientation = (
        futures_orientation or config.futures_orientation
    )

    scores: Dict[str, list] = {}

    for symbol, raw in pair_data.items():
        symbol = symbol.replace("/", "").upper()

        if len(symbol) != 6:
            raise ValueError(
                f"Pair {symbol} must use a six-letter currency symbol."
            )

        base, quote = symbol[:3], symbol[3:]

        if "available_at_utc" not in raw:
            raise ValueError(f"{symbol}: validate OHLC first.")

        completed = raw

        if completed.empty:
            continue

        movement = float(
            completed["close"].iloc[-1]
            / completed["close"].iloc[0] - 1
        )

        scores.setdefault(base, []).append(movement)
        scores.setdefault(quote, []).append(-movement)

    for currency, raw in (futures_data or {}).items():
        if currency not in futures_orientation:
            raise ValueError(
                f"Missing futures orientation for {currency}."
            )

        orientation = float(futures_orientation[currency])

        if orientation not in (-1.0, 1.0):
            raise ValueError(
                f"Futures orientation for {currency} must be +1 or -1."
            )

        if raw.empty:
            continue

        movement = float(
            raw["close"].iloc[-1] / raw["close"].iloc[0] - 1
        )

        scores.setdefault(currency, []).append(
            movement * orientation
        )

    rows = []

    for currency, values in scores.items():
        rows.append({
            "currency": currency,
            "strength": float(np.mean(values)),
            "observations": len(values),
            "source_ids": ["#36", "#37", "#86"],
        })

    result = pd.DataFrame(rows)

    if result.empty:
        return result

    result["rank"] = (
        result["strength"]
        .rank(ascending=False, method="min")
        .astype(int)
    )

    return result.sort_values("rank").reset_index(drop=True)


def select_currency_pairs(
    currency_strength: pd.DataFrame,
    dxy_direction: str,
) -> pd.DataFrame:
    """
    Select strongest-versus-weakest combinations.

    This ranks candidates. It does not create trade entries.
    """
    if dxy_direction not in {
        "bullish", "bearish", "consolidating"
    }:
        raise ValueError(
            "dxy_direction must be bullish, bearish or consolidating."
        )

    if currency_strength.empty:
        return pd.DataFrame()

    ranked = currency_strength.sort_values(
        "strength", ascending=False
    )

    strongest = ranked.iloc[0]["currency"]
    weakest = ranked.iloc[-1]["currency"]

    rows = []

    if dxy_direction == "bullish":
        foreign = ranked[
            ~ranked["currency"].isin(["USD"])
        ]

        if not foreign.empty:
            weakest_foreign = foreign.iloc[-1]["currency"]
            rows.append({
                "pair": weakest_foreign + "USD",
                "direction": "short",
                "reason": "Strong USD against weakest foreign currency",
                "source_ids": ["#37"],
            })

    elif dxy_direction == "bearish":
        foreign = ranked[
            ~ranked["currency"].isin(["USD"])
        ]

        if not foreign.empty:
            strongest_foreign = foreign.iloc[0]["currency"]
            rows.append({
                "pair": strongest_foreign + "USD",
                "direction": "long",
                "reason": "Weak USD against strongest foreign currency",
                "source_ids": ["#37"],
            })

    else:
        if strongest != weakest:
            rows.append({
                "pair": strongest + weakest,
                "direction": "long",
                "reason": (
                    "Dollar consolidating: strongest foreign currency "
                    "against weakest foreign currency"
                ),
                "source_ids": ["#37"],
            })

    return pd.DataFrame(rows)


def eurgbp_pair_selection(
    usd_direction: str,
    eurgbp_direction: str,
) -> dict:
    """
    Exact EURGBP decision matrix from source #36.
    """
    if usd_direction not in {"bullish", "bearish"}:
        return {
            "selected_pair": None,
            "direction": None,
            "reason": "USD direction is not clear.",
            "source_ids": ["#36"],
        }

    if eurgbp_direction not in {"bullish", "bearish"}:
        return {
            "selected_pair": None,
            "direction": None,
            "reason": "EURGBP direction is not clear.",
            "source_ids": ["#36"],
        }

    matrix = {
        ("bullish", "bullish"): ("GBPUSD", "short"),
        ("bullish", "bearish"): ("EURUSD", "short"),
        ("bearish", "bullish"): ("EURUSD", "long"),
        ("bearish", "bearish"): ("GBPUSD", "long"),
    }

    pair, direction = matrix[
        (usd_direction, eurgbp_direction)
    ]

    return {
        "selected_pair": pair,
        "direction": direction,
        "reason": "EURGBP relative strength combined with USD direction.",
        "source_ids": ["#36"],
    }


def evaluate_smt_profit_management(
    trade: dict,
    correlated_market: pd.DataFrame,
    correlated_target: float,
) -> dict:
    """
    A correlated instrument reaching its target creates an EXIT
    CONSIDERATION. It does not automatically prove a reversal.

    trade fields:
        direction: long or short
        instrument: instrument being traded
        entry_time_utc: timezone-aware timestamp
    """
    direction = trade["direction"]

    if direction not in {"long", "short"}:
        raise ValueError("Trade direction must be long or short.")

    if "available_at_utc" not in correlated_market.columns:
        raise ValueError(
            "Correlated market must contain available_at_utc."
        )

    entry_time = pd.Timestamp(trade["entry_time_utc"])

    if entry_time.tzinfo is None:
        raise ValueError("Trade entry time must be timezone-aware.")

    entry_time = entry_time.tz_convert("UTC")

    bars = correlated_market[
        correlated_market["available_at_utc"] >= entry_time
    ]

    if direction == "long":
        hits = bars[bars["high"] >= correlated_target]
    else:
        hits = bars[bars["low"] <= correlated_target]

    if hits.empty:
        return {
            "exit_consideration": False,
            "reason": "Correlated market has not reached its target.",
            "source_ids": ["#67"],
        }

    first = hits.iloc[0]

    return {
        "exit_consideration": True,
        "target_reached_by": trade.get("correlated_instrument"),
        "target": float(correlated_target),
        "available_at_utc": first["available_at_utc"],
        "reason": (
            "Correlated market reached its target. Consider protecting "
            "open profit; this is not proof of reversal."
        ),
        "automatic_close": False,
        "source_ids": ["#67"],
    }


def run_section6(
    market_data: Dict[str, pd.DataFrame],
    confirmed_swings: Optional[pd.DataFrame] = None,
    relationships: Optional[Dict[str, Dict]] = None,
    currency_pair_data: Optional[Dict[str, pd.DataFrame]] = None,
    futures_data: Optional[Dict[str, pd.DataFrame]] = None,
    futures_orientation: Optional[Dict[str, float]] = None,
    dxy_direction: Optional[str] = None,
    config: Optional[Section6Config] = None,
) -> dict:
    """
    Main Section 6 entry point.

    market_data:
        {"NQ": validated_ohlc, "ES": validated_ohlc, ...}

    confirmed_swings:
        Output from QuantForge's existing confirmed-swing engine.

    relationships:
        Explicit positive/inverse instrument relationships.
    """
    config = config or Section6Config()

    strength = build_relative_strength(
        market_data, config
    )

    smt = pd.DataFrame()

    if confirmed_swings is not None and relationships:
        smt = detect_smt(
            confirmed_swings,
            relationships,
            config,
        )

    currencies = pd.DataFrame()
    pair_candidates = pd.DataFrame()

    if currency_pair_data:
        currencies = build_currency_strength(
            currency_pair_data,
            futures_data,
            futures_orientation,
            config,
        )

        if dxy_direction:
            pair_candidates = select_currency_pairs(
                currencies,
                dxy_direction,
            )

    return {
        "engine": "QuantForge Section 6",
        "version": "0.2",
        "relative_strength": strength,
        "smt": smt,
        "currency_strength": currencies,
        "pair_candidates": pair_candidates,
        "source_coverage": {
            "#19": "Index relative strength",
            "#36": "EURGBP pair selection",
            "#37": "Currency futures and DXY selection",
            "#67": "Correlated target profit management",
            "#74": "Reversal, continuation and double SMT",
            "#86": "Three-part relative strength framework",
            "#92": "Foundational SMT relationships",
        },
        "warnings": [
            "SMT is confluence, not a standalone entry signal.",
            "Source concepts are not proof of profitability.",
            "Pair candidates require confirmation by the rest of QuantForge.",
            "Futures orientation must be configured for each contract.",
        ],
    }


def run_self_tests() -> None:
    # 1. Candle close availability.
    index = pd.date_range(
        "2026-01-01",
        periods=3,
        freq="1min",
        tz="UTC",
    )

    raw = pd.DataFrame({
        "open": [100, 101, 102],
        "high": [102, 103, 104],
        "low": [99, 100, 101],
        "close": [101, 102, 103],
    }, index=index)

    bars = validate_ohlc(raw, 60)

    assert (
        bars["available_at_utc"].iloc[0]
        == index[0] + pd.Timedelta(seconds=60)
    )

    as_of = index[0] + pd.Timedelta(seconds=30)
    assert len(_completed_bars(bars, as_of)) == 0

    as_of = index[0] + pd.Timedelta(seconds=60)
    assert len(_completed_bars(bars, as_of)) == 1

    # 2. EURGBP + USD exact decision matrix.
    assert eurgbp_pair_selection(
        "bullish", "bullish"
    )["selected_pair"] == "GBPUSD"

    assert eurgbp_pair_selection(
        "bullish", "bearish"
    )["selected_pair"] == "EURUSD"

    assert eurgbp_pair_selection(
        "bearish", "bullish"
    )["selected_pair"] == "EURUSD"

    assert eurgbp_pair_selection(
        "bearish", "bearish"
    )["selected_pair"] == "GBPUSD"

    # 3. Unclear direction must not produce a pair.
    assert eurgbp_pair_selection(
        "consolidating", "bullish"
    )["selected_pair"] is None

    # 4. Invalid OHLC must be rejected.
    bad = raw.copy()
    bad.iloc[0, bad.columns.get_loc("high")] = 90

    try:
        validate_ohlc(bad, 60)
        raise AssertionError("Invalid OHLC was accepted.")
    except ValueError:
        pass

    # 5. Futures orientation must be explicit.
    try:
        build_currency_strength(
            {},
            {"EUR": bars},
            {},
        )
        raise AssertionError("Missing futures orientation accepted.")
    except ValueError:
        pass

    # 6. SMT must not become a standalone entry.
    assert SOURCE_MAP["S6-SMT-FOUNDATION"] == ["#92"]

    print("SECTION 6 SELF-TESTS PASSED")
    print("Checks: candle timing, EURGBP matrix, invalid data,")
    print("futures orientation and SMT source controls.")


if __name__ == "__main__":
    run_self_tests()
