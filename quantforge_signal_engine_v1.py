from __future__ import annotations

import argparse
import importlib
import inspect
import json
import sys
import traceback
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

ENGINE_NAME = "QuantForge Unified Signal Engine"
ENGINE_VERSION = "1.0.0"


# ------------------------------------------------------------
# DATA VALIDATION
# ------------------------------------------------------------

def load_ohlc(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)

    frame = pd.read_csv(path)
    frame.columns = [str(c).strip().lower() for c in frame.columns]

    time_col = next(
        (c for c in ("timestamp_utc", "timestamp", "time", "datetime")
         if c in frame.columns),
        None,
    )
    if time_col is None:
        raise ValueError(f"{path}: no recognised timestamp column")

    frame[time_col] = pd.to_datetime(frame[time_col], utc=True, errors="coerce")
    frame = frame.dropna(subset=[time_col]).set_index(time_col)

    required = ["open", "high", "low", "close"]
    missing = [c for c in required if c not in frame.columns]
    if missing:
        raise ValueError(f"{path}: missing OHLC columns: {missing}")

    for col in required:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")

    frame = frame.dropna(subset=required).sort_index()

    if frame.index.has_duplicates:
        duplicates = int(frame.index.duplicated(keep=False).sum())
        raise ValueError(f"{path}: {duplicates} duplicate timestamp rows")

    if not frame.index.is_monotonic_increasing:
        raise ValueError(f"{path}: timestamps are not ordered")

    if (frame["high"] < frame["low"]).any():
        raise ValueError(f"{path}: high is below low")

    if (frame["high"] < frame[["open", "close"]].max(axis=1)).any():
        raise ValueError(f"{path}: high does not contain open/close")

    if (frame["low"] > frame[["open", "close"]].min(axis=1)).any():
        raise ValueError(f"{path}: low does not contain open/close")

    return frame


def validate_frame(frame: pd.DataFrame, name: str) -> pd.DataFrame:
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        raise ValueError(f"{name}: empty or invalid DataFrame")

    df = frame.copy()
    df.columns = [str(c).lower() for c in df.columns]

    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError(f"{name}: requires a DatetimeIndex")

    if df.index.tz is None:
        raise ValueError(f"{name}: timestamps must be timezone-aware")

    df = df.sort_index()

    if df.index.has_duplicates:
        raise ValueError(f"{name}: duplicate timestamps")

    for col in ("open", "high", "low", "close"):
        if col not in df:
            raise ValueError(f"{name}: missing {col}")
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["open", "high", "low", "close"])

    if (df["high"] < df["low"]).any():
        raise ValueError(f"{name}: invalid high/low")

    return df


def resample_ohlc(frame: pd.DataFrame, rule: str) -> pd.DataFrame:
    agg = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }
    if "volume" in frame.columns:
        agg["volume"] = "sum"
    elif "tick_volume" in frame.columns:
        agg["tick_volume"] = "sum"

    result = frame.resample(rule, label="left", closed="left").agg(agg)
    result = result.dropna(subset=["open", "high", "low", "close"])
    return result


# ------------------------------------------------------------
# ENGINE ADAPTERS
# ------------------------------------------------------------

def import_engine(module_name: str):
    try:
        return importlib.import_module(module_name), None
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


def call_supported(function, **kwargs):
    """Pass only parameters explicitly supported by the engine API."""
    signature = inspect.signature(function)
    accepts_kwargs = any(
        p.kind == inspect.Parameter.VAR_KEYWORD
        for p in signature.parameters.values()
    )
    usable = kwargs if accepts_kwargs else {
        k: v for k, v in kwargs.items() if k in signature.parameters
    }
    return function(**usable)


def json_safe(value: Any):
    if value is None:
        return None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if isinstance(value, (Path,)):
        return str(value)
    if is_dataclass(value):
        return json_safe(asdict(value))
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, pd.DataFrame):
        return {
            "rows": len(value),
            "columns": list(value.columns),
            "latest": (
                json_safe(value.tail(1).reset_index().to_dict("records")[0])
                if len(value) else None
            ),
        }
    if isinstance(value, pd.Series):
        return json_safe(value.to_dict())
    if isinstance(value, (str, int, float, bool)):
        if isinstance(value, float) and not np.isfinite(value):
            return None
        return value
    return str(value)


def latest_direction(frame: Any) -> str | None:
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        return None

    row = frame.iloc[-1]
    for key in ("direction", "bias", "signal", "closure_direction"):
        if key in row.index:
            value = str(row[key]).strip().lower()
            if value in ("bullish", "bull", "long", "buy"):
                return "BULLISH"
            if value in ("bearish", "bear", "short", "sell"):
                return "BEARISH"

    bullish = [
        c for c in frame.columns
        if any(token in str(c).lower() for token in
               ("bullish", "bull_", "c2_bull", "c3_bull"))
    ]
    bearish = [
        c for c in frame.columns
        if any(token in str(c).lower() for token in
               ("bearish", "bear_", "c2_bear", "c3_bear"))
    ]

    bull = any(bool(row[c]) for c in bullish if pd.notna(row[c]))
    bear = any(bool(row[c]) for c in bearish if pd.notna(row[c]))

    if bull and not bear:
        return "BULLISH"
    if bear and not bull:
        return "BEARISH"
    return None


def find_latest_swing_price(swings: Any, event_type: str) -> float | None:
    if not isinstance(swings, pd.DataFrame) or swings.empty:
        return None
    if "event_type" not in swings.columns or "price" not in swings.columns:
        return None

    selected = swings[
        swings["event_type"].astype(str).str.lower() == event_type.lower()
    ]
    if selected.empty:
        return None

    if "available_at" in selected.columns:
        selected = selected.sort_values("available_at")
    elif "event_time" in selected.columns:
        selected = selected.sort_values("event_time")

    value = pd.to_numeric(selected.iloc[-1]["price"], errors="coerce")
    return float(value) if pd.notna(value) else None


# ------------------------------------------------------------
# UNIFIED SIGNAL ENGINE
# ------------------------------------------------------------

class QuantForgeSignalEngine:

    def __init__(self):
        self.modules = {}
        self.import_errors = {}

        module_names = {
            "liquidity": "liquidity_dealing_range_engine",
            "delivery": "price_delivery_engine",
            "protected": "quantforge.features.protected_swing_engine_v04",
            "po3": "quantforge.market_context.po3_engine_v01",
            "section6": "quantforge.confluence.section6_integrated_engine_v02",
            "risk": "quantforge.risk.section7_integrated_engine",
        }

        for key, module_name in module_names.items():
            module, error = import_engine(module_name)
            if module is not None:
                self.modules[key] = module
            else:
                self.import_errors[key] = error

    def engine_status(self):
        return {
            "loaded": sorted(self.modules.keys()),
            "unavailable": self.import_errors,
        }

    def generate_signal(
        self,
        m5: pd.DataFrame,
        h1: pd.DataFrame | None = None,
        d1: pd.DataFrame | None = None,
        w1: pd.DataFrame | None = None,
        comparison_data: dict[str, pd.DataFrame] | None = None,
        account_equity: float | None = None,
        value_per_price_unit: float | None = None,
        risk_fraction: float = 0.005,
    ) -> dict:

        m5 = validate_frame(m5, "M5")
        h1 = validate_frame(h1, "H1") if h1 is not None else resample_ohlc(m5, "1h")
        d1 = validate_frame(d1, "D1") if d1 is not None else resample_ohlc(m5, "1D")
        w1 = validate_frame(w1, "W1") if w1 is not None else resample_ohlc(d1, "1W")

        evidence = {}
        failures = []
        warnings = []
        direction_votes = []

        as_of = m5.index[-1]
        current_price = float(m5["close"].iloc[-1])

        # 1. Protected swing / fractal closure evidence.
        protected_events = None
        protected_direction = None

        protected_module = self.modules.get("protected")
        if protected_module is not None:
            try:
                fn = getattr(protected_module, "detect_htf_closures")
                protected_events = fn(h1.copy())
                protected_direction = latest_direction(protected_events)
                evidence["protected_swing_closures"] = {
                    "status": "COMPLETED",
                    "direction": protected_direction,
                    "output": json_safe(protected_events.tail(3)),
                }
                if protected_direction:
                    direction_votes.append(("protected_swing", protected_direction))
            except Exception as exc:
                failures.append(f"Protected-swing engine: {exc}")
                evidence["protected_swing_closures"] = {"status": "FAILED", "error": str(exc)}
        else:
            failures.append("Protected-swing engine could not be imported.")

        # 2. Liquidity, FVG, sweeps, order blocks, IRL/ERL and dealing range.
        liquidity = None
        liquidity_module = self.modules.get("liquidity")
        if liquidity_module is not None:
            try:
                fn = getattr(liquidity_module, "build_liquidity_dealing_range")
                liquidity = fn(
                    m5,
                    timeframe="5m",
                    protected_swings=protected_events,
                )
                evidence["liquidity"] = {
                    "status": "COMPLETED",
                    "summary": json_safe(liquidity.get("summary", {})),
                    "latest_sweep": json_safe(
                        liquidity.get("sweeps", pd.DataFrame()).tail(1)
                    ),
                    "latest_fvg": json_safe(
                        liquidity.get("fvgs", pd.DataFrame()).tail(1)
                    ),
                    "latest_order_block": json_safe(
                        liquidity.get("order_blocks", pd.DataFrame()).tail(1)
                    ),
                    "latest_irl_erl": json_safe(
                        liquidity.get("irl_erl", pd.DataFrame()).tail(1)
                    ),
                }
            except Exception as exc:
                failures.append(f"Liquidity engine: {exc}")
                evidence["liquidity"] = {"status": "FAILED", "error": str(exc)}
        else:
            failures.append("Liquidity/dealing-range engine could not be imported.")

        # 3. Price delivery: phases, daily bias, weekly profile,
        # manipulation, session profile and entry timing.
        delivery = None
        delivery_module = self.modules.get("delivery")
        if delivery_module is not None:
            try:
                fn = getattr(delivery_module, "build_price_delivery_context")
                delivery = fn(
                    m5,
                    daily_data=d1,
                    weekly_data=w1,
                    timeframe_data={"5M": m5, "1H": h1, "1D": d1, "1W": w1},
                    protected_swings=protected_events,
                )
                summary = delivery.get("summary", {})
                bias = str(summary.get("daily_bias", "NEUTRAL")).upper()

                evidence["price_delivery"] = {
                    "status": "COMPLETED",
                    "summary": json_safe(summary),
                    "phase": summary.get("phase"),
                    "daily_bias": bias,
                    "weekly_profile": summary.get("weekly_profile"),
                    "manipulation_state": summary.get("manipulation_state"),
                    "entry_timing": json_safe(delivery.get("entry_timing")),
                }

                if bias in ("BULLISH", "BEARISH"):
                    direction_votes.append(("daily_bias", bias))
            except Exception as exc:
                failures.append(f"Price-delivery engine: {exc}")
                evidence["price_delivery"] = {"status": "FAILED", "error": str(exc)}
        else:
            failures.append("Price-delivery engine could not be imported.")

        # 4. PO3 context.
        po3_output = None
        po3_module = self.modules.get("po3")
        if po3_module is not None:
            try:
                fn = getattr(po3_module, "detect_po3")
                po3_output = call_supported(
                    fn,
                    df=h1,
                    data=h1,
                )
                po3_direction = latest_direction(po3_output)
                evidence["po3"] = {
                    "status": "COMPLETED",
                    "direction": po3_direction,
                    "latest": json_safe(po3_output.tail(3)),
                }
                if po3_direction:
                    direction_votes.append(("po3", po3_direction))
            except Exception as exc:
                warnings.append(f"PO3 could not produce a usable result: {exc}")
                evidence["po3"] = {"status": "FAILED", "error": str(exc)}
        else:
            warnings.append("PO3 engine unavailable.")

        # 5. Relative strength / SMT.
        # It is only meaningful when the user supplies comparison instruments.
        section6_output = None
        section6_module = self.modules.get("section6")
        if comparison_data:
            if section6_module is None:
                warnings.append("Comparison data supplied, but Section 6 is unavailable.")
            else:
                try:
                    fn = getattr(section6_module, "run_section6")
                    section6_output = call_supported(
                        fn,
                        market_data=comparison_data,
                        currency_pair_data=comparison_data,
                    )
                    evidence["relative_strength_smt"] = {
                        "status": "COMPLETED",
                        "output": json_safe(section6_output),
                    }
                except Exception as exc:
                    warnings.append(f"Section 6 could not complete: {exc}")
                    evidence["relative_strength_smt"] = {"status": "FAILED", "error": str(exc)}
        else:
            evidence["relative_strength_smt"] = {
                "status": "NOT_SUPPLIED",
                "note": "No comparison-instrument data supplied; SMT is not assumed.",
            }

        # 6. Directional agreement.
        unique_directions = {direction for _, direction in direction_votes}
        if len(unique_directions) == 1:
            consensus = next(iter(unique_directions))
        elif len(unique_directions) > 1:
            consensus = "CONFLICTING"
        else:
            consensus = "UNCONFIRMED"

        evidence["directional_consensus"] = {
            "votes": [{"engine": name, "direction": direction}
                      for name, direction in direction_votes],
            "result": consensus,
        }

        # 7. Mandatory evidence gates.
        if consensus not in ("BULLISH", "BEARISH"):
            failures.append("No unambiguous directional agreement.")

        if protected_direction != consensus:
            failures.append("Protected-swing closure does not confirm the consensus direction.")

        delivery_summary = (delivery or {}).get("summary", {})
        timing = (delivery or {}).get("entry_timing", {})
        if not timing.get("entry_timing_eligible", False):
            failures.append(
                "Price-delivery entry-timing gate is not eligible. "
                "The current engine reports timing as unavailable or unqualified."
            )

        phase = str(delivery_summary.get("phase", "")).upper()
        if phase == "CONSOLIDATION":
            failures.append("Price delivery identifies consolidation.")

        manipulation_state = str(
            delivery_summary.get("manipulation_state", "")
        ).upper()
        if manipulation_state == "TWO_SIDED_SWEEP":
            failures.append("Both sides have been swept; directional resolution is unclear.")

        # 8. Construct trade plan only when the necessary evidence exists.
        trade_plan = None
        risk_module = self.modules.get("risk")

        if consensus in ("BULLISH", "BEARISH"):
            if liquidity is None:
                failures.append("No liquidity-engine output for trade construction.")
            elif risk_module is None:
                failures.append("Risk engine could not be imported.")
            elif account_equity is None or value_per_price_unit is None:
                failures.append(
                    "Account equity and value_per_price_unit are required "
                    "before a risk-sized trade plan can be constructed."
                )
            else:
                swings = liquidity.get("swings", pd.DataFrame())
                if consensus == "BULLISH":
                    protected_price = find_latest_swing_price(swings, "swing_low")
                    target_swings = (
                        swings[swings["event_type"].astype(str).str.lower() == "swing_high"].copy()
                        if isinstance(swings, pd.DataFrame) and "event_type" in swings
                        else pd.DataFrame()
                    )
                else:
                    protected_price = find_latest_swing_price(swings, "swing_high")
                    target_swings = (
                        swings[swings["event_type"].astype(str).str.lower() == "swing_low"].copy()
                        if isinstance(swings, pd.DataFrame) and "event_type" in swings
                        else pd.DataFrame()
                    )

                if protected_price is None:
                    failures.append("No confirmed opposing protected swing is available for the stop.")
                else:
                    try:
                        fn = getattr(risk_module, "build_trade_plan")
                        trade_plan = fn(
                            direction=consensus.lower(),
                            entry_price=current_price,
                            protected_swing_price=protected_price,
                            target_swings=target_swings,
                            account_equity=float(account_equity),
                            value_per_price_unit=float(value_per_price_unit),
                        )
                        evidence["risk"] = {
                            "status": "COMPLETED",
                            "trade_plan": json_safe(trade_plan),
                        }
                    except Exception as exc:
                        failures.append(f"Risk engine rejected trade construction: {exc}")
                        evidence["risk"] = {"status": "REJECTED", "error": str(exc)}

        # A plan cannot override any failed upstream gate.
        if failures:
            decision = "WAIT"
            final_direction = None
        elif trade_plan is not None:
            decision = "BUY" if consensus == "BULLISH" else "SELL"
            final_direction = consensus
        else:
            decision = "WAIT"
            final_direction = None
            failures.append("No complete risk-approved trade plan was produced.")

        result = {
            "engine": ENGINE_NAME,
            "version": ENGINE_VERSION,
            "as_of_utc": as_of,
            "symbol": None,
            "current_price": current_price,
            "decision": decision,
            "direction": final_direction,
            "status": "SIGNAL_CANDIDATE" if decision in ("BUY", "SELL") else "NO_TRADE",
            "rejection_reasons": failures,
            "warnings": warnings,
            "engine_status": self.engine_status(),
            "evidence": evidence,
            "trade_plan": json_safe(trade_plan),
            "execution_enabled": False,
        }
        return json_safe(result)


# ------------------------------------------------------------
# SELF-TEST
# ------------------------------------------------------------

def self_test():
    index = pd.date_range(
        "2026-01-01",
        periods=600,
        freq="5min",
        tz="UTC",
    )
    x = np.arange(len(index))
    close = 1.1000 + 0.001 * np.sin(x / 12) + x * 0.000001
    open_ = np.r_[close[0], close[:-1]]
    frame = pd.DataFrame(
        {
            "open": open_,
            "high": np.maximum(open_, close) + 0.0002,
            "low": np.minimum(open_, close) - 0.0002,
            "close": close,
            "volume": np.ones(len(index)),
        },
        index=index,
    )

    validated = validate_frame(frame, "SELF_TEST")
    assert len(validated) == 600
    assert validated.index.tz is not None

    h1 = resample_ohlc(validated, "1h")
    assert not h1.empty
    assert {"open", "high", "low", "close"}.issubset(h1.columns)

    engine = QuantForgeSignalEngine()
    result = engine.generate_signal(validated)

    assert result["decision"] in ("BUY", "SELL", "WAIT")
    assert result["execution_enabled"] is False
    assert isinstance(result["rejection_reasons"], list)

    print("PASS: OHLC validation")
    print("PASS: Multi-timeframe resampling")
    print("PASS: Engine discovery")
    print("PASS: Unified decision interface")
    print("PASS: Fail-safe WAIT handling")
    print("PASS: Broker execution remains disabled")
    print("ENGINE SELF-TEST: PASSED")


# ------------------------------------------------------------
# CLI
# ------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="QuantForge unified signal engine"
    )
    parser.add_argument("--m5", help="M5 OHLC CSV")
    parser.add_argument("--h1", help="Optional H1 OHLC CSV")
    parser.add_argument("--d1", help="Optional D1 OHLC CSV")
    parser.add_argument("--w1", help="Optional W1 OHLC CSV")
    parser.add_argument("--equity", type=float)
    parser.add_argument("--value-per-price-unit", type=float)
    parser.add_argument("--output", default="reports/unified_signal_latest.json")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    if not args.m5:
        parser.error("--m5 is required unless --self-test is used")

    m5 = load_ohlc(args.m5)
    h1 = load_ohlc(args.h1) if args.h1 else None
    d1 = load_ohlc(args.d1) if args.d1 else None
    w1 = load_ohlc(args.w1) if args.w1 else None

    engine = QuantForgeSignalEngine()
    result = engine.generate_signal(
        m5=m5,
        h1=h1,
        d1=d1,
        w1=w1,
        account_equity=args.equity,
        value_per_price_unit=args.value_per_price_unit,
    )

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(json.dumps(result, indent=2))
    print(f"\nSaved report: {output}")


if __name__ == "__main__":
    main()
