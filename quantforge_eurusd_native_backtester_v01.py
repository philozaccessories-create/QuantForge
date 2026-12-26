#!/usr/bin/env python3
"""
QuantForge native-pipeline chronological backtester (research only).

IMPORTANT:
- This runs the CURRENT quantforge_decision_pipeline_v2.py interface:
  H1 structure / M5 entry, with D1 and W1 context.
- It does NOT pretend that the current hard-coded pipeline supports the
  four proposed profiles (W1/D1/H4, D1/H4/M15, H4/M15/M1, H1/M15/M1).
  Those require a profile-aware decision-pipeline revision first.
- Uses only completed candles at each decision time; enters at the next M5 open.
- Uses normalized sizing inputs only to pass the pipeline's Section 7 gate.
  They are NOT broker contract specifications and are never used for P&L.
- No broker connection or order execution.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import traceback
from collections import Counter
from pathlib import Path
from datetime import time, timezone, datetime

import numpy as np
import pandas as pd

NY = "America/New_York"
PIP = 0.0001
REQUIRED = ["open", "high", "low", "close"]


def log(message: str) -> None:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}", flush=True)


def load_parquet(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Market data file not found: {path}")
    df = pd.read_parquet(path)
    df.columns = [str(c).strip().lower() for c in df.columns]
    if not isinstance(df.index, pd.DatetimeIndex):
        timestamp_col = next(
            (c for c in ("timestamp_utc", "timestamp", "time", "datetime", "date")
             if c in df.columns), None
        )
        if timestamp_col is None:
            raise ValueError(f"{path}: expected a DatetimeIndex or timestamp column")
        idx = pd.to_datetime(df.pop(timestamp_col), utc=True, errors="coerce")
        df.index = pd.DatetimeIndex(idx, name="timestamp_utc")
    if df.index.tz is None:
        raise ValueError(f"{path}: timestamps must be timezone-aware")
    df.index = df.index.tz_convert("UTC")
    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f"{path}: missing OHLC columns: {sorted(missing)}")
    df = df[REQUIRED].apply(pd.to_numeric, errors="coerce").sort_index()
    if df.index.has_duplicates or not df.index.is_monotonic_increasing:
        raise ValueError(f"{path}: duplicate or unsorted timestamps")
    if df[REQUIRED].isna().any().any():
        raise ValueError(f"{path}: missing/non-numeric OHLC values")
    bad = (
        (df.high < df.low) | (df.high < df.open) | (df.high < df.close)
        | (df.low > df.open) | (df.low > df.close)
    )
    if bad.any():
        raise ValueError(f"{path}: {int(bad.sum())} invalid OHLC rows")
    if len(df) < 100:
        raise ValueError(f"{path}: only {len(df)} rows; at least 100 required")
    df.index.name = "timestamp_utc"
    return df


def validate_bars(df: pd.DataFrame, name: str) -> pd.DataFrame:
    if not isinstance(df.index, pd.DatetimeIndex) or df.index.tz is None:
        raise ValueError(f"{name}: timezone-aware DatetimeIndex required")
    if df.index.has_duplicates or not df.index.is_monotonic_increasing:
        raise ValueError(f"{name}: duplicate or unsorted timestamps")
    return df


def resample_from_project(m1_or_m5: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    # Reuse QuantForge's New York 17:00 FX rollover implementation.
    import price_delivery_engine as delivery
    return validate_bars(
        delivery.resample_trading_bars(m1_or_m5, timeframe),
        f"resampled {timeframe}",
    )


def completed_htf(frame: pd.DataFrame, now: pd.Timestamp, tf: str) -> pd.DataFrame:
    """Keep only HTF bars whose interval has ended by `now`."""
    if frame.empty:
        return frame
    idx = frame.index
    if tf == "1h":
        close_at = idx + pd.Timedelta(hours=1)
    elif tf == "1D":
        local = idx.tz_convert(NY)
        close_at = (local + pd.DateOffset(days=1)).tz_convert("UTC")
    elif tf == "1W":
        local = idx.tz_convert(NY)
        close_at = (local + pd.DateOffset(weeks=1)).tz_convert("UTC")
    else:
        raise ValueError(f"Unsupported completion timeframe: {tf}")
    return frame.loc[close_at <= now]


def session_name(ts: pd.Timestamp) -> str:
    local = ts.tz_convert(NY)
    t = local.time()
    if time(2, 0) <= t < time(5, 0):
        return "LONDON"
    if time(8, 0) <= t < time(11, 0):
        return "NEW_YORK_AM"
    if time(13, 0) <= t < time(16, 0):
        return "NEW_YORK_PM"
    return "OTHER"


def resolve_exit(direction: str, stop: float, target: float,
                 future: pd.DataFrame, max_hold_bars: int):
    """Conservative intrabar rule: if stop and target both hit, assume stop."""
    window = future.iloc[:max_hold_bars]
    for ts, bar in window.iterrows():
        if direction == "BUY":
            stop_hit = float(bar.low) <= stop
            target_hit = float(bar.high) >= target
        else:
            stop_hit = float(bar.high) >= stop
            target_hit = float(bar.low) <= target
        if stop_hit and target_hit:
            return ts, stop, "STOP_AND_TARGET_SAME_BAR_STOP_FIRST"
        if stop_hit:
            return ts, stop, "STOP"
        if target_hit:
            return ts, target, "TARGET"
    if window.empty:
        return None, None, "NO_FUTURE_BARS"
    last = window.iloc[-1]
    return window.index[-1], float(last.close), "TIME_EXIT"


def calc_metrics(trades: pd.DataFrame, risk_fraction: float) -> dict:
    if trades.empty:
        return {
            "trade_count": 0, "win_rate_pct": None, "expectancy_r": None,
            "profit_factor": None, "max_drawdown_pct": None,
            "average_winner_r": None, "average_loser_r": None,
        }
    r = trades["net_r"].astype(float)
    wins, losses = r[r > 0], r[r < 0]
    eq = [1.0]
    for value in r:
        eq.append(eq[-1] * (1.0 + risk_fraction * float(value)))
    curve = np.asarray(eq, dtype=float)
    peaks = np.maximum.accumulate(curve)
    dd = (curve / peaks) - 1.0
    gross_wins = float(wins.sum())
    gross_losses = float(abs(losses.sum()))
    return {
        "trade_count": int(len(trades)),
        "wins": int((r > 0).sum()),
        "losses": int((r < 0).sum()),
        "breakeven": int((r == 0).sum()),
        "win_rate_pct": round(float((r > 0).mean() * 100), 4),
        "expectancy_r": round(float(r.mean()), 6),
        "profit_factor": (
            round(gross_wins / gross_losses, 6) if gross_losses > 0 else None
        ),
        "average_winner_r": round(float(wins.mean()), 6) if len(wins) else None,
        "average_loser_r": round(float(losses.mean()), 6) if len(losses) else None,
        "largest_winner_r": round(float(wins.max()), 6) if len(wins) else None,
        "largest_loser_r": round(float(losses.min()), 6) if len(losses) else None,
        "max_drawdown_pct": round(float(abs(dd.min()) * 100), 6),
        "ending_equity_multiple": round(float(curve[-1]), 6),
        "average_hold_minutes": round(float(trades.hold_minutes.mean()), 3),
        "median_hold_minutes": round(float(trades.hold_minutes.median()), 3),
        "gross_expectancy_r": round(float(trades.gross_r.mean()), 6),
    }


def grouped_results(trades: pd.DataFrame, column: str) -> list[dict]:
    if trades.empty:
        return []
    out = []
    for key, group in trades.groupby(column, dropna=False):
        r = group.net_r.astype(float)
        out.append({
            column: str(key),
            "trades": int(len(group)),
            "wins": int((r > 0).sum()),
            "losses": int((r < 0).sum()),
            "win_rate_pct": round(float((r > 0).mean() * 100), 3),
            "average_r": round(float(r.mean()), 5),
            "total_r": round(float(r.sum()), 5),
        })
    return sorted(out, key=lambda x: x["trades"], reverse=True)


def run(args) -> Path:
    project = Path(args.project_root).expanduser().resolve()
    if not project.is_dir():
        raise FileNotFoundError(f"QuantForge root not found: {project}")
    sys.path.insert(0, str(project))

    pipeline = __import__("quantforge_decision_pipeline_v2")
    if not hasattr(pipeline, "run_pipeline"):
        raise RuntimeError("quantforge_decision_pipeline_v2.run_pipeline not found")

    data_root = Path(args.data_dir).expanduser().resolve()
    m5 = load_parquet(data_root / "m5.parquet")
    h1 = load_parquet(data_root / "h1.parquet")
    # Derive D1/W1 using the repository's own FX rollover convention.
    d1 = resample_from_project(m5, "1D")
    w1 = resample_from_project(m5, "1W")

    # Verify the pipeline's actual native contract before spending time.
    import inspect
    sig = inspect.signature(pipeline.run_pipeline)
    expected = {"m5", "h1", "d1", "w1"}
    if not expected.issubset(set(sig.parameters)):
        raise RuntimeError(
            f"Pipeline API changed. Expected parameters {sorted(expected)}; got {sig}"
        )

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    report = project / "reports" / f"eurusd_native_pipeline_backtest_{stamp}"
    report.mkdir(parents=True, exist_ok=True)

    # Normalized values solely satisfy the engine's Section 7 sizing gate.
    # No resulting units are used in performance calculations.
    normalized_equity = 100_000.0
    normalized_value_per_price_unit = 1.0

    spread_cost = args.spread_pips * PIP
    commission_cost = args.commission_pips * PIP
    slippage_cost = 2.0 * args.slippage_pips * PIP
    round_trip_cost = spread_cost + commission_cost + slippage_cost

    log(f"M5={len(m5):,}; H1={len(h1):,}; D1={len(d1):,}; W1={len(w1):,}")
    log(f"Coverage: {m5.index.min()} -> {m5.index.max()}")
    log(f"Evaluation every {args.step} M5 bars; max hold={args.max_hold_bars} bars")
    log("Running native pipeline H1 -> M5 with D1/W1 context (not the four profiles).")

    records = []
    rejections = Counter()
    i = max(args.warmup_bars, 1)
    next_allowed_index = i
    calls = 0
    total = len(m5)

    while i < total - 1:
        if i < next_allowed_index:
            i += 1
            continue

        decision_time = m5.index[i]
        # All market bars passed to the model end BEFORE the execution bar.
        m5_hist = m5.iloc[:i]
        # The last M5 candle is usable only after its five-minute interval ends.
        m5_hist = m5_hist.loc[
            (m5_hist.index + pd.Timedelta(minutes=5)) <= decision_time
        ]
        h1_hist = completed_htf(h1, decision_time, "1h")
        d1_hist = completed_htf(d1, decision_time, "1D")
        w1_hist = completed_htf(w1, decision_time, "1W")

        if min(len(m5_hist), len(h1_hist), len(d1_hist), len(w1_hist)) < 2:
            i += args.step
            continue

        try:
            result = pipeline.run_pipeline(
                m5=m5_hist,
                h1=h1_hist,
                d1=d1_hist,
                w1=w1_hist,
                account_equity=normalized_equity,
                value_per_price_unit=normalized_value_per_price_unit,
                risk_fraction=args.risk_fraction,
                minimum_rr=args.minimum_rr,
            )
            calls += 1
        except Exception as exc:
            raise RuntimeError(
                f"Pipeline failed at decision time {decision_time}: "
                f"{type(exc).__name__}: {exc}"
            ) from exc

        decision = str(result.get("decision", "WAIT")).upper()
        if decision not in ("BUY", "SELL"):
            for reason in result.get("rejection_reasons", []) or ["WAIT_WITHOUT_REASON"]:
                rejections[str(reason)] += 1
            i += args.step
            continue

        plan = result.get("risk_plan") or {}
        required_plan = ("entry_price", "stop_price", "target_price")
        if not all(k in plan and plan[k] is not None for k in required_plan):
            rejections["BUY_SELL_WITHOUT_COMPLETE_RISK_PLAN"] += 1
            i += args.step
            continue

        # Enter on the next M5 candle open, never on the signal candle close.
        fill_bar = m5.iloc[i]
        raw_entry = float(fill_bar.open)
        stop = float(plan["stop_price"])
        target = float(plan["target_price"])
        if decision == "BUY" and not (stop < raw_entry < target):
            rejections["INVALID_LONG_GEOMETRY_AT_NEXT_OPEN"] += 1
            i += args.step
            continue
        if decision == "SELL" and not (target < raw_entry < stop):
            rejections["INVALID_SHORT_GEOMETRY_AT_NEXT_OPEN"] += 1
            i += args.step
            continue

        risk_distance = abs(raw_entry - stop)
        if risk_distance <= 0:
            rejections["ZERO_RISK_DISTANCE"] += 1
            i += args.step
            continue

        exit_time, exit_price, exit_reason = resolve_exit(
            decision, stop, target, m5.iloc[i:], args.max_hold_bars
        )
        if exit_time is None:
            i += args.step
            continue

        if decision == "BUY":
            gross_r = (float(exit_price) - raw_entry) / risk_distance
        else:
            gross_r = (raw_entry - float(exit_price)) / risk_distance
        net_r = gross_r - (round_trip_cost / risk_distance)

        # Exit timestamp is the opening time of the exit candle; conservatively
        # count the full five-minute candle as elapsed holding time.
        hold_minutes = max(
            0.0, (exit_time - m5.index[i]).total_seconds() / 60.0
        ) + 5.0
        local = decision_time.tz_convert(NY)
        evidence = result.get("evidence") or {}
        records.append({
            "profile": "CURRENT_NATIVE_H1_M5",
            "decision_time_utc": decision_time.isoformat(),
            "entry_time_utc": m5.index[i].isoformat(),
            "exit_time_utc": exit_time.isoformat(),
            "direction": decision,
            "entry_price_next_open": raw_entry,
            "planned_entry_price": float(plan["entry_price"]),
            "stop_price": stop,
            "target_price": target,
            "exit_price": float(exit_price),
            "exit_reason": exit_reason,
            "risk_distance": risk_distance,
            "gross_r": gross_r,
            "estimated_round_trip_cost_price": round_trip_cost,
            "net_r": net_r,
            "hold_minutes": hold_minutes,
            "session": session_name(decision_time),
            "ny_hour": int(local.hour),
            "weekday": local.day_name(),
            "price_phase": evidence.get("price_phase"),
            "daily_bias": evidence.get("daily_bias"),
            "premium_discount": evidence.get("premium_discount"),
            "po3_direction": evidence.get("po3_direction"),
            "expected_rr_at_signal": plan.get("expected_rr"),
            "source_trace": "|".join(plan.get("source_trace", [])),
        })

        # One position at a time. Resume only after the exit candle.
        exit_pos = m5.index.get_indexer([exit_time])[0]
        next_allowed_index = max(i + 1, exit_pos + 1)
        i = next_allowed_index

        if calls and calls % 100 == 0:
            log(f"Pipeline evaluations={calls:,}; completed trades={len(records):,}; "
                f"bar={i:,}/{total:,}")

    trades = pd.DataFrame(records)
    trades_path = report / "trades.csv"
    trades.to_csv(trades_path, index=False)

    metrics = calc_metrics(trades, args.risk_fraction)
    metrics.update({
        "symbol": "EURUSD",
        "data_start_utc": m5.index.min().isoformat(),
        "data_end_utc": m5.index.max().isoformat(),
        "m5_rows": len(m5),
        "h1_rows": len(h1),
        "d1_rows": len(d1),
        "w1_rows": len(w1),
        "pipeline_evaluations": calls,
        "risk_fraction_per_trade": args.risk_fraction,
        "minimum_rr": args.minimum_rr,
        "spread_pips_assumption": args.spread_pips,
        "commission_pips_round_trip_assumption": args.commission_pips,
        "slippage_pips_per_side_assumption": args.slippage_pips,
        "normalized_risk_gate_inputs_only": {
            "account_equity": normalized_equity,
            "value_per_price_unit": normalized_value_per_price_unit,
            "used_for_backtest_pnl": False,
        },
        "execution_enabled": False,
        "status": "RESEARCH_ONLY_NOT_VALIDATED",
        "scope": "CURRENT_NATIVE_H1_M5_PIPELINE_ONLY",
        "warning": (
            "This is not the four-profile backtest. The current pipeline is "
            "hard-coded to H1/M5 and its matching H1/M5 liquidity/confirmation "
            "logic. Do not interpret this result as Swing, Intraday Expansion, "
            "Short Intraday, or Scalping performance."
        ),
    })
    (report / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    by_session = grouped_results(trades, "session") if not trades.empty else []
    by_hour = grouped_results(trades, "ny_hour") if not trades.empty else []
    by_weekday = grouped_results(trades, "weekday") if not trades.empty else []
    (report / "time_analysis.json").write_text(json.dumps({
        "by_session": by_session,
        "by_new_york_hour": by_hour,
        "by_weekday": by_weekday,
    }, indent=2), encoding="utf-8")
    (report / "rejection_analysis.json").write_text(json.dumps(
        rejections.most_common(), indent=2
    ), encoding="utf-8")

    summary = [
        "QUANTFORGE EURUSD NATIVE PIPELINE BACKTEST",
        "=" * 54,
        f"Status: {metrics['status']}",
        f"Scope: {metrics['scope']}",
        f"Pipeline evaluations: {calls:,}",
        f"Trades: {metrics['trade_count']}",
        f"Win rate: {metrics.get('win_rate_pct')}",
        f"Expectancy (net R): {metrics.get('expectancy_r')}",
        f"Profit factor: {metrics.get('profit_factor')}",
        f"Max drawdown: {metrics.get('max_drawdown_pct')}%",
        f"Average winner (R): {metrics.get('average_winner_r')}",
        f"Average loser (R): {metrics.get('average_loser_r')}",
        f"Average hold (minutes): {metrics.get('average_hold_minutes')}",
        "",
        "IMPORTANT: CURRENT NATIVE H1/M5 PIPELINE ONLY.",
        "This does not represent the four proposed timeframe profiles.",
        f"Reports: {report}",
    ]
    (report / "SUMMARY.txt").write_text("\n".join(summary), encoding="utf-8")
    log("Backtest complete.")
    log(f"Trades: {metrics['trade_count']} | win rate: {metrics.get('win_rate_pct')}% | "
        f"expectancy: {metrics.get('expectancy_r')}R")
    log(f"Reports written to: {report}")
    return report


def self_test():
    idx = pd.date_range("2026-01-01", periods=5, freq="5min", tz="UTC")
    sample = pd.DataFrame({
        "open": [1.0] * 5, "high": [1.002] * 5,
        "low": [0.998] * 5, "close": [1.0] * 5,
    }, index=idx)
    ts, px, reason = resolve_exit("BUY", 0.999, 1.001, sample, 5)
    assert px == 0.999 and reason == "STOP_AND_TARGET_SAME_BAR_STOP_FIRST"
    m = calc_metrics(pd.DataFrame({
        "net_r": [1.0, -1.0], "gross_r": [1.0, -1.0],
        "hold_minutes": [5.0, 10.0],
    }), 0.01)
    assert m["trade_count"] == 2 and m["win_rate_pct"] == 50.0
    print("PASS: conservative same-bar exit")
    print("PASS: R-multiple metrics")
    print("PASS: self-test complete")


def main():
    p = argparse.ArgumentParser(description="QuantForge EURUSD native H1/M5 backtester")
    p.add_argument("--project-root", default=str(Path.home() / "QuantForge"))
    p.add_argument("--data-dir", default=str(Path.home() / "trading_bot/data/parquet/EURUSD"))
    p.add_argument("--risk-fraction", type=float, default=0.01)
    p.add_argument("--minimum-rr", type=float, default=2.0)
    p.add_argument("--spread-pips", type=float, default=0.0,
                   help="Explicit full round-trip spread assumption in pips; 0 means gross-only spread assumption.")
    p.add_argument("--commission-pips", type=float, default=0.0,
                   help="Explicit round-trip commission equivalent in pips.")
    p.add_argument("--slippage-pips", type=float, default=0.0,
                   help="Explicit adverse slippage assumption per side in pips.")
    p.add_argument("--step", type=int, default=1,
                   help="Evaluate every N M5 bars. 1 is full 5-minute evaluation.")
    p.add_argument("--warmup-bars", type=int, default=500)
    p.add_argument("--max-hold-bars", type=int, default=288)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()

    if args.self_test:
        self_test()
        return
    if not (0 < args.risk_fraction <= 0.02):
        p.error("--risk-fraction must be > 0 and <= 0.02")
    if args.minimum_rr < 2.0:
        p.error("--minimum-rr cannot be below 2.0")
    if args.step < 1 or args.warmup_bars < 100 or args.max_hold_bars < 1:
        p.error("--step/max-hold must be positive and warmup-bars >= 100")
    if min(args.spread_pips, args.commission_pips, args.slippage_pips) < 0:
        p.error("Cost assumptions cannot be negative")
    try:
        run(args)
    except Exception as exc:
        log(f"FAILED: {type(exc).__name__}: {exc}")
        traceback.print_exc()
        raise SystemExit(1)


if __name__ == "__main__":
    main()
