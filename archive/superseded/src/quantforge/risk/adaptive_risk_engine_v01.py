#!/usr/bin/env python3
"""QuantForge Adaptive Risk Engine v0.1.

Risk progression is measured in normalized base-risk units.
No account balance or percentage-risk assumption is built in.
"""

import argparse
import json
import math
from dataclasses import dataclass, asdict
from datetime import date
from pathlib import Path


@dataclass
class RiskState:
    risk_multiplier: float
    wins: int = 0
    losses: int = 0
    consecutive_wins: int = 0
    consecutive_losses: int = 0
    cumulative_base_r: float = 0.0
    equity_peak_base_r: float = 0.0
    max_drawdown_base_r: float = 0.0
    daily_base_r: float = 0.0
    current_day: str = ""
    daily_pause_day: str = ""
    permanent_pause_reason: str = ""


class AdaptiveRiskEngine:

    REQUIRED_POLICY = {
        "initial_multiplier",
        "min_multiplier",
        "max_multiplier",
        "win_step",
        "loss_action",
        "loss_factor",
        "reset_multiplier",
        "breakeven_action",
        "max_consecutive_losses",
        "max_daily_loss_base_r",
        "max_drawdown_base_r",
        "max_open_risk_units",
    }

    def __init__(self, policy):
        missing = self.REQUIRED_POLICY - set(policy)
        if missing:
            raise ValueError(f"Missing policy settings: {sorted(missing)}")

        self.policy = policy
        self._validate_policy()

        self.state = RiskState(
            risk_multiplier=float(policy["initial_multiplier"])
        )

    def _validate_policy(self):
        p = self.policy

        numeric_positive = [
            "initial_multiplier",
            "min_multiplier",
            "max_multiplier",
            "max_consecutive_losses",
            "max_daily_loss_base_r",
            "max_drawdown_base_r",
            "max_open_risk_units",
        ]

        for key in numeric_positive:
            value = float(p[key])
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"{key} must be a positive finite number")

        if not (
            float(p["min_multiplier"])
            <= float(p["initial_multiplier"])
            <= float(p["max_multiplier"])
        ):
            raise ValueError("Initial multiplier must be within min/max bounds")

        if p["loss_action"] not in ("reduce", "reset"):
            raise ValueError("loss_action must be reduce or reset")

        if p["breakeven_action"] not in ("hold", "reset"):
            raise ValueError("breakeven_action must be hold or reset")

        if float(p["win_step"]) < 0:
            raise ValueError("win_step cannot be negative")

        if not 0 < float(p["loss_factor"]) <= 1:
            raise ValueError("loss_factor must be greater than 0 and at most 1")

        if not (
            float(p["min_multiplier"])
            <= float(p["reset_multiplier"])
            <= float(p["max_multiplier"])
        ):
            raise ValueError("reset_multiplier must be within min/max bounds")

        if int(p["max_consecutive_losses"]) != float(
            p["max_consecutive_losses"]
        ):
            raise ValueError("max_consecutive_losses must be an integer")

    def _check_day(self, trade_day):
        date.fromisoformat(trade_day)

        if self.state.current_day != trade_day:
            self.state.current_day = trade_day
            self.state.daily_base_r = 0.0

    def approve_trade(
        self,
        trade_day,
        base_risk_units,
        open_risk_units=0.0,
    ):
        """Check whether a proposed trade is permitted."""

        self._check_day(trade_day)

        s = self.state
        p = self.policy

        if s.permanent_pause_reason:
            return {
                "approved": False,
                "reason": s.permanent_pause_reason,
                "risk_multiplier": s.risk_multiplier,
            }

        if s.daily_pause_day == trade_day:
            return {
                "approved": False,
                "reason": "Daily loss limit reached; paused for this day",
                "risk_multiplier": s.risk_multiplier,
            }

        if s.consecutive_losses >= int(p["max_consecutive_losses"]):
            s.permanent_pause_reason = "Maximum consecutive losses reached"
            return {
                "approved": False,
                "reason": s.permanent_pause_reason,
                "risk_multiplier": s.risk_multiplier,
            }

        if s.max_drawdown_base_r >= float(p["max_drawdown_base_r"]):
            s.permanent_pause_reason = "Maximum drawdown limit reached"
            return {
                "approved": False,
                "reason": s.permanent_pause_reason,
                "risk_multiplier": s.risk_multiplier,
            }

        base_risk_units = float(base_risk_units)
        open_risk_units = float(open_risk_units)

        if (
            not math.isfinite(base_risk_units)
            or not math.isfinite(open_risk_units)
            or base_risk_units <= 0
            or open_risk_units < 0
        ):
            raise ValueError("Invalid base or open risk units")

        proposed_risk = base_risk_units * s.risk_multiplier
        combined_risk = open_risk_units + proposed_risk

        if combined_risk > float(p["max_open_risk_units"]):
            return {
                "approved": False,
                "reason": "Combined open-risk limit would be exceeded",
                "risk_multiplier": s.risk_multiplier,
                "proposed_risk_units": proposed_risk,
                "combined_risk_units": combined_risk,
            }

        return {
            "approved": True,
            "reason": "Risk controls passed",
            "risk_multiplier": s.risk_multiplier,
            "proposed_risk_units": proposed_risk,
            "combined_risk_units": combined_risk,
        }

    def record_trade(self, r_multiple, trade_day):
        """Record a CLOSED trade and calculate the next risk multiplier.

        r_multiple is net PnL divided by the actual initial risk of that trade.
        """

        self._check_day(trade_day)

        r = float(r_multiple)
        if not math.isfinite(r):
            raise ValueError("Trade R-multiple must be finite")

        s = self.state
        p = self.policy

        multiplier_used = s.risk_multiplier
        realized_base_r = r * multiplier_used

        s.cumulative_base_r += realized_base_r
        s.daily_base_r += realized_base_r

        s.equity_peak_base_r = max(
            s.equity_peak_base_r,
            s.cumulative_base_r,
        )

        drawdown = s.equity_peak_base_r - s.cumulative_base_r
        s.max_drawdown_base_r = max(s.max_drawdown_base_r, drawdown)

        if r > 0:
            s.wins += 1
            s.consecutive_wins += 1
            s.consecutive_losses = 0

            s.risk_multiplier += float(p["win_step"])

        elif r < 0:
            s.losses += 1
            s.consecutive_losses += 1
            s.consecutive_wins = 0

            if p["loss_action"] == "reset":
                s.risk_multiplier = float(p["reset_multiplier"])
            else:
                s.risk_multiplier *= float(p["loss_factor"])

        else:
            s.consecutive_wins = 0
            s.consecutive_losses = 0

            if p["breakeven_action"] == "reset":
                s.risk_multiplier = float(p["reset_multiplier"])

        s.risk_multiplier = min(
            float(p["max_multiplier"]),
            max(float(p["min_multiplier"]), s.risk_multiplier),
        )

        if s.daily_base_r <= -float(p["max_daily_loss_base_r"]):
            s.daily_pause_day = trade_day

        if s.max_drawdown_base_r >= float(p["max_drawdown_base_r"]):
            s.permanent_pause_reason = "Maximum drawdown limit reached"

        if s.consecutive_losses >= int(p["max_consecutive_losses"]):
            s.permanent_pause_reason = "Maximum consecutive losses reached"

        return {
            "r_multiple": r,
            "multiplier_used": multiplier_used,
            "realized_base_r": realized_base_r,
            "next_multiplier": s.risk_multiplier,
            "daily_base_r": s.daily_base_r,
            "cumulative_base_r": s.cumulative_base_r,
            "drawdown_base_r": drawdown,
            "consecutive_wins": s.consecutive_wins,
            "consecutive_losses": s.consecutive_losses,
            "pause_reason": (
                s.permanent_pause_reason
                or (
                    "Daily loss limit reached"
                    if s.daily_pause_day == trade_day
                    else ""
                )
            ),
        }

    @staticmethod
    def calculate_position_size(
        risk_budget_currency,
        risk_multiplier,
        stop_distance,
        value_per_price_unit_per_quantity,
    ):
        """Calculate quantity from actual monetary risk and instrument data.

        value_per_price_unit_per_quantity:
            Monetary PnL change for one quantity unit per one price-unit move.
        """

        values = [
            risk_budget_currency,
            risk_multiplier,
            stop_distance,
            value_per_price_unit_per_quantity,
        ]

        values = [float(v) for v in values]

        if any(not math.isfinite(v) or v <= 0 for v in values):
            raise ValueError("All position-sizing inputs must be positive and finite")

        budget, multiplier, distance, value = values

        adjusted_risk = budget * multiplier
        loss_per_quantity = distance * value
        quantity = adjusted_risk / loss_per_quantity

        return {
            "adjusted_risk_currency": adjusted_risk,
            "loss_per_quantity_at_stop": loss_per_quantity,
            "quantity": quantity,
        }

    def snapshot(self):
        return asdict(self.state)


def run_simulation(policy, outcomes, base_risk_units):
    engine = AdaptiveRiskEngine(policy)
    results = []

    for index, item in enumerate(outcomes, start=1):
        trade_day = item.get("date", "2026-01-01")
        r_multiple = float(item["r"])
        open_risk = float(item.get("open_risk_units", 0.0))

        approval = engine.approve_trade(
            trade_day=trade_day,
            base_risk_units=base_risk_units,
            open_risk_units=open_risk,
        )

        if not approval["approved"]:
            results.append({
                "trade_number": index,
                "executed": False,
                "reason": approval["reason"],
            })
            continue

        outcome = engine.record_trade(r_multiple, trade_day)

        results.append({
            "trade_number": index,
            "executed": True,
            "approval": approval,
            "outcome": outcome,
        })

    return {
        "results": results,
        "final_state": engine.snapshot(),
    }


def self_test():
    # Explicitly synthetic test policy. These are test values,
    # not recommended live-trading settings.
    policy = {
        "initial_multiplier": 1.0,
        "min_multiplier": 0.25,
        "max_multiplier": 2.0,
        "win_step": 0.25,
        "loss_action": "reduce",
        "loss_factor": 0.5,
        "reset_multiplier": 1.0,
        "breakeven_action": "hold",
        "max_consecutive_losses": 3,
        "max_daily_loss_base_r": 3.0,
        "max_drawdown_base_r": 5.0,
        "max_open_risk_units": 3.0,
    }

    engine = AdaptiveRiskEngine(policy)

    first = engine.approve_trade("2026-12-21", 1.0)
    assert first["approved"]
    assert first["risk_multiplier"] == 1.0

    win1 = engine.record_trade(1.0, "2026-12-21")
    assert win1["next_multiplier"] == 1.25

    win2 = engine.record_trade(1.0, "2026-12-21")
    assert win2["next_multiplier"] == 1.5

    loss = engine.record_trade(-1.0, "2026-12-21")
    assert loss["next_multiplier"] == 0.75

    breakeven = engine.record_trade(0.0, "2026-12-21")
    assert breakeven["next_multiplier"] == 0.75

    capped = engine.approve_trade(
        "2026-12-21",
        base_risk_units=1.0,
        open_risk_units=2.5,
    )
    assert not capped["approved"]

    sizing = AdaptiveRiskEngine.calculate_position_size(
        risk_budget_currency=100,
        risk_multiplier=0.5,
        stop_distance=0.002,
        value_per_price_unit_per_quantity=1000,
    )
    assert math.isclose(sizing["adjusted_risk_currency"], 50)
    assert math.isclose(sizing["quantity"], 25)

    loss_engine = AdaptiveRiskEngine(policy)
    for _ in range(3):
        loss_engine.record_trade(-1.0, "2026-12-21")

    blocked = loss_engine.approve_trade("2026-12-21", 1.0)
    assert not blocked["approved"]

    print("SELF-TEST PASSED")
    print("Checks:")
    print("- Risk multiplier increases after wins")
    print("- Risk multiplier reduces after losses")
    print("- Breakeven policy is respected")
    print("- Maximum combined open-risk control")
    print("- Consecutive-loss trading pause")
    print("- Position sizing from explicit instrument inputs")
    print("- No assumed account balance or fixed percentage risk")
    print("\nSynthetic tests only; no live-trading policy has been selected.")


def main():
    parser = argparse.ArgumentParser(
        description="QuantForge Adaptive Risk Engine v0.1"
    )
    parser.add_argument("command", choices=["test", "simulate", "size"])
    parser.add_argument("--policy", help="JSON risk-policy file")
    parser.add_argument("--outcomes", help="JSON file containing trade outcomes")
    parser.add_argument("--base-risk-units", type=float)
    parser.add_argument("--risk-budget", type=float)
    parser.add_argument("--multiplier", type=float)
    parser.add_argument("--stop-distance", type=float)
    parser.add_argument("--value-per-price-unit", type=float)
    parser.add_argument("--output", help="Optional simulation JSON output")
    args = parser.parse_args()

    if args.command == "test":
        self_test()
        return

    if args.command == "size":
        required = [
            args.risk_budget,
            args.multiplier,
            args.stop_distance,
            args.value_per_price_unit,
        ]
        if any(value is None for value in required):
            parser.error("size requires --risk-budget, --multiplier, "
                         "--stop-distance and --value-per-price-unit")

        result = AdaptiveRiskEngine.calculate_position_size(
            args.risk_budget,
            args.multiplier,
            args.stop_distance,
            args.value_per_price_unit,
        )
        print(json.dumps(result, indent=2))
        return

    if not args.policy or not args.outcomes or args.base_risk_units is None:
        parser.error("simulate requires --policy, --outcomes and --base-risk-units")

    with open(Path(args.policy).expanduser(), encoding="utf-8") as f:
        policy = json.load(f)

    with open(Path(args.outcomes).expanduser(), encoding="utf-8") as f:
        outcomes = json.load(f)

    result = run_simulation(policy, outcomes, args.base_risk_units)

    output = json.dumps(result, indent=2)

    if args.output:
        destination = Path(args.output).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(output + "\n", encoding="utf-8")
        print(f"SIMULATION REPORT: {destination}")

    print(output)


if __name__ == "__main__":
    main()
