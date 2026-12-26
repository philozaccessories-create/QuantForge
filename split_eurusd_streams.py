import pandas as pd
from pathlib import Path

source = Path.home() / (
    "Library/Application Support/net.metaquotes.wine.metatrader5/"
    "drive_c/Program Files/MetaTrader 5/MQL5/Files/"
    "mt5_collector/EURUSD/m1_bars.csv"
)

out = Path("data/market/eurusd_recovered")
out.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(source, on_bad_lines="skip", engine="python")

required = [
    "timestamp_utc", "open", "high", "low", "close",
    "tick_volume", "spread", "real_volume"
]
missing = set(required) - set(df.columns)
if missing:
    raise SystemExit(f"Missing required columns: {sorted(missing)}")

df = df[required].copy()
df["timestamp_utc"] = pd.to_datetime(
    df["timestamp_utc"], utc=True, errors="coerce"
)
df = df.dropna(subset=["timestamp_utc", "open", "high", "low", "close"])

before = len(df)
df = df.drop_duplicates()
print("Exact duplicate rows removed:", before - len(df))

groups = df.groupby("timestamp_utc", sort=True)
a, b = [], []
ambiguous = []

for timestamp, group in groups:
    group = group.sort_values(["open", "close"]).drop_duplicates()

    if len(group) > 2:
        ambiguous.append((timestamp, len(group)))
        continue

    if len(group) == 1:
        a.append(group.iloc[0])
        b.append(group.iloc[0])
    else:
        a.append(group.iloc[0])
        b.append(group.iloc[1])

if ambiguous:
    raise SystemExit(
        f"Found {len(ambiguous)} timestamps with more than two "
        f"distinct candles. No candidate files written."
    )

for name, rows in [("A", a), ("B", b)]:
    result = pd.DataFrame(rows).sort_values("timestamp_utc")
    result.to_csv(out / f"EURUSD_M1_candidate_{name}.csv", index=False)

    ts = result["timestamp_utc"]
    print(f"\nCandidate {name}")
    print("Rows:", len(result))
    print("First:", ts.min())
    print("Last:", ts.max())
    print("Duplicate timestamps:", ts.duplicated().sum())
    print("Saved:", out / f"EURUSD_M1_candidate_{name}.csv")

print("\nOriginal source preserved.")
print("Candidates are separated, NOT yet certified as the correct feed.")
