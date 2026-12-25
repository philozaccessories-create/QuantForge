#!/usr/bin/env python3
"""Real cross-engine unification for QuantForge.

Keeps the corrective CISD / Candle 3 / EQ / projection-anchor rules from
apply_quantforge_v1.py and routes existing repo concept engines through one
typed stage contract.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import importlib
import inspect
from pathlib import Path
import sys
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent
SRC_ROOT = REPO_ROOT / "src"
for p in (REPO_ROOT, SRC_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cisd_core import find_cisd  # noqa: E402
from fractal_model_v1 import COLS, M5, closure, resample, run_model, swings  # noqa: E402


@dataclass
class StageResult:
    stage: str
    module: str
    status: str  # "ok" | "skipped" | "error"
    callable_used: str | None = None
    summary: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


@dataclass
class UnifiedModelOutput:
    signals: pd.DataFrame
    rejected: dict[str, int]
    cisd_h1_count: int
    cisd_m5_count: int
    stages: list[StageResult]


def _try_import(mod_name: str) -> tuple[Any | None, str | None]:
    try:
        return importlib.import_module(mod_name), None
    except Exception as exc:  # noqa: BLE001
        return None, f"{type(exc).__name__}: {exc}"


def _call_first_compatible(mod: Any, names: list[str], df: pd.DataFrame) -> tuple[str | None, Any, str | None]:
    last_err = None
    for name in names:
        fn = getattr(mod, name, None)
        if not callable(fn):
            continue
        sig = inspect.signature(fn)
        params = [
            p for p in sig.parameters.values()
            if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
        ]
        required = [p for p in params if p.default is inspect.Parameter.empty]
        try:
            if len(required) == 0:
                return name, fn(), None
            if len(required) == 1:
                return name, fn(df), None
            # Try passing df + common optional defaults if signature asks for more
            kwargs: dict[str, Any] = {}
            for p in params[1:]:
                if p.default is not inspect.Parameter.empty:
                    continue
                if p.name in ("timeframe", "tf"):
                    kwargs[p.name] = "1h"
                elif p.name in ("direction", "side"):
                    kwargs[p.name] = "bullish"
                elif p.name in ("symbol", "pair"):
                    kwargs[p.name] = "EURCAD"
            return name, fn(df, **kwargs), None
        except Exception as exc:  # noqa: BLE001
            last_err = f"{name}: {type(exc).__name__}: {exc}"
    return None, None, last_err or "no compatible entrypoint"


def _summarize_obj(obj: Any) -> dict[str, Any]:
    if obj is None:
        return {"type": "None"}
    if isinstance(obj, pd.DataFrame):
        return {"type": "DataFrame", "rows": len(obj), "cols": list(obj.columns)}
    if isinstance(obj, dict):
        return {"type": "dict", "keys": list(obj.keys())[:10]}
    if isinstance(obj, (list, tuple)):
        return {"type": "sequence", "len": len(obj)}
    return {"type": type(obj).__name__}


def run_stage(stage: str, mod_name: str, candidates: list[str], df: pd.DataFrame) -> StageResult:
    mod, err = _try_import(mod_name)
    if mod is None:
        return StageResult(stage=stage, module=mod_name, status="error", error=err)
    used, out, call_err = _call_first_compatible(mod, candidates, df)
    if used is None:
        return StageResult(stage=stage, module=mod_name, status="skipped", error=call_err)
    return StageResult(
        stage=stage,
        module=mod_name,
        status="ok",
        callable_used=used,
        summary=_summarize_obj(out),
    )


def load_parquet_m5(path: Path) -> pd.DataFrame:
    df = pd.read_parquet(path)
    df.columns = [str(c).strip().lower() for c in df.columns]
    if not isinstance(df.index, pd.DatetimeIndex):
        for col in ("timestamp_utc", "time", "datetime", "date", "open_time"):
            if col in df.columns:
                df = df.drop(columns=[col]).set_index(pd.to_datetime(df[col], utc=True, errors="coerce"))
                break
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    else:
        df.index = df.index.tz_convert("UTC")
    df = df[~df.index.isna()].sort_index()
    df = df[~df.index.duplicated(keep="last")][COLS].astype(float).dropna()
    deltas = df.index.to_series().diff().dropna()
    if len(deltas) and deltas.median() < M5:
        df = (
            df.resample("5min", label="left", closed="left")
            .agg({"open": "first", "high": "max", "low": "min", "close": "last"})
            .dropna()
        )
    return df


def run_cross_engine(m5: pd.DataFrame, stop_buffer: float = 0.0001) -> UnifiedModelOutput:
    m5_utc = m5.tz_convert("UTC")
    hourly = resample(m5_utc, "1h")
    cisd_h1 = find_cisd(hourly)
    cisd_m5 = find_cisd(m5_utc)

    # Core corrective v1 signal runner (CISD + C2/C3 + EQ + leg projections)
    signals, rejected = run_model(m5_utc, stop_buffer=stop_buffer)

    # Attach repo engines as unified stages (no external filters added)
    stage_specs = [
        ("structure", "fractal_architecture", ["detect_fractal_closures"], hourly),
        ("structure", "quantforge.features.protected_swing_engine_v04", ["detect_protected_swings", "run"], hourly),
        ("structure", "quantforge.features.multi_timeframe_structure_engine_v03", ["analyze_mtf_structure", "run"], hourly),
        ("liquidity", "liquidity_dealing_range_engine", ["build_dealing_range", "analyze_liquidity"], hourly),
        ("delivery", "price_delivery_engine", ["analyze_price_delivery", "run"], hourly),
        ("fvg_poi", "quantforge.features.fvg_lifecycle_engine_v01", ["track_fvg_lifecycle", "run"], hourly),
        ("fvg_poi", "quantforge.features.fvg_poi_engine_v02", ["detect_fvg_pois", "run"], hourly),
        ("context", "quantforge.market_context.po3_engine_v01", ["detect_po3_phases", "run"], hourly),
        ("confluence", "quantforge.confluence.section6_integrated_engine_v02", ["evaluate_confluence", "run"], hourly),
        ("entries", "quantforge.entries.section9_integrated_engine", ["generate_entries", "run"], m5_utc),
        ("targets", "quantforge.targets.fibonacci_projection_v01", ["compute_projections", "run"], hourly),
        ("targets", "quantforge.targets.standard_deviation_projection_v01", ["compute_projections", "run"], hourly),
        ("risk", "quantforge.risk.section7_integrated_engine", ["project_manipulation_leg", "run"], hourly),
        ("risk", "quantforge.risk.adaptive_risk_engine_v02", ["compute_adaptive_risk", "run"], hourly),
        ("backtest", "quantforge.backtesting.execution_cost_model_v01", ["apply_costs", "run"], signals),
        ("backtest", "quantforge.backtesting.trade_ledger_v01", ["build_ledger", "run"], signals),
    ]

    stages = [
        run_stage(stage, mod, names, frame)
        for stage, mod, names, frame in stage_specs
    ]

    # Verify core primitives are active even if optional stage signatures differ
    _ = swings(hourly)
    _ = closure(hourly, max(1, len(hourly) - 1))

    return UnifiedModelOutput(
        signals=signals,
        rejected=dict(rejected),
        cisd_h1_count=len(cisd_h1),
        cisd_m5_count=len(cisd_m5),
        stages=stages,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", required=True, help="Path to local EURCAD Parquet")
    ap.add_argument("--stop-buffer", type=float, default=0.0001)
    ap.add_argument("--out-csv", default="")
    args = ap.parse_args()

    m5 = load_parquet_m5(Path(args.parquet).expanduser())
    out = run_cross_engine(m5, stop_buffer=args.stop_buffer)

    print(f"Bars(M5)={len(m5)}  CISD_H1={out.cisd_h1_count}  CISD_M5={out.cisd_m5_count}")
    print(f"Signals={len(out.signals)}  Rejected={out.rejected}")
    for s in out.stages:
        print(f"  [{s.stage:10s}] {s.status:7s} {s.module} fn={s.callable_used} info={s.summary or s.error}")

    if args.out_csv and not out.signals.empty:
        out_path = Path(args.out_csv).expanduser()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out.signals.to_csv(out_path, index=False)
        print(f"Saved signals: {out_path}")


if __name__ == "__main__":
    main()
