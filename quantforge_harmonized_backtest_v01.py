#!/usr/bin/env python3
"""
QuantForge harmonized-model backtest runner v0.1
Runs the existing harmonized model on EURCAD OHLC Parquet/CSV, then simulates
only BUY/SELL decisions actually emitted by that model. It does not invent
signals, stops, targets, or protected swings.

Intrabar ambiguity policy: if stop and target are both touched in one candle,
the stop is assumed hit first (conservative).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from quantforge_harmonized_model_v01 import harmonize, _jsonable

TS_ALIASES = (
    "timestamp_utc", "timestamp", "datetime", "time", "date",
    "datetime_utc", "time_utc", "bar_time", "open_time"
)

def load_ohlc(path: str, timestamp_column: str | None, assume_timezone: str | None) -> pd.DataFrame:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(p)
    if p.suffix.lower() in (".parquet", ".pq"):
        raw = pd.read_parquet(p)
    elif p.suffix.lower() == ".csv":
        raw = pd.read_csv(p)
    else:
        raise ValueError("Input must be .parquet, .pq, or .csv")
    raw.columns = [str(c).strip().lower() for c in raw.columns]

    aliases = {
        "o": "open", "open_price": "open", "bidopen": "open",
        "h": "high", "high_price": "high", "bidhigh": "high",
        "l": "low", "low_price": "low", "bidlow": "low",
        "c": "close", "close_price": "close", "bidclose": "close",
        "tickvol": "volume", "tick_volume": "volume",
    }
    raw = raw.rename(columns={k: v for k, v in aliases.items() if k in raw.columns and v not in raw.columns})

    ts_col = timestamp_column.strip().lower() if timestamp_column else next((c for c in TS_ALIASES if c in raw.columns), None)
    if not ts_col or ts_col not in raw.columns:
        raise ValueError(f"Timestamp column not found. Available columns: {list(raw.columns)}")
    missing = [c for c in ("open", "high", "low", "close") if c not in raw.columns]
    if missing:
        raise ValueError(f"Missing OHLC columns {missing}. Available columns: {list(raw.columns)}")

    ts = pd.to_datetime(raw.pop(ts_col), errors="coerce", utc=False)
    if ts.isna().any():
        raise ValueError(f"{int(ts.isna().sum())} invalid timestamps.")
    if ts.dt.tz is None:
        if not assume_timezone:
            raise ValueError("Timestamps are timezone-naive; pass --assume-timezone with the true source timezone.")
        ts = ts.dt.tz_localize(assume_timezone, ambiguous="raise", nonexistent="raise")
    raw.index = pd.DatetimeIndex(ts).tz_convert("UTC")
    raw.index.name = "timestamp_utc"
    cols = ["open", "high", "low", "close"]
    if "volume" in raw.columns:
        cols.append("volume")
    if "real_volume" in raw.columns:
        cols.append("real_volume")
    out = raw[cols].apply(pd.to_numeric, errors="coerce").dropna(subset=["open", "high", "low", "close"]).sort_index()
    if out.index.has_duplicates:
        # Identical timestamp+OHLC rows are safe to collapse; conflicting rows fail closed.
        grouped = out.groupby(level=0)
        for ts_key, g in grouped:
            if len(g[["open", "high", "low", "close"]].drop_duplicates()) > 1:
                raise ValueError(f"Conflicting OHLC rows at timestamp {ts_key}; refusing to choose a stream.")
        out = out[~out.index.duplicated(keep="first")]
    invalid = (out["high"] < out[["open", "close", "low"]].max(axis=1)) | (out["low"] > out[["open", "close", "high"]].min(axis=1))
    if invalid.any():
        raise ValueError(f"{int(invalid.sum())} invalid OHLC candles.")
    if len(out) < 100:
        raise ValueError(f"Only {len(out)} usable candles; insufficient for this backtest.")
    return out

def simulate(ledger: pd.DataFrame, bars: pd.DataFrame, spread_pips: float, pip_size: float,
             max_holding_bars: int) -> pd.DataFrame:
    if ledger.empty:
        return pd.DataFrame()
    signals = ledger[ledger.get("decision", pd.Series(index=ledger.index, dtype=str)).isin(["BUY", "SELL"])].copy()
    results = []
    spread = spread_pips * pip_size
    half_spread = spread / 2.0
    for _, s in signals.iterrows():
        direction = str(s["decision"]).upper()
        entry_time = pd.to_datetime(s["reference_entry_time_utc"], utc=True)
        entry_mid = float(s["reference_entry_price"])
        stop = float(s["stop_price"])
        target = float(s["target_price"])
        side = 1.0 if direction == "BUY" else -1.0
        # Pay half-spread on entry and exit.
        entry = entry_mid + half_spread if side > 0 else entry_mid - half_spread
        future = bars.loc[bars.index >= entry_time].head(max_holding_bars)
        if future.empty:
            continue
        exit_price, exit_time, reason = float(future.close.iloc[-1]), future.index[-1], "TIME_EXIT"
        for ts, bar in future.iterrows():
            stop_hit = float(bar.low) <= stop if side > 0 else float(bar.high) >= stop
            target_hit = float(bar.high) >= target if side > 0 else float(bar.low) <= target
            if stop_hit and target_hit:
                exit_price, exit_time, reason = stop, ts, "STOP_AND_TARGET_SAME_BAR_STOP_FIRST"
                break
            if stop_hit:
                exit_price, exit_time, reason = stop, ts, "STOP"
                break
            if target_hit:
                exit_price, exit_time, reason = target, ts, "TARGET"
                break
        exit_fill = exit_price - half_spread if side > 0 else exit_price + half_spread
        initial_risk = abs(entry_mid - stop)
        if initial_risk <= 0:
            continue
        pnl_price = (exit_fill - entry) * side
        r_multiple = pnl_price / initial_risk
        results.append({
            "symbol": s.get("symbol", "EURCAD"), "direction": direction,
            "decision_time_utc": s.get("decision_time_utc"),
            "entry_time_utc": str(entry_time), "entry_price_mid": entry_mid,
            "entry_fill": entry, "stop": stop, "target": target,
            "exit_time_utc": str(exit_time), "exit_fill": exit_fill,
            "exit_reason": reason, "holding_bars": int(future.index.get_loc(exit_time)) + 1,
            "gross_R_before_spread": ((exit_price - entry_mid) * side) / initial_risk,
            "net_R_after_spread": r_multiple,
            "expected_RR": s.get("expected_rr"),
        })
    return pd.DataFrame(results)

def main() -> int:
    ap = argparse.ArgumentParser(description="Backtest actual QuantForge harmonized-model decisions")
    ap.add_argument("--data", required=True, help="EURCAD canonical OHLC Parquet or CSV")
    ap.add_argument("--symbol", default="EURCAD")
    ap.add_argument("--profile", default="standard_intraday",
                    choices=["standard_intraday", "expansion_intraday", "scalping", "swing"])
    ap.add_argument("--timestamp-column")
    ap.add_argument("--assume-timezone")
    ap.add_argument("--spread-pips", type=float, default=0.0,
                    help="Round-turn spread in pips; default 0. Supply a realistic value for net results.")
    ap.add_argument("--pip-size", type=float, default=0.0001)
    ap.add_argument("--max-holding-bars", type=int, default=500)
    ap.add_argument("--output-dir", default="reports/harmonized_backtest_v01")
    args = ap.parse_args()

    bars = load_ohlc(args.data, args.timestamp_column, args.assume_timezone)
    ledger, diagnostics = harmonize(bars, args.symbol, args.profile)
    trades = simulate(ledger, bars, args.spread_pips, args.pip_size, args.max_holding_bars)

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    ledger_path = out / f"{args.symbol}_model_decisions.csv"
    trades_path = out / f"{args.symbol}_backtest_trades.csv"
    summary_path = out / f"{args.symbol}_backtest_summary.json"
    ledger.to_csv(ledger_path, index=False)
    trades.to_csv(trades_path, index=False)

    if trades.empty:
        summary = {
            "symbol": args.symbol, "profile": args.profile,
            "input_candles": len(bars), "model_decisions": len(ledger),
            "executed_backtest_trades": 0,
            "result": "NO_BUY_SELL_DECISIONS_EMITTED",
            "model_diagnostics": _jsonable(diagnostics),
            "note": "No trades were fabricated. Check the model's explicit blocking status; this is not evidence of strategy profitability or failure."
        }
    else:
        r = trades["net_R_after_spread"].astype(float)
        wins, losses = r[r > 0], r[r < 0]
        gross_profit, gross_loss = wins.sum(), abs(losses.sum())
        equity = r.cumsum()
        drawdown = equity - equity.cummax().clip(lower=0)
        summary = {
            "symbol": args.symbol, "profile": args.profile,
            "input_candles": len(bars), "executed_backtest_trades": len(trades),
            "spread_pips_round_turn": args.spread_pips,
            "win_rate": float((r > 0).mean()),
            "profit_factor": float(gross_profit / gross_loss) if gross_loss else None,
            "expectancy_R": float(r.mean()), "total_R": float(r.sum()),
            "max_drawdown_R": float(drawdown.min()),
            "average_win_R": float(wins.mean()) if len(wins) else None,
            "average_loss_R": float(losses.mean()) if len(losses) else None,
            "exit_reasons": trades["exit_reason"].value_counts().to_dict(),
            "model_diagnostics": _jsonable(diagnostics),
        }
    summary_path.write_text(json.dumps(_jsonable(summary), indent=2), encoding="utf-8")
    print(json.dumps(_jsonable(summary), indent=2))
    print(f"\nDecisions: {ledger_path}\nTrades: {trades_path}\nSummary: {summary_path}")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"QUANTFORGE BACKTEST ERROR: {exc}", file=sys.stderr)
        raise
