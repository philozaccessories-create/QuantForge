from pathlib import Path
from datetime import datetime
import json
import pandas as pd

ROOT = Path.home() / "QuantForge"
INPUT = ROOT / "data" / "features" / "market_behaviour_v01"
OUTPUT = ROOT / "data" / "features" / "behaviour_transitions_v01"
REPORTS = ROOT / "reports" / "market_behaviour"

OUTPUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

STATES = [
    "consolidation",
    "expansion",
    "retracement",
    "continuation",
    "transition"
]

def build_transitions(df):
    df = df.copy()

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True, errors="coerce"
    )
    df = df.dropna(subset=["timestamp_utc"])
    df = df.sort_values("timestamp_utc").reset_index(drop=True)

    state = df["behaviour_state"].astype("string")

    # Previous state: historical information only.
    df["previous_behaviour_state"] = state.shift(1)

    df["state_changed"] = (
        state != df["previous_behaviour_state"]
    ).fillna(False)

    # First candle begins the first episode.
    if len(df):
        df.loc[0, "state_changed"] = True

    # Convert nullable PyArrow boolean to a NumPy-compatible integer.
    # This avoids PyArrow bool cumsum incompatibility.
    df["episode_id"] = (
        df["state_changed"]
        .fillna(False)
        .astype("int64")
        .cumsum()
    )

    # Number of candles spent in the current episode so far.
    df["bars_in_current_state"] = (
        df.groupby("episode_id").cumcount() + 1
    )

    df["transition_version"] = "0.1"

    # Episode table
    episodes = (
        df.groupby("episode_id", sort=True)
        .agg(
            state=("behaviour_state", "first"),
            start_utc=("timestamp_utc", "first"),
            end_utc=("timestamp_utc", "last"),
            duration_bars=("timestamp_utc", "size")
        )
        .reset_index()
    )

    episodes["previous_state"] = episodes["state"].shift(1)
    episodes["next_state_observed"] = episodes["state"].shift(-1)

    # The final episode is still ongoing in the available dataset.
    episodes["episode_status"] = "completed"
    if len(episodes):
        episodes.loc[
            episodes.index[-1], "episode_status"
        ] = "ongoing_at_dataset_end"

    # Transition matrix: counts only observed state changes.
    transitions = episodes.dropna(subset=["previous_state"]).copy()

    counts = pd.crosstab(
        transitions["previous_state"],
        transitions["state"]
    ).reindex(index=STATES, columns=STATES, fill_value=0)

    probabilities = counts.div(
        counts.sum(axis=1).replace(0, pd.NA), axis=0
    )

    return df, episodes, counts, probabilities


def main():
    print("\nQUANTFORGE — BEHAVIOUR TRANSITION ENGINE v0.1")
    print("=" * 65)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    summaries = []

    for symbol_dir in sorted(INPUT.iterdir()):
        if not symbol_dir.is_dir():
            continue

        files = sorted(symbol_dir.glob("*.parquet"))
        if not files:
            continue

        # Use the latest available behaviour dataset.
        source = files[-1]

        print(f"\nProcessing: {symbol_dir.name}")
        print("Source:", source.name)

        try:
            df = pd.read_parquet(source)

            required = ["timestamp_utc", "behaviour_state"]
            missing = [c for c in required if c not in df.columns]

            if missing:
                print("SKIPPED — missing:", missing)
                continue

            enriched, episodes, counts, probabilities = (
                build_transitions(df)
            )

            symbol = symbol_dir.name
            destination = OUTPUT / symbol
            destination.mkdir(parents=True, exist_ok=True)

            feature_file = destination / (
                f"{symbol}_transitions_v01_{stamp}.parquet"
            )
            episode_file = destination / (
                f"{symbol}_episodes_v01_{stamp}.csv"
            )
            matrix_file = destination / (
                f"{symbol}_transition_counts_v01_{stamp}.csv"
            )
            probability_file = destination / (
                f"{symbol}_transition_probabilities_v01_{stamp}.csv"
            )

            enriched.to_parquet(feature_file, index=False)
            episodes.to_csv(episode_file, index=False)
            counts.to_csv(matrix_file)
            probabilities.to_csv(probability_file)

            state_counts = (
                episodes["state"].value_counts().to_dict()
            )

            summary = {
                "symbol": symbol,
                "source": str(source),
                "feature_output": str(feature_file),
                "episode_output": str(episode_file),
                "rows": len(enriched),
                "episodes": len(episodes),
                "state_episode_counts": state_counts,
                "transition_counts": counts.to_dict(),
                "transition_probabilities": probabilities.to_dict(),
                "version": "0.1"
            }

            summaries.append(summary)

            print("Candles:", f"{len(enriched):,}")
            print("Episodes:", f"{len(episodes):,}")
            print("State changes:", int(enriched["state_changed"].sum()))
            print("\nObserved transition counts:")
            print(counts.to_string())
            print("\nTransition probabilities:")
            print(probabilities.round(3).to_string())

        except Exception as exc:
            print("ERROR:", repr(exc))

    report = REPORTS / f"behaviour_transitions_v01_{stamp}.json"
    report.write_text(json.dumps(summaries, indent=2, default=str))

    print("\n" + "=" * 65)
    print("TRANSITION ENGINE COMPLETE")
    print("Datasets processed:", len(summaries))
    print("Report:", report)
    print("Original data and v0.1 labels were not modified.")


if __name__ == "__main__":
    main()
