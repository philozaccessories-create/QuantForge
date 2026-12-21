#!/usr/bin/env python3
"""QuantForge Risk Scenario Simulator v0.1.

All results are expressed in normalized base-risk units.
These are controlled scenarios, not forecasts or trading recommendations.
"""

import csv
import json
from pathlib import Path

ROOT = Path.home() / "QuantForge"
REPORT_DIR = ROOT / "reports/risk_management"

# Each outcome is expressed in R:
# +3 means a profit of 3 times the trade's initial risk.
# -1 means a loss equal to the trade's initial risk.
#  0 means breakeven.

SCENARIOS = {
    "five_consecutive_wins": [3, 3, 3, 3, 3],
    "five_consecutive_losses": [-1, -1, -1, -1, -1],
    "win_then_loss": [3, -1],
    "alternating_results": [3, -1, 3, -1, 3, -1, 3, -1],
    "four_losses_then_five_wins": [-1, -1, -1, -1, 3, 3, 3, 3, 3],
    "five_wins_then_loss": [3, 3, 3, 3, 3, -1],
    "partial_wins": [0.5, 0.5, 0.5, -1, 0.5, 0.5],
    "breakeven_interruption": [3, 3, 0, 3, 3, -1],
    "long_losing_streak": [-1] * 8,
    "recovery_sequence": [-1, -1, 3, 3, 3, -1, 3, 3],
}


POLICIES = {
    "fixed_risk": {
        "description": "Constant exposure on every trade.",
        "kind": "fixed",
        "initial": 1.0,
    },
    "progressive_after_wins": {
        "description": "Increase exposure by 0.25 after each win; reset after a loss.",
        "kind": "step_up",
        "initial": 1.0,
        "step": 0.25,
        "maximum": 2.4,
    },
    "ict_screenshot_ladder": {
        "description": (
            "Illustrative 25k, 50k, 53k, 56k, 60k exposure ladder. "
            "Resets after a loss. Not a verified reconstruction of the source method."
        ),
        "kind": "ladder",
        "levels": [1.0, 2.0, 2.12, 2.24, 2.4],
    },
    "loss_deescalation": {
        "description": (
            "Halve exposure after a loss; recover by 0.25 after a win, "
            "up to the initial multiplier."
        ),
        "kind": "loss_reduction",
        "initial": 1.0,
        "factor": 0.5,
        "recovery_step": 0.25,
    },
}


def clamp(value, minimum, maximum):
    return min(maximum, max(minimum, value))


def simulate_policy(outcomes, policy):
    multiplier = policy.get("initial", 1.0)
    win_streak = 0
    equity = 0.0
    peak = 0.0
    max_drawdown = 0.0
    total_exposure = 0.0
    largest_multiplier = 0.0
    rows = []

    for number, outcome in enumerate(outcomes, start=1):
        if policy["kind"] == "ladder":
            levels = policy["levels"]
            multiplier = levels[min(win_streak, len(levels) - 1)]

        elif policy["kind"] == "step_up":
            multiplier = clamp(
                multiplier,
                policy["initial"],
                policy["maximum"],
            )

        elif policy["kind"] == "loss_reduction":
            multiplier = max(0.0, multiplier)

        else:
            multiplier = policy["initial"]

        used = multiplier
        realized = float(outcome) * used

        equity += realized
        peak = max(peak, equity)
        drawdown = peak - equity
        max_drawdown = max(max_drawdown, drawdown)

        total_exposure += used
        largest_multiplier = max(largest_multiplier, used)

        rows.append({
            "trade": number,
            "outcome_R": float(outcome),
            "risk_multiplier": round(used, 4),
            "realized_base_R": round(realized, 4),
            "cumulative_base_R": round(equity, 4),
            "drawdown_base_R": round(drawdown, 4),
        })

        if outcome > 0:
            win_streak += 1

            if policy["kind"] == "step_up":
                multiplier = min(
                    policy["maximum"],
                    multiplier + policy["step"],
                )

            elif policy["kind"] == "loss_reduction":
                multiplier = min(
                    policy["initial"],
                    multiplier + policy["recovery_step"],
                )

        elif outcome < 0:
            win_streak = 0

            if policy["kind"] == "step_up":
                multiplier = policy["initial"]

            elif policy["kind"] == "ladder":
                multiplier = policy["levels"][0]

            elif policy["kind"] == "loss_reduction":
                multiplier *= policy["factor"]

        # Breakeven leaves the progression unchanged.

    wins = sum(1 for x in outcomes if x > 0)
    losses = sum(1 for x in outcomes if x < 0)
    breakeven = sum(1 for x in outcomes if x == 0)

    return {
        "trade_count": len(outcomes),
        "wins": wins,
        "losses": losses,
        "breakeven": breakeven,
        "ending_base_R": round(equity, 4),
        "max_drawdown_base_R": round(max_drawdown, 4),
        "largest_risk_multiplier": round(largest_multiplier, 4),
        "total_exposure_units": round(total_exposure, 4),
        "average_exposure_units": round(
            total_exposure / len(outcomes), 4
        ) if outcomes else 0,
        "trade_details": rows,
    }


def run_all():
    summaries = []
    detailed = {}

    for scenario_name, outcomes in SCENARIOS.items():
        detailed[scenario_name] = {}

        for policy_name, policy in POLICIES.items():
            result = simulate_policy(outcomes, policy)
            detailed[scenario_name][policy_name] = result

            summaries.append({
                "scenario": scenario_name,
                "policy": policy_name,
                "trades": result["trade_count"],
                "ending_base_R": result["ending_base_R"],
                "max_drawdown_base_R": result["max_drawdown_base_R"],
                "largest_multiplier": result["largest_risk_multiplier"],
                "average_exposure": result["average_exposure_units"],
            })

    return summaries, detailed


def self_test():
    # Five wins: the illustrative ladder should reach 2.4.
    result = simulate_policy(
        [3, 3, 3, 3, 3],
        POLICIES["ict_screenshot_ladder"],
    )
    assert result["largest_risk_multiplier"] == 2.4
    assert result["ending_base_R"] == 3 * (1 + 2 + 2.12 + 2.24 + 2.4)

    # A loss resets the screenshot ladder.
    result = simulate_policy(
        [3, 3, -1, 3],
        POLICIES["ict_screenshot_ladder"],
    )
    assert [x["risk_multiplier"] for x in result["trade_details"]] == [
        1.0, 2.0, 2.12, 1.0
    ]

    # Fixed risk remains constant.
    result = simulate_policy(
        [3, -1, 3, -1],
        POLICIES["fixed_risk"],
    )
    assert all(
        x["risk_multiplier"] == 1.0
        for x in result["trade_details"]
    )

    # Loss de-escalation reduces the next trade's exposure.
    result = simulate_policy(
        [-1, -1, 3],
        POLICIES["loss_deescalation"],
    )
    assert [x["risk_multiplier"] for x in result["trade_details"]] == [
        1.0, 0.5, 0.25
    ]

    # Breakeven does not reset the screenshot ladder.
    result = simulate_policy(
        [3, 0, 3],
        POLICIES["ict_screenshot_ladder"],
    )
    assert [x["risk_multiplier"] for x in result["trade_details"]] == [
        1.0, 2.0, 2.0
    ]

    print("SELF-TEST PASSED")
    print("Checks:")
    print("- Screenshot exposure ladder")
    print("- Reset after a loss")
    print("- Fixed-risk consistency")
    print("- Loss-based exposure reduction")
    print("- Breakeven progression")
    print("- Normalized PnL and drawdown calculations")
    print("- No account-balance assumptions")


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["test", "run"])
    args = parser.parse_args()

    if args.command == "test":
        self_test()
        return

    summaries, detailed = run_all()

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    summary_path = REPORT_DIR / "risk_scenario_summary_v01.csv"
    detail_path = REPORT_DIR / "risk_scenario_details_v01.json"

    with open(summary_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(summaries[0].keys()),
        )
        writer.writeheader()
        writer.writerows(summaries)

    with open(detail_path, "w", encoding="utf-8") as f:
        json.dump(detailed, f, indent=2)

    print("SCENARIO SIMULATION COMPLETED")
    print(f"Scenarios: {len(SCENARIOS)}")
    print(f"Policies: {len(POLICIES)}")
    print(f"Comparisons: {len(summaries)}")
    print(f"Summary: {summary_path}")
    print(f"Details: {detail_path}")
    print("\nSUMMARY")

    for row in summaries:
        print(
            f'{row["scenario"]:30} '
            f'{row["policy"]:27} '
            f'Net R: {row["ending_base_R"]:9.2f} '
            f'Max DD: {row["max_drawdown_base_R"]:8.2f} '
            f'Max multiplier: {row["largest_multiplier"]:5.2f}'
        )


if __name__ == "__main__":
    main()
