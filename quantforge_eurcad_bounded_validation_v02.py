#!/usr/bin/env python3
"""
QuantForge EURCAD Integrated Research & Validation Runner
=========================================================
Single-file orchestration layer for the existing QuantForge engines.

It does NOT place orders, connect to MT5, or modify source market data.
It rejects conflicting same-timestamp candles, collapses only identical-OHLC
duplicates, isolates long data gaps, and records every exclusion.

The strategy candidate engine is the existing quantforge_integrated_strategy_lab.
Its current A+ checklist contains hard-coded confirmation inputs; therefore
all outputs are labelled PROVISIONAL RESEARCH, not validated live signals.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import subprocess
import traceback
import unittest
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PAIR = "EURCAD"
TIMEFRAME = "5min"
OHLC = ["open", "high", "low", "close"]
MAX_CONTIGUOUS_GAP_HOURS = 72
MIN_M1_ROWS = 1000
MIN_5M_BARS = 500
# Earlier agreed sizing rule: 20 usable records per feature per outcome class.
# The prior comparison used seven entry-time features: 20 * 7 * 2 = 280
# minimum usable trade records; the 2.5x cap is therefore 700 records.
REFERENCE_FEATURE_COUNT = 7
OBSERVATIONS_PER_FEATURE_PER_CLASS = 20
SAMPLE_MULTIPLIER = 2.5
INITIAL_WINDOW_5M_BARS = 20_000
NY = "America/New_York"


@dataclass
class DataAudit:
    source: str
    input_rows: int
    valid_timestamp_rows: int
    invalid_timestamp_rows: int
    invalid_ohlc_rows: int
    duplicate_timestamp_groups: int
    duplicate_rows_removed: int
    conflicting_timestamp_groups: int
    non_ohlc_duplicate_variations: int
    unique_rows: int
    segments: list[dict[str, Any]]
    selected_segment: dict[str, Any] | None
    rows_excluded_outside_selected_segment: int
    first_timestamp_utc: str | None
    last_timestamp_utc: str | None
    median_interval_seconds: float | None
    gaps_over_one_minute: int
    longest_gap_hours: float | None
    status: str
    notes: list[str]


def log(message: str) -> None:
    print(f"[QuantForge EURCAD] {message}", flush=True)


def json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, Path):
        return str(value)
    if pd.isna(value):
        return None
    return value


def discover_eurcad_source(explicit: str | None) -> Path:
    if explicit:
        path = Path(explicit).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Specified EURCAD data file does not exist: {path}")
        return path

    home = Path.home()
    candidates = [
        home / "QuantForge/data/canonical/EURCAD/MT5_EURCAD_052_20261221_041519.parquet",
        home / "QuantForge/data/canonical/EURCAD/EURCAD_M1.parquet",
        home / "QuantForge/data/canonical/EURCAD/EURCAD_m1_validation.csv",
        home / "QuantForge/data/canonical/EURCAD/EURCAD_m1_validation.parquet",
        home / "Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Files/mt5_collector/EURCAD/m1_bars.csv",
        home / "eurusd_adaptive_bot/data/EURCAD_M1.parquet",
    ]
    for path in candidates:
        if path.is_file():
            return path

    # Search only the known project data locations; never scan the whole home folder.
    roots = [
        home / "QuantForge/data/canonical/EURCAD",
        home / "QuantForge/data/raw/EURCAD",
        home / "QuantForge/data/market_data/EURCAD",
        home / "Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Files/mt5_collector/EURCAD",
    ]
    excluded_parts = {"features", "backtesting", "reports", "outputs", "processed"}
    for root in roots:
        if root.exists():
            matches = sorted(
                [p for p in root.rglob("*") if p.is_file() and
                 p.suffix.lower() in {".csv", ".parquet"} and
                 "eurcad" in p.name.lower() and
                 not (set(part.lower() for part in p.parts) & excluded_parts)],
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            if matches:
                return matches[0]

    raise FileNotFoundError(
        "Could not locate EURCAD M1 data automatically. Re-run with "
        "--data '/full/path/to/EURCAD/m1_bars.csv' or the EURCAD Parquet file."
    )


def read_source(path: Path, assume_timezone: str | None) -> pd.DataFrame:
    if path.suffix.lower() == ".parquet":
        raw = pd.read_parquet(path)
    elif path.suffix.lower() in {".csv", ".txt"}:
        raw = pd.read_csv(path, on_bad_lines="warn", engine="python")
    else:
        raise ValueError(f"Unsupported file type: {path.suffix}")

    raw.columns = [str(c).strip().lower() for c in raw.columns]
    time_col = next((c for c in (
        "timestamp_utc", "timestamp", "datetime", "time", "date"
    ) if c in raw.columns), None)

    if time_col is None:
        raise ValueError(f"No recognised timestamp column in {path.name}: {list(raw.columns)}")

    if time_col == "date" and "time" in raw.columns:
        stamps = pd.to_datetime(
            raw["date"].astype(str) + " " + raw["time"].astype(str),
            errors="coerce",
        )
    else:
        stamps = pd.to_datetime(raw[time_col], errors="coerce")

    # A field explicitly named timestamp_utc is UTC by contract.
    if getattr(stamps.dt, "tz", None) is None:
        if time_col == "timestamp_utc":
            stamps = stamps.dt.tz_localize("UTC")
        elif assume_timezone:
            stamps = stamps.dt.tz_localize(
                assume_timezone, ambiguous="raise", nonexistent="raise"
            ).dt.tz_convert("UTC")
        else:
            raise ValueError(
                f"{time_col} is timezone-naive. Supply --assume-timezone only "
                "if the source timezone is known; do not guess."
            )
    else:
        stamps = stamps.dt.tz_convert("UTC")

    missing = [c for c in OHLC if c not in raw.columns]
    if missing:
        raise ValueError(f"Missing OHLC columns: {missing}")

    frame = raw.copy()
    frame["_timestamp_utc"] = stamps
    for col in OHLC:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    return frame


def audit_and_clean(raw: pd.DataFrame, source: str,
                    max_gap_hours: float = MAX_CONTIGUOUS_GAP_HOURS
                    ) -> tuple[pd.DataFrame, DataAudit]:
    notes: list[str] = []
    n_input = len(raw)
    valid_ts = raw["_timestamp_utc"].notna()
    invalid_ts = int((~valid_ts).sum())
    df = raw.loc[valid_ts].copy()

    numeric_ok = df[OHLC].notna().all(axis=1)
    df = df.loc[numeric_ok].copy()
    valid_ohlc = (
        (df.high >= df.low) &
        (df.high >= df.open) & (df.high >= df.close) &
        (df.low <= df.open) & (df.low <= df.close)
    )
    invalid_ohlc = int((~valid_ohlc).sum())
    df = df.loc[valid_ohlc].copy()

    if df.empty:
        raise ValueError("No valid timestamped OHLC rows remain after basic validation.")

    # Conflicts are assessed only on OHLC. Different volume/spread metadata
    # is recorded separately and is not used to manufacture a price stream.
    df = df.sort_values("_timestamp_utc", kind="mergesort")
    grouped = df.groupby("_timestamp_utc", sort=False)
    ohlc_nunique = grouped[OHLC].nunique(dropna=False).max(axis=1)
    conflict_times = ohlc_nunique[ohlc_nunique > 1].index
    conflict_groups = int(len(conflict_times))

    if conflict_groups:
        examples = []
        for ts in list(conflict_times[:5]):
            rows = df.loc[df["_timestamp_utc"] == ts, ["_timestamp_utc"] + OHLC]
            examples.append(rows.to_dict("records"))
        raise ValueError(
            f"DATA BLOCKED: {conflict_groups:,} timestamps contain conflicting "
            f"OHLC candles. No automatic stream assignment will be attempted. "
            f"Examples: {json.dumps(json_safe(examples))}"
        )

    duplicate_groups = int((grouped.size() > 1).sum())
    duplicate_rows = int(df.duplicated("_timestamp_utc", keep="first").sum())

    # Count duplicate groups where metadata differs despite identical OHLC.
    metadata_cols = [c for c in ("tick_volume", "real_volume", "spread", "source_id")
                     if c in df.columns]
    metadata_variations = 0
    if metadata_cols:
        meta_nunique = grouped[metadata_cols].nunique(dropna=False).max(axis=1)
        metadata_variations = int((meta_nunique > 1).sum())
        if metadata_variations:
            notes.append(
                f"{metadata_variations:,} duplicate timestamp groups have "
                "different non-OHLC metadata; first source row retained."
            )

    # OHLC-identical duplicate timestamps can be collapsed without inventing prices.
    df = df.drop_duplicates("_timestamp_utc", keep="first")
    df = df.set_index("_timestamp_utc").sort_index()
    df.index.name = "timestamp_utc"

    if df.index.has_duplicates:
        raise AssertionError("Internal validation error: duplicates remain.")

    diffs = df.index.to_series().diff().dropna()
    median_seconds = float(diffs.median().total_seconds()) if len(diffs) else None
    gaps_over_min = int((diffs > pd.Timedelta(minutes=1)).sum())
    longest_gap = float(diffs.max().total_seconds() / 3600) if len(diffs) else None

    # Split on unusually long gaps and use the largest contiguous segment.
    # This avoids synthesising candles across outages or unrelated periods.
    split = diffs > pd.Timedelta(hours=max_gap_hours)
    segment_id = split.cumsum().reindex(df.index, method="ffill").fillna(0).astype(int)
    segments = []
    for seg_id, part in df.groupby(segment_id):
        segments.append({
            "segment_id": int(seg_id),
            "rows": int(len(part)),
            "start_utc": part.index.min().isoformat(),
            "end_utc": part.index.max().isoformat(),
            "duration_days": float((part.index.max() - part.index.min()).total_seconds() / 86400),
        })
    selected = max(segments, key=lambda x: (x["rows"], x["duration_days"]))
    selected_id = selected["segment_id"]
    clean = df.loc[segment_id == selected_id].copy()
    excluded = int(len(df) - len(clean))

    if excluded:
        notes.append(
            f"Excluded {excluded:,} rows outside the largest contiguous segment; "
            f"gap threshold was {max_gap_hours:g} hours."
        )
    if invalid_ts:
        notes.append(f"Discarded {invalid_ts:,} rows with invalid timestamps.")
    if invalid_ohlc:
        notes.append(f"Discarded {invalid_ohlc:,} rows with invalid OHLC relationships.")

    status = "PASS" if len(clean) >= MIN_M1_ROWS else "BLOCKED_INSUFFICIENT_DATA"
    audit = DataAudit(
        source=source,
        input_rows=n_input,
        valid_timestamp_rows=int(valid_ts.sum()),
        invalid_timestamp_rows=invalid_ts,
        invalid_ohlc_rows=invalid_ohlc,
        duplicate_timestamp_groups=duplicate_groups,
        duplicate_rows_removed=duplicate_rows,
        conflicting_timestamp_groups=conflict_groups,
        non_ohlc_duplicate_variations=metadata_variations,
        unique_rows=len(df),
        segments=segments,
        selected_segment=selected,
        rows_excluded_outside_selected_segment=excluded,
        first_timestamp_utc=clean.index.min().isoformat() if len(clean) else None,
        last_timestamp_utc=clean.index.max().isoformat() if len(clean) else None,
        median_interval_seconds=median_seconds,
        gaps_over_one_minute=gaps_over_min,
        longest_gap_hours=longest_gap,
        status=status,
        notes=notes,
    )
    return clean[OHLC].astype(float), audit


def resample_complete_5m(m1: pd.DataFrame) -> pd.DataFrame:
    # Require all five M1 observations; no forward-fill or synthetic bars.
    grouped = m1.resample("5min", label="left", closed="left")
    bars = grouped.agg({
        "open": "first", "high": "max", "low": "min", "close": "last"
    })
    counts = grouped["close"].count()
    bars = bars.loc[counts == 5].dropna()
    bars.index = pd.DatetimeIndex(bars.index).tz_convert("UTC")
    bars.index.name = "timestamp_utc"
    return bars


def calc_metrics(trades: pd.DataFrame) -> dict[str, Any]:
    if trades is None or trades.empty:
        return {
            "trades": 0, "win_rate_pct": None, "expectancy_net_r": None,
            "profit_factor": None, "total_net_r": 0.0, "max_drawdown_pct": None
        }
    r = pd.to_numeric(trades["net_r"], errors="coerce").dropna().to_numpy(float)
    if not len(r):
        return {"trades": 0, "win_rate_pct": None, "expectancy_net_r": None,
                "profit_factor": None, "total_net_r": 0.0, "max_drawdown_pct": None}
    wins, losses = r[r > 0], r[r < 0]
    equity = np.cumprod(1.0 + 0.01 * r)
    peaks = np.maximum.accumulate(equity)
    dd = equity / peaks - 1.0
    return {
        "trades": int(len(r)),
        "win_rate_pct": float((r > 0).mean() * 100),
        "expectancy_net_r": float(r.mean()),
        "profit_factor": float(wins.sum() / abs(losses.sum())) if len(losses) else None,
        "total_net_r": float(r.sum()),
        "max_drawdown_pct": float(abs(dd.min()) * 100),
    }


def run_self_tests() -> None:
    class PipelineTests(unittest.TestCase):
        def test_identical_ohlc_duplicates_are_collapsed(self):
            idx = pd.date_range("2026-01-01", periods=4, freq="min", tz="UTC")
            base = pd.DataFrame({
                "_timestamp_utc": list(idx) + [idx[1]],
                "open": [1, 1.1, 1.2, 1.3, 1.1],
                "high": [1.01, 1.11, 1.21, 1.31, 1.11],
                "low": [0.99, 1.09, 1.19, 1.29, 1.09],
                "close": [1, 1.1, 1.2, 1.3, 1.1],
            })
            cleaned, audit = audit_and_clean(base, "synthetic")
            self.assertEqual(len(cleaned), 4)
            self.assertEqual(audit.duplicate_rows_removed, 1)
            self.assertEqual(audit.conflicting_timestamp_groups, 0)

        def test_conflicting_ohlc_duplicates_are_rejected(self):
            idx = pd.Timestamp("2026-01-01", tz="UTC")
            base = pd.DataFrame({
                "_timestamp_utc": [idx, idx],
                "open": [1.0, 1.2], "high": [1.1, 1.3],
                "low": [0.9, 1.1], "close": [1.0, 1.2],
            })
            with self.assertRaisesRegex(ValueError, "conflicting OHLC"):
                audit_and_clean(base, "synthetic")

        def test_invalid_ohlc_is_removed(self):
            idx = pd.date_range("2026-01-01", periods=3, freq="min", tz="UTC")
            base = pd.DataFrame({
                "_timestamp_utc": idx,
                "open": [1, 1, 1], "high": [1.1, 0.9, 1.1],
                "low": [0.9, 1.0, 0.9], "close": [1, 1, 1],
            })
            cleaned, audit = audit_and_clean(base, "synthetic")
            self.assertEqual(len(cleaned), 2)
            self.assertEqual(audit.invalid_ohlc_rows, 1)

        def test_complete_5m_bars_only(self):
            idx = pd.date_range("2026-01-01", periods=10, freq="min", tz="UTC")
            frame = pd.DataFrame({
                "open": np.ones(10), "high": np.ones(10) * 1.1,
                "low": np.ones(10) * .9, "close": np.ones(10),
            }, index=idx)
            frame = frame.drop(index=idx[7])
            bars = resample_complete_5m(frame)
            self.assertEqual(len(bars), 1)

        def test_metrics(self):
            t = pd.DataFrame({"net_r": [1.0, -1.0, 2.0]})
            m = calc_metrics(t)
            self.assertEqual(m["trades"], 3)
            self.assertAlmostEqual(m["expectancy_net_r"], 2 / 3)

        def test_shared_2_5x_sample_cap(self):
            minimum = OBSERVATIONS_PER_FEATURE_PER_CLASS * REFERENCE_FEATURE_COUNT * 2
            target = math.ceil(minimum * SAMPLE_MULTIPLIER)
            self.assertEqual(minimum, 280)
            self.assertEqual(target, 700)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PipelineTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit("SELF-TESTS FAILED.")
    log(f"Self-tests passed: {result.testsRun}/{result.testsRun}")


def import_existing_strategy_lab(project_root: Path):
    sys.path.insert(0, str(project_root))
    sys.path.insert(0, str(project_root / "src"))
    try:
        import quantforge_integrated_strategy_lab as lab
    except Exception as exc:
        raise RuntimeError(
            "Could not import the existing integrated QuantForge strategy lab. "
            f"Import error: {exc}"
        ) from exc
    return lab


def try_optional_ml(train: pd.DataFrame, validation: pd.DataFrame,
                    test: pd.DataFrame, report_dir: Path) -> dict[str, Any]:
    result: dict[str, Any] = {"status": "not_run", "threshold": None}
    feature_cols = sorted(
        c for c in train.columns
        if c.startswith("feat_") and c in validation.columns and c in test.columns
    )
    if len(train) < 100 or len(validation) < 30 or len(test) < 30:
        result["status"] = "insufficient_chronological_samples"
        return result
    if not feature_cols:
        result["status"] = "no_entry_time_features"
        return result

    try:
        from sklearn.impute import SimpleImputer
        from sklearn.pipeline import Pipeline
        from sklearn.ensemble import HistGradientBoostingClassifier
        from sklearn.metrics import roc_auc_score
    except ImportError:
        result["status"] = "scikit_learn_not_installed"
        return result

    X_train = train[feature_cols].replace([np.inf, -np.inf], np.nan)
    X_val = validation[feature_cols].replace([np.inf, -np.inf], np.nan)
    X_test = test[feature_cols].replace([np.inf, -np.inf], np.nan)
    y_train = (train["net_r"] > 0).astype(int)
    y_val = (validation["net_r"] > 0).astype(int)

    if y_train.nunique() < 2 or y_val.nunique() < 2:
        result["status"] = "single_class_in_train_or_validation"
        return result

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", HistGradientBoostingClassifier(
            max_iter=150, learning_rate=0.05, max_leaf_nodes=7,
            l2_regularization=2.0, random_state=42
        )),
    ])
    model.fit(X_train, y_train)
    val_prob = model.predict_proba(X_val)[:, 1]

    # Threshold chosen on validation only, with a minimum validation sample.
    choices = []
    for threshold in np.arange(0.35, 0.751, 0.025):
        mask = val_prob >= threshold
        if int(mask.sum()) >= 15:
            choices.append((float(validation.loc[mask, "net_r"].mean()),
                            int(mask.sum()), float(threshold)))
    if not choices:
        result["status"] = "no_validation_threshold_with_minimum_sample"
        return result
    _, _, threshold = max(choices, key=lambda x: (x[0], x[1]))
    test_prob = model.predict_proba(X_test)[:, 1]
    filtered = test.loc[test_prob >= threshold].copy()
    filtered["ml_probability"] = test_prob[test_prob >= threshold]
    filtered.to_csv(report_dir / "eurcad_ml_oos_trades.csv", index=False)

    try:
        auc = float(roc_auc_score(y_val, val_prob))
    except Exception:
        auc = None

    result.update({
        "status": "evaluated_on_untouched_test",
        "feature_count": len(feature_cols),
        "validation_auc": auc,
        "validation_selected_threshold": threshold,
        "test_rule_metrics": calc_metrics(test),
        "test_ml_filtered_metrics": calc_metrics(filtered),
        "warning": "ML is a candidate filter only; no independent trade generation."
    })
    return result




def run_existing_project_tests(project_root: Path, report_dir: Path,
                               timeout_seconds: int = 900) -> dict[str, Any]:
    """Run the repository pytest suite and preserve its full output."""
    pytest_file = report_dir / "existing_project_pytest.txt"
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
        output = (proc.stdout or "") + "\n" + (proc.stderr or "")
        pytest_file.write_text(output, encoding="utf-8")
        return {
            "status": "passed" if proc.returncode == 0 else "failed",
            "return_code": int(proc.returncode),
            "output_file": str(pytest_file),
            "tail": output[-12000:],
        }
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        if isinstance(stdout, bytes):
            stdout = stdout.decode("utf-8", errors="replace")
        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", errors="replace")
        pytest_file.write_text(stdout + "\n" + stderr + "\nTIMEOUT\n", encoding="utf-8")
        return {"status": "timeout", "output_file": str(pytest_file)}
    except Exception as exc:
        return {"status": "unavailable_or_failed_to_start", "error": str(exc)}


def run_pipeline(args) -> int:
    project_root = Path(args.project_root).expanduser().resolve()
    if not project_root.exists():
        raise FileNotFoundError(f"QuantForge project root not found: {project_root}")

    source = discover_eurcad_source(args.data)
    log(f"Using source: {source}")
    raw = read_source(source, args.assume_timezone)
    m1, audit = audit_and_clean(
        raw, str(source), max_gap_hours=args.max_gap_hours
    )

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    report_dir = project_root / "reports" / f"eurcad_integrated_validation_{stamp}"
    report_dir.mkdir(parents=True, exist_ok=True)

    with open(report_dir / "eurcad_data_audit.json", "w") as f:
        json.dump(json_safe(asdict(audit)), f, indent=2)

    log(
        f"Data audit: {audit.status}; input={audit.input_rows:,}; "
        f"identical duplicates removed={audit.duplicate_rows_removed:,}; "
        f"conflicts={audit.conflicting_timestamp_groups}; "
        f"selected contiguous rows={len(m1):,}"
    )
    if audit.status != "PASS":
        raise RuntimeError("EURCAD data failed minimum sample gate; see data audit report.")

    bars_all = resample_complete_5m(m1)
    if len(bars_all) < MIN_5M_BARS:
        raise RuntimeError(
            f"Only {len(bars_all):,} complete 5-minute bars remain; "
            f"minimum is {MIN_5M_BARS:,}. No strategy test run."
        )
    if bars_all.index.has_duplicates or not bars_all.index.is_monotonic_increasing:
        raise RuntimeError("Resampled 5-minute bars failed timestamp integrity.")

    lab = import_existing_strategy_lab(project_root)
    # Start with the prior seven-feature reference. If the strategy ledger
    # exposes feat_* columns, replace this with the actual feature count.
    feature_count = REFERENCE_FEATURE_COUNT
    minimum_trade_records = OBSERVATIONS_PER_FEATURE_PER_CLASS * feature_count * 2
    target_trade_records = int(math.ceil(minimum_trade_records * SAMPLE_MULTIPLIER))

    # Adaptive recent-window search: run the actual candidate engine on a bounded
    # recent candle window, doubling only when it has not yet produced the target.
    # This reduces strategy-engine runtime and keeps the evaluation sample small.
    window_size = min(len(bars_all), INITIAL_WINDOW_5M_BARS)
    selected = None
    probe_history = []
    costs = {
        "spread_pips": args.spread_pips,
        "slippage_pips": args.slippage_pips,
        "commission_pips": args.commission_pips,
    }
    if min(costs.values()) < 0:
        raise ValueError("Spread, slippage and commission cannot be negative.")

    while True:
        start_pos = max(0, len(bars_all) - window_size)
        bars = bars_all.iloc[start_pos:].copy()
        log(f"Testing recent EURCAD window: {len(bars):,} M5 bars "
            f"({bars.index.min()} to {bars.index.max()}).")
        frames = {PAIR: bars}
        candidates, suite = lab.make_candidates(PAIR, bars, frames, TIMEFRAME)
        probe = lab.simulate(
            bars, candidates, PAIR,
            args.spread_pips, args.slippage_pips, args.commission_pips,
            max_hold_bars=args.max_hold_bars,
        ) if candidates else pd.DataFrame()
        probe_features = [
            c for c in probe.columns if str(c).startswith("feat_")
        ] if not probe.empty else []
        feature_count = len(probe_features) if probe_features else REFERENCE_FEATURE_COUNT
        minimum_trade_records = OBSERVATIONS_PER_FEATURE_PER_CLASS * feature_count * 2
        target_trade_records = int(math.ceil(minimum_trade_records * SAMPLE_MULTIPLIER))
        usable = len(probe)
        probe_history.append({
            "bars": len(bars), "candidates": len(candidates),
            "completed_trades": usable,
            "feature_count_used_for_minimum": feature_count,
            "minimum_trade_records": minimum_trade_records,
            "maximum_trade_records": target_trade_records,
            "start_utc": bars.index.min().isoformat(),
            "end_utc": bars.index.max().isoformat(),
        })
        selected = (bars, candidates, suite, probe, start_pos)
        if usable >= target_trade_records or start_pos == 0:
            break
        window_size = min(len(bars_all), window_size * 2)

    bars, candidates, suite, probe_trades, source_start_pos = selected
    if not candidates or probe_trades.empty:
        raise RuntimeError(
            "EURCAD produced no completed trades in the available bounded windows. "
            "No backtest or ML result will be fabricated."
        )

    # Apply the identical record cap to the hard-coded rule backtest and ML.
    # Use a chronological contiguous sample, never random trade selection.
    probe_trades = probe_trades.copy()
    if "entry_time" not in probe_trades.columns:
        raise RuntimeError("Strategy simulator did not return entry_time.")
    probe_trades["entry_time"] = pd.to_datetime(probe_trades["entry_time"], utc=True)
    probe_trades["exit_time"] = pd.to_datetime(probe_trades["exit_time"], utc=True)
    probe_trades = probe_trades.sort_values(["entry_time", "exit_time"]).reset_index(drop=True)
    actual_sample_count = min(len(probe_trades), target_trade_records)
    sample_trades = probe_trades.iloc[:actual_sample_count].copy()
    sample_end_time = pd.Timestamp(sample_trades["entry_time"].iloc[-1])
    # Limit candidate entries to the same chronological sample end.
    def candidate_entry_time(candidate):
        ix = int(candidate.get("entry_index", -1))
        return bars.index[ix] if 0 <= ix < len(bars) else pd.NaT
    candidates = [
        c for c in candidates
        if pd.notna(candidate_entry_time(c)) and
        candidate_entry_time(c) <= sample_end_time
    ]

    # Candidate engine inventory is from the selected bounded window only.
    inventory = {
        "candles_5m": len(bars),
        "swings": len(suite.get("swings", [])),
        "liquidity_sweeps": len(suite.get("liquidity_sweeps", [])),
        "fvgs": len(suite.get("fvgs", [])),
        "order_blocks": len(suite.get("order_blocks", [])),
        "breaker_blocks": len(suite.get("breaker_blocks", [])),
        "unicorn_setups": len(suite.get("unicorn_setups", [])),
        "qualified_candidates_within_sample": len(candidates),
    }
    with open(report_dir / "engine_inventory.json", "w") as f:
        json.dump(json_safe(inventory), f, indent=2)

    candidate_frame = pd.DataFrame(candidates)
    candidate_frame.to_csv(report_dir / "eurcad_candidates.csv", index=False)

    # Final rule-backtest execution, clipped to the same capped chronological sample.
    trades = lab.simulate(
        bars, candidates, PAIR,
        args.spread_pips, args.slippage_pips, args.commission_pips,
        max_hold_bars=args.max_hold_bars,
    )
    if trades.empty:
        raise RuntimeError("Candidates produced no completed trades.")
    trades["entry_time"] = pd.to_datetime(trades["entry_time"], utc=True)
    trades["exit_time"] = pd.to_datetime(trades["exit_time"], utc=True)
    trades = trades.sort_values(["entry_time", "exit_time"]).head(target_trade_records).copy()
    trades.to_csv(report_dir / "eurcad_all_trades_capped.csv", index=False)

    # Split the capped trade records chronologically 60/20/20. The rule backtest
    # and ML see precisely the same train/validation/test records.
    n_trades = len(trades)
    train_end = int(n_trades * 0.60)
    validation_end = int(n_trades * 0.80)
    train_cut = pd.Timestamp(trades.iloc[train_end]["entry_time"]) if train_end < n_trades else pd.Timestamp(trades.iloc[-1]["entry_time"])
    validation_cut = pd.Timestamp(trades.iloc[validation_end]["entry_time"]) if validation_end < n_trades else pd.Timestamp(trades.iloc[-1]["entry_time"])
    train = trades.iloc[:train_end].copy()
    validation = trades.iloc[train_end:validation_end].copy()
    test = trades.iloc[validation_end:].copy()

    train.to_csv(report_dir / "eurcad_train_trades.csv", index=False)
    validation.to_csv(report_dir / "eurcad_validation_trades.csv", index=False)
    test.to_csv(report_dir / "eurcad_untouched_test_trades.csv", index=False)

    trades = lab.simulate(
        bars, candidates, PAIR,
        args.spread_pips, args.slippage_pips, args.commission_pips,
        max_hold_bars=args.max_hold_bars,
    )
    if trades.empty:
        raise RuntimeError("Candidates produced no completed trades.")

    trades.to_csv(report_dir / "eurcad_all_trades.csv", index=False)
    trades["entry_time"] = pd.to_datetime(trades["entry_time"], utc=True)
    trades["exit_time"] = pd.to_datetime(trades["exit_time"], utc=True)

    train = trades[(trades.entry_time < train_cut) & (trades.exit_time < train_cut)].copy()
    validation = trades[
        (trades.entry_time >= train_cut) &
        (trades.entry_time < validation_cut) &
        (trades.exit_time < validation_cut)
    ].copy()
    test = trades[trades.entry_time >= validation_cut].copy()

    train.to_csv(report_dir / "eurcad_train_trades.csv", index=False)
    validation.to_csv(report_dir / "eurcad_validation_trades.csv", index=False)
    test.to_csv(report_dir / "eurcad_untouched_test_trades.csv", index=False)

    if not test.empty:
        test_start_time = pd.Timestamp(test["entry_time"].min())
        stress_candidates = [
            c for c in candidates
            if 0 <= int(c.get("entry_index", -1)) < len(bars)
            and bars.index[int(c["entry_index"])] >= test_start_time
            and bars.index[int(c["entry_index"])] <= sample_end_time
        ]
    else:
        stress_candidates = []

    stress = {}
    for multiplier in (1.0, 1.5, 2.0):
        stressed = lab.simulate(
            bars, stress_candidates, PAIR,
            args.spread_pips, args.slippage_pips, args.commission_pips,
            cost_multiplier=multiplier,
            max_hold_bars=args.max_hold_bars,
        )
        if not stressed.empty and "entry_time" in stressed.columns:
            stressed["entry_time"] = pd.to_datetime(stressed["entry_time"], utc=True)
            stressed = stressed[stressed["entry_time"] >= test_start_time].head(len(test))
        stress[f"cost_{multiplier:.1f}x"] = calc_metrics(stressed)
        if multiplier == 1.0:
            stressed.to_csv(report_dir / "eurcad_test_cost_base.csv", index=False)

    delayed = lab.simulate(
        bars, stress_candidates, PAIR,
        args.spread_pips, args.slippage_pips, args.commission_pips,
        entry_delay=1, max_hold_bars=args.max_hold_bars,
    )
    if not delayed.empty and "entry_time" in delayed.columns:
        delayed["entry_time"] = pd.to_datetime(delayed["entry_time"], utc=True)
        delayed = delayed[delayed["entry_time"] >= test_start_time].head(len(test))
    stress["one_bar_entry_delay"] = calc_metrics(delayed)
    delayed.to_csv(report_dir / "eurcad_test_one_bar_delay.csv", index=False)

    base_oos = lab.simulate(
        bars, stress_candidates, PAIR,
        args.spread_pips, args.slippage_pips, args.commission_pips,
        max_hold_bars=args.max_hold_bars,
    )
    if not base_oos.empty and "entry_time" in base_oos.columns:
        base_oos["entry_time"] = pd.to_datetime(base_oos["entry_time"], utc=True)
        base_oos = base_oos[base_oos["entry_time"] >= test_start_time].head(len(test))
    monte_carlo = lab.monte_carlo(base_oos, iterations=args.mc_iterations)

    ml_result = try_optional_ml(train, validation, test, report_dir)

    # Run the repository test suite in this same delivery.
    project_tests = run_existing_project_tests(project_root, report_dir)

    # Invoke Section 7's reporting evaluator when its current interface accepts
    # the produced ledger. Failure is recorded, never silently swallowed.
    section7_result = {"status": "not_run"}
    try:
        from quantforge.risk.section7_integrated_engine import evaluate_backtest
        section7_result = json_safe(evaluate_backtest(
            trades[["net_r", "exit_time"]].rename(columns={"exit_time": "timestamp"})
        ))
        section7_result = {"status": "completed", "result": section7_result}
    except Exception as exc:
        section7_result = {"status": "failed", "error": str(exc)}

    report = {
        "project": "QuantForge",
        "pair": PAIR,
        "status": "PROVISIONAL_RESEARCH_ONLY",
        "live_execution": False,
        "data_audit": json_safe(asdict(audit)),
        "engine_inventory": inventory,
        "sample_control": {
            "minimum_reference_trade_records": minimum_trade_records,
            "multiplier": SAMPLE_MULTIPLIER,
            "maximum_trade_records": target_trade_records,
            "actual_trade_records": len(trades),
            "sample_cap_applied_to": ["hard_coded_rule_backtest", "ML"],
            "chronological_split": "60/20/20",
            "adaptive_window_attempts": probe_history,
            "selected_market_bars": len(bars),
            "selected_market_start_utc": bars.index.min().isoformat(),
            "selected_market_end_utc": bars.index.max().isoformat(),
            "ml_feature_reference_count": REFERENCE_FEATURE_COUNT,
            "class_balance": {
                "train_wins": int((train["net_r"] > 0).sum()),
                "train_losses": int((train["net_r"] <= 0).sum()),
                "validation_wins": int((validation["net_r"] > 0).sum()),
                "validation_losses": int((validation["net_r"] <= 0).sum()),
                "test_wins": int((test["net_r"] > 0).sum()),
                "test_losses": int((test["net_r"] <= 0).sum()),
            },
            "sample_target_reached": len(trades) >= target_trade_records,
        },
        "configuration": {
            "timeframe": TIMEFRAME,
            "gap_split_hours": args.max_gap_hours,
            **costs,
            "max_hold_bars": args.max_hold_bars,
            "risk_fraction_for_equity_curve": 0.01,
        },
        "chronological_partitions": {
            "train_cut_utc": train_cut.isoformat(),
            "validation_cut_utc": validation_cut.isoformat(),
            "train_trades": len(train),
            "validation_trades": len(validation),
            "untouched_test_trades": len(test),
        },
        "performance": {
            "all_trades": calc_metrics(trades),
            "train": calc_metrics(train),
            "validation": calc_metrics(validation),
            "untouched_test": calc_metrics(test),
        },
        "stress_tests": stress,
        "monte_carlo_bootstrap": monte_carlo,
        "optional_ml": ml_result,
        "section7_risk_evaluator": section7_result,
        "existing_project_tests": project_tests,
        "known_limitations": [
            "The existing strategy lab supplies the candidate-generation logic.",
            "Its Section 9 A+ checklist currently receives several hard-coded True values; this is not accepted as independent confirmation evidence.",
            "The current strategy lab uses a daily-context proxy and a provisional 5-minute execution path; source-rule reconciliation remains necessary.",
            "Only one pair is loaded, so live multi-pair SMT/relative-strength confirmation is unavailable in this EURCAD-only run.",
            "Spread/slippage/commission are modelled as an R deduction, not tick-level bid/ask execution.",
            "OHLC-only intrabar sequencing cannot establish which level was hit first; the existing simulator uses stop-first conservatism.",
            "This package does not submit orders, connect to MT5, or enable live execution."
        ],
        "interpretation_gate": {
            "data_integrity_passed": True,
            "strategy_tests_completed": project_tests.get("status") == "passed",
            "robustness_passed": False,
            "live_ready": False,
            "commit_eligible_after_review": project_tests.get("status") == "passed",
            "reason": "A passing repository test suite supports a code commit after report review; it does not establish strategy profitability or live readiness."
        },
        "report_directory": str(report_dir),
    }
    with open(report_dir / "eurcad_integrated_report.json", "w") as f:
        json.dump(json_safe(report), f, indent=2)

    # Compact human-readable summary.
    lines = [
        "QUANTFORGE EURCAD INTEGRATED VALIDATION",
        "=" * 48,
        f"Status: {report['status']}",
        f"Data: {len(m1):,} cleaned M1 rows; {len(bars):,} complete M5 bars",
        f"Candidates: {len(candidates):,}; capped trades: {len(trades):,}/{target_trade_records:,}",
        f"Train / validation / untouched test: {len(train)} / {len(validation)} / {len(test)}",
        f"Selected M5 window: {len(bars):,} bars ({bars.index.min()} to {bars.index.max()})",
        "",
        "NET PERFORMANCE (R):",
        json.dumps(json_safe(report["performance"]), indent=2),
        "",
        "STRESS TESTS:",
        json.dumps(json_safe(stress), indent=2),
        "",
        "ML:",
        json.dumps(json_safe(ml_result), indent=2),
        "",
        "EXISTING PROJECT TESTS:",
        json.dumps(json_safe(project_tests), indent=2),
        "",
        "IMPORTANT: provisional research only; not live-ready.",
        f"Reports: {report_dir}",
    ]
    (report_dir / "SUMMARY.txt").write_text("\n".join(lines), encoding="utf-8")
    log(f"Completed. Reports written to {report_dir}")
    log("This run does not authorize live execution.")
    return 0


def parse_args():
    parser = argparse.ArgumentParser(
        description="One-step QuantForge EURCAD bounded-sample strategy, backtest and robustness runner."
    )
    parser.add_argument("--project-root", default=str(Path.home() / "QuantForge"))
    parser.add_argument("--data", default=None, help="Explicit EURCAD CSV or Parquet path.")
    parser.add_argument("--assume-timezone", default=None,
                        help="Required only for timezone-naive non-timestamp_utc data.")
    parser.add_argument("--max-gap-hours", type=float, default=MAX_CONTIGUOUS_GAP_HOURS)
    parser.add_argument("--spread-pips", type=float, default=0.8)
    parser.add_argument("--slippage-pips", type=float, default=0.1)
    parser.add_argument("--commission-pips", type=float, default=0.0)
    parser.add_argument("--max-hold-bars", type=int, default=288)
    parser.add_argument("--mc-iterations", type=int, default=1000)
    parser.add_argument("--self-test", action="store_true",
                        help="Run embedded unit tests only; no market data required.")
    return parser.parse_args()


def main():
    args = parse_args()
    if args.self_test:
        run_self_tests()
        return 0
    if args.max_gap_hours <= 0 or args.max_hold_bars <= 0 or args.mc_iterations < 100:
        raise ValueError("Gap hours and max hold must be positive; MC iterations must be >=100.")
    run_self_tests()
    return run_pipeline(args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        log(f"FAILED: {exc}")
        traceback.print_exc()
        raise SystemExit(1)
