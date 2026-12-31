from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from quantforge.reconciliation import (
    BotGuardConfig,
    Candle,
    EngineAdapters,
    POIEvent,
    POIType,
    ProtectedSwingRecord,
    ProtectedSwingStatus,
    RuleProvenance,
    check_pair_and_poi_guards,
    classify_c2_c3,
    compute_confidence_score,
    evaluate_2027_sequential_pipeline,
    evaluate_wick_policy,
    normalize_paper_ledger_rows,
)

UTC = timezone.utc


def find_usdchf_dataset() -> Path | None:
    candidates = [
        ROOT / "data/canonical/USDCHF/USDCHF_M1_20210125_20261229.parquet",
        ROOT / "data/canonical/USDCHF/MT5_USDCHF_052_20261221_041519.parquet",
        Path.home() / "eurusd_adaptive_bot/data/USDCHF_M1.parquet",
        Path.home() / "eurusd_adaptive_bot/data/usdchf_m1.parquet",
        ROOT / "data/USDCHF_M1.parquet",
    ]
    for p in candidates:
        if p.exists() and p.stat().st_size > 0:
            return p
    resolved_root = ROOT / "data/canonical_resolved_v01"
    if resolved_root.exists():
        matches = sorted(resolved_root.rglob("*USDCHF*"))
        for m in matches:
            if m.is_file() and m.stat().st_size > 0:
                return m
    return None


def load_h1_candles_from_file(path: Path) -> list[Candle]:
    import pandas as pd

    df = pd.read_parquet(path) if path.suffix.lower() == ".parquet" else pd.read_csv(path)
    df = df.rename(columns={c: c.lower() for c in df.columns})

    if isinstance(df.index, pd.DatetimeIndex):
        ts = pd.to_datetime(df.index, utc=True)
        df = df.copy()
        df["_ts"] = ts
        ts_col = "_ts"
    else:
        ts_col = next((c for c in ("timestamp_utc", "timestamp", "time", "datetime", "ts", "date") if c in df.columns), None)
        if ts_col is None:
            raise ValueError(f"No timestamp column/index in {path}; cols={list(df.columns)}")
        df[ts_col] = pd.to_datetime(df[ts_col], utc=True)

    for flag_col, expected in (("timestamp_valid", True), ("ohlc_valid", True), ("duplicate_timestamp", False)):
        if flag_col in df.columns:
            df = df[df[flag_col] == expected]
    df = df.dropna(subset=[ts_col]).sort_values(ts_col).set_index(ts_col)
    required = {"open", "high", "low", "close"}
    if not required.issubset(df.columns):
        raise ValueError(f"Missing OHLC columns in {path}; cols={list(df.columns)}")

    h1 = df.resample("1h").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()

    candles: list[Candle] = []
    for ts, row in h1.tail(250).iterrows():
        t_dt = ts.to_pydatetime()
        candles.append(
            Candle(
                timestamp=t_dt,
                close_time=t_dt + timedelta(hours=1),
                open=float(row["open"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
            )
        )
    return candles


def synthetic_usdchf_h1() -> list[Candle]:
    base = 0.8820
    candles: list[Candle] = []
    t0 = datetime(2026, 12, 28, 0, 0, tzinfo=UTC)
    for i in range(40):
        o = base + (i % 5) * 0.0004
        h = o + 0.0018
        l = o - 0.0016
        c = o + 0.0007
        if i % 6 == 4:
            l = o - 0.0028
            c = o - 0.0020
        if i % 6 == 5:
            o = base - 0.0015
            h = base + 0.0014
            l = base - 0.0022
            c = base + 0.0010
        ts = t0 + timedelta(hours=i)
        candles.append(Candle(ts, ts + timedelta(hours=1), o, h, l, c))
    return candles


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--parquet", type=Path, default=None)
    args = parser.parse_args()
    dataset = args.parquet if args.parquet is not None else find_usdchf_dataset()
    if dataset is not None:
        candles = load_h1_candles_from_file(dataset)
        source_label = f"FILE:{dataset}"
    else:
        candles = synthetic_usdchf_h1()
        source_label = "SYNTHETIC_FALLBACK"

    adapters = EngineAdapters(
        protected_swing_fn=lambda _: [],
        section9_fn=lambda _: {"authorized": True, "reason": "ok"},
        section7_fn=lambda _: {"rr": 2.4},
    )
    prop_limits = {"max_daily_loss_r": 3.0, "max_total_drawdown_r": 6.0}
    guard_cfg = BotGuardConfig()

    ledger_rows: list[dict[str, object]] = []
    approved_count = 0
    blocked_count = 0

    for i in range(2, len(candles)):
        c1, c2, c3 = candles[i - 2], candles[i - 1], candles[i]
        closure = classify_c2_c3(c1, c2, c3)
        as_of = c3.close_time + timedelta(minutes=1)

        poi_mid = c3.close - 0.0015 if closure.direction == "BULLISH" else c3.close + 0.0015
        guard_ok, guard_reason, risk_r = check_pair_and_poi_guards(
            instrument="USDCHF",
            spot_price=c3.close,
            poi_mid_price=poi_mid,
            in_red_folder_pause=False,
            in_post_news_window=False,
            base_risk_r=1.0,
            guard=guard_cfg,
        )
        wick_action = evaluate_wick_policy(closure.wick_to_range_ratio, mode="contextual")

        poi = POIEvent(
            event_id=f"usdchf_poi_{i}",
            event_type="POI",
            direction=closure.direction or "BULLISH",
            instrument="USDCHF",
            timeframe="H1",
            formed_at=c1.timestamp,
            confirmed_at=c2.close_time,
            available_at=c2.close_time,
            source_engine="reconciled_backtest",
            rule_id="poi_fvg",
            provenance=RuleProvenance.SOURCE_DEFINED,
            status="ACTIVE",
            poi_type=POIType.FVG,
            lower=poi_mid - 0.0005,
            upper=poi_mid + 0.0005,
            touched_at=c2.close_time,
        )
        ps = ProtectedSwingRecord(
            swing_id=f"usdchf_ps_{i}",
            direction=closure.direction or "BULLISH",
            invalidation_price=c3.low - 0.0010,
            origin_method="FVG_REACTION",
            poi_id=poi.event_id,
            cisd_confirmed_at=c3.timestamp + timedelta(minutes=15),
            available_at=c3.close_time,
            status=ProtectedSwingStatus.PROTECTED,
        )

        res = evaluate_2027_sequential_pipeline(
            as_of=as_of,
            instrument="USDCHF",
            htf_candle=c3,
            closure=closure,
            pois=[poi],
            protected_swing=ps,
            ltf_fractal_aligned=True,
            continuation_confirmed=True,
            adr_remaining_ratio=0.5,
            range_consumed_ratio=0.3,
            adapters=adapters,
            prop_limits=prop_limits,
        )

        confidence = compute_confidence_score(
            bias_aligned=closure.direction is not None,
            poi_matched=guard_ok,
            protected_swing_ready=True,
            timing_early=res.timing_bucket.value == "EARLY",
            adr_ok=True,
            smt_confirmed=False,
        )

        final_decision = res.decision if (guard_ok and res.decision != "WAIT") else "WAIT"
        reason = guard_reason if not guard_ok else res.reason
        if final_decision in ("BUY", "SELL"):
            approved_count += 1
        else:
            blocked_count += 1

        ledger_rows.append(
            {
                "timestamp": c3.close_time.isoformat(),
                "instrument": "USDCHF",
                "decision": final_decision,
                "route": res.daily_bias_route,
                "stage": res.stage_reached,
                "confidence": confidence,
                "risk_r": risk_r if final_decision != "WAIT" else 0.0,
                "wick_action": wick_action.value,
                "status": "OPEN" if final_decision != "WAIT" else "SKIPPED",
                "exit_time_est": None,
                "reason": reason,
            }
        )

    clean_rows = normalize_paper_ledger_rows(ledger_rows)
    print(f"Source: {source_label}")
    print(f"Bars evaluated: {len(clean_rows)} | Approved: {approved_count} | WAIT/Skipped: {blocked_count}")
    for row in clean_rows[-5:]:
        print(row)


if __name__ == "__main__":
    main()
