from __future__ import annotations

import argparse
import inspect
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from cascade_engine import PROFILES, CascadeBundle, load_cascade_bundle  # noqa: E402
from structure_rules import StructureConfig, evaluate_structure  # noqa: E402
import fractal_model_v1 as fm  # noqa: E402
import backtest_unified_v1 as bu  # noqa: E402


def pip_size_for_symbol(symbol: str) -> float:
    return 0.01 if symbol.upper().endswith("JPY") else 0.0001


def default_stop_buffer(symbol: str) -> float:
    return 0.01 if symbol.upper().endswith("JPY") else 0.0001


def _direction_sign(direction: str) -> int:
    d = direction.lower()
    if d in {"bullish", "long", "buy", "up"}:
        return 1
    if d in {"bearish", "short", "sell", "down"}:
        return -1
    return 0



def _closed_pos_asof(df: pd.DataFrame, ts: pd.Timestamp, tf: str) -> int:
    if df.empty:
        return -1
    offset = pd.tseries.frequencies.to_offset(tf)
    return int((df.index + offset).searchsorted(ts, side="right")) - 1


def _bias_at_ts(bias_df: pd.DataFrame, ts: pd.Timestamp, tf: str = "1D") -> int:
    offset = pd.tseries.frequencies.to_offset(tf)
    prior = bias_df[bias_df.index + offset <= ts]
    if prior.empty:
        return 0
    row = prior.iloc[-1]
    delta = float(row["close"]) - float(row["open"])
    if delta > 0:
        return 1
    if delta < 0:
        return -1
    return 0


def _mid_context_score(
    mid_df: pd.DataFrame,
    mid_cisd: list[dict[str, Any]],
    ts: pd.Timestamp,
    sign: int,
    lookback_bars: int = 12,
) -> tuple[bool, float, int]:
    """Return (has_context, confidence_score, mid_cisd_hits_in_window)."""
    if mid_df.empty or sign == 0:
        return False, 0.0, 0
    pos = _closed_pos_asof(mid_df, ts, "1h")
    if pos < 1:
        return False, 0.0, 0

    lo = max(0, pos - lookback_bars)
    window = mid_df.iloc[lo : pos + 1]
    mid_eq = 0.5 * (float(window["high"].max()) + float(window["low"].min()))
    last_close = float(window["close"].iloc[-1])
    eq_aligned = (last_close >= mid_eq) if sign > 0 else (last_close <= mid_eq)

    target_dir = "bullish" if sign > 0 else "bearish"
    cisd_hits = sum(
        1
        for e in mid_cisd
        if e.get("direction") == target_dir and lo <= int(e.get("i", -1)) <= pos
    )

    score = 0.4 + (0.35 if eq_aligned else 0.0) + min(0.25, 0.125 * cisd_hits)
    return True, round(score, 3), cisd_hits


def extract_cascade_signals(
    bundle: CascadeBundle,
    require_bias_alignment: bool = True,
    require_mid_cisd: bool = False,
    mid_lookback_bars: int = 12,
    stop_buffer: float | None = None,
    structure_cfg: StructureConfig | None = None,
) -> tuple[pd.DataFrame, dict[str, int]]:
    entry_df = bundle.entry_df
    if entry_df.empty:
        return pd.DataFrame(), {"empty_entry_df": 1}

    buf = default_stop_buffer(bundle.symbol) if stop_buffer is None else float(stop_buffer)
    pip = pip_size_for_symbol(bundle.symbol)
    min_rr = float(bundle.profile.min_rr)

    rejected = {
        "bias_mismatch": 0,
        "no_mid_context": 0,
        "no_mid_cisd": 0,
        "structure_filter": 0,
        "invalid_geometry": 0,
        "no_min_rr_target": 0,
    }
    scfg = structure_cfg or StructureConfig()
    rows: list[dict[str, Any]] = []

    highs = entry_df["high"].to_numpy(dtype=float)
    lows = entry_df["low"].to_numpy(dtype=float)
    closes = entry_df["close"].to_numpy(dtype=float)

    for ev in bundle.entry_cisd:
        idx = int(ev.get("i", -1))
        if idx < 4 or idx >= len(entry_df):
            continue
        direction = str(ev.get("direction", "")).lower()
        sign = _direction_sign(direction)
        if sign == 0:
            continue

        ts = entry_df.index[idx]
        bias_sign = _bias_at_ts(bundle.bias_df, ts, "1D")
        if require_bias_alignment and bias_sign != sign:
            rejected["bias_mismatch"] += 1
            continue

        has_ctx, conf, mid_hits = _mid_context_score(
            bundle.mid_df, bundle.mid_cisd, ts, sign, lookback_bars=mid_lookback_bars
        )
        if not has_ctx:
            rejected["no_mid_context"] += 1
            continue
        if require_mid_cisd and mid_hits == 0:
            rejected["no_mid_cisd"] += 1
            continue
        s_eval = evaluate_structure(bundle.mid_df, entry_df, ts, idx, direction, scfg)
        if not s_eval.get("valid", False):
            rejected["structure_filter"] += 1
            continue

        entry = float(ev.get("confirming_close", closes[idx]))
        win_lo = max(0, idx - 4)
        extreme = float(lows[win_lo : idx + 1].min()) if sign > 0 else float(highs[win_lo : idx + 1].max())
        stop = extreme - sign * buf
        risk = abs(entry - stop)
        if risk <= 1e-9:
            rejected["invalid_geometry"] += 1
            continue

        # Candidate targets: structural swing extensions + min_rr anchor
        look_slice = highs[max(0, idx - 40) : idx] if sign > 0 else lows[max(0, idx - 40) : idx]
        candidates: list[float] = []
        if len(look_slice) > 0:
            ext_move = float(look_slice.max() - entry) if sign > 0 else float(entry - look_slice.min())
            if ext_move > 0:
                candidates.append(entry + sign * ext_move)
                candidates.append(entry + sign * 0.618 * ext_move)
        candidates.append(entry + sign * min_rr * risk)

        pick_fn = getattr(fm, "pick_target", None)
        if callable(pick_fn):
            target = pick_fn(sign, entry, stop, candidates, min_rr=min_rr)
        else:
            good = [t for t in candidates if (t - entry) * sign >= min_rr * risk - 1e-9]
            target = min(good, key=lambda t: abs(t - entry)) if good else None

        if target is None:
            rejected["no_min_rr_target"] += 1
            continue

        planned_rr = abs(float(target) - entry) / risk
        rows.append(
            {
                "symbol": bundle.symbol,
                "profile": bundle.profile.name,
                "entry_time": ts.isoformat(),
                "entry_idx": idx,
                "direction": direction,
                "entry": entry,
                "stop": float(stop),
                "target": float(target),
                "risk_pips": round(risk / pip, 2),
                "planned_rr": round(planned_rr, 3),
                "confidence": conf,
                "mid_cisd_hits": mid_hits,
                "bias_aligned": int(bias_sign == sign),
                "closure_type": s_eval.get("closure_type", "neutral"),
                "ideal_formation": int(bool(s_eval.get("ideal_formation", False))),
                "protected_swing": int(bool(s_eval.get("protected_swing", False))),
                "wick_ratio": s_eval.get("wick_ratio", 0.0),
            }
        )

    return pd.DataFrame(rows), rejected


def simulate_cascade_ledger(
    entry_df: pd.DataFrame,
    signals_df: pd.DataFrame,
    symbol: str,
    spread_pips: float,
    max_hold_bars: int,
    risk_pct: float,
    equity: float,
) -> pd.DataFrame:
    if signals_df.empty:
        return pd.DataFrame()

    # Try backtest_unified_v1.simulate_trades if signature matches
    sim_fn = getattr(bu, "simulate_trades", None)
    if callable(sim_fn):
        try:
            sig = inspect.signature(sim_fn)
            if {"m5", "signals"}.issubset(sig.parameters):
                kw: dict[str, Any] = {"m5": entry_df, "signals": signals_df}
                for k, v in (
                    ("spread_pips", spread_pips),
                    ("max_hold_bars", max_hold_bars),
                    ("risk_pct", risk_pct),
                    ("equity", equity),
                    ("symbol", symbol),
                ):
                    if k in sig.parameters:
                        kw[k] = v
                res = sim_fn(**kw)
                if isinstance(res, pd.DataFrame):
                    return res
                if isinstance(res, dict) and isinstance(res.get("trades"), pd.DataFrame):
                    return res["trades"]
        except Exception:
            pass

    # Deterministic fallback bar-walk simulator (no live execution)
    pip = pip_size_for_symbol(symbol)
    spread_px = spread_pips * pip
    highs = entry_df["high"].to_numpy(dtype=float)
    lows = entry_df["low"].to_numpy(dtype=float)
    eq = float(equity)
    fixed_eq = float(equity)
    out: list[dict[str, Any]] = []

    for i, row in signals_df.reset_index(drop=True).iterrows():
        idx = int(row["entry_idx"])
        sign = _direction_sign(str(row["direction"]))
        entry = float(row["entry"]) + (0.5 * spread_px if sign > 0 else -0.5 * spread_px)
        stop = float(row["stop"])
        target = float(row["target"])
        risk = abs(entry - stop)
        if risk <= 1e-9:
            continue

        end_idx = min(len(entry_df) - 1, idx + int(max_hold_bars))
        outcome = "time_exit"
        exit_px = float(entry_df["close"].iloc[end_idx])
        bars_held = end_idx - idx

        for j in range(idx + 1, end_idx + 1):
            h = highs[j] - (0.5 * spread_px if sign < 0 else 0.0)
            l = lows[j] + (0.5 * spread_px if sign > 0 else 0.0)
            if sign > 0:
                if l <= stop:
                    outcome, exit_px, bars_held = "loss", stop, j - idx
                    break
                if h >= target:
                    outcome, exit_px, bars_held = "win", target, j - idx
                    break
            else:
                if h >= stop:
                    outcome, exit_px, bars_held = "loss", stop, j - idx
                    break
                if l <= target:
                    outcome, exit_px, bars_held = "win", target, j - idx
                    break

        realized_r = ((exit_px - entry) * sign) / risk
        pnl = eq * risk_pct * realized_r
        fixed_pnl = float(equity) * risk_pct * realized_r
        eq = max(0.0, eq + pnl)
        fixed_eq += fixed_pnl
        out.append(
            {
                "trade_no": i + 1,
                "profile": row["profile"],
                "direction": row["direction"],
                "entry_time": row["entry_time"],
                "bars_held": bars_held,
                "outcome": outcome,
                "realized_r": round(realized_r, 3),
                "pnl": round(pnl, 2),
                "equity_after": round(eq, 2),
                "fixed_equity_after": round(fixed_eq, 2),
            }
        )
    return pd.DataFrame(out)


def summarize_ledger(ledger: pd.DataFrame, equity: float) -> dict[str, Any]:
    if ledger.empty or "realized_r" not in ledger.columns:
        return {"trades": 0, "win_rate_pct": 0.0, "total_r": 0.0, "max_dd_r": 0.0, "end_equity": equity}
    r = pd.to_numeric(ledger["realized_r"], errors="coerce").dropna()
    if r.empty:
        return {"trades": 0, "win_rate_pct": 0.0, "total_r": 0.0, "max_dd_r": 0.0, "end_equity": equity}
    cum = r.cumsum()
    dd_r = float((cum - cum.cummax()).min())
    end_eq = float(ledger["equity_after"].iloc[-1]) if "equity_after" in ledger.columns else equity
    return {
        "trades": int(len(r)),
        "win_rate_pct": round(float((r > 0).mean() * 100.0), 1),
        "total_r": round(float(r.sum()), 3),
        "max_dd_r": round(dd_r, 3),
        "end_equity": round(end_eq, 2),
    }



def compute_stress_metrics(ledger: pd.DataFrame, equity: float, days_span: float = 90.0) -> dict[str, Any]:
    base = summarize_ledger(ledger, equity)
    if ledger.empty or "realized_r" not in ledger.columns:
        return {**base, "expectancy_r": 0.0, "profit_factor": 0.0, "trades_per_day": 0.0, "oos_total_r": 0.0, "boot_p_le_0_pct": 100.0}

    r = pd.to_numeric(ledger["realized_r"], errors="coerce").dropna().to_numpy(dtype=float)
    if len(r) == 0:
        return {**base, "expectancy_r": 0.0, "profit_factor": 0.0, "trades_per_day": 0.0, "oos_total_r": 0.0, "boot_p_le_0_pct": 100.0}

    gross_win = float(r[r > 0].sum())
    gross_loss = float(abs(r[r < 0].sum()))
    pf = round(gross_win / gross_loss, 3) if gross_loss > 0 else (999.0 if gross_win > 0 else 0.0)

    split = max(1, int(len(r) * 0.7))
    oos_r = float(r[split:].sum()) if split < len(r) else float(r[-1])

    rng = np.random.default_rng(42)
    n_boot = 2000 if len(r) > 3000 else 5000
    boot_sums = np.array([rng.choice(r, size=len(r), replace=True).sum() for _ in range(n_boot)])

    return {
        **base,
        "expectancy_r": round(float(r.mean()), 4),
        "profit_factor": pf,
        "trades_per_day": round(float(len(r)) / max(1.0, days_span), 2),
        "oos_total_r": round(oos_r, 3),
        "boot_p_le_0_pct": round(float((boot_sums <= 0).mean() * 100.0), 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Run & stress-test QuantForge cascade profiles")
    ap.add_argument("--parquet", required=True)
    ap.add_argument("--symbol", default=None)
    ap.add_argument("--profiles", nargs="+", default=["standard_intraday", "expansion_intraday"])
    ap.add_argument("--spreads", nargs="+", type=float, default=[1.5, 2.5, 4.0])
    ap.add_argument("--max-hold-bars", type=int, default=288)
    ap.add_argument("--risk-pct", type=float, default=0.01)
    ap.add_argument("--equity", type=float, default=10000.0)
    ap.add_argument("--ab-mid-cisd", action="store_true", help="Compare require_mid_cisd=False vs True")
    ap.add_argument("--require-ideal-formation", action="store_true")
    ap.add_argument("--allow-neutral-closure", action="store_true")
    ap.add_argument("--max-wick-ratio", type=float, default=0.65)
    ap.add_argument("--tag", default="drive_rules")
    ap.add_argument("--out-dir", default="reports/cascade_stress")
    args = ap.parse_args()

    parquet_path = Path(args.parquet).expanduser()
    symbol = (args.symbol or parquet_path.stem.replace("_M1", "")).upper()
    out_root = REPO_ROOT / args.out_dir / symbol
    out_root.mkdir(parents=True, exist_ok=True)

    summary_rows: list[dict[str, Any]] = []
    modes = [False, True] if args.ab_mid_cisd else [False]

    for prof in args.profiles:
        if prof not in PROFILES:
            print(f"[SKIP] unknown profile: {prof}")
            continue
        try:
            bundle = load_cascade_bundle(parquet_path, profile_name=prof, symbol=symbol)
        except Exception as exc:
            print(f"[SKIP] {prof}: {exc}")
            continue

        for req_mid in modes:
            signals, rejected = extract_cascade_signals(
                bundle,
                require_bias_alignment=True,
                require_mid_cisd=req_mid,
                structure_cfg=StructureConfig(
                    require_ideal_formation=args.require_ideal_formation,
                    require_c2_or_c3_closure=not args.allow_neutral_closure,
                    max_wick_to_range=args.max_wick_ratio,
                ),
            )
            sig_path = out_root / f"{prof}_midcisd_{int(req_mid)}_signals.csv"
            signals.to_csv(sig_path, index=False)

            for sp in args.spreads:
                ledger = simulate_cascade_ledger(
                    bundle.entry_df,
                    signals,
                    symbol=symbol,
                    spread_pips=sp,
                    max_hold_bars=args.max_hold_bars,
                    risk_pct=args.risk_pct,
                    equity=args.equity,
                )
                csv_path = out_root / f"{args.tag}_{prof}_midcisd_{int(req_mid)}_sp{sp}.csv"
                ledger.to_csv(csv_path, index=False)
                span_days = max(1.0, (bundle.entry_df.index[-1] - bundle.entry_df.index[0]).total_seconds() / 86400.0) if len(bundle.entry_df) > 1 else 90.0
                metrics = compute_stress_metrics(ledger, args.equity, days_span=span_days)
                rec = {
                    "symbol": symbol,
                    "profile": prof,
                    "require_mid_cisd": req_mid,
                    "spread_pips": sp,
                    "signals": int(len(signals)),
                    **metrics,
                    "rejected": rejected,
                }
                summary_rows.append(rec)
                print(json.dumps(rec, default=str))

    # Bootstrap on baseline (first profile, mid_cisd=False, first spread)
    if summary_rows:
        first = summary_rows[0]
        base_csv = out_root / f"{first['profile']}_midcisd_0_sp{first['spread_pips']}.csv"
        if base_csv.exists():
            df_r = pd.read_csv(base_csv)
            if "realized_r" in df_r.columns and len(df_r) >= 2:
                r = pd.to_numeric(df_r["realized_r"], errors="coerce").dropna().to_numpy()
                rng = np.random.default_rng(42)
                boot_sums = np.array([rng.choice(r, size=len(r), replace=True).sum() for _ in range(10_000)])
                print(
                    f"[BOOTSTRAP {symbol} {first['profile']}] n={len(r)} "
                    f"P(R<=0)={(boot_sums<=0).mean()*100:.2f}% "
                    f"p05/p50/p95={np.percentile(boot_sums,[5,50,95]).round(3)}"
                )

    (out_root / "summary.json").write_text(json.dumps(summary_rows, indent=2, default=str))


if __name__ == "__main__":
    main()
