import csv
import json
from pathlib import Path

from adaptive_risk_engine_v02 import (
    AdaptiveRiskEngine,
    RiskPolicy,
    AccountRules,
)

ROOT = Path.home() / "QuantForge"

OUTPUT_DIR = ROOT / "reports/risk_management"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Existing scenario set from Risk Scenario Simulator v0.1.
SCENARIOS = {
    "five_consecutive_wins": [3, 3, 3, 3, 3],
    "five_consecutive_losses": [-1, -1, -1, -1, -1],
    "win_then_loss": [3, -1],
    "alternating_results": [3, -1, 3, -1, 3, -1, 3, -1],
    "four_losses_then_five_wins": [-1, -1, -1, -1, 3, 3, 3, 3, 3],
    "five_wins_then_loss": [3, 3, 3, 3, 3, -1],
    "partial_wins": [0.5, 0.5, 0.5, -1, 0.5, 0.5],
    "breakeven_interruption": [3, 3, 0, 3, 3, -1],
    "eight_consecutive_losses": [-1] * 8,
    "recovery_sequence": [-1, -1, 3, 3, 3, -1, 3, 3],
}

# Identical strategy behaviour for both account profiles.
# Fixed 1R risk; no progression after wins or losses.
STRATEGY_POLICY = RiskPolicy(
    initial_multiplier=1.0,
    min_multiplier=1.0,
    max_multiplier=1.0,
    win_step=0.0,
    loss_action="hold",
    loss_factor=1.0,
    reset_multiplier=1.0,
    breakeven_action="hold",
    max_consecutive_losses=None,
)

# The user's unrestricted personal/live profile.
PERSONAL_PROFILE = AccountRules(
    profile_name="personal_live_unrestricted",
)

# Synthetic restrictions used ONLY to test account-rule enforcement.
# Replace these with verified rules before modelling a real prop firm.
TEST_PROP_PROFILE = AccountRules(
    profile_name="synthetic_prop_test_only",
    max_daily_loss_r=3.0,
    max_total_drawdown_r=5.0,
    max_open_risk_r=2.0,
)


def run_scenario(name, outcomes, profile):
    engine = AdaptiveRiskEngine(
        policy=STRATEGY_POLICY,
        account_rules=profile,
    )

    accepted = 0
    blocked = 0
    blocked_reasons = []
    trade_log = []

    # Each scenario is treated as one synthetic trading day.
    # This allows daily-loss restrictions to be tested.
    synthetic_day = "SIMULATION_DAY_1"

    for index, outcome in enumerate(outcomes, start=1):
        decision = engine.approve_trade(
            trade_day=synthetic_day,
            current_open_risk_r=0.0,
            proposed_trade_risk_r=1.0,
        )

        if not decision["approved"]:
            blocked += 1
            blocked_reasons.extend(decision["reasons"])

            trade_log.append({
                "trade_number": index,
                "planned_outcome_r": outcome,
                "executed": False,
                "realized_r": 0.0,
                "block_reasons": decision["reasons"],
            })
            continue

        accepted += 1

        result = engine.record_trade(
            r_multiple=outcome,
            trade_day=synthetic_day,
            multiplier_at_entry=1.0,
        )

        trade_log.append({
            "trade_number": index,
            "planned_outcome_r": outcome,
            "executed": True,
            "realized_r": result["realized_r"],
            "block_reasons": [],
        })

    state = engine.state

    return {
        "scenario": name,
        "account_profile": profile.profile_name,
        "planned_trades": len(outcomes),
        "executed_trades": accepted,
        "blocked_trades": blocked,
        "final_realized_r": round(state.cumulative_r, 4),
        "daily_realized_r": round(state.daily_r, 4),
        "maximum_drawdown_r": round(state.max_drawdown_r, 4),
        "block_reasons": sorted(set(blocked_reasons)),
        "trade_log": trade_log,
    }


def main():
    profiles = [PERSONAL_PROFILE, TEST_PROP_PROFILE]

    results = []

    for scenario_name, outcomes in SCENARIOS.items():
        for profile in profiles:
            results.append(
                run_scenario(scenario_name, outcomes, profile)
            )

    summary_path = OUTPUT_DIR / "account_profile_comparison_v01.csv"
    details_path = OUTPUT_DIR / "account_profile_comparison_v01.json"

    with summary_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "scenario",
                "account_profile",
                "planned_trades",
                "executed_trades",
                "blocked_trades",
                "final_realized_r",
                "daily_realized_r",
                "maximum_drawdown_r",
            ],
        )
        writer.writeheader()

        for result in results:
            writer.writerow({
                key: result[key]
                for key in writer.fieldnames
            })

    with details_path.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    print("\nACCOUNT PROFILE COMPARISON")
    print("=" * 75)
    print(f"{'SCENARIO':34} {'PROFILE':25} {'EXEC':>5} {'BLOCK':>6} {'NET R':>8}")

    for result in results:
        print(
            f"{result['scenario'][:34]:34} "
            f"{result['account_profile'][:25]:25} "
            f"{result['executed_trades']:>5} "
            f"{result['blocked_trades']:>6} "
            f"{result['final_realized_r']:>8.2f}"
        )

    print("\nFiles created:")
    print(summary_path)
    print(details_path)

    print("\nIMPORTANT:")
    print("Synthetic prop limits are test values, not real firm rules.")
    print("Each scenario is treated as one synthetic trading day.")
    print("Both profiles use the same fixed 1R strategy.")
    print("No account balance or percentage risk is assumed.")


if __name__ == "__main__":
    main()
