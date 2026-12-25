#!/usr/bin/env python3
"""Forward-bar backtest for QuantForge standalone unified signals.

Simulates strictly forward from `available_at` with conservative same-bar
stop-first tie-breaking. Computes trade ledger, win rate, profit factor,
expectancy, total R, equity curve, and max drawdown.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from unified_cross_engine import load_parquet_m5, run_cross_engine


def simulate_trades(
    m5: pd.DataFrame,
    signals: pd.DataFrame,
    risk_pct: float = 0.01,
    initial_equity: float = 10_000.0,
    spread_pips: float = 0.0,
    pip_size: float = 0.0001,
    max_hold_bars: int = 288,  # 24 hours on M5
) -> tuple[pd.DataFrame, dict]:
    if signals.empty:
        return pd.DataFrame(), {"trades": 0}

    half_spread = 0.5 * spread_pips * pip_size
    equity = initial_equity
    peak = initial_equity
    max_dd_pct = 0.0
    max_dd_r = 0.0
    cum_r = 0.0
    peak_r = 0.0
    rows = []

    for idx, sig in signals.sort_values("available_at").reset_index(drop=True).iterrows():
        direction = sig["direction"]
        sign = 1 if direction == "bullish" else -1
        avail = pd.Timestamp(sig["available_at"]).tz_convert("UTC")

        raw_entry = float(sig["entry"])
        stop = float(sig["stop"])
        target = float(sig["target"])
        entry = raw_entry + sign * half_spread
        risk = abs(entry - stop)
        if risk <= 0:
            continue

        start_pos = m5.index.searchsorted(avail, side="left")
        end_pos = min(len(m5), start_pos + max_hold_bars)

        exit_time = None
        exit_price = None
        outcome = "open"
        bars_held = 0

        for j in range(start_pos, end_pos):
            bar = m5.iloc[j]
            bars_held = j - start_pos + 1
            hi, lo = float(bar.high), float(bar.low)

            hit_stop = (lo <= stop) if sign == 1 else (hi >= stop)
            hit_tp = (hi >= target) if sign == 1 else (lo <= target)

            # Conservative tie-break: if both touch on the same M5 bar, count SL first.
            if hit_stop:
                exit_time = m5.index[j]
                exit_price = stop - sign * half_spread
                outcome = "loss"
                break
            if hit_tp:
                exit_time = m5.index[j]
                exit_price = target - sign * half_spread
                outcome = "win"
                break

        if exit_time is None:
            if end_pos > start_pos:
                last_j = end_pos - 1
                exit_time = m5.index[last_j]
                exit_price = float(m5.iloc[last_j].close) - sign * half_spread
                outcome = "time_exit"
            else:
                exit_time = avail
                exit_price = entry
                outcome = "no_data"

        pnl_r = ((exit_price - entry) * sign) / risk
        pnl_usd = equity * risk_pct * pnl_r
        equity += pnl_usd
        cum_r += pnl_r

        peak = max(peak, equity)
        dd_pct = ((equity - peak) / peak) * 100.0 if peak > 0 else 0.0
        max_dd_pct = min(max_dd_pct, dd_pct)

        peak_r = max(peak_r, cum_r)
        max_dd_r = min(max_dd_r, cum_r - peak_r)

        rows.append({
            "trade_no": idx + 1,
            "direction": direction,
            "closure": sig.get("closure", ""),
            "entry_time": avail,
            "exit_time": exit_time,
            "bars_held_m5": bars_held,
            "entry": round(entry, 6),
            "stop": round(stop, 6),
            "target": round(target, 6),
            "exit_price": round(exit_price, 6),
            "outcome": outcome,
            "planned_rr": round(float(sig["rr"]), 2),
            "realized_r": round(pnl_r, 3),
            "cum_r": round(cum_r, 3),
            "pnl_usd": round(pnl_usd, 2),
            "equity_usd": round(equity, 2),
            "dd_pct": round(dd_pct, 2),
        })

    ledger = pd.DataFrame(rows)
    if ledger.empty:
        return ledger, {"trades": 0}

    wins = ledger[ledger["realized_r"] > 0]
    losses = ledger[ledger["realized_r"] < 0]
    gross_win = float(wins["realized_r"].sum())
    gross_loss = abs(float(losses["realized_r"].sum()))
    pf = gross_win / gross_loss if gross_loss > 0 else float("inf") if gross_win > 0 else 0.0

    summary = {
        "trades": len(ledger),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate_pct": round((len(wins) / len(ledger)) * 100.0, 2),
        "profit_factor": round(pf, 3) if pf != float("inf") else "inf",
        "expectancy_r": round(float(ledger["realized_r"].mean()), 3),
        "total_r": round(float(ledger["realized_r"].sum()), 3),
        "avg_win_r": round(float(wins["realized_r"].mean()), 3) if len(wins) else 0.0,
        "avg_loss_r": round(float(losses["realized_r"].mean()), 3) if len(losses) else 0.0,
        "max_dd_r": round(max_dd_r, 3),
        "max_dd_pct": round(max_dd_pct, 2),
        "start_equity": round(initial_equity, 2),
        "end_equity": round(equity, 2),
        "return_pct": round(((equity - initial_equity) / initial_equity) * 100.0, 2),
    }
    return ledger, summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", required=True)
    ap.add_argument("--risk-pct", type=float, default=0.01)
    ap.add_argument("--equity", type=float, default=10_000.0)
    ap.add_argument("--spread-pips", type=float, default=1.5)
    ap.add_argument("--max-hold-bars", type=int, default=288)
    ap.add_argument("--out-csv", default="reports/backtesting/eurcad_unified_trades.csv")
    args = ap.parse_args()

    m5 = load_parquet_m5(Path(args.parquet).expanduser())
    res = run_cross_engine(m5, stop_buffer=0.0001)
    ledger, summary = simulate_trades(
        m5=m5,
        signals=res.signals,
        risk_pct=args.risk_pct,
        initial_equity=args.equity,
        spread_pips=args.spread_pips,
        max_hold_bars=args.max_hold_bars,
    )

    print("=== BACKTEST SUMMARY ===")
    for k, v in summary.items():
        print(f"  {k:16s}: {v}")
    print(f"  {'rejected':16s}: {res.rejected}")

    if not ledger.empty:
        print("\n=== TRADE LEDGER ===")
        print(ledger.to_string(index=False))
        out = Path(args.out_csv).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        ledger.to_csv(out, index=False)
        print(f"\nSaved trade ledger: {out}")


if __name__ == "__main__":
    main()
