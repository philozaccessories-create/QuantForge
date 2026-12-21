from pathlib import Path
import json
import pandas as pd

ROOT = Path.home() / "QuantForge"
RUN = "20261221_101430"

folder = ROOT / "data/features/structure_hierarchy_v02" / RUN
report_dir = ROOT / "reports/market_behaviour"
report_dir.mkdir(parents=True, exist_ok=True)

results = []

print("\nSTRUCTURE HIERARCHY V0.2 — VALIDATION AUDIT")
print("=" * 65)

for path in sorted(folder.glob("*_structure_hierarchy_v02.parquet")):
    df = pd.read_parquet(path)
    symbol = path.name.split("_")[0]

    checks = {}

    # Check source candle timestamps.
    checks["duplicate_candle_timestamps"] = int(
        df["timestamp_utc"].duplicated().sum()
    )

    for direction in ["low", "high"]:
        st = f"short_term_{direction}"
        it = f"intermediate_term_{direction}"

        st_flag = df[f"{st}_confirmed"].eq(True)
        it_flag = df[f"{it}_confirmed"].eq(True)

        st_pivots = pd.to_datetime(
            df.loc[st_flag, f"{st}_pivot_timestamp"], utc=True
        ).dropna()

        it_pivots = pd.to_datetime(
            df.loc[it_flag, f"{it}_pivot_timestamp"], utc=True
        ).dropna()

        st_available = pd.to_datetime(
            df.loc[st_flag, f"{st}_available_at_utc"], utc=True
        )

        it_available = pd.to_datetime(
            df.loc[it_flag, f"{it}_available_at_utc"], utc=True
        )

        # Every intermediate pivot must exist as a short-term pivot.
        st_set = set(st_pivots)
        missing_from_st = sum(p not in st_set for p in it_pivots)

        # Check that confirmation is not earlier than the pivot.
        it_pivot_times = pd.to_datetime(
            df.loc[it_flag, f"{it}_pivot_timestamp"], utc=True
        )

        invalid_availability = int(
            (it_available < it_pivot_times).fillna(False).sum()
        )

        checks[f"{direction}_st_confirmed"] = int(st_flag.sum())
        checks[f"{direction}_it_confirmed"] = int(it_flag.sum())
        checks[f"{direction}_it_not_in_st"] = int(missing_from_st)
        checks[f"{direction}_duplicate_it_pivots"] = int(
            it_pivots.duplicated().sum()
        )
        checks[f"{direction}_invalid_availability"] = invalid_availability

        checks[f"{direction}_st_missing_pivot_timestamp"] = int(
            df.loc[st_flag, f"{st}_pivot_timestamp"].isna().sum()
        )
        checks[f"{direction}_it_missing_pivot_timestamp"] = int(
            df.loc[it_flag, f"{it}_pivot_timestamp"].isna().sum()
        )

    passed = (
        checks["duplicate_candle_timestamps"] == 0
        and checks["low_it_not_in_st"] == 0
        and checks["high_it_not_in_st"] == 0
        and checks["low_duplicate_it_pivots"] == 0
        and checks["high_duplicate_it_pivots"] == 0
        and checks["low_invalid_availability"] == 0
        and checks["high_invalid_availability"] == 0
        and checks["low_st_missing_pivot_timestamp"] == 0
        and checks["high_st_missing_pivot_timestamp"] == 0
        and checks["low_it_missing_pivot_timestamp"] == 0
        and checks["high_it_missing_pivot_timestamp"] == 0
    )

    result = {
        "symbol": symbol,
        "rows": len(df),
        "passed": passed,
        "checks": checks,
    }
    results.append(result)

    print(f"\n{symbol}: {'PASS' if passed else 'CHECK FAILED'}")
    for name, value in checks.items():
        print(f"  {name}: {value}")

overall = bool(results) and all(r["passed"] for r in results)

report = {
    "version": "structure_hierarchy_v02_audit",
    "run_id": RUN,
    "overall_pass": overall,
    "files_audited": len(results),
    "results": results,
    "limitations": [
        "This checks internal consistency, not independent source fidelity.",
        "It does not independently reconstruct the neighbouring-pivot confirmation sequence.",
        "It does not validate long-term structure."
    ]
}

output = report_dir / "structure_hierarchy_v02_validation.json"
output.write_text(json.dumps(report, indent=2))

print("\n" + "=" * 65)
print("OVERALL:", "PASS" if overall else "CHECK REQUIRED")
print("Report:", output)
