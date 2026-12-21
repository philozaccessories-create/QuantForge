from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional


# ============================================================
# 1. STRATEGY RISK POLICY
# These are strategy choices, not broker or prop-firm rules.
# ============================================================

@dataclass
class RiskPolicy:
    initial_multiplier: float = 1.0
    min_multiplier: float = 0.25
    max_multiplier: float = 2.0
    win_step: float = 0.25
    loss_action: str = "reduce"       # reduce, reset, hold
    loss_factor: float = 0.5
    reset_multiplier: float = 1.0
    breakeven_action: str = "hold"    # hold, reset
    max_consecutive_losses: Optional[int] = None


# ============================================================
# 2. ACCOUNT RULES
# Optional restrictions. None means NOT ENFORCED.
# Values are expressed in R units for this first version.
# ============================================================

@dataclass
class AccountRules:
    profile_name: str = "unrestricted"
    max_daily_loss_r: Optional[float] = None
    max_total_drawdown_r: Optional[float] = None
    max_open_risk_r: Optional[float] = None


# ============================================================
# 3. ENGINE STATE
# ============================================================

@dataclass
class RiskState:
    risk_multiplier: float
    cumulative_r: float = 0.0
    equity_peak_r: float = 0.0
    max_drawdown_r: float = 0.0
    daily_r: float = 0.0
    current_day: Optional[str] = None
    consecutive_losses: int = 0
    consecutive_wins: int = 0
    strategy_paused: bool = False
    strategy_pause_reason: Optional[str] = None


# ============================================================
# 4. ADAPTIVE RISK ENGINE
# ============================================================

class AdaptiveRiskEngine:

    def __init__(
        self,
        policy: RiskPolicy,
        account_rules: Optional[AccountRules] = None,
        state: Optional[RiskState] = None,
    ):
        self.policy = policy
        self.account_rules = account_rules or AccountRules()

        self.state = state or RiskState(
            risk_multiplier=policy.initial_multiplier
        )

        self._validate_configuration()

    def _validate_configuration(self):
        p = self.policy

        if p.min_multiplier <= 0:
            raise ValueError("Minimum multiplier must be positive.")

        if p.max_multiplier < p.min_multiplier:
            raise ValueError("Maximum multiplier is below minimum.")

        if not p.min_multiplier <= p.initial_multiplier <= p.max_multiplier:
            raise ValueError("Initial multiplier is outside permitted bounds.")

        if p.loss_action not in {"reduce", "reset", "hold"}:
            raise ValueError("Invalid loss_action.")

        if p.breakeven_action not in {"hold", "reset"}:
            raise ValueError("Invalid breakeven_action.")

        if not 0 < p.loss_factor <= 1:
            raise ValueError("loss_factor must be greater than 0 and <= 1.")

        if p.max_consecutive_losses is not None:
            if p.max_consecutive_losses < 1:
                raise ValueError("max_consecutive_losses must be positive.")

        for field_name in (
            "max_daily_loss_r",
            "max_total_drawdown_r",
            "max_open_risk_r",
        ):
            value = getattr(self.account_rules, field_name)
            if value is not None and value <= 0:
                raise ValueError(f"{field_name} must be positive or None.")

    # --------------------------------------------------------
    # Day tracking
    # --------------------------------------------------------

    def _update_day(self, trade_day: str):
        if not trade_day:
            raise ValueError("trade_day is required.")

        if self.state.current_day != trade_day:
            self.state.current_day = trade_day
            self.state.daily_r = 0.0

    # --------------------------------------------------------
    # Account-level restrictions
    # --------------------------------------------------------

    def account_restrictions(
        self,
        proposed_open_risk_r: float = 0.0,
    ) -> list[str]:

        rules = self.account_rules
        state = self.state
        reasons = []

        if (
            rules.max_daily_loss_r is not None
            and state.daily_r <= -rules.max_daily_loss_r
        ):
            reasons.append(
                f"Account daily loss limit reached "
                f"({state.daily_r:.2f}R)."
            )

        if (
            rules.max_total_drawdown_r is not None
            and state.max_drawdown_r >= rules.max_total_drawdown_r
        ):
            reasons.append(
                f"Account maximum drawdown reached "
                f"({state.max_drawdown_r:.2f}R)."
            )

        if rules.max_open_risk_r is not None:
            if proposed_open_risk_r > rules.max_open_risk_r:
                reasons.append(
                    f"Proposed combined open risk "
                    f"({proposed_open_risk_r:.2f}R) exceeds account limit."
                )

        return reasons

    # --------------------------------------------------------
    # Trade approval
    # --------------------------------------------------------

    def approve_trade(
        self,
        trade_day: str,
        current_open_risk_r: float = 0.0,
        proposed_trade_risk_r: float = 0.0,
    ) -> dict:

        self._update_day(trade_day)

        if current_open_risk_r < 0 or proposed_trade_risk_r < 0:
            raise ValueError("Open risk cannot be negative.")

        combined_risk = current_open_risk_r + proposed_trade_risk_r

        reasons = []

        if self.state.strategy_paused:
            reasons.append(
                self.state.strategy_pause_reason or "Strategy is paused."
            )

        max_losses = self.policy.max_consecutive_losses
        if (
            max_losses is not None
            and self.state.consecutive_losses >= max_losses
        ):
            reasons.append(
                f"Strategy loss-streak limit reached "
                f"({self.state.consecutive_losses})."
            )

        reasons.extend(self.account_restrictions(combined_risk))

        return {
            "approved": len(reasons) == 0,
            "reasons": reasons,
            "risk_multiplier": self.state.risk_multiplier,
            "combined_open_risk_r": combined_risk,
            "account_profile": self.account_rules.profile_name,
        }

    # --------------------------------------------------------
    # Record a completed trade
    # --------------------------------------------------------

    def record_trade(
        self,
        r_multiple: float,
        trade_day: str,
        multiplier_at_entry: Optional[float] = None,
    ) -> dict:

        self._update_day(trade_day)

        if multiplier_at_entry is None:
            multiplier_at_entry = self.state.risk_multiplier

        if multiplier_at_entry <= 0:
            raise ValueError("multiplier_at_entry must be positive.")

        # The result is normalized to the original baseline R.
        realized_r = r_multiple * multiplier_at_entry

        self.state.cumulative_r += realized_r
        self.state.daily_r += realized_r

        self.state.equity_peak_r = max(
            self.state.equity_peak_r,
            self.state.cumulative_r,
        )

        current_drawdown = (
            self.state.equity_peak_r - self.state.cumulative_r
        )

        self.state.max_drawdown_r = max(
            self.state.max_drawdown_r,
            current_drawdown,
        )

        if realized_r > 0:
            self.state.consecutive_wins += 1
            self.state.consecutive_losses = 0
            self._after_win()

        elif realized_r < 0:
            self.state.consecutive_losses += 1
            self.state.consecutive_wins = 0
            self._after_loss()

        else:
            self.state.consecutive_wins = 0
            self.state.consecutive_losses = 0
            self._after_breakeven()

        # A strategy loss-streak pause is deliberately separate
        # from account restrictions.
        max_losses = self.policy.max_consecutive_losses
        if (
            max_losses is not None
            and self.state.consecutive_losses >= max_losses
        ):
            self.state.strategy_paused = True
            self.state.strategy_pause_reason = (
                f"Strategy paused after {self.state.consecutive_losses} "
                f"consecutive losses."
            )

        return {
            "realized_r": realized_r,
            "daily_r": self.state.daily_r,
            "cumulative_r": self.state.cumulative_r,
            "max_drawdown_r": self.state.max_drawdown_r,
            "risk_multiplier_next": self.state.risk_multiplier,
            "consecutive_losses": self.state.consecutive_losses,
            "strategy_paused": self.state.strategy_paused,
        }

    # --------------------------------------------------------
    # Strategy risk progression
    # --------------------------------------------------------

    def _clamp(self, value: float) -> float:
        return max(
            self.policy.min_multiplier,
            min(self.policy.max_multiplier, value),
        )

    def _after_win(self):
        self.state.risk_multiplier = self._clamp(
            self.state.risk_multiplier + self.policy.win_step
        )

    def _after_loss(self):
        action = self.policy.loss_action

        if action == "reduce":
            self.state.risk_multiplier = self._clamp(
                self.state.risk_multiplier * self.policy.loss_factor
            )

        elif action == "reset":
            self.state.risk_multiplier = self._clamp(
                self.policy.reset_multiplier
            )

    def _after_breakeven(self):
        if self.policy.breakeven_action == "reset":
            self.state.risk_multiplier = self._clamp(
                self.policy.reset_multiplier
            )

    # --------------------------------------------------------
    # Manual strategy-pause reset
    # This does NOT override account restrictions.
    # --------------------------------------------------------

    def resume_strategy(self):
        self.state.strategy_paused = False
        self.state.strategy_pause_reason = None
        self.state.consecutive_losses = 0

    # --------------------------------------------------------
    # Explicit position sizing
    # No account balance or fixed percentage is assumed.
    # --------------------------------------------------------

    def calculate_position_size(
        self,
        baseline_risk_money: float,
        stop_distance: float,
        value_per_price_unit_per_quantity: float,
    ) -> dict:

        if baseline_risk_money <= 0:
            raise ValueError("baseline_risk_money must be positive.")

        if stop_distance <= 0:
            raise ValueError("stop_distance must be positive.")

        if value_per_price_unit_per_quantity <= 0:
            raise ValueError(
                "value_per_price_unit_per_quantity must be positive."
            )

        adjusted_risk_money = (
            baseline_risk_money * self.state.risk_multiplier
        )

        loss_per_quantity = (
            stop_distance * value_per_price_unit_per_quantity
        )

        quantity = adjusted_risk_money / loss_per_quantity

        return {
            "baseline_risk_money": baseline_risk_money,
            "risk_multiplier": self.state.risk_multiplier,
            "adjusted_risk_money": adjusted_risk_money,
            "stop_distance": stop_distance,
            "value_per_price_unit_per_quantity":
                value_per_price_unit_per_quantity,
            "raw_quantity": quantity,
        }

    def snapshot(self) -> dict:
        return {
            "policy": asdict(self.policy),
            "account_rules": asdict(self.account_rules),
            "state": asdict(self.state),
        }


# ============================================================
# 5. ACCOUNT PROFILE LOADING
# ============================================================

def load_account_profile(path: Optional[str]) -> AccountRules:

    if path is None:
        return AccountRules()

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return AccountRules(**data)


def write_example_profiles():
    directory = Path.home() / "QuantForge/config/risk"
    directory.mkdir(parents=True, exist_ok=True)

    profiles = {
        "personal_live_unrestricted.json": {
            "profile_name": "personal_live_unrestricted",
            "max_daily_loss_r": None,
            "max_total_drawdown_r": None,
            "max_open_risk_r": None,
        },
        "prop_firm_template.json": {
            "profile_name": "prop_firm_template",
            "max_daily_loss_r": None,
            "max_total_drawdown_r": None,
            "max_open_risk_r": None,
        },
    }

    for filename, data in profiles.items():
        path = directory / filename
        path.write_text(
            json.dumps(data, indent=4),
            encoding="utf-8",
        )
        print(f"Created: {path}")


# ============================================================
# 6. SELF-TEST
# ============================================================

def self_test():

    policy = RiskPolicy(
        initial_multiplier=1.0,
        min_multiplier=0.25,
        max_multiplier=2.0,
        win_step=0.25,
        loss_action="reduce",
        loss_factor=0.5,
        reset_multiplier=1.0,
        breakeven_action="hold",
        max_consecutive_losses=3,
    )

    # Test 1: unrestricted account profile.
    engine = AdaptiveRiskEngine(policy)

    result = engine.approve_trade(
        trade_day="2026-12-21",
        current_open_risk_r=0.0,
        proposed_trade_risk_r=1.0,
    )
    assert result["approved"]

    # Test 2: risk increases after a win.
    engine.record_trade(2.0, "2026-12-21", 1.0)
    assert engine.state.risk_multiplier == 1.25

    # Test 3: risk reduces after a loss.
    engine.record_trade(-1.0, "2026-12-21", 1.25)
    assert engine.state.risk_multiplier == 0.625

    # Test 4: account daily loss restriction.
    account = AccountRules(
        profile_name="test_prop",
        max_daily_loss_r=2.0,
        max_total_drawdown_r=None,
        max_open_risk_r=None,
    )

    restricted = AdaptiveRiskEngine(
        policy=policy,
        account_rules=account,
    )

    restricted.record_trade(-1.0, "2026-12-21", 1.0)
    restricted.record_trade(-1.0, "2026-12-21", 1.0)

    result = restricted.approve_trade("2026-12-21")
    assert not result["approved"]
    assert any("daily loss" in reason.lower() for reason in result["reasons"])

    # Test 5: daily reset does not erase cumulative drawdown.
    result = restricted.approve_trade("2026-12-22")
    assert result["approved"]

    # Test 6: account open-risk restriction.
    exposure_rules = AccountRules(
        profile_name="exposure_test",
        max_open_risk_r=2.0,
    )

    exposure_engine = AdaptiveRiskEngine(policy, exposure_rules)

    result = exposure_engine.approve_trade(
        trade_day="2026-12-21",
        current_open_risk_r=1.5,
        proposed_trade_risk_r=1.0,
    )
    assert not result["approved"]

    # Test 7: strategy loss-streak pause.
    streak_engine = AdaptiveRiskEngine(policy)

    for _ in range(3):
        streak_engine.record_trade(-1.0, "2026-12-21", 1.0)

    assert streak_engine.state.strategy_paused
    assert not streak_engine.approve_trade("2026-12-21")["approved"]

    streak_engine.resume_strategy()
    assert streak_engine.approve_trade("2026-12-21")["approved"]

    # Test 8: position sizing uses explicit instrument inputs.
    sizing = engine.calculate_position_size(
        baseline_risk_money=100,
        stop_distance=0.0020,
        value_per_price_unit_per_quantity=100000,
    )
    assert sizing["raw_quantity"] > 0

    print("SELF-TEST PASSED")
    print("Tests: 8")
    print("Account restrictions: separate from strategy policy")
    print("Unspecified account limits: not enforced")
    print("No assumed account balance or fixed percentage risk.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--write-example-profiles", action="store_true")
    parser.add_argument("--profile", type=str, default=None)
    args = parser.parse_args()

    if args.write_example_profiles:
        write_example_profiles()

    if args.self_test:
        self_test()

    if args.profile:
        rules = load_account_profile(args.profile)
        print("\nLoaded account profile:")
        print(json.dumps(asdict(rules), indent=4))


if __name__ == "__main__":
    main()
