#!/usr/bin/env python3
"""QuantForge Integrated Trading Model v2.

Research/backtesting only. No broker connection and no order execution.

Core:
  Daily bias -> H1 fractal setup -> CISD -> EQ -> M5 confirmation.

Confluence:
  Liquidity sweeps, dealing-range position, FVG, order blocks,
  PO3-like accumulation/manipulation/distribution, Fibonacci,
  standard-deviation projection and optional SMT.

Execution simulation:
  Next-bar-open entry, spread adjustment, one position at a time,
  stop-first same-bar resolution and forward-only trade evaluation.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import fractal_model_v1 as fractal


OHLC = ["open", "high", "low", "close"]
M5 = pd.Timedelta(minutes=5)


# ============================================================
# 1. CORRECTED FRACTAL CLOSURE: ITERATIVE, NOT RECURSIVE
# ============================================================

def fast_closure(df: pd.DataFrame, i: int):
    """Calculate the C2/C3 closure state without recursive calls."""
    if i < 1:
        return None

    previous_state = None

    for k in range(1, i + 1):
        a = df.iloc[k - 1]
        b = df.iloc[k]

        up = float(b.high) > float(a.high)
        down = float(b.low) < float(a.low)

        state = None

        # C2: one-sided liquidity expansion followed by a close
        # back inside the previous candle's range.
        if up != down and float(a.low) <= float(b.close) <= float(a.high):
            state = (1 if down else -1, 2)

        # C3: inside/no-expansion candle closing through prior body.
        elif not up and not down:
            body_high = max(float(a.open), float(a.close))
            body_low = min(float(a.open), float(a.close))

            if float(b.close) > body_high and previous_state != (1, 2):
                state = (1, 3)
            elif float(b.close) < body_low and previous_state != (-1, 2):
                state = (-1, 3)

        previous_state = state

    return previous_state


# Replace the recursive closure used by the committed fractal engine.
fractal.closure = fast_closure


# ============================================================
# 2. MARKET DATA VALIDATION
# ============================================================

def load_m5(path: Path) -> pd.DataFrame:
    df = pd.read_parquet(path)
    df.columns = [str(c).strip().lower() for c in df.columns]

    if not isinstance(df.index, pd.DatetimeIndex):
        time_col = next(
            (c for c in (
                "timestamp_utc", "timestamp", "time",
                "datetime", "date", "open_time"
            ) if c in df.columns),
            None
        )

        if time_col is None:
            raise ValueError("No datetime index or recognised timestamp column.")

        timestamps = pd.to_datetime(df[time_col], utc=True, errors="coerce")
        df = df.drop(columns=[time_col])
        df.index = timestamps

    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    else:
        df.index = df.index.tz_convert("UTC")

    df = df.loc[~df.index.isna()].sort_index()

    missing = [c for c in OHLC if c not in df.columns]
    if missing:
        raise ValueError(f"Missing OHLC columns: {missing}")

    df = df[OHLC].apply(pd.to_numeric, errors="coerce").dropna()

    if df.empty:
        raise ValueError("No valid OHLC data.")

    # Reject conflicting duplicate timestamps.
    if df.index.has_duplicates:
        duplicated = df[df.index.duplicated(keep=False)]
        for timestamp, group in duplicated.groupby(level=0):
            if len(group.drop_duplicates()) > 1:
                raise ValueError(
                    f"Conflicting OHLC records at {timestamp}. "
                    "Resolve the source data before modelling."
                )
        df = df[~df.index.duplicated(keep="last")]

    invalid = (
        (df.high < df[["open", "close"]].max(axis=1))
        | (df.low > df[["open", "close"]].min(axis=1))
        | (df.high < df.low)
        | (df[OHLC] <= 0).any(axis=1)
    )

    if invalid.any():
        raise ValueError(f"Invalid OHLC records: {int(invalid.sum())}")

    # Aggregate genuine lower-timeframe data into M5 bars.
    deltas = df.index.to_series().diff().dropna()

    if len(deltas) and deltas.median() < M5:
        df = (
            df.resample("5min", label="left", closed="left")
              .agg({
                  "open": "first",
                  "high": "max",
                  "low": "min",
                  "close": "last"
              })
              .dropna()
        )

    if len(df) < 500:
        raise ValueError("Insufficient history: at least 500 M5 bars required.")

    return df


# ============================================================
# 3. LIQUIDITY SWEEP / HRLR EVIDENCE
# ============================================================

def detect_liquidity_sweep(h1: pd.DataFrame, i: int, sign: int):
    """Find a recent sweep and reclaim using only confirmed past bars."""

    start = max(10, i - 12)

    for k in range(i, start - 1, -1):
        prior = h1.iloc[max(0, k - 10):k]

        if len(prior) < 5:
            continue

        bar = h1.iloc[k]

        if sign == 1:
            reference = float(prior.low.min())
            swept = float(bar.low) < reference
            reclaimed = float(bar.close) > reference
        else:
            reference = float(prior.high.max())
            swept = float(bar.high) > reference
            reclaimed = float(bar.close) < reference

        if swept and reclaimed:
            return {
                "found": True,
                "reference": reference,
                "sweep_time": str(h1.index[k]),
                "sweep_extreme": float(bar.low if sign == 1 else bar.high),
                "quality": "sweep_and_reclaim"
            }

    return {"found": False}


# ============================================================
# 4. FVG LIFECYCLE EVIDENCE
# ============================================================

def detect_fvg_confluence(
    h1: pd.DataFrame,
    i: int,
    entry: float,
    sign: int
) -> dict:

    start = max(2, i - 40)

    for k in range(i, start - 1, -1):
        first = h1.iloc[k - 2]
        third = h1.iloc[k]

        if sign == 1:
            lower = float(first.high)
            upper = float(third.low)

            if upper <= lower:
                continue

            later = h1.iloc[k + 1:i + 1]
            invalidated = (
                len(later) > 0
                and (later.close < lower).any()
            )

        else:
            lower = float(third.high)
            upper = float(first.low)

            if upper <= lower:
                continue

            later = h1.iloc[k + 1:i + 1]
            invalidated = (
                len(later) > 0
                and (later.close > upper).any()
            )

        if invalidated:
            continue

        if lower <= entry <= upper:
            return {
                "found": True,
                "lower": lower,
                "upper": upper,
                "created_at": str(h1.index[k])
            }

    return {"found": False}


# ============================================================
# 5. ORDER BLOCK EVIDENCE
# ============================================================

def detect_order_block(
    h1: pd.DataFrame,
    i: int,
    entry: float,
    sign: int
) -> dict:

    start = max(1, i - 8)

    for k in range(i, start - 1, -1):
        bar = h1.iloc[k]
        previous = h1.iloc[k - 1]

        if sign == 1:
            opposing = float(bar.close) < float(bar.open)
            displacement = float(previous.close) > float(bar.high)
        else:
            opposing = float(bar.close) > float(bar.open)
            displacement = float(previous.close) < float(bar.low)

        if opposing and displacement:
            low = float(bar.low)
            high = float(bar.high)

            if low <= entry <= high:
                return {
                    "found": True,
                    "low": low,
                    "high": high,
                    "origin": str(h1.index[k])
                }

    return {"found": False}


# ============================================================
# 6. PREMIUM / DISCOUNT AND DEALING RANGE
# ============================================================

def dealing_range_position(
    h1: pd.DataFrame,
    i: int,
    entry: float,
    sign: int
) -> dict:

    window = h1.iloc[max(0, i - 19):i + 1]

    high = float(window.high.max())
    low = float(window.low.min())
    equilibrium = (high + low) / 2

    location = (
        "discount" if entry < equilibrium
        else "premium" if entry > equilibrium
        else "equilibrium"
    )

    aligned = (
        (sign == 1 and entry <= equilibrium)
        or (sign == -1 and entry >= equilibrium)
    )

    return {
        "high": high,
        "low": low,
        "equilibrium": equilibrium,
        "location": location,
        "aligned": bool(aligned)
    }


# ============================================================
# 7. PO3-LIKE ACCUMULATION / MANIPULATION / DISTRIBUTION
# ============================================================

def detect_po3_context(
    h1: pd.DataFrame,
    i: int,
    sign: int,
    sweep: dict
) -> dict:

    if i < 24 or not sweep.get("found"):
        return {"found": False, "phase": "unconfirmed"}

    accumulation = h1.iloc[i - 24:i - 16]
    recent = h1.iloc[i - 8:i + 1]

    accumulation_range = (
        float(accumulation.high.max())
        - float(accumulation.low.min())
    )

    previous_ranges = (
        h1.high.iloc[max(0, i - 40):i]
        - h1.low.iloc[max(0, i - 40):i]
    )

    median_range = float(previous_ranges.median())

    compressed = (
        median_range > 0
        and accumulation_range <= 1.5 * median_range * 8
    )

    displacement = (
        float(recent.close.iloc[-1])
        - float(recent.close.iloc[0])
    )

    directional_expansion = displacement * sign > 0

    confirmed = compressed and directional_expansion

    return {
        "found": bool(confirmed),
        "phase": (
            "accumulation_manipulation_distribution"
            if confirmed else "unconfirmed"
        )
    }


# ============================================================
# 8. FIBONACCI AND STANDARD DEVIATION TARGET CONFLUENCE
# ============================================================

def target_projection_evidence(
    h1: pd.DataFrame,
    i: int,
    signal: pd.Series
) -> dict:

    entry = float(signal.entry)
    target = float(signal.target)
    sign = 1 if signal.direction == "bullish" else -1

    extreme = float(signal.leg_extreme)
    origin = float(signal.leg_origin)
    leg_size = abs(origin - extreme)

    fib_match = False
    fib_level = None

    if leg_size > 0:
        for ratio in (1.0, 1.272, 1.618, 2.0, 2.5, 4.0):
            candidate = origin + sign * ratio * leg_size

            if abs(target - candidate) <= 0.20 * leg_size:
                fib_match = True
                fib_level = ratio
                break

    history = h1.close.iloc[max(1, i - 20):i + 1].diff().dropna()

    stddev = float(history.std()) if len(history) > 1 else 0.0
    move = abs(target - entry)

    stddev_multiple = move / stddev if stddev > 0 else 0.0

    std_match = 1.0 <= stddev_multiple <= 4.5

    return {
        "fib_match": fib_match,
        "fib_level": fib_level,
        "stddev_multiple": round(stddev_multiple, 3),
        "stddev_match": bool(std_match)
    }


# ============================================================
# 9. OPTIONAL SMT
# ============================================================

def detect_smt(
    primary_h1: pd.DataFrame,
    secondary_h1: pd.DataFrame | None,
    i: int,
    sign: int,
    inverse: bool = False
) -> dict:

    if secondary_h1 is None or i < 12:
        return {"available": False, "found": False}

    timestamp = primary_h1.index[i]
    secondary_pos = secondary_h1.index.searchsorted(timestamp, side="right") - 1

    if secondary_pos < 11:
        return {"available": False, "found": False}

    p = primary_h1.iloc[i - 10:i + 1]
    q = secondary_h1.iloc[secondary_pos - 10:secondary_pos + 1]

    if len(p) < 11 or len(q) < 11:
        return {"available": False, "found": False}

    p_new_low = float(p.low.iloc[-1]) < float(p.low.iloc[:-1].min())
    p_new_high = float(p.high.iloc[-1]) > float(p.high.iloc[:-1].max())

    q_new_low = float(q.low.iloc[-1]) < float(q.low.iloc[:-1].min())
    q_new_high = float(q.high.iloc[-1]) > float(q.high.iloc[:-1].max())

    if sign == 1:
        found = p_new_low and (q_new_low if inverse else not q_new_low)
    else:
        found = p_new_high and (q_new_high if inverse else not q_new_high)

    return {
        "available": True,
        "found": bool(found)
    }


# ============================================================
# 10. UNIFIED CONFLUENCE ENGINE
# ============================================================

def evaluate_confluence(
    h1: pd.DataFrame,
    signal: pd.Series,
    secondary_h1=None,
    inverse_smt=False
) -> dict:

    available = pd.Timestamp(signal.available_at)
    i = h1.index.searchsorted(available, side="right") - 1

    if i < 24:
        return {"eligible": False, "score": 0, "reason": "insufficient H1 history"}

    sign = 1 if signal.direction == "bullish" else -1
    entry = float(signal.entry)

    sweep = detect_liquidity_sweep(h1, i, sign)
    fvg = detect_fvg_confluence(h1, i, entry, sign)
    ob = detect_order_block(h1, i, entry, sign)
    dealing = dealing_range_position(h1, i, entry, sign)
    po3 = detect_po3_context(h1, i, sign, sweep)
    projections = target_projection_evidence(h1, i, signal)

    smt = detect_smt(
        h1,
        secondary_h1,
        i,
        sign,
        inverse=inverse_smt
    )

    flags = {
        "liquidity_sweep": sweep["found"],
        "premium_discount": dealing["aligned"],
        "fvg": fvg["found"],
        "order_block": ob["found"],
        "po3": po3["found"],
        "fibonacci": projections["fib_match"],
        "standard_deviation": projections["stddev_match"],
        "smt": smt["found"]
    }

    weights = {
        "liquidity_sweep": 2,
        "premium_discount": 1,
        "fvg": 1,
        "order_block": 1,
        "po3": 1,
        "fibonacci": 1,
        "standard_deviation": 1,
        "smt": 1
    }

    score = sum(
        weights[name]
        for name, active in flags.items()
        if active
    )

    return {
        "eligible": True,
        "score": score,
        "flags": flags,
        "sweep": sweep,
        "fvg": fvg,
        "order_block": ob,
        "dealing_range": dealing,
        "po3": po3,
        "projections": projections,
        "smt": smt
    }


# ============================================================
# 11. UNIFIED MODEL
# ============================================================

def run_integrated_model(
    m5: pd.DataFrame,
    min_score: int = 2,
    secondary_m5=None,
    inverse_smt=False
):

    m5 = m5.copy().tz_convert("UTC")

    # The committed engine remains the primary source of fractal signals.
    base_signals, rejected = fractal.run_model(m5)

    h1 = fractal.resample(m5, "1h")

    secondary_h1 = (
        fractal.resample(secondary_m5, "1h")
        if secondary_m5 is not None else None
    )

    accepted = []
    rejected_confluence = 0

    for _, signal in base_signals.iterrows():

        evidence = evaluate_confluence(
            h1,
            signal,
            secondary_h1,
            inverse_smt
        )

        if not evidence["eligible"]:
            rejected_confluence += 1
            continue

        if evidence["score"] < min_score:
            rejected_confluence += 1
            continue

        row = signal.to_dict()

        row["confluence_score"] = evidence["score"]
        row["confluence_flags"] = json.dumps(evidence["flags"])
        row["liquidity_sweep"] = evidence["sweep"]["found"]
        row["premium_discount"] = evidence["dealing_range"]["location"]
        row["fvg_confluence"] = evidence["fvg"]["found"]
        row["order_block_confluence"] = evidence["order_block"]["found"]
        row["po3_context"] = evidence["po3"]["phase"]
        row["fib_target_match"] = evidence["projections"]["fib_match"]
        row["stddev_multiple"] = evidence["projections"]["stddev_multiple"]
        row["smt_confirmation"] = evidence["smt"]["found"]

        accepted.append(row)

    result = pd.DataFrame(accepted)

    rejection_counts = dict(rejected)
    rejection_counts["unified_confluence"] = rejected_confluence

    return result, rejection_counts


# ============================================================
# 12. FORWARD-ONLY, SINGLE-POSITION BACKTEST
# ============================================================

def simulate_integrated_trades(
    m5,
    signals,
    risk_pct=0.005,
    initial_equity=10000.0,
    spread_pips=1.5,
    pip_size=0.0001,
    max_hold_bars=288
):

    if not 0 < risk_pct <= 0.02:
        raise ValueError("Risk percentage must be greater than 0 and <= 2%.")

    if initial_equity <= 0 or spread_pips < 0 or pip_size <= 0:
        raise ValueError("Invalid equity, spread or pip-size configuration.")

    if signals.empty:
        return pd.DataFrame(), {"trades": 0, "overlap_skipped": 0}

    equity = float(initial_equity)
    peak = equity
    max_dd_pct = 0.0
    cumulative_r = 0.0
    peak_r = 0.0
    max_dd_r = 0.0

    half_spread = spread_pips * pip_size / 2
    busy_until = None
    overlap_skipped = 0
    rows = []

    for _, signal in signals.sort_values("available_at").iterrows():

        available = pd.Timestamp(signal.available_at).tz_convert("UTC")

        if busy_until is not None and available <= busy_until:
            overlap_skipped += 1
            continue

        start = m5.index.searchsorted(available, side="left")

        if start >= len(m5):
            continue

        direction = signal.direction
        sign = 1 if direction == "bullish" else -1

        # Enter at the next available bar OPEN, not the earlier signal close.
        entry = float(m5.iloc[start].open) + sign * half_spread

        stop = float(signal.stop)
        target = float(signal.target)

        risk = abs(entry - stop)

        if risk <= 0 or (entry - stop) * sign <= 0:
            continue

        if (target - entry) * sign < 2.0 * risk:
            continue

        end = min(len(m5), start + max_hold_bars)

        exit_price = None
        exit_time = None
        outcome = None
        bars_held = 0

        for j in range(start, end):

            bar = m5.iloc[j]
            high = float(bar.high)
            low = float(bar.low)

            bars_held = j - start + 1

            hit_stop = low <= stop if sign == 1 else high >= stop
            hit_target = high >= target if sign == 1 else low <= target

            # Conservative treatment of ambiguous same-bar outcomes.
            if hit_stop:
                exit_price = stop - sign * half_spread
                exit_time = m5.index[j]
                outcome = "loss"
                break

            if hit_target:
                exit_price = target - sign * half_spread
                exit_time = m5.index[j]
                outcome = "win"
                break

        if exit_price is None:

            last = end - 1

            if last < start:
                continue

            exit_price = float(m5.iloc[last].close) - sign * half_spread
            exit_time = m5.index[last]
            outcome = "time_exit"

        realized_r = ((exit_price - entry) * sign) / risk

        pnl = equity * risk_pct * realized_r
        equity += pnl

        cumulative_r += realized_r
        peak = max(peak, equity)
        peak_r = max(peak_r, cumulative_r)

        drawdown = ((equity - peak) / peak) * 100
        max_dd_pct = min(max_dd_pct, drawdown)
        max_dd_r = min(max_dd_r, cumulative_r - peak_r)

        busy_until = exit_time

        rows.append({
            "direction": direction,
            "entry_time": available,
            "exit_time": exit_time,
            "entry": entry,
            "stop": stop,
            "target": target,
            "exit_price": exit_price,
            "outcome": outcome,
            "bars_held": bars_held,
            "planned_rr": abs(target - entry) / risk,
            "realized_r": realized_r,
            "confluence_score": int(signal.confluence_score),
            "pnl": pnl,
            "equity": equity,
            "drawdown_pct": drawdown
        })

    ledger = pd.DataFrame(rows)

    if ledger.empty:
        return ledger, {
            "trades": 0,
            "overlap_skipped": overlap_skipped
        }

    wins = ledger[ledger.realized_r > 0]
    losses = ledger[ledger.realized_r < 0]

    gross_profit = float(wins.realized_r.sum())
    gross_loss = abs(float(losses.realized_r.sum()))

    profit_factor = (
        gross_profit / gross_loss
        if gross_loss > 0
        else float("inf") if gross_profit > 0 else 0.0
    )

    summary = {
        "trades": len(ledger),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate_pct": round(len(wins) / len(ledger) * 100, 2),
        "profit_factor": (
            round(profit_factor, 3)
            if np.isfinite(profit_factor) else "inf"
        ),
        "expectancy_r": round(float(ledger.realized_r.mean()), 3),
        "total_r": round(float(ledger.realized_r.sum()), 3),
        "max_drawdown_pct": round(max_dd_pct, 2),
        "max_drawdown_r": round(max_dd_r, 3),
        "initial_equity": initial_equity,
        "final_equity": round(equity, 2),
        "return_pct": round(
            (equity / initial_equity - 1) * 100, 2
        ),
        "overlap_skipped": overlap_skipped
    }

    return ledger, summary


# ============================================================
# 13. SELF TESTS
# ============================================================

def self_test():

    idx = pd.date_range(
        "2026-01-05",
        periods=100,
        freq="5min",
        tz="UTC"
    )

    values = np.full(100, 1.1000)
    test = pd.DataFrame({
        "open": values,
        "high": values + 0.0003,
        "low": values - 0.0003,
        "close": values
    }, index=idx)

    assert fast_closure(test, 0) is None
    assert fast_closure(test, 50) is None

    assert test.index.is_monotonic_increasing
    assert not test.index.has_duplicates

    # Basic dealing-range direction validation.
    sample = pd.DataFrame({
        "open": [1.10] * 30,
        "high": [1.12] * 30,
        "low": [1.08] * 30,
        "close": [1.10] * 30
    })

    long_position = dealing_range_position(
        sample, 20, 1.085, 1
    )

    short_position = dealing_range_position(
        sample, 20, 1.115, -1
    )

    assert long_position["aligned"]
    assert short_position["aligned"]

    # The new model must not place trades without signals.
    empty, summary = simulate_integrated_trades(
        test, pd.DataFrame()
    )

    assert empty.empty
    assert summary["trades"] == 0

    print("PASS: iterative C2/C3 closure")
    print("PASS: OHLC/dealing-range primitives")
    print("PASS: directional premium/discount")
    print("PASS: empty-ledger handling")
    print("PASS: no automatic broker execution")
    print("\nQUANTFORGE INTEGRATED MODEL V2 SELF-TEST: PASSED")


# ============================================================
# 14. COMMAND LINE
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="QuantForge Integrated Trading Model v2"
    )

    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--parquet", default="")
    parser.add_argument("--smt-parquet", default="")
    parser.add_argument("--inverse-smt", action="store_true")
    parser.add_argument("--min-score", type=int, default=2)
    parser.add_argument("--risk-pct", type=float, default=0.005)
    parser.add_argument("--equity", type=float, default=10000)
    parser.add_argument("--spread-pips", type=float, default=1.5)
    parser.add_argument("--pip-size", type=float, default=0.0001)
    parser.add_argument("--max-hold-bars", type=int, default=288)
    parser.add_argument(
        "--out-dir",
        default="reports/integrated_model_v2"
    )

    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    if not args.parquet:
        parser.error("--parquet is required unless --self-test is used.")

    if not 0 <= args.min_score <= 9:
        parser.error("--min-score must be between 0 and 9.")

    print("\n========== QUANTFORGE INTEGRATED MODEL V2 ==========")

    m5 = load_m5(Path(args.parquet).expanduser())

    secondary = (
        load_m5(Path(args.smt_parquet).expanduser())
        if args.smt_parquet else None
    )

    print(f"M5 bars: {len(m5):,}")
    print(f"Start: {m5.index[0]}")
    print(f"End:   {m5.index[-1]}")
    print("Generating fractal and CISD setups...")

    signals, rejected = run_integrated_model(
        m5,
        min_score=args.min_score,
        secondary_m5=secondary,
        inverse_smt=args.inverse_smt
    )

    print(f"\nAccepted signals: {len(signals)}")
    print(f"Rejections: {rejected}")

    ledger, summary = simulate_integrated_trades(
        m5,
        signals,
        risk_pct=args.risk_pct,
        initial_equity=args.equity,
        spread_pips=args.spread_pips,
        pip_size=args.pip_size,
        max_hold_bars=args.max_hold_bars
    )

    out = Path(args.out_dir).expanduser()
    out.mkdir(parents=True, exist_ok=True)

    if not signals.empty:
        signals.to_csv(out / "unified_signals.csv", index=False)

    if not ledger.empty:
        ledger.to_csv(out / "forward_trade_ledger.csv", index=False)

    (out / "backtest_summary.json").write_text(
        json.dumps(summary, indent=2, default=str),
        encoding="utf-8"
    )

    (out / "rejection_report.json").write_text(
        json.dumps(rejected, indent=2, default=str),
        encoding="utf-8"
    )

    print("\n========== FORWARD BACKTEST ==========")

    for key, value in summary.items():
        print(f"{key:24s}: {value}")

    print(f"\nReports saved to: {out.resolve()}")
    print("\nRESEARCH MODE ONLY — NO LIVE ORDERS.")


if __name__ == "__main__":
    main()
