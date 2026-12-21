from pathlib import Path
from datetime import datetime, timezone
import pandas as pd

PROJECT = Path.home() / "QuantForge"
ROOT = PROJECT / "data/features/behaviour_validation_v02"
REPORTS = PROJECT / "reports/market_behaviour"

runs = sorted(
    [p for p in ROOT.iterdir() if p.is_dir()],
    key=lambda p: p.name
)

if not runs:
    raise SystemExit("No v0.2 validation runs found.")

run = runs[-1]

events_file = run / "event_outcomes_v02.csv"
summary_file = run / "validation_summary_v02.csv"

if not events_file.exists() or not summary_file.exists():
    raise SystemExit("Required v0.2 output files are missing.")

events = pd.read_csv(events_file)
summary = pd.read_csv(summary_file)

# Focus on the reduced-overlap directional sample.
sample = events[
    events["non_overlapping"].astype(str).str.lower().isin(
        ["true", "1"]
    )
    & events["direction"].isin([-1, 1])
].copy()

if sample.empty:
    raise SystemExit("No valid directional observations found.")

REPORTS.mkdir(parents=True, exist_ok=True)

lines = []

def add(text=""):
    lines.append(str(text))

def section(title):
    add()
    add("=" * 78)
    add(title.upper())
    add("=" * 78)

def fmt(value, digits=3):
    if pd.isna(value):
        return "N/A"
    return f"{value:.{digits}f}"

# ---------------------------------------------------------
# REPORT HEADER
# ---------------------------------------------------------

add("# QUANTFORGE")
add("# Behaviour Validation Engine v0.2 — Research Report")
add()
add(f"Run ID: {run.name}")
add(
    "Report generated (UTC): "
    + datetime.now(timezone.utc).isoformat()
)
add()
add("## 1. Executive summary")
add()

add(
    f"- Total event-horizon observations generated: "
    f"{len(events):,}"
)
add(
    f"- Reduced-overlap observations selected: "
    f"{int(events['non_overlapping'].sum()):,}"
)
add(
    f"- Directional observations analysed: "
    f"{len(sample):,}"
)
add(
    f"- Instruments: "
    f"{', '.join(sorted(sample['symbol'].unique()))}"
)
add(
    f"- Behaviour states: "
    f"{', '.join(sorted(sample['behaviour_state'].unique()))}"
)
add(
    f"- Evaluation horizons: "
    f"{', '.join(map(str, sorted(sample['horizon_bars'].unique())))} bars"
)

overall_accuracy = sample["directional_accuracy"].mean()
overall_return = sample["signed_close_return_atr"].mean()

add()
add(f"- Overall directional accuracy: {fmt(overall_accuracy * 100, 2)}%")
add(f"- Overall mean signed close return: {fmt(overall_return)} ATR")

add()
add(
    "These are descriptive measurements of the current provisional "
    "behaviour labels and EMA-based direction classifier. They do not "
    "establish a profitable trading strategy."
)

# ---------------------------------------------------------
# METHODOLOGY
# ---------------------------------------------------------

section("2. Methodology")

add("- Entry reference: close of the event candle.")
add("- Measurement begins on the next candle.")
add("- MFE: maximum favourable movement within the future window.")
add("- MAE: maximum adverse movement within the future window.")
add("- MFE and MAE are also divided by event-time ATR.")
add("- Direction comes from the event-time trend_direction field.")
add("- Directional accuracy measures whether the final future close "
    "is favourable to that direction.")
add("- Horizons: 5, 15, 30 and 60 subsequent bars.")
add("- Neutral-direction events are excluded from directional metrics.")
add("- Reduced-overlap selection is performed separately for each "
    "symbol, behaviour state, direction and horizon.")
add("- Transaction costs are not included.")

# ---------------------------------------------------------
# POOLED RESULTS
# ---------------------------------------------------------

section("3. Pooled results by behaviour and direction")

pooled = (
    sample.groupby([
        "behaviour_state",
        "trend_direction",
        "horizon_bars"
    ])
    .agg(
        observations=("direction", "size"),
        accuracy=("directional_accuracy", "mean"),
        mfe=("mfe_atr", "mean"),
        mae=("mae_atr", "mean"),
        signed_return=("signed_close_return_atr", "mean"),
        median_return=("signed_close_return_atr", "median")
    )
    .reset_index()
    .sort_values([
        "behaviour_state",
        "trend_direction",
        "horizon_bars"
    ])
)

add()
add("| Behaviour | Direction | Bars | N | Accuracy | Mean MFE | Mean MAE | Mean return | Median return |")
add("|---|---|---:|---:|---:|---:|---:|---:|---:|")

for _, r in pooled.iterrows():
    add(
        f"| {r.behaviour_state} "
        f"| {r.trend_direction} "
        f"| {int(r.horizon_bars)} "
        f"| {int(r.observations):,} "
        f"| {fmt(r.accuracy * 100, 2)}% "
        f"| {fmt(r.mfe)} "
        f"| {fmt(r.mae)} "
        f"| {fmt(r.signed_return)} "
        f"| {fmt(r.median_return)} |"
    )

# ---------------------------------------------------------
# INSTRUMENT COMPARISON
# ---------------------------------------------------------

section("4. Instrument consistency")

instrument = (
    sample.groupby([
        "behaviour_state",
        "trend_direction",
        "horizon_bars",
        "symbol"
    ])
    .agg(
        observations=("direction", "size"),
        accuracy=("directional_accuracy", "mean"),
        signed_return=("signed_close_return_atr", "mean")
    )
    .reset_index()
)

consistency = (
    instrument.groupby([
        "behaviour_state",
        "trend_direction",
        "horizon_bars"
    ])
    .agg(
        instruments=("symbol", "nunique"),
        positive_return_instruments=(
            "signed_return",
            lambda x: int((x > 0).sum())
        ),
        average_symbol_return=("signed_return", "mean"),
        lowest_symbol_return=("signed_return", "min"),
        highest_symbol_return=("signed_return", "max")
    )
    .reset_index()
)

add()
add(
    "| Behaviour | Direction | Bars | Instruments | Positive instruments | "
    "Average symbol return | Lowest | Highest |"
)
add("|---|---|---:|---:|---:|---:|---:|---:|")

for _, r in consistency.iterrows():
    add(
        f"| {r.behaviour_state} "
        f"| {r.trend_direction} "
        f"| {int(r.horizon_bars)} "
        f"| {int(r.instruments)} "
        f"| {int(r.positive_return_instruments)}/{int(r.instruments)} "
        f"| {fmt(r.average_symbol_return)} "
        f"| {fmt(r.lowest_symbol_return)} "
        f"| {fmt(r.highest_symbol_return)} |"
    )

# ---------------------------------------------------------
# STRONGEST AND WEAKEST CANDIDATES
# ---------------------------------------------------------

section("5. Preliminary observations")

eligible = pooled[
    pooled["observations"] >= 100
].copy()

if not eligible.empty:
    best = eligible.sort_values(
        "signed_return", ascending=False
    ).head(5)

    add("### Highest mean signed returns")
    add()
    for _, r in best.iterrows():
        add(
            f"- {r.behaviour_state}, {r.trend_direction}, "
            f"{int(r.horizon_bars)} bars: "
            f"{fmt(r.signed_return)} ATR; "
            f"accuracy {fmt(r.accuracy * 100, 2)}%; "
            f"N={int(r.observations):,}."
        )

    worst = eligible.sort_values(
        "signed_return", ascending=True
    ).head(5)

    add()
    add("### Lowest mean signed returns")
    add()
    for _, r in worst.iterrows():
        add(
            f"- {r.behaviour_state}, {r.trend_direction}, "
            f"{int(r.horizon_bars)} bars: "
            f"{fmt(r.signed_return)} ATR; "
            f"accuracy {fmt(r.accuracy * 100, 2)}%; "
            f"N={int(r.observations):,}."
        )
else:
    add("Insufficient groups with at least 100 observations.")

# ---------------------------------------------------------
# LIMITATIONS AND NEXT WORK
# ---------------------------------------------------------

section("6. Limitations")

limitations = [
    "The five behaviour labels are provisional rule-based classifications.",
    "The EMA-based trend direction has not demonstrated predictive "
    "advantage yet.",
    "Reduced-overlap windows can still overlap across different "
    "behaviour-state or direction groups.",
    "The observations come from only three instruments.",
    "The instruments may share market-wide influences; they are not "
    "fully independent markets.",
    "MFE and MAE do not account for the order in which price reached "
    "favourable and adverse levels.",
    "No spread, commission, slippage or execution costs are included.",
    "The results have not yet been tested on a separate unseen period.",
    "The event selection and classification rules may introduce "
    "selection bias."
]

for item in limitations:
    add(f"- {item}")

section("7. Research conclusions")

add(
    "This experiment measures the behaviour of price after provisional "
    "state-entry events. It does not yet demonstrate that the current "
    "state labels or trend classifier can produce a repeatable trading edge."
)
add()
add(
    "A candidate behaviour should only advance toward strategy testing "
    "if its results are sufficiently consistent across instruments, "
    "time periods and independent samples, and remain meaningful after "
    "realistic trading costs."
)
add()
add(
    "The next research priorities are to validate the state definitions, "
    "test alternative causal direction/structure features, separate "
    "training and unseen evaluation periods, and build realistic "
    "execution-cost modelling."
)

section("8. Source files and reproducibility")

add(f"- Run directory: `{run}`")
add(f"- Event outcomes: `{events_file}`")
add(f"- Original validation summary: `{summary_file}`")
add("- Original v0.1 and v0.2 datasets were not modified.")
add("- This report is generated from the saved v0.2 event outcomes.")

# ---------------------------------------------------------
# SAVE REPORT
# ---------------------------------------------------------

report_path = (
    REPORTS / f"behaviour_validation_v02_report_{run.name}.md"
)

report_path.write_text(
    "\n".join(lines) + "\n",
    encoding="utf-8"
)

# Save reusable analysis tables too.
pooled_path = (
    REPORTS / f"behaviour_validation_v02_pooled_{run.name}.csv"
)

consistency_path = (
    REPORTS / f"behaviour_validation_v02_consistency_{run.name}.csv"
)

pooled.to_csv(pooled_path, index=False)
consistency.to_csv(consistency_path, index=False)

print("\n" + "=" * 65)
print("QUANTFORGE — V0.2 REPORT GENERATED")
print("=" * 65)
print(f"\nReport: {report_path}")
print(f"Pooled results: {pooled_path}")
print(f"Instrument consistency: {consistency_path}")
print("\nReport generation complete.")
