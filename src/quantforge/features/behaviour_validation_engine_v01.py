from pathlib import Path
from datetime import datetime
import pandas as pd
import numpy as np

ROOT = Path.home() / "QuantForge"
INPUT = ROOT / "data" / "features" / "market_behaviour_v01"
OUTPUT = ROOT / "data" / "features" / "behaviour_validation_v01"
REPORTS = ROOT / "reports" / "market_behaviour"

OUTPUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

HORIZONS = [5, 15, 30, 60]
STATES = [
    "consolidation", "expansion",
    "retracement", "continuation", "transition"
]

def analyse(source, stamp):
    symbol = source.parent.name
    df = pd.read_parquet(source)

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True, errors="coerce"
    )
    df = df.dropna(subset=["timestamp_utc"])
    df = df.sort_values("timestamp_utc").reset_index(drop=True)

    close = pd.to_numeric(df["close"], errors="coerce")
    state = df["behaviour_state"].astype("string")

    # Identify the first candle of each new behavioural episode.
    changed = state.ne(state.shift(1)).fillna(True)
    changed = changed.astype("int64")

    df["episode_id"] = changed.cumsum()
    df["state_entry"] = changed.astype(bool)

    episodes = (
        df.groupby("episode_id")
        .agg(
            state=("behaviour_state", "first"),
            start_utc=("timestamp_utc", "first"),
            duration_bars=("timestamp_utc", "size")
        )
        .reset_index()
    )

    episodes["symbol"] = symbol

    duration = (
        episodes.groupby("state")["duration_bars"]
        .agg(
            episodes="count",
            mean_bars="mean",
            median_bars="median",
            p90_bars=lambda x: x.quantile(0.90),
            max_bars="max"
        )
        .reset_index()
    )
    duration["symbol"] = symbol

    # Evaluate price movement after each state begins.
    # These forward returns are outcomes, NOT model input features.
    events = df.loc[
        df["state_entry"],
        ["timestamp_utc", "close", "behaviour_state", "trend_direction"]
    ].copy()

    events = events.rename(columns={
        "timestamp_utc": "event_timestamp_utc",
        "close": "entry_close",
        "behaviour_state": "state"
    })

    events["symbol"] = symbol

    direction = events["trend_direction"].map({
        "bullish": 1,
        "bearish": -1
    })

    for horizon in HORIZONS:
        future_close = close.shift(-horizon).reindex(events.index)

        raw_return = future_close.to_numpy() / events["entry_close"].to_numpy() - 1

        events[f"forward_return_{horizon}"] = raw_return

        events[f"trend_aligned_return_{horizon}"] = (
            raw_return * direction.to_numpy()
        )

    outcome_rows = []

    for state_name, group in events.groupby("state"):
        for horizon in HORIZONS:
            raw = group[f"forward_return_{horizon}"].dropna()
            aligned = group[f"trend_aligned_return_{horizon}"].dropna()

            outcome_rows.append({
                "symbol": symbol,
                "state": state_name,
                "horizon_bars": horizon,
                "observations": len(raw),
                "mean_forward_return": raw.mean(),
                "median_forward_return": raw.median(),
                "positive_return_rate": (raw > 0).mean(),
                "mean_trend_aligned_return": aligned.mean(),
                "positive_trend_aligned_rate": (aligned > 0).mean()
            })

    outcomes = pd.DataFrame(outcome_rows)

    return episodes, duration, events, outcomes


def main():
    print("\nQUANTFORGE — BEHAVIOUR VALIDATION ENGINE v0.1")
    print("=" * 70)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    all_episodes = []
    all_durations = []
    all_events = []
    all_outcomes = []

    for folder in sorted(INPUT.iterdir()):
        if not folder.is_dir():
            continue

        files = sorted(folder.glob("*.parquet"))
        if not files:
            continue

        source = files[-1]
        print(f"\nAnalysing {folder.name}: {source.name}")

        try:
            episodes, duration, events, outcomes = analyse(source, stamp)

            all_episodes.append(episodes)
            all_durations.append(duration)
            all_events.append(events)
            all_outcomes.append(outcomes)

            print("Episodes:", f"{len(episodes):,}")
            print("\nEpisode duration:")
            print(duration[
                ["state", "episodes", "mean_bars", "median_bars", "p90_bars"]
            ].round(2).to_string(index=False))

            print("\nForward outcome analysis:")
            print(outcomes[[
                "state", "horizon_bars", "observations",
                "mean_forward_return", "positive_return_rate",
                "mean_trend_aligned_return"
            ]].round(5).to_string(index=False))

        except Exception as exc:
            print("ERROR:", repr(exc))

    if not all_episodes:
        raise RuntimeError("No datasets successfully analysed.")

    episodes = pd.concat(all_episodes, ignore_index=True)
    durations = pd.concat(all_durations, ignore_index=True)
    events = pd.concat(all_events, ignore_index=True)
    outcomes = pd.concat(all_outcomes, ignore_index=True)

    paths = {
        "episodes": OUTPUT / f"episodes_{stamp}.csv",
        "durations": OUTPUT / f"durations_{stamp}.csv",
        "events": OUTPUT / f"forward_outcomes_{stamp}.csv",
        "summary": OUTPUT / f"outcome_summary_{stamp}.csv"
    }

    episodes.to_csv(paths["episodes"], index=False)
    durations.to_csv(paths["durations"], index=False)
    events.to_csv(paths["events"], index=False)
    outcomes.to_csv(paths["summary"], index=False)

    print("\n" + "=" * 70)
    print("VALIDATION COMPLETE")
    print("Instruments:", episodes["symbol"].nunique())
    print("Episodes:", f"{len(episodes):,}")
    print("Outcome observations:", f"{len(events):,}")
    for name, path in paths.items():
        print(f"{name}: {path}")

    print("\nForward outcomes are research measurements,")
    print("not validated trading signals or forecasts.")
    print("No original data or behaviour labels were modified.")


if __name__ == "__main__":
    main()
