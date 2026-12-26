#!/usr/bin/env python3
"""
QuantForge EURUSD: rule-based vs ML-filtered comparison.

Run from ~/QuantForge:
    python quantforge_eurusd_ml_comparison.py

Uses only local files. It searches the known QuantForge backtesting folders for:
  - EURUSD_trades.csv (preferred trade ledger)
  - EURUSD market bars (optional; used for coverage/inventory checks)

Important:
- The model uses only columns already present in the trade ledger that appear
  to be entry-time features. It deliberately excludes identifiers, timestamps,
  prices, exits, PnL, R outcomes, and other likely leakage fields.
- If the ledger has no usable entry-time feature columns, the script stops and
  explains that the existing offline backtest must export those features.
- It does not invent TTrades features from generic OHLC indicators.
- Chronological train/validation/test split; no random shuffling.
- Test comparison uses identical held-out trades.
"""

from __future__ import annotations

import json
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=FutureWarning)

ROOT = Path(__file__).resolve().parent
TRADE_CANDIDATES = [
    ROOT / "data/backtesting/price_action_v02/EURUSD_trades.csv",
    ROOT / "data/backtesting/EURUSD_trades.csv",
    ROOT / "data/backtesting/trade_ledger_v01.csv",
]
BAR_CANDIDATES = [
    ROOT / "MQL5/Files/mt5_collector/EURUSD/m1_bars.csv",
    ROOT / "data/market_data/EURUSD_m1.csv",
    ROOT / "data/EURUSD_m1.csv",
]
OUT_DIR = ROOT / "reports/eurusd_ml_comparison"


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(s).strip().lower()).strip("_")


def find_trade_file() -> Path | None:
    for p in TRADE_CANDIDATES:
        if p.exists():
            return p
    matches = sorted((ROOT / "data").rglob("*EURUSD*trade*.csv"))
    return matches[0] if matches else None


def find_bar_file() -> Path | None:
    for p in BAR_CANDIDATES:
        if p.exists():
            return p
    matches = sorted((ROOT / "MQL5").rglob("*EURUSD*.csv")) if (ROOT / "MQL5").exists() else []
    if matches:
        # Prefer likely raw bars, not trade exports.
        for p in matches:
            if "bar" in p.name.lower() or "m1" in p.name.lower():
                return p
    return None


def read_csv(path: Path) -> pd.DataFrame:
    # Read as strings first to preserve timestamp formats and avoid mixed-type surprises.
    return pd.read_csv(path, low_memory=False)


def pick_column(df: pd.DataFrame, aliases: list[str]) -> str | None:
    lookup = {norm(c): c for c in df.columns}
    for a in aliases:
        if norm(a) in lookup:
            return lookup[norm(a)]
    # Fuzzy fallback: exact alias token sequence contained in normalized name.
    for a in aliases:
        na = norm(a)
        for nc, original in lookup.items():
            if na and (na in nc or nc in na):
                return original
    return None


def numeric_series(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(",", "", regex=False), errors="coerce")


def parse_dates(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s, errors="coerce", utc=True)


def classify_outcome(df: pd.DataFrame) -> tuple[pd.Series, str, str]:
    # Prefer realized R, then explicit PnL/profit, then explicit outcome labels.
    rcol = pick_column(df, ["r_multiple", "result_r", "realized_r", "net_r", "r"])
    if rcol:
        v = numeric_series(df[rcol])
        return (v > 0).astype(int).where(v.notna()), rcol, "R"

    pcol = pick_column(df, ["net_profit", "profit", "pnl", "net_pnl", "realized_pnl"])
    if pcol:
        v = numeric_series(df[pcol])
        return (v > 0).astype(int).where(v.notna()), pcol, "PnL"

    ocol = pick_column(df, ["outcome", "result", "trade_result", "status"])
    if ocol:
        raw = df[ocol].astype(str).str.lower().str.strip()
        wins = raw.isin(["win", "won", "tp", "take_profit", "profit", "1", "true"])
        losses = raw.isin(["loss", "lost", "sl", "stop_loss", "0", "false"])
        y = pd.Series(np.nan, index=df.index)
        y.loc[wins] = 1
        y.loc[losses] = 0
        return y, ocol, "label"

    raise ValueError(
        "Could not identify a realized trade outcome. Expected an R, PnL, "
        "profit, or outcome/result column. Available columns: "
        + ", ".join(map(str, df.columns))
    )


def candidate_features(df: pd.DataFrame, excluded: set[str]) -> list[str]:
    chosen = []
    for c in df.columns:
        if c in excluded:
            continue
        n = norm(c)
        # Explicitly exclude likely leakage and identifiers.
        bad_tokens = (
            "exit", "close_time", "exit_time", "profit", "pnl", "result",
            "outcome", "r_multiple", "realized", "commission", "swap",
            "ticket", "order_id", "deal_id", "trade_id", "comment",
            "symbol", "pair", "magic", "balance", "equity",
        )
        if any(t in n for t in bad_tokens):
            continue
        # Only accept numeric/bool or low-cardinality categorical features.
        s = df[c]
        num = numeric_series(s)
        if num.notna().mean() >= 0.70 and num.nunique(dropna=True) > 1:
            chosen.append(c)
        elif s.nunique(dropna=True) <= 12 and s.nunique(dropna=True) > 1:
            # Avoid free-text fields.
            if s.astype(str).str.len().median() <= 32:
                chosen.append(c)
    return chosen


def profit_factor(r: pd.Series) -> float:
    gains = r[r > 0].sum()
    losses = -r[r < 0].sum()
    if losses == 0:
        return float("inf") if gains > 0 else 0.0
    return float(gains / losses)


def max_drawdown_r(r: pd.Series) -> float:
    curve = r.fillna(0).cumsum()
    dd = curve - curve.cummax()
    return float(dd.min()) if len(dd) else 0.0


def report_metrics(name: str, frame: pd.DataFrame, outcome_col: str, outcome_kind: str) -> dict:
    y = frame["_target"].astype(int)
    if outcome_kind == "R":
        rv = numeric_series(frame[outcome_col]).dropna()
        win_rate = float((rv > 0).mean()) if len(rv) else float(y.mean())
        avg_r = float(rv.mean()) if len(rv) else float("nan")
        pf = profit_factor(rv) if len(rv) else float("nan")
        mdd = max_drawdown_r(rv)
        total_r = float(rv.sum())
    elif outcome_kind == "PnL":
        pv = numeric_series(frame[outcome_col]).dropna()
        win_rate = float((pv > 0).mean()) if len(pv) else float(y.mean())
        avg_r = float("nan")
        pf = profit_factor(pv) if len(pv) else float("nan")
        mdd = max_drawdown_r(pv)
        total_r = float(pv.sum())
    else:
        win_rate = float(y.mean())
        avg_r = pf = mdd = total_r = float("nan")
    return {
        "strategy": name,
        "trades": int(len(frame)),
        "win_rate_pct": round(win_rate * 100, 2),
        "average_R": round(avg_r, 4) if np.isfinite(avg_r) else None,
        "profit_factor": round(pf, 4) if np.isfinite(pf) else ("infinity" if pf == float("inf") else None),
        "max_drawdown_in_outcome_units": round(mdd, 4) if np.isfinite(mdd) else None,
        "total_outcome_units": round(total_r, 4) if np.isfinite(total_r) else None,
    }


def main() -> int:
    print("=" * 72)
    print("QUANTFORGE EURUSD — OFFLINE RULE-BASED vs ML COMPARISON")
    print("=" * 72)
    print(f"Project: {ROOT}")

    trade_path = find_trade_file()
    bar_path = find_bar_file()

    if not trade_path:
        print("\nSTOP: No EURUSD trade CSV found.")
        print("Expected: data/backtesting/price_action_v02/EURUSD_trades.csv")
        return 2

    print(f"\nTrade ledger: {trade_path.relative_to(ROOT)}")
    if bar_path:
        print(f"Market bars:  {bar_path.relative_to(ROOT)}")
        try:
            bars = read_csv(bar_path)
            print(f"Market bars rows: {len(bars):,}; columns: {len(bars.columns)}")
            print("Market bar columns:", ", ".join(map(str, bars.columns)))
        except Exception as exc:
            print(f"WARNING: Could not read bars file: {exc}")
    else:
        print("Market bars: not found in the standard local paths (trade comparison can still proceed).")

    try:
        df = read_csv(trade_path)
    except Exception as exc:
        print(f"\nSTOP: Could not read trade CSV: {exc}")
        return 2

    print(f"\nTrade rows: {len(df):,}")
    print("Trade columns:")
    for c in df.columns:
        print(f"  - {c}")

    if len(df) < 100:
        print("\nSTOP: Fewer than 100 trade rows; not enough for a meaningful chronological comparison.")
        return 2

    date_col = pick_column(df, [
        "entry_time", "entry_datetime", "open_time", "open_datetime",
        "entry_timestamp", "time", "datetime", "timestamp",
    ])
    if not date_col:
        print("\nSTOP: Cannot identify entry timestamp. Chronological validation is mandatory.")
        return 2

    df["_entry_dt"] = parse_dates(df[date_col])
    df = df.loc[df["_entry_dt"].notna()].sort_values("_entry_dt").reset_index(drop=True)
    if len(df) < 100:
        print("\nSTOP: Fewer than 100 rows have valid entry timestamps.")
        return 2

    y, outcome_col, outcome_kind = classify_outcome(df)
    df["_target"] = y
    df = df.loc[df["_target"].notna()].copy().reset_index(drop=True)
    df["_target"] = df["_target"].astype(int)

    # Exclude all outcome and timestamp fields from model inputs.
    excluded = {date_col, "_entry_dt", "_target", outcome_col}
    for c in df.columns:
        n = norm(c)
        if any(t in n for t in (
            "exit", "close_time", "exit_time", "profit", "pnl", "result",
            "outcome", "r_multiple", "realized", "commission", "swap",
        )):
            excluded.add(c)

    features = candidate_features(df, excluded)
    print(f"\nValid dated trades: {len(df):,}")
    print(f"Date range: {df['_entry_dt'].min()} to {df['_entry_dt'].max()}")
    print(f"Outcome field: {outcome_col} ({outcome_kind})")
    print(f"Outcome classes: wins={int(df['_target'].sum()):,}, losses={int((1-df['_target']).sum()):,}")
    print(f"Candidate entry-time features found: {len(features)}")
    if features:
        print("Features:", ", ".join(features))

    if len(features) == 0:
        print("\nSTOP: This ledger contains trade outcomes/timestamps but no usable entry-time feature columns.")
        print("The offline market bars alone do not identify which TTrades concepts were true at each entry.")
        print("The correct next step is to export entry-time feature snapshots from QuantForge's existing")
        print("TTrades engines for each candidate trade. This script intentionally will not invent them.")
        return 3

    # Remove columns that are almost entirely missing or constant.
    usable = []
    for c in features:
        if numeric_series(df[c]).notna().mean() >= 0.70:
            if numeric_series(df[c]).nunique(dropna=True) > 1:
                usable.append(c)
        elif df[c].nunique(dropna=True) > 1:
            usable.append(c)
    features = usable
    if not features:
        print("\nSTOP: Candidate columns did not survive feature-quality checks.")
        return 3

    # Sample-size target is explicit and data-dependent rather than a made-up universal rule.
    # For a compact regularized model, use 20 observations per feature per class as a
    # conservative screening floor, then target 2.5x that floor.
    minority = int(df["_target"].value_counts().min())
    min_per_class = max(100, 20 * len(features))
    target_total = int(np.ceil(2.5 * min_per_class * 2))
    print(f"\nFeature count: {len(features)}")
    print(f"Minority class count: {minority:,}")
    print(f"Screening floor: {min_per_class:,} observations per class")
    print(f"2.5x target: approximately {target_total:,} total trades")
    if minority < min_per_class:
        print("WARNING: Current sample is below the screening floor. Results will be exploratory only.")

    # Chronological 60/20/20 split.
    n = len(df)
    train_end = int(n * 0.60)
    val_end = int(n * 0.80)
    train = df.iloc[:train_end].copy()
    val = df.iloc[train_end:val_end].copy()
    test = df.iloc[val_end:].copy()

    if min(train["_target"].value_counts().min(), val["_target"].value_counts().min(),
           test["_target"].value_counts().min()) < 5:
        print("\nSTOP: One of the chronological splits has too few examples of a class.")
        return 3

    try:
        from sklearn.compose import ColumnTransformer
        from sklearn.impute import SimpleImputer
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import OneHotEncoder, StandardScaler
        from sklearn.linear_model import LogisticRegression
        from sklearn.ensemble import HistGradientBoostingClassifier
        from sklearn.metrics import roc_auc_score
    except Exception as exc:
        print(f"\nSTOP: scikit-learn import failed: {exc}")
        print("Install with: python -m pip install -U scikit-learn joblib")
        return 2

    numeric_features = [c for c in features if numeric_series(train[c]).notna().mean() >= 0.70]
    categorical_features = [c for c in features if c not in numeric_features]

    transformers = []
    if numeric_features:
        transformers.append(("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scale", StandardScaler()),
        ]), numeric_features))
    if categorical_features:
        transformers.append(("cat", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]), categorical_features))

    prep = ColumnTransformer(transformers, remainder="drop")
    models = {
        "logistic": Pipeline([
            ("prep", prep),
            ("model", LogisticRegression(max_iter=2000, class_weight="balanced", C=0.25)),
        ]),
        "hist_gradient_boosting": Pipeline([
            ("prep", prep),
            ("model", HistGradientBoostingClassifier(
                max_iter=100, learning_rate=0.05, max_leaf_nodes=7,
                l2_regularization=2.0, random_state=42
            )),
        ]),
    }

    X_train, y_train = train[features], train["_target"]
    X_val, y_val = val[features], val["_target"]
    X_test = test[features]

    fitted = {}
    for name, model in models.items():
        try:
            model.fit(X_train, y_train)
            fitted[name] = model
            val_probs = model.predict_proba(X_val)[:, 1]
            auc = roc_auc_score(y_val, val_probs) if y_val.nunique() == 2 else float("nan")
            print(f"\n{name}: validation ROC-AUC={auc:.4f}" if np.isfinite(auc) else f"\n{name}: validation ROC-AUC unavailable")
        except Exception as exc:
            print(f"\nModel {name} skipped: {exc}")

    if not fitted:
        print("\nSTOP: No model trained successfully.")
        return 3

    # Select the model and threshold using validation only. Prefer AUC; choose threshold
    # to retain at least 50% of validation trades, maximizing mean outcome if R/PnL exists.
    val_scores = {}
    for name, model in fitted.items():
        probs = model.predict_proba(X_val)[:, 1]
        auc = roc_auc_score(y_val, probs) if y_val.nunique() == 2 else 0.5
        val_scores[name] = (auc, probs)
    best_name = max(val_scores, key=lambda k: val_scores[k][0])
    best_model = fitted[best_name]
    val_probs = val_scores[best_name][1]

    thresholds = np.unique(np.quantile(val_probs, np.linspace(0.0, 0.50, 51)))
    best_threshold = float(np.min(val_probs))
    best_val_score = -np.inf
    val_outcomes = numeric_series(val[outcome_col])
    for threshold in thresholds:
        mask = val_probs >= threshold
        if mask.sum() < max(20, int(0.50 * len(val))):
            continue
        if outcome_kind in ("R", "PnL"):
            score = numeric_series(val.loc[mask, outcome_col]).mean()
        else:
            score = val.loc[mask, "_target"].mean()
        if pd.notna(score) and score > best_val_score:
            best_val_score = float(score)
            best_threshold = float(threshold)

    test_probs = best_model.predict_proba(X_test)[:, 1]
    test = test.copy()
    test["_ml_probability"] = test_probs
    ml_test = test.loc[test["_ml_probability"] >= best_threshold].copy()

    # Baseline is every original rule-generated trade in the same test window.
    results = [
        report_metrics("Rule-based baseline (all test trades)", test, outcome_col, outcome_kind),
        report_metrics(f"ML-filtered ({best_name})", ml_test, outcome_col, outcome_kind),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(results).to_csv(OUT_DIR / "comparison_metrics.csv", index=False)
    test.to_csv(OUT_DIR / "eurusd_test_predictions.csv", index=False)

    summary = {
        "pair": "EURUSD",
        "trade_file": str(trade_path),
        "market_bar_file": str(bar_path) if bar_path else None,
        "rows_after_valid_timestamp_and_outcome": int(len(df)),
        "date_start_utc": str(df["_entry_dt"].min()),
        "date_end_utc": str(df["_entry_dt"].max()),
        "outcome_column": outcome_col,
        "outcome_kind": outcome_kind,
        "features_used": features,
        "split": {"train": len(train), "validation": len(val), "test": len(test)},
        "selected_model": best_name,
        "validation_selected_threshold": best_threshold,
        "sample_size_screening_floor_per_class": min_per_class,
        "approx_2_5x_total_trade_target": target_total,
        "warning": "Exploratory only. This is not a live-trading approval or proof of robustness.",
        "results": results,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print("\n" + "=" * 72)
    print("HELD-OUT EURUSD COMPARISON (chronological final 20%)")
    print("=" * 72)
    print(pd.DataFrame(results).to_string(index=False))
    print(f"\nSelected model: {best_name}")
    print(f"Threshold chosen on validation only: {best_threshold:.5f}")
    print(f"\nSaved reports to: {OUT_DIR.relative_to(ROOT)}")
    print("Files: comparison_metrics.csv, eurusd_test_predictions.csv, summary.json")
    print("\nNOTE: This is an initial offline experiment, not a deployment decision.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
