#!/usr/bin/env python3
"""QUANTFORGE HARMONIZED MODEL v0.1.0

A research-only orchestration layer over the existing QuantForge engines.

Pipeline:
  validated OHLC -> fractal timeframe architecture -> daily bias ->
  HTF liquidity + PD arrays -> LTF C2/C3 + CISD -> untaken HTF target ->
  risk sizing (when account inputs are supplied) -> decision ledger.

IMPORTANT SAFETY/INTEGRITY RULE:
This version deliberately DOES NOT label a C2 candle extreme as a confirmed
protected swing. Until the full protected-swing confirmation/lifecycle engine
is available through a verified import, candidates remain WAIT / BLOCKED and
are not presented as executable BUY/SELL signals. This prevents the v0.1
prototype's known stop-reference shortcut from becoming a false trade signal.

No backtesting, broker connection, MT5 order submission, or Telegram execution.
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path
from typing import Optional, Any

import numpy as np
import pandas as pd

PROFILE_NAMES = ("standard_intraday", "expansion_intraday", "scalping", "swing")

MODEL_NAME = "QuantForge Harmonized Fractal Model"
MODEL_VERSION = "0.1.0"
MINIMUM_RR = 2.0


def _jsonable(value: Any) -> Any:
    if isinstance(value, (pd.Timestamp, pd.Timedelta)):
        return str(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if pd.isna(value) if not isinstance(value, (dict, list, tuple)) else False:
        return None
    return value


def load_market_data(path: str, timestamp_column: Optional[str] = None,
                     assume_timezone: Optional[str] = None) -> pd.DataFrame:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(p)
    raw = pd.read_csv(p)
    raw.columns = [str(c).strip().lower() for c in raw.columns]
    ts_col = timestamp_column.strip().lower() if timestamp_column else next(
        (c for c in ("timestamp_utc", "timestamp", "datetime", "time", "date", "gmt time", "datetime_utc") if c in raw.columns), None)
    if not ts_col or ts_col not in raw:
        raise ValueError("Timestamp column not found; provide --timestamp-column.")
    raw = raw.rename(columns={"tickvol": "volume", "tick_volume": "volume", "vol": "volume", "real_volume": "volume"})
    missing = [c for c in ("open", "high", "low", "close") if c not in raw]
    if missing:
        raise ValueError(f"Missing OHLC columns: {missing}")
    ts = pd.to_datetime(raw.pop(ts_col), errors="coerce")
    if ts.isna().any():
        raise ValueError(f"Found {int(ts.isna().sum())} invalid timestamps.")
    if ts.dt.tz is None:
        if not assume_timezone:
            raise ValueError("Naive timestamps: specify the true source timezone with --assume-timezone.")
        ts = ts.dt.tz_localize(assume_timezone, ambiguous="raise", nonexistent="raise")
    raw.index = pd.DatetimeIndex(ts).tz_convert("UTC")
    raw.index.name = "timestamp_utc"
    cols = ["open", "high", "low", "close"] + (["volume"] if "volume" in raw else [])
    return validate_ohlcv(raw[cols].sort_index())


def _interval(frame: pd.DataFrame) -> pd.Timedelta:
    d = frame.index.to_series().diff().dropna()
    if d.empty or d.median() <= pd.Timedelta(0):
        raise ValueError("Cannot infer a positive candle interval.")
    return d.median()


def _c2_sweep(previous: pd.Series, c2: pd.Series, direction: str) -> bool:
    sh, sl = c2.high > previous.high, c2.low < previous.low
    if sh and sl:
        return False
    returned_inside = previous.low <= c2.close <= previous.high
    return bool(returned_inside and (sl if direction == "bullish" else sh))


def _c3_confirmation(c2: pd.Series, c3: pd.Series, direction: str) -> bool:
    if c3.high > c2.high or c3.low < c2.low:
        return False
    body_hi, body_lo = max(c2.open, c2.close), min(c2.open, c2.close)
    return bool(c3.close > body_hi if direction == "bullish" else c3.close < body_lo)


def _daily_bias_asof(frame: pd.DataFrame, decision_time: pd.Timestamp) -> str:
    if frame is None or frame.empty or len(frame) < 2 or "daily_bias" not in frame:
        return "UNAVAILABLE"
    # Bias on a daily candle is not usable until that candle has closed.
    close_times = frame.index[1:]
    completed = frame.iloc[:-1].copy()
    completed.index = close_times
    completed = completed.loc[completed.index <= decision_time]
    return str(completed.daily_bias.iloc[-1]).upper() if not completed.empty else "UNAVAILABLE"


def _poi_at_c2(fvgs: pd.DataFrame, direction: str, c2: pd.Series,
               c2_close: pd.Timestamp) -> Optional[dict]:
    if fvgs is None or fvgs.empty or "direction" not in fvgs:
        return None
    lo = "lower" if "lower" in fvgs else "zone_low"
    hi = "upper" if "upper" in fvgs else "zone_high"
    if lo not in fvgs or hi not in fvgs:
        return None
    z = fvgs[fvgs.direction.astype(str).str.lower() == direction].copy()
    if "available_at" in z:
        z["available_at"] = pd.to_datetime(z.available_at, utc=True)
        z = z[z.available_at <= c2_close]
    z = z[(z[lo].astype(float) <= float(c2.high)) & (z[hi].astype(float) >= float(c2.low))]
    if z.empty:
        return None
    if "available_at" in z:
        z = z.sort_values("available_at")
    r = z.iloc[-1]
    return {"kind": "HTF_FVG", "direction": direction, "lower": float(r[lo]),
            "upper": float(r[hi]), "available_at": str(r.get("available_at", "")),
            "source_ids": str(r.get("source_ids", "#49"))}


def _recent_sweep(sweeps: pd.DataFrame, direction: str, decision_time: pd.Timestamp,
                  htf_interval: pd.Timedelta) -> Optional[dict]:
    if sweeps is None or sweeps.empty or not {"direction", "available_at"}.issubset(sweeps.columns):
        return None
    s = sweeps.copy()
    # The source engine's event timestamp is a candle-open timestamp; only
    # permit use after that candle has closed.
    s["available_at"] = pd.to_datetime(s.available_at, utc=True) + htf_interval
    s = s[(s.direction.astype(str).str.lower() == direction) &
          (s.available_at <= decision_time) &
          (s.available_at >= decision_time - 3 * htf_interval)]
    if s.empty:
        return None
    r = s.sort_values("available_at").iloc[-1]
    return {"direction": direction, "price": _jsonable(r.get("price")),
            "available_at": str(r.available_at), "source_ids": str(r.get("source_ids", ""))}


def _cisd_asof(events: pd.DataFrame, direction: str, c2_open: pd.Timestamp,
               decision_time: pd.Timestamp) -> Optional[dict]:
    if events is None or events.empty or not {"direction", "event_time", "available_at"}.issubset(events.columns):
        return None
    e = events.copy()
    e["event_time"] = pd.to_datetime(e.event_time, utc=True)
    e["available_at"] = pd.to_datetime(e.available_at, utc=True)
    e = e[(e.direction.astype(str).str.lower() == direction) &
          (e.event_time >= c2_open) & (e.available_at <= decision_time)]
    if e.empty:
        return None
    r = e.sort_values("available_at").iloc[-1]
    return {"direction": direction, "reference_price": float(r.reference_price),
            "event_time": str(r.event_time), "available_at": str(r.available_at),
            "source_ids": str(r.get("source_ids", "#37"))}


def _untaken_targets(swings: pd.DataFrame, structure: pd.DataFrame, direction: str,
                     entry: float, decision_time: pd.Timestamp,
                     htf_interval: pd.Timedelta) -> list[dict]:
    if swings is None or swings.empty or not {"event_type", "price", "available_at"}.issubset(swings.columns):
        return []
    out = []
    for r in swings.itertuples(index=False):
        kind = str(getattr(r, "event_type", "")).lower()
        price = float(getattr(r, "price", np.nan))
        available = pd.Timestamp(getattr(r, "available_at"))
        available = available.tz_localize("UTC") if available.tzinfo is None else available.tz_convert("UTC")
        available += htf_interval
        if available > decision_time or not np.isfinite(price):
            continue
        if direction == "bullish" and (kind != "swing_high" or price <= entry):
            continue
        if direction == "bearish" and (kind != "swing_low" or price >= entry):
            continue
        later = structure.loc[(structure.index > available) & (structure.index <= decision_time)]
        if not later.empty:
            taken = (later.high >= price).any() if direction == "bullish" else (later.low <= price).any()
            if taken:
                continue
        out.append({"price": price, "type": "HTF_UNTAKEN_SWING", "available_at": str(available),
                    "source_ids": str(getattr(r, "source_ids", "#10|#46|#71"))})
    return sorted(out, key=lambda x: abs(x["price"] - entry))


def _load_confirmation_adapter():
    """Load only a real installed confirmation module; never fake a protected swing."""
    candidates = (
        "src.quantforge.structure.confirmation_engine",
        "src.quantforge.features.confirmation_engine_v01",
        "confirmation_engine",
    )
    for name in candidates:
        try:
            mod = importlib.import_module(name)
        except Exception:
            continue
        if callable(getattr(mod, "build_protected_swings", None)):
            return mod
    return None


def harmonize(data: pd.DataFrame, symbol: str, profile: str = "standard_intraday",
              account_equity: Optional[float] = None,
              value_per_price_unit: Optional[float] = None,
              remaining_drawdown: Optional[float] = None) -> tuple[pd.DataFrame, dict]:
    # Import the repository engines lazily so --self-test can run independently.
    from fractal_architecture import TIMEFRAME_PROFILES, build_timeframe_architecture, validate_ohlcv
    from price_delivery_engine import classify_daily_bias, classify_price_phases
    from liquidity_dealing_range_engine import build_liquidity_dealing_range
    from quantforge_integrated_pd_array_engine import build_pd_array_suite, detect_cisd_events
    from src.quantforge.risk.section7_integrated_engine import calculate_position_size
    if profile not in TIMEFRAME_PROFILES:
        raise ValueError(f"Unknown profile {profile}. Available: {list(TIMEFRAME_PROFILES)}")
    data = data.sort_index()

    # Resolve duplicate column labels safely before OHLCV validation.
    if data.columns.has_duplicates:
        duplicate_names = data.columns[
            data.columns.duplicated(keep=False)
        ].unique().tolist()

        for name in duplicate_names:
            group = data.loc[:, data.columns == name]
            reference = group.iloc[:, 0]

            for position in range(1, group.shape[1]):
                if not reference.equals(group.iloc[:, position]):
                    raise ValueError(
                        f"Conflicting duplicate column: {name!r}. "
                        "Refusing to discard conflicting data."
                    )

        data = data.loc[:, ~data.columns.duplicated(keep="first")].copy()

    data = validate_ohlcv(data)
    arch = build_timeframe_architecture(data, profile)
    daily, structure, entry = arch["bias"], arch["structure"], arch["entry"]
    if min(len(daily), len(structure), len(entry)) < 5:
        raise ValueError("Insufficient history for selected fractal profile.")

    daily_bias = classify_daily_bias(daily)
    phases = classify_price_phases(structure)
    liquidity = build_liquidity_dealing_range(structure, timeframe=TIMEFRAME_PROFILES[profile].structure)
    htf_pd = build_pd_array_suite(structure)
    ltf_pd = build_pd_array_suite(entry)
    htf_fvgs = htf_pd.get("fvgs", pd.DataFrame())
    swings = liquidity.get("swings", pd.DataFrame())
    sweeps = liquidity.get("sweeps", pd.DataFrame())
    cisd = detect_cisd_events(entry, timeframe=TIMEFRAME_PROFILES[profile].entry)
    entry_dt, htf_dt = _interval(entry), _interval(structure)
    confirmation_module = _load_confirmation_adapter()

    # If the confirmed lifecycle adapter is present, it must provide actual
    # confirmation records. We still do not fall back to C2 highs/lows.
    protected = pd.DataFrame()
    confirmation_status = "BLOCKED_NO_VERIFIED_PROTECTED_SWING_ADAPTER"
    if confirmation_module is not None:
        try:
            # Different versions expose different configuration signatures.
            # Do not guess arguments: require a module-level adapter contract.
            adapter = getattr(confirmation_module, "build_quantforge_protected_swings", None)
            if callable(adapter):
                protected = adapter(structure_data=structure, entry_data=entry,
                                    cisd_events=cisd, htf_fvgs=htf_fvgs)
                if isinstance(protected, pd.DataFrame) and not protected.empty:
                    confirmation_status = "PROTECTED_SWING_ADAPTER_RETURNED_RECORDS"
        except Exception as exc:
            confirmation_status = f"PROTECTED_SWING_ADAPTER_ERROR: {type(exc).__name__}: {exc}"

    records = []
    for i in range(1, len(entry) - 2):
        prev, c2, c3, next_bar = entry.iloc[i-1], entry.iloc[i], entry.iloc[i+1], entry.iloc[i+2]
        c2_open = entry.index[i]
        c2_close = c2_open + entry_dt
        c3_close = entry.index[i+1] + entry_dt
        entry_time = c3_close
        entry_price = float(next_bar.open)
        for direction in ("bullish", "bearish"):
            if not _c2_sweep(prev, c2, direction) or not _c3_confirmation(c2, c3, direction):
                continue
            bias = _daily_bias_asof(daily_bias, c3_close)
            if bias != direction.upper():
                continue
            poi = _poi_at_c2(htf_fvgs, direction, c2, c2_close)
            if poi is None:
                continue
            htf_sweep = _recent_sweep(sweeps, direction, c2_close, htf_dt)
            if htf_sweep is None:
                continue
            cisd_event = _cisd_asof(cisd, direction, c2_open, c3_close)
            if cisd_event is None:
                continue
            targets = _untaken_targets(swings, structure, direction, entry_price, c3_close, htf_dt)
            if not targets:
                continue
            # We intentionally refuse to manufacture a protected swing from C2.
            # If the verified adapter returned active swing records, match one
            # by direction and availability, otherwise keep WAIT.
            matched_ps = None
            if not protected.empty and {"direction", "protected_price", "available_at", "status"}.issubset(protected.columns):
                ps = protected.copy()
                ps["available_at"] = pd.to_datetime(ps.available_at, utc=True)
                ps = ps[(ps.direction.astype(str).str.lower() == direction) &
                        (ps.status.astype(str).str.lower() == "active") &
                        (ps.available_at <= c3_close)]
                if not ps.empty:
                    matched_ps = ps.sort_values("available_at").iloc[-1]
            if matched_ps is None:
                records.append({"symbol": symbol, "direction": direction.upper(), "decision": "WAIT",
                    "status": "BLOCKED_PROTECTED_SWING_NOT_CONFIRMED", "daily_bias": bias,
                    "decision_time_utc": str(c3_close), "reference_entry_time_utc": str(entry_time),
                    "reference_entry_price": entry_price, "poi": poi, "htf_sweep": htf_sweep,
                    "cisd": cisd_event, "nearest_untaken_target": targets[0],
                    "protected_swing": None, "stop_price": None, "target_price": None,
                    "expected_rr": None, "source_trace": ["#21", "#49", "#37", "#28", "#64", "#71", "#74"],
                    "execution_enabled": False, "block_reason": confirmation_status})
                continue
            stop = float(matched_ps.protected_price)
            risk = entry_price - stop if direction == "bullish" else stop - entry_price
            if risk <= 0:
                continue
            valid = []
            for t in targets:
                reward = t["price"] - entry_price if direction == "bullish" else entry_price - t["price"]
                rr = reward / risk
                if rr >= MINIMUM_RR:
                    valid.append({**t, "rr": float(rr)})
            if not valid:
                continue
            target = valid[0]
            rec = {"symbol": symbol, "direction": direction.upper(), "decision": "BUY" if direction == "bullish" else "SELL",
                "status": "RESEARCH_SIGNAL_NOT_EXECUTED", "daily_bias": bias,
                "decision_time_utc": str(c3_close), "reference_entry_time_utc": str(entry_time),
                "reference_entry_price": entry_price, "protected_swing": _jsonable(matched_ps.to_dict()),
                "stop_price": stop, "target_price": target["price"], "target_type": target["type"],
                "expected_rr": target["rr"], "poi": poi, "htf_sweep": htf_sweep, "cisd": cisd_event,
                "source_trace": ["#21", "#49", "#37", "#28", "#64", "#71", "#74"],
                "execution_enabled": False}
            if account_equity is not None and value_per_price_unit is not None:
                sizing = calculate_position_size(account_equity=float(account_equity), risk_fraction=0.01,
                    entry_price=entry_price, stop_price=stop, value_per_price_unit=float(value_per_price_unit),
                    remaining_drawdown=remaining_drawdown, max_drawdown_risk_fraction=0.10)
                rec["position_size"] = _jsonable({"units": sizing.units, "risk_amount": sizing.risk_amount,
                    "estimated_loss": sizing.estimated_loss, "valid": sizing.valid, "reason": sizing.reason})
                if not sizing.valid:
                    rec["decision"], rec["status"] = "WAIT", "BLOCKED_RISK_LIMIT"
            else:
                rec["position_size"] = "NOT_CALCULATED_ACCOUNT_INPUTS_REQUIRED"
            records.append(rec)

    # Current snapshot decision: most recent eligible candidate, otherwise WAIT.
    ledger = pd.DataFrame(records)
    if ledger.empty:
        ledger = pd.DataFrame([{"symbol": symbol, "decision": "WAIT", "status": "NO_SETUP_PASSED_ALL_AVAILABLE_GATES",
                                "decision_time_utc": str(entry.index[-1] + entry_dt), "execution_enabled": False}])
    diagnostics = {"model": MODEL_NAME, "version": MODEL_VERSION, "symbol": symbol, "profile": profile,
        "input_candles": len(data), "daily_candles": len(daily), "structure_candles": len(structure),
        "entry_candles": len(entry), "htf_swings": len(swings), "htf_sweeps": len(sweeps),
        "htf_fvgs": len(htf_fvgs), "ltf_fvgs": len(ltf_pd.get("fvgs", [])), "entry_cisds": len(cisd),
        "phase_rows": len(phases), "protected_swing_adapter": confirmation_status,
        "candidate_decisions": len(records), "execution_enabled": False,
        "explicit_nonclaims": ["No backtest or performance claim.", "No live execution.",
          "SMT/relative strength is not inferred from a single-symbol input.",
          "Fibonacci and standard-deviation targets are not yet wired into this decision route.",
          "Unverified setup families remain excluded rather than silently approximated."]}
    return ledger, diagnostics


def run_self_tests() -> None:
    # Deterministic unit tests for the decision gates that can be tested in isolation.
    p = pd.Series({"high": 1.1, "low": 1.0, "close": 1.05})
    c2 = pd.Series({"open": 1.04, "high": 1.09, "low": 0.99, "close": 1.04})
    c3 = pd.Series({"high": 1.08, "low": 1.00, "open": 1.03, "close": 1.07})
    assert _c2_sweep(p, c2, "bullish")
    assert _c3_confirmation(c2, c3, "bullish")
    assert not _c3_confirmation(c2, pd.Series({"high": 1.11, "low": 1.0, "open": 1.03, "close": 1.07}), "bullish")
    idx = pd.date_range("2026-01-01", periods=3, freq="D", tz="UTC")
    bias = pd.DataFrame({"daily_bias": ["BULLISH", "BEARISH", "BULLISH"]}, index=idx)
    assert _daily_bias_asof(bias, idx[1] + pd.Timedelta(hours=1)) == "BULLISH"
    assert _daily_bias_asof(bias, idx[1] - pd.Timedelta(seconds=1)) == "UNAVAILABLE"
    print("QuantForge harmonized model unit tests: PASS (5 assertions)")


def main() -> int:
    ap = argparse.ArgumentParser(description=MODEL_NAME)
    ap.add_argument("--data", help="CSV with OHLC + timestamp")
    ap.add_argument("--symbol", default="UNKNOWN")
    ap.add_argument("--profile", default="standard_intraday", choices=list(PROFILE_NAMES))
    ap.add_argument("--timestamp-column")
    ap.add_argument("--assume-timezone")
    ap.add_argument("--account-equity", type=float)
    ap.add_argument("--value-per-price-unit", type=float)
    ap.add_argument("--remaining-drawdown", type=float)
    ap.add_argument("--output-dir", default="reports/harmonized_model_v01")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        run_self_tests()
        return 0
    if not args.data:
        ap.error("--data is required unless --self-test is used")
    data = load_market_data(args.data, args.timestamp_column, args.assume_timezone)
    ledger, diag = harmonize(data, args.symbol, args.profile, args.account_equity,
                             args.value_per_price_unit, args.remaining_drawdown)
    out = Path(args.output_dir); out.mkdir(parents=True, exist_ok=True)
    csv_path = out / f"{args.symbol}_{args.profile}_decision_ledger.csv"
    json_path = out / f"{args.symbol}_{args.profile}_diagnostics.json"
    ledger.to_csv(csv_path, index=False)
    json_path.write_text(json.dumps(_jsonable(diag), indent=2), encoding="utf-8")
    print(json.dumps(_jsonable(diag), indent=2))
    print("\nLATEST DECISIONS")
    print(ledger.tail(10).to_string(index=False))
    print(f"\nLedger: {csv_path}\nDiagnostics: {json_path}")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"QUANTFORGE HARMONIZED MODEL ERROR: {exc}", file=sys.stderr)
        raise
