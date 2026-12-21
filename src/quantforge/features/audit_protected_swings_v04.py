from pathlib import Path
import json
import pandas as pd

HOME = Path.home()

V03 = HOME / "QuantForge/data/features/protected_swings_v03/20261221_053522"
V04 = HOME / "QuantForge/data/features/protected_swings_v04/20261221_054136"

REPORT_DIR = HOME / "QuantForge/reports/market_behaviour"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

report = {
    "engine": "Protected Swing Engine v0.4",
    "comparison": {},
    "checks": {},
    "instruments": {}
}


def load_files(folder):
    result = {}
    for path in folder.glob("*.parquet"):
        df = pd.read_parquet(path)
        symbol = path.name.split("_")[0]
        result[symbol] = df
    return result


old = load_files(V03)
new = load_files(V04)

for symbol in sorted(set(old) | set(new)):
    if symbol not in old or symbol not in new:
        print(f"{symbol}: missing v0.3 or v0.4 dataset")
        continue

    a = old[symbol].copy()
    b = new[symbol].copy()

    for df in (a, b):
        for col in [
            "available_at_utc",
            "invalidation_time_utc",
            "htf_open_utc",
            "htf_close_utc",
            "ltf_cisd_event_utc",
        ]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], utc=True)

    if "poi_touch_time_utc" in b.columns:
        b["poi_touch_time_utc"] = pd.to_datetime(
            b["poi_touch_time_utc"], utc=True
        )

    old_count = len(a)
    new_count = len(b)

    invalidated = (
        b["status"].eq("invalidated").sum()
        if "status" in b else 0
    )

    still_confirmed = (
        b["status"].eq("confirmed").sum()
        if "status" in b else 0
    )

    delays = (
        b.loc[b["status"].eq("invalidated"),
              "invalidation_time_utc"]
        - b.loc[b["status"].eq("invalidated"),
                "available_at_utc"]
    ).dt.total_seconds() / 3600

    # Check ordering of POI touch, CISD and availability.
    ordering = {}
    if "poi_touch_time_utc" in b.columns:
        ordering["poi_before_cisd"] = int(
            (b["poi_touch_time_utc"] < b["ltf_cisd_event_utc"]).sum()
        )
        ordering["cisd_before_availability"] = int(
            (b["ltf_cisd_event_utc"] < b["available_at_utc"]).sum()
        )
        ordering["same_or_late_poi_touch"] = int(
            (b["poi_touch_time_utc"] >= b["ltf_cisd_event_utc"]).sum()
        )
    else:
        ordering["poi_touch_timestamp_missing"] = True

    # Duplicate event checks.
    duplicate_columns = [
        c for c in [
            "direction",
            "htf_open_utc",
            "ltf_cisd_event_utc",
            "protected_level"
        ] if c in b.columns
    ]

    duplicates = (
        int(b.duplicated(subset=duplicate_columns).sum())
        if duplicate_columns else None
    )

    # Compare v0.3 and v0.4 using common event identifiers.
    common = [
        c for c in [
            "direction",
            "htf_open_utc",
            "ltf_cisd_event_utc"
        ] if c in a.columns and c in b.columns
    ]

    if common:
        old_keys = set(map(tuple, a[common].astype(str).to_numpy()))
        new_keys = set(map(tuple, b[common].astype(str).to_numpy()))
        retained = len(old_keys & new_keys)
    else:
        retained = None

    poi_counts = (
        b["poi_type"].value_counts(dropna=False).to_dict()
        if "poi_type" in b else {}
    )

    direction_counts = (
        b["direction"].value_counts(dropna=False).to_dict()
        if "direction" in b else {}
    )

    reason_counts = (
        b["invalidation_reason"].value_counts(dropna=False).to_dict()
        if "invalidation_reason" in b else {}
    )

    report["instruments"][symbol] = {
        "v03_events": old_count,
        "v04_events": new_count,
        "event_reduction": old_count - new_count,
        "v04_invalidated": int(invalidated),
        "v04_still_confirmed": int(still_confirmed),
        "v04_invalidation_rate_pct": round(
            invalidated / new_count * 100, 2
        ) if new_count else None,
        "median_invalidation_hours": (
            round(float(delays.median()), 2)
            if len(delays.dropna()) else None
        ),
        "mean_invalidation_hours": (
            round(float(delays.mean()), 2)
            if len(delays.dropna()) else None
        ),
        "poi_types": poi_counts,
        "directions": direction_counts,
        "invalidation_reasons": reason_counts,
        "ordering_checks": ordering,
        "duplicate_events": duplicates,
        "matching_v03_events": retained
    }

    print(f"\n{symbol}")
    print("-" * 45)
    print(f"v0.3 events: {old_count}")
    print(f"v0.4 events: {new_count}")
    print(f"Invalidated: {invalidated}")
    print(f"Still confirmed: {still_confirmed}")
    print(f"Median invalidation hours: {delays.median():.2f}")
    print(f"Duplicate events: {duplicates}")
    print(f"Matching v0.3 events: {retained}")
    print("POI types:", poi_counts)
    print("Ordering:", ordering)

report["comparison"]["v03_total"] = sum(
    len(df) for df in old.values()
)
report["comparison"]["v04_total"] = sum(
    len(df) for df in new.values()
)

report["comparison"]["reduction"] = (
    report["comparison"]["v03_total"]
    - report["comparison"]["v04_total"]
)

report["comparison"]["reduction_pct"] = round(
    report["comparison"]["reduction"]
    / report["comparison"]["v03_total"] * 100, 2
) if report["comparison"]["v03_total"] else None

json_path = REPORT_DIR / "protected_swings_v04_audit.json"
json_path.write_text(json.dumps(report, indent=2, default=str))

print("\n" + "=" * 55)
print("PROTECTED SWING V0.4 AUDIT COMPLETE")
print("=" * 55)
print("v0.3 total:", report["comparison"]["v03_total"])
print("v0.4 total:", report["comparison"]["v04_total"])
print("Reduction:", report["comparison"]["reduction"])
print("Reduction %:", report["comparison"]["reduction_pct"])
print("Report:", json_path)
