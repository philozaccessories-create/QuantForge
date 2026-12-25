#!/usr/bin/env python3
"""Full QuantForge trading-concept inventory + corrective v1 unified model runner.

Uses ONLY concepts present in the QuantForge repository and the corrective
CISD / Candle 3 / EQ / projection-anchor rules from apply_quantforge_v1.py.
"""
from __future__ import annotations

import argparse
import ast
import importlib
import json
from pathlib import Path
import sys
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent
SRC_ROOT = REPO_ROOT / "src"
for p in (REPO_ROOT, SRC_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

CONCEPT_MODULES: dict[str, list[str]] = {
    "cisd_and_closures": [
        "cisd_core.py",
        "fractal_architecture.py",
        "market_structure_engine.py",
        "market_structure_confirmation_engine.py",
        "src/quantforge/features/protected_swing_engine_v04.py",
        "src/quantforge/features/multi_timeframe_structure_engine_v03.py",
        "src/quantforge/features/structure_hierarchy_engine_v02.py",
        "src/quantforge/features/structure_primitives_engine_v01.py",
    ],
    "liquidity_and_dealing_ranges": [
        "liquidity_dealing_range_engine.py",
        "liquidity_dealing_range_engine_pre_hrlr_ob_fix.py",
        "price_delivery_engine.py",
        "price_delivery_hardening.py",
        "quantforge_integrated_pd_array_engine.py",
    ],
    "fvg_and_poi": [
        "src/quantforge/features/fvg_lifecycle_engine_v01.py",
        "src/quantforge/features/fvg_poi_engine_v02.py",
        "src/quantforge/features/behaviour_transition_engine_v01.py",
        "src/quantforge/features/behaviour_validation_engine_v02.py",
        "src/quantforge/features/market_behaviour_engine_v01.py",
    ],
    "context_and_po3": [
        "src/quantforge/market_context/po3_engine_v01.py",
        "src/quantforge/profiles/section8_integrated_engine.py",
    ],
    "smt_and_strength": [
        "src/quantforge/confluence/smt_engine_v01.py",
        "src/quantforge/confluence/relative_strength_engine_v01.py",
        "src/quantforge/selection/currency_strength_engine_v01.py",
        "src/quantforge/confluence/section6_integrated_engine_v02.py",
    ],
    "entries_and_projections": [
        "fractal_model_v1.py",
        "src/quantforge/entries/section9_integrated_engine.py",
        "src/quantforge/targets/fibonacci_projection_v01.py",
        "src/quantforge/targets/standard_deviation_projection_v01.py",
    ],
    "risk_and_backtesting": [
        "src/quantforge/risk/section7_integrated_engine.py",
        "src/quantforge/risk/adaptive_risk_engine_v02.py",
        "src/quantforge/risk/account_rules_validation_v01.py",
        "src/quantforge/backtesting/execution_cost_model_v01.py",
        "src/quantforge/backtesting/trade_ledger_v01.py",
        "src/quantforge/backtesting/ledger_risk_replay_v01.py",
        "src/quantforge/backtesting/performance_metrics_engine_v01.py",
        "src/quantforge/backtesting/backtest_risk_adapter_v01.py",
        "src/quantforge/backtesting/backtest_reporting_pipeline_v01.py",
        "src/quantforge/strategies/price_action_backtest_v02.py",
    ],
}

SPEC_AND_CONFIG_PATHS: list[str] = [
    "config/ttrades/model_v01.yaml",
    "config/risk/prop_firm_template.json",
    "configs/source_registry_v01.json",
    "configs/source_rules_v01.json",
    "docs/ttrades/MASTER_MODEL_BLUEPRINT.md",
    "docs/source_model_spec_v01.md",
    "trading-model-development/02_extracted_knowledge/TTRADES_MASTER_CONCEPT_INDEX_v01.md",
    "trading-model-development/03_mathematical_framework/DEFINITIONS.md",
    "trading-model-development/03_mathematical_framework/FORMULAS.md",
    "trading-model-development/03_mathematical_framework/PARAMETER_REGISTRY.csv",
    "trading-model-development/03_specifications/S1_WILLIAMS/README.md",
    "trading-model-development/03_specifications/S2_LIQUIDITY_SWEEP/README.md",
    "trading-model-development/03_specifications/S3_MMXM/README.md",
    "trading-model-development/03_specifications/S4_FVG_RETEST/README.md",
]


def extract_symbols(py_path: Path) -> dict[str, list[str]]:
    tree = ast.parse(py_path.read_text(encoding="utf-8", errors="replace"))
    classes = [n.name for n in tree.body if isinstance(n, ast.ClassDef)]
    funcs = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    return {"classes": classes, "functions": funcs}


def build_inventory(repo_root: Path = REPO_ROOT) -> dict[str, Any]:
    buckets: dict[str, list[dict[str, Any]]] = {}
    for bucket, rel_paths in CONCEPT_MODULES.items():
        entries = []
        for rel in rel_paths:
            p = repo_root / rel
            exists = p.exists()
            entry: dict[str, Any] = {
                "path": rel,
                "exists": exists,
                "size_bytes": p.stat().st_size if exists else 0,
            }
            if exists:
                entry.update(extract_symbols(p))
            entries.append(entry)
        buckets[bucket] = entries

    specs = [
        {
            "path": rel,
            "exists": (repo_root / rel).exists(),
            "size_bytes": (repo_root / rel).stat().st_size if (repo_root / rel).exists() else 0,
        }
        for rel in SPEC_AND_CONFIG_PATHS
    ]

    return {
        "repo_root": str(repo_root),
        "concept_buckets": buckets,
        "specs_and_configs": specs,
    }


def _module_name_from_path(rel: str) -> str:
    mod = rel[:-3].replace("/", ".")
    if mod.startswith("src."):
        mod = mod[4:]
    return mod


def load_available_engines(inventory: dict[str, Any]) -> dict[str, Any]:
    loaded: dict[str, Any] = {}
    for bucket, entries in inventory["concept_buckets"].items():
        loaded[bucket] = {}
        for item in entries:
            if not item["exists"]:
                continue
            mod_name = _module_name_from_path(item["path"])
            try:
                loaded[bucket][mod_name] = importlib.import_module(mod_name)
            except Exception as exc:  # noqa: BLE001
                loaded[bucket][mod_name] = f"IMPORT_ERROR: {type(exc).__name__}: {exc}"
    return loaded


def run_unified_model(
    m5: pd.DataFrame,
    stop_buffer: float = 0.0001,
    include_inventory: bool = True,
) -> dict[str, Any]:
    from fractal_model_v1 import run_model

    signals, rejected = run_model(m5, stop_buffer=stop_buffer)
    inventory = build_inventory() if include_inventory else None
    engines = load_available_engines(inventory) if inventory else {}

    imported_ok = sum(
        1
        for mods in engines.values()
        for obj in mods.values()
        if not isinstance(obj, str)
    )
    imported_err = {
        f"{bucket}.{mod}": obj
        for bucket, mods in engines.items()
        for mod, obj in mods.items()
        if isinstance(obj, str)
    }

    return {
        "signals": signals,
        "rejected": dict(rejected),
        "inventory": inventory,
        "engines_imported_ok": imported_ok,
        "engines_import_errors": imported_err,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory-only", action="store_true")
    ap.add_argument("--json-out", default="")
    ap.add_argument("--csv", default="", help="Optional M5 CSV (time,open,high,low,close)")
    ap.add_argument("--stop-buffer", type=float, default=0.0001)
    args = ap.parse_args()

    inv = build_inventory()
    if args.json_out:
        out = Path(args.json_out).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(inv, indent=2), encoding="utf-8")
        print(f"Wrote inventory JSON: {out}")

    for bucket, entries in inv["concept_buckets"].items():
        present = [e["path"] for e in entries if e["exists"]]
        print(f"[{bucket}] present={len(present)}/{len(entries)}")
        for e in entries:
            if e["exists"]:
                fns = ", ".join(e.get("functions", [])[:6])
                print(f"  OK  {e['path']} ({e['size_bytes']}B) -> {fns}")
            else:
                print(f"  --  {e['path']} (not found)")

    if args.inventory_only:
        return

    if args.csv:
        df = pd.read_csv(args.csv)
        df.columns = [c.lower() for c in df.columns]
        df.index = pd.to_datetime(df.pop("time"), utc=True)
        res = run_unified_model(df[["open", "high", "low", "close"]].astype(float), args.stop_buffer)
        print(f"Signals: {len(res['signals'])}  Rejected: {res['rejected']}")
        print(f"Engines imported OK: {res['engines_imported_ok']}  Errors: {len(res['engines_import_errors'])}")
        for k, v in res["engines_import_errors"].items():
            print(f"  ERR {k}: {v}")


if __name__ == "__main__":
    main()
