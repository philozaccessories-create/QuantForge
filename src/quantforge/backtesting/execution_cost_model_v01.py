"""
QuantForge Execution Cost Model v0.1

Calculates spread, slippage and commission costs.
Uses midpoint prices as the reference price.
No broker-specific assumptions are hardcoded.
"""

from dataclasses import dataclass, asdict
from typing import Literal
import json


@dataclass(frozen=True)
class ExecutionCosts:
    pip_size: float
    spread_pips: float
    slippage_pips_per_side: float
    commission_pips_round_turn: float

    def __post_init__(self):
        if self.pip_size <= 0:
            raise ValueError("pip_size must be positive")

        for name in (
            "spread_pips",
            "slippage_pips_per_side",
            "commission_pips_round_turn",
        ):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} cannot be negative")

    @property
    def total_cost_pips(self):
        return (
            self.spread_pips
            + 2 * self.slippage_pips_per_side
            + self.commission_pips_round_turn
        )

    @property
    def total_cost_price(self):
        return self.total_cost_pips * self.pip_size


def simulate_trade(
    entry_mid: float,
    exit_mid: float,
    direction: Literal["long", "short"],
    costs: ExecutionCosts,
):
    """
    Simulate a completed trade using midpoint reference prices.

    Spread is charged across entry and exit combined.
    Slippage is charged once at entry and once at exit.
    Commission is deducted in pip-equivalent terms.
    """

    if direction not in ("long", "short"):
        raise ValueError("direction must be 'long' or 'short'")

    if entry_mid <= 0 or exit_mid <= 0:
        raise ValueError("Prices must be positive")

    half_spread = costs.spread_pips * costs.pip_size / 2
    slippage = costs.slippage_pips_per_side * costs.pip_size

    if direction == "long":
        entry_fill = entry_mid + half_spread + slippage
        exit_fill = exit_mid - half_spread - slippage
        gross_pips = (exit_mid - entry_mid) / costs.pip_size
        net_pips = (exit_fill - entry_fill) / costs.pip_size
    else:
        entry_fill = entry_mid - half_spread - slippage
        exit_fill = exit_mid + half_spread + slippage
        gross_pips = (entry_mid - exit_mid) / costs.pip_size
        net_pips = (entry_fill - exit_fill) / costs.pip_size

    commission_pips = costs.commission_pips_round_turn
    net_after_commission = net_pips - commission_pips

    return {
        "direction": direction,
        "entry_mid": entry_mid,
        "exit_mid": exit_mid,
        "entry_fill": round(entry_fill, 10),
        "exit_fill": round(exit_fill, 10),
        "gross_pips": round(gross_pips, 4),
        "spread_cost_pips": costs.spread_pips,
        "slippage_cost_pips": 2 * costs.slippage_pips_per_side,
        "commission_cost_pips": commission_pips,
        "total_cost_pips": costs.total_cost_pips,
        "total_cost_price": costs.total_cost_price,
        "net_pips": round(net_after_commission, 4),
    }


def self_test():
    # Illustrative values only; not actual broker costs.
    costs = ExecutionCosts(
        pip_size=0.0001,
        spread_pips=1.0,
        slippage_pips_per_side=0.2,
        commission_pips_round_turn=0.6,
    )

    long_trade = simulate_trade(
        entry_mid=1.1000,
        exit_mid=1.1020,
        direction="long",
        costs=costs,
    )

    short_trade = simulate_trade(
        entry_mid=1.1000,
        exit_mid=1.0980,
        direction="short",
        costs=costs,
    )

    assert abs(costs.total_cost_pips - 2.0) < 1e-9
    assert abs(long_trade["gross_pips"] - 20.0) < 1e-4
    assert abs(long_trade["net_pips"] - 18.0) < 1e-4
    assert abs(short_trade["gross_pips"] - 20.0) < 1e-4
    assert abs(short_trade["net_pips"] - 18.0) < 1e-4

    # A losing trade must become more negative after costs.
    losing_trade = simulate_trade(
        entry_mid=1.1000,
        exit_mid=1.0990,
        direction="long",
        costs=costs,
    )
    assert losing_trade["net_pips"] < losing_trade["gross_pips"]

    print("SELF-TEST PASSED")
    print("Total illustrative round-trip cost:", costs.total_cost_pips, "pips")
    print("\nLONG TRADE:")
    print(json.dumps(long_trade, indent=2))
    print("\nSHORT TRADE:")
    print(json.dumps(short_trade, indent=2))
    print("\nLOSING TRADE NET:", losing_trade["net_pips"], "pips")


if __name__ == "__main__":
    self_test()
