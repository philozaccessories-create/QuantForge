"""
QuantForge - Section 7 Integrated Engine
Risk, position sizing, exits and testing.

Primary source rules:
#14  Fractal-model structural targets
#28  Positional entries
#29  Protected-swing invalidation
#47  Opposing-run 50% stop refinement
#48  Backtesting workflow
#54  Fibonacci projections
#60  Market vs limit execution
#70  Standard-deviation projections
#78  Time-based exits
#82  Protected-swing trailing stops
#84  AMD + standard-deviation projections
#91  Position sizing

This module uses completed/confirmed inputs supplied by upstream engines.
It does not independently invent CISD, protected swings, AMD phases,
or broker contract specifications.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from math import floor, isfinite
from typing import Optional, Any

import numpy as np
import pandas as pd


SOURCE_MAP = {
    "#14": {
        "name": "How to Set Price Targets Using the Fractal Model",
        "rules": [
            "Bullish trades target previous/untouched higher-timeframe highs.",
            "Bearish trades target previous/untouched higher-timeframe lows.",
            "Lower-timeframe entries can target higher-timeframe structure.",
            "Short-term targets may secure partial profits; HTF targets may serve runners.",
        ],
    },
    "#28": {
        "name": "Positional Entries - Enter Before The Expansion",
        "rules": [
            "Requires a completed fractal model before positional entry.",
            "Requires valid HTF Candle 2 or Candle 3 closure.",
            "Requires lower-timeframe CISD.",
            "Requires an already-formed, appropriate protected swing.",
            "Entry may occur at the new HTF candle open.",
        ],
    },
    "#29": {
        "name": "Stop Loss Mastery - Protected Swings",
        "rules": [
            "Bullish invalidation is below the protected low.",
            "Bearish invalidation is above the protected high.",
            "Do not anticipate reversals without supporting HTF confirmation.",
        ],
    },
    "#47": {
        "name": "How to Have Better Stop Losses for Trading (TTFM)",
        "rules": [
            "Swing point is the standard stop location.",
            "A candle-body stop is permitted only if it is beyond 50% of the opposing run.",
            "If the body does not qualify, retain the swing stop or refine the entry.",
        ],
    },
    "#48": {
        "name": "Backtesting Simplified",
        "rules": [
            "Learn the model, reverse-engineer examples, then formally backtest.",
            "Use consistent rules and journal entries, stops, targets and management.",
            "50-100 examples are a suggested study baseline, not statistical proof.",
        ],
    },
    "#54": {
        "name": "Understanding Fibonacci Projections",
        "rules": [
            "Anchor projections to the manipulation leg after Candle 2/CISD.",
            "Average leg: -2 to -2.5.",
            "Expanding leg: -4 to -4.5.",
            "Large manipulation leg: reduce expectation toward -1.",
        ],
    },
    "#60": {
        "name": "Market Order vs Limit Order",
        "rules": [
            "Prefer market execution when the confirmed entry already gives 2R.",
            "Consider a limit order when the market entry no longer gives 2R.",
            "If the limit is not filled, do not assume participation.",
            "A new continuation may provide another market entry.",
        ],
    },
    "#70": {
        "name": "Standard Deviation Projections",
        "rules": [
            "Project the manipulation leg, not arbitrary swings.",
            "The -2 to -2.5 area is the primary reaction zone.",
            "The -4 area represents maximum expansion.",
            "Use FVGs, equal highs/lows and failure swings as confluence.",
        ],
    },
    "#78": {
        "name": "Using Time Based Exits For Trading Expansions",
        "rules": [
            "Higher-timeframe candle closes are possible exit decision points.",
            "Expansion candles can reverse before closing.",
            "A time-based exit is a decision point, not an automatic hold instruction.",
        ],
    },
    "#82": {
        "name": "Quit Moving Your Stop Loss Before You Know This",
        "rules": [
            "Trail only after a new protected swing forms.",
            "Allow the higher-timeframe wick to form first.",
            "Consider remaining daily range and distance to the liquidity objective.",
            "Sometimes taking profit is preferable to trailing.",
        ],
    },
    "#84": {
        "name": "Standard Deviation Projections With AMD",
        "rules": [
            "Identify accumulation, manipulation and distribution.",
            "Project the manipulation leg.",
            "The -2 to -2.5 area is the primary target zone.",
            "The -4 area is the maximum expansion target.",
            "Session sequence can provide context, not certainty.",
        ],
    },
    "#91": {
        "name": "Position Sizing in Trading",
        "rules": [
            "Risk amount divided by stop distance and instrument value determines size.",
            "Fixed money/percentage risk is more consistent than fixed contracts.",
            "Prop-account risk should consider the actual drawdown limit.",
        ],
    },
}


@dataclass
class Section7Config:
    minimum_rr: float = 2.0
    risk_fraction: float = 0.01
    max_drawdown_risk_fraction: float = 0.10
    projection_levels: tuple = (-1.0, -2.0, -2.5, -4.0, -4.5)
    default_adr_fraction_remaining: Optional[float] = None
    stop_buffer: float = 0.0
    require_completed_bars: bool = True


@dataclass
class StopDecision:
    price: float
    method: str
    source: str
    opposing_run_midpoint: Optional[float] = None
    refinement_allowed: bool = False
    reason: str = ""


@dataclass
class OrderDecision:
    order_type: str
    entry_price: Optional[float]
    expected_rr: Optional[float]
    reason: str
    source: str


@dataclass
class PositionSize:
    units: float
    risk_amount: float
    stop_distance: float
    estimated_loss: float
    source: str
    valid: bool
    reason: str


@dataclass
class TradePlan:
    direction: str
    entry_price: float
    stop: StopDecision
    target_price: float
    target_source: str
    target_type: str
    expected_rr: float
    order: OrderDecision
    position_size: PositionSize
    positional_entry: bool
    source_trace: tuple


def _direction(direction: str) -> str:
    d = str(direction).lower().strip()
    if d not in ("bullish", "bearish"):
        raise ValueError("direction must be 'bullish' or 'bearish'")
    return d


def _finite(value: Any) -> bool:
    try:
        return isfinite(float(value))
    except (TypeError, ValueError):
        return False


def _rr(direction: str, entry: float, stop: float, target: float) -> float:
    direction = _direction(direction)
    risk = abs(entry - stop)
    if risk <= 0:
        return 0.0

    reward = target - entry if direction == "bullish" else entry - target
    if reward <= 0:
        return 0.0

    return reward / risk


# ---------------------------------------------------------
# 1. FRACTAL TARGETS - SOURCE #14
# ---------------------------------------------------------

def select_fractal_targets(
    swings: pd.DataFrame,
    direction: str,
    entry_price: float,
) -> list[dict]:
    """
    Required columns:
        price: swing price
        kind: 'high' or 'low'
        taken: True if liquidity has already been taken

    Only untouched targets in the trade direction are returned.
    """
    direction = _direction(direction)

    if swings is None or swings.empty:
        return []

    required = {"price", "kind", "taken"}
    missing = required - set(swings.columns)
    if missing:
        raise ValueError(f"swings missing columns: {sorted(missing)}")

    candidates = []

    for row in swings.to_dict("records"):
        price = float(row["price"])
        kind = str(row["kind"]).lower()
        taken = bool(row["taken"])

        if taken:
            continue

        if direction == "bullish" and kind == "high" and price > entry_price:
            candidates.append({
                "price": price,
                "type": "higher_timeframe_liquidity",
                "source": "#14",
                "details": row,
            })

        if direction == "bearish" and kind == "low" and price < entry_price:
            candidates.append({
                "price": price,
                "type": "higher_timeframe_liquidity",
                "source": "#14",
                "details": row,
            })

    # Nearest valid higher-timeframe objective first.
    candidates.sort(
        key=lambda x: abs(x["price"] - entry_price)
    )
    return candidates


# ---------------------------------------------------------
# 2. PROJECTIONS - SOURCES #54, #70 AND #84
# ---------------------------------------------------------

def project_manipulation_leg(
    leg_start: float,
    leg_end: float,
    direction: str,
    levels: tuple = (-1.0, -2.0, -2.5, -4.0, -4.5),
    method: str = "fibonacci",
) -> list[dict]:
    """
    Projects the measured leg beyond its endpoint.

    IMPORTANT:
    This uses an explicit endpoint-extension convention:
        target = leg_end + direction * abs(level) * leg_range

    The source lessons describe negative projection levels but do not
    provide a machine-readable anchor convention. Keep this convention
    configurable and validate its chart output before live use.
    """
    direction = _direction(direction)

    if not _finite(leg_start) or not _finite(leg_end):
        raise ValueError("leg anchors must be finite numbers")

    leg_range = abs(float(leg_end) - float(leg_start))
    if leg_range <= 0:
        raise ValueError("manipulation leg must have non-zero range")

    sign = 1.0 if direction == "bullish" else -1.0
    results = []

    for level in levels:
        multiplier = abs(float(level))
        target = float(leg_end) + sign * multiplier * leg_range

        results.append({
            "price": target,
            "level": float(level),
            "type": method,
            "source": "#54" if method == "fibonacci" else "#70",
        })

    return results


def choose_projection_levels(
    manipulation_leg_range: float,
    average_leg_range: Optional[float] = None,
) -> tuple:
    """
    Source #54:
      average leg -> -2 to -2.5
      expanding leg -> -4 to -4.5
      already-large leg -> -1

    The comparison baseline must be supplied from historical data.
    """
    if average_leg_range is None or average_leg_range <= 0:
        return (-2.0, -2.5)

    ratio = manipulation_leg_range / average_leg_range

    if ratio >= 1.5:
        return (-1.0,)

    if ratio >= 1.0:
        return (-4.0, -4.5)

    return (-2.0, -2.5)


def build_projection_targets(
    leg_start: float,
    leg_end: float,
    direction: str,
    average_leg_range: Optional[float] = None,
) -> list[dict]:
    leg_range = abs(float(leg_end) - float(leg_start))
    levels = choose_projection_levels(leg_range, average_leg_range)

    fib = project_manipulation_leg(
        leg_start, leg_end, direction, levels, "fibonacci"
    )
    std = project_manipulation_leg(
        leg_start, leg_end, direction, levels, "standard_deviation"
    )

    # Both methods are preserved separately.
    # Do not count matching levels as independent confirmations.
    for item in std:
        item["source"] = "#70/#84"

    return fib + std


# ---------------------------------------------------------
# 3. INITIAL STOP AND STOP REFINEMENT - #29 AND #47
# ---------------------------------------------------------

def protected_swing_stop(
    direction: str,
    entry_price: float,
    protected_swing_price: float,
    buffer: float = 0.0,
) -> StopDecision:
    direction = _direction(direction)
    entry = float(entry_price)
    swing = float(protected_swing_price)
    buffer = abs(float(buffer))

    if direction == "bullish":
        stop = swing - buffer
        if stop >= entry:
            raise ValueError("bullish protected low must be below entry")
    else:
        stop = swing + buffer
        if stop <= entry:
            raise ValueError("bearish protected high must be above entry")

    return StopDecision(
        price=stop,
        method="protected_swing",
        source="#29",
        reason="Initial stop is beyond the structural invalidation point.",
    )


def refine_stop_using_opposing_run(
    direction: str,
    entry_price: float,
    swing_stop: float,
    opposing_run_high: float,
    opposing_run_low: float,
    body_stop: Optional[float],
) -> StopDecision:
    """
    Source #47:
    A body stop is allowed only when the body stop lies beyond the
    midpoint of the opposing run, on the invalidation side.

    If the test fails, the original swing stop remains in force.
    """
    direction = _direction(direction)

    high = float(opposing_run_high)
    low = float(opposing_run_low)
    entry = float(entry_price)
    swing_stop = float(swing_stop)

    if high <= low:
        raise ValueError("opposing run high must exceed its low")

    midpoint = (high + low) / 2.0

    if body_stop is None or not _finite(body_stop):
        return StopDecision(
            price=swing_stop,
            method="protected_swing",
            source="#47",
            opposing_run_midpoint=midpoint,
            reason="No valid body stop supplied; retain swing stop.",
        )

    body = float(body_stop)

    if direction == "bullish":
        beyond_midpoint = body < midpoint
        valid_side = body < entry
    else:
        beyond_midpoint = body > midpoint
        valid_side = body > entry

    if beyond_midpoint and valid_side:
        return StopDecision(
            price=body,
            method="refined_candle_body",
            source="#47",
            opposing_run_midpoint=midpoint,
            refinement_allowed=True,
            reason="Body stop passed the opposing-run 50% test.",
        )

    return StopDecision(
        price=swing_stop,
        method="protected_swing",
        source="#47",
        opposing_run_midpoint=midpoint,
        refinement_allowed=False,
        reason="Body stop failed the 50% test; retain structural swing stop.",
    )


# ---------------------------------------------------------
# 4. POSITIONAL ENTRY - SOURCE #28
# ---------------------------------------------------------

def evaluate_positional_entry(
    htf_candle_open: float,
    htf_candle_type: str,
    htf_closure_confirmed: bool,
    lower_tf_cisd_confirmed: bool,
    protected_swing_confirmed: bool,
    protected_swing_price: Optional[float],
) -> dict:
    """
    A positional entry is allowed only when the complete framework
    has already been confirmed.
    """
    candle_type = str(htf_candle_type).upper().strip()

    valid = (
        candle_type in ("C2", "C3")
        and bool(htf_closure_confirmed)
        and bool(lower_tf_cisd_confirmed)
        and bool(protected_swing_confirmed)
        and protected_swing_price is not None
    )

    return {
        "allowed": valid,
        "entry_price": float(htf_candle_open) if valid else None,
        "protected_swing": (
            float(protected_swing_price) if valid else None
        ),
        "source": "#28",
        "reason": (
            "All positional-entry conditions are present."
            if valid else
            "Blocked: the completed fractal model, CISD or protected swing is missing."
        ),
    }


# ---------------------------------------------------------
# 5. MARKET VS LIMIT ORDER - SOURCE #60
# ---------------------------------------------------------

def choose_order_type(
    direction: str,
    market_entry: float,
    stop_price: float,
    target_price: float,
    minimum_rr: float = 2.0,
    proposed_limit_entry: Optional[float] = None,
) -> OrderDecision:
    direction = _direction(direction)

    market_rr = _rr(
        direction, market_entry, stop_price, target_price
    )

    if market_rr >= minimum_rr:
        return OrderDecision(
            order_type="market",
            entry_price=float(market_entry),
            expected_rr=market_rr,
            reason="Confirmed market entry already meets the required R:R.",
            source="#60",
        )

    if proposed_limit_entry is not None:
        limit_rr = _rr(
            direction,
            float(proposed_limit_entry),
            stop_price,
            target_price,
        )

        if limit_rr >= minimum_rr:
            return OrderDecision(
                order_type="limit",
                entry_price=float(proposed_limit_entry),
                expected_rr=limit_rr,
                reason=(
                    "Market entry fails the R:R requirement. "
                    "Limit entry meets it, but may never fill."
                ),
                source="#60",
            )

    return OrderDecision(
        order_type="wait_for_new_continuation",
        entry_price=None,
        expected_rr=None,
        reason=(
            "Neither available entry meets the required R:R. "
            "Do not chase the move."
        ),
        source="#60",
    )


# ---------------------------------------------------------
# 6. POSITION SIZE - SOURCE #91
# ---------------------------------------------------------

def calculate_position_size(
    account_equity: float,
    risk_fraction: float,
    entry_price: float,
    stop_price: float,
    value_per_price_unit: float,
    remaining_drawdown: Optional[float] = None,
    max_drawdown_risk_fraction: float = 0.10,
    unit_increment: float = 0.01,
    minimum_units: float = 0.01,
) -> PositionSize:
    """
    value_per_price_unit:
        Money gained/lost for one unit of position size per 1.0 price move.

    This must come from the broker/instrument specification.
    It is NOT guessed here.

    Example:
        If one lot loses $10 for each 0.0001 price movement,
        value_per_price_unit must be supplied in the matching price units.
    """
    equity = float(account_equity)
    risk_fraction = float(risk_fraction)
    distance = abs(float(entry_price) - float(stop_price))
    unit_value = float(value_per_price_unit)

    if equity <= 0 or risk_fraction <= 0:
        raise ValueError("equity and risk fraction must be positive")

    if distance <= 0 or unit_value <= 0:
        raise ValueError("stop distance and instrument value must be positive")

    risk_budget = equity * risk_fraction

    if remaining_drawdown is not None:
        drawdown_budget = (
            float(remaining_drawdown)
            * float(max_drawdown_risk_fraction)
        )
        risk_budget = min(risk_budget, drawdown_budget)

    raw_units = risk_budget / (distance * unit_value)

    if unit_increment <= 0:
        raise ValueError("unit_increment must be positive")

    units = floor(raw_units / unit_increment) * unit_increment

    if units < minimum_units:
        return PositionSize(
            units=0.0,
            risk_amount=risk_budget,
            stop_distance=distance,
            estimated_loss=0.0,
            source="#91",
            valid=False,
            reason="Calculated size is below the broker's minimum size.",
        )

    estimated_loss = units * distance * unit_value

    return PositionSize(
        units=units,
        risk_amount=risk_budget,
        stop_distance=distance,
        estimated_loss=estimated_loss,
        source="#91",
        valid=True,
        reason="Position size calculated from risk, stop distance and instrument value.",
    )


# ---------------------------------------------------------
# 7. TRADE MANAGEMENT - SOURCES #78 AND #82
# ---------------------------------------------------------

def manage_open_trade(
    direction: str,
    current_stop: float,
    current_price: float,
    target_price: float,
    new_protected_swing: Optional[float] = None,
    new_protected_swing_confirmed: bool = False,
    higher_timeframe_wick_formed: bool = False,
    higher_timeframe_close_due: bool = False,
    expansion_candle: bool = False,
    reversal_or_consolidation: bool = False,
    target_reached: bool = False,
    daily_range_used_fraction: Optional[float] = None,
) -> dict:
    direction = _direction(direction)

    stop = float(current_stop)
    price = float(current_price)
    target = float(target_price)

    decision = "hold"
    proposed_stop = stop
    reasons = []
    sources = []

    if target_reached:
        decision = "take_profit"
        reasons.append("The selected target has been reached.")
        sources.append("#14/#54/#70/#84")

    elif reversal_or_consolidation:
        decision = "evaluate_exit_or_reduce"
        reasons.append(
            "Price is no longer showing clean expansion. Reassess the target and open profit."
        )
        sources.append("#78")

    else:
        if (
            new_protected_swing_confirmed
            and new_protected_swing is not None
            and higher_timeframe_wick_formed
        ):
            candidate = float(new_protected_swing)

            if direction == "bullish" and stop < candidate < price:
                proposed_stop = candidate
                decision = "trail_stop"
                reasons.append("A new confirmed protected low supports a higher stop.")

            elif direction == "bearish" and price < candidate < stop:
                proposed_stop = candidate
                decision = "trail_stop"
                reasons.append("A new confirmed protected high supports a lower stop.")

            sources.append("#82")

        elif new_protected_swing_confirmed and not higher_timeframe_wick_formed:
            reasons.append(
                "Wait for the higher-timeframe wick before trailing the stop."
            )
            sources.append("#82")

        if higher_timeframe_close_due:
            if expansion_candle and not reversal_or_consolidation:
                if decision == "hold":
                    decision = "evaluate_time_exit"
                reasons.append(
                    "A higher-timeframe candle is closing. Evaluate whether expansion remains healthy."
                )
            else:
                reasons.append(
                    "Higher-timeframe close is due, but expansion conditions are not strong."
                )
            sources.append("#78")

        if daily_range_used_fraction is not None:
            used = float(daily_range_used_fraction)
            if used >= 1.0:
                reasons.append(
                    "Average daily range has been reached or exceeded; review taking profit."
                )
                sources.append("#82")

    return {
        "decision": decision,
        "current_stop": stop,
        "proposed_stop": proposed_stop,
        "target": target,
        "reasons": reasons,
        "sources": sorted(set(sources)),
    }


# ---------------------------------------------------------
# 8. COMPLETE TRADE PLAN - CONNECTS THE COMPONENTS
# ---------------------------------------------------------

def build_trade_plan(
    *,
    direction: str,
    entry_price: float,
    protected_swing_price: float,
    target_swings: Optional[pd.DataFrame],
    account_equity: float,
    value_per_price_unit: float,
    config: Optional[Section7Config] = None,
    opposing_run_high: Optional[float] = None,
    opposing_run_low: Optional[float] = None,
    proposed_body_stop: Optional[float] = None,
    proposed_limit_entry: Optional[float] = None,
    remaining_drawdown: Optional[float] = None,
    manipulation_leg_start: Optional[float] = None,
    manipulation_leg_end: Optional[float] = None,
    average_leg_range: Optional[float] = None,
    positional_entry_context: Optional[dict] = None,
) -> TradePlan:
    """
    Main Section 7 entry point.

    Inputs such as protected swings and confirmed HTF/LTF conditions
    must be supplied by the upstream structure and signal engines.
    """
    config = config or Section7Config()
    direction = _direction(direction)
    entry = float(entry_price)

    positional = False
    source_trace = ["#14", "#29", "#47", "#60", "#91"]

    # Positional entry is optional and must pass every #28 condition.
    if positional_entry_context is not None:
        pos = evaluate_positional_entry(**positional_entry_context)

        if not pos["allowed"]:
            raise ValueError(
                "Positional entry rejected: " + pos["reason"]
            )

        entry = float(pos["entry_price"])
        protected_swing_price = float(pos["protected_swing"])
        positional = True
        source_trace.append("#28")

    # Initial structural stop.
    stop = protected_swing_stop(
        direction,
        entry,
        protected_swing_price,
        config.stop_buffer,
    )

    # Optional stop refinement using the #47 opposing-run rule.
    if (
        opposing_run_high is not None
        and opposing_run_low is not None
    ):
        stop = refine_stop_using_opposing_run(
            direction=direction,
            entry_price=entry,
            swing_stop=stop.price,
            opposing_run_high=opposing_run_high,
            opposing_run_low=opposing_run_low,
            body_stop=proposed_body_stop,
        )
        source_trace.append("#47")

    # Structural targets from higher-timeframe swings.
    targets = select_fractal_targets(
        target_swings, direction, entry
    )

    # Projection targets from the manipulation leg.
    if (
        manipulation_leg_start is not None
        and manipulation_leg_end is not None
    ):
        projections = build_projection_targets(
            manipulation_leg_start,
            manipulation_leg_end,
            direction,
            average_leg_range,
        )
        targets.extend(projections)
        source_trace.extend(["#54", "#70", "#84"])

    # Keep only targets that offer the required reward.
    valid_targets = []

    for item in targets:
        target_price = float(item["price"])
        rr = _rr(direction, entry, stop.price, target_price)

        if rr >= config.minimum_rr:
            valid_targets.append({
                **item,
                "rr": rr,
            })

    if not valid_targets:
        raise ValueError(
            "No supplied structural/projection target meets the required R:R. "
            "Do not invent a target; wait or provide another valid objective."
        )

    # Closest valid target is the first target to evaluate.
    valid_targets.sort(
        key=lambda x: abs(float(x["price"]) - entry)
    )
    selected_target = valid_targets[0]
    target_price = float(selected_target["price"])

    # Market vs limit vs wait.
    order = choose_order_type(
        direction=direction,
        market_entry=entry,
        stop_price=stop.price,
        target_price=target_price,
        minimum_rr=config.minimum_rr,
        proposed_limit_entry=proposed_limit_entry,
    )

    if order.entry_price is None:
        raise ValueError(order.reason)

    final_entry = float(order.entry_price)
    final_rr = _rr(
        direction, final_entry, stop.price, target_price
    )

    # Position size is based on the final entry and actual stop.
    size = calculate_position_size(
        account_equity=account_equity,
        risk_fraction=config.risk_fraction,
        entry_price=final_entry,
        stop_price=stop.price,
        value_per_price_unit=value_per_price_unit,
        remaining_drawdown=remaining_drawdown,
        max_drawdown_risk_fraction=config.max_drawdown_risk_fraction,
    )

    if not size.valid:
        raise ValueError(size.reason)

    return TradePlan(
        direction=direction,
        entry_price=final_entry,
        stop=stop,
        target_price=target_price,
        target_source=selected_target["source"],
        target_type=selected_target["type"],
        expected_rr=final_rr,
        order=order,
        position_size=size,
        positional_entry=positional,
        source_trace=tuple(sorted(set(source_trace + [selected_target["source"]]))),
    )


# ---------------------------------------------------------
# 9. BACKTEST RESULTS - SOURCE #48
# ---------------------------------------------------------

def evaluate_backtest(
    trades: pd.DataFrame,
    initial_equity: float = 1.0,
) -> dict:
    """
    Required:
        net_r: trade result expressed in R multiples.
        timestamp: optional trade close time.

    This evaluates supplied trade results. It does not perform
    historical simulation or prove that the inputs are free of lookahead.
    """
    if trades is None or trades.empty:
        raise ValueError("No trades supplied for evaluation")

    if "net_r" not in trades.columns:
        raise ValueError("trades must contain a net_r column")

    results = pd.to_numeric(
        trades["net_r"], errors="coerce"
    ).dropna()

    if results.empty:
        raise ValueError("No valid trade results found")

    wins = results[results > 0]
    losses = results[results < 0]

    gross_profit = float(wins.sum())
    gross_loss = abs(float(losses.sum()))

    equity = float(initial_equity)
    peak = equity
    max_drawdown = 0.0
    equity_curve = []

    for result in results:
        equity += float(result)
        peak = max(peak, equity)

        if peak > 0:
            drawdown = (peak - equity) / peak
            max_drawdown = max(max_drawdown, drawdown)

        equity_curve.append(equity)

    profit_factor = (
        gross_profit / gross_loss
        if gross_loss > 0 else float("inf")
    )

    return {
        "trade_count": int(len(results)),
        "win_rate": float((results > 0).mean()),
        "average_r": float(results.mean()),
        "median_r": float(results.median()),
        "expectancy_r": float(results.mean()),
        "gross_profit_r": gross_profit,
        "gross_loss_r": gross_loss,
        "profit_factor": profit_factor,
        "max_drawdown_fraction": max_drawdown,
        "net_r": float(results.sum()),
        "equity_curve": equity_curve,
        "source": "#48",
        "warning": (
            "Results are only as reliable as the supplied trades. "
            "Include spread, commission, slippage, missed fills and realistic execution."
        ),
    }


# ---------------------------------------------------------
# 10. SOURCE-AWARE OUTPUT
# ---------------------------------------------------------

def explain_source(source_id: str) -> dict:
    if source_id not in SOURCE_MAP:
        raise KeyError(f"Unknown Section 7 source: {source_id}")
    return SOURCE_MAP[source_id]


def section7_source_register() -> dict:
    return SOURCE_MAP.copy()


# ---------------------------------------------------------
# 11. BUILT-IN CHECKS
# ---------------------------------------------------------

def run_self_tests() -> dict:
    checks = {}

    # Protected swing stop.
    bull_stop = protected_swing_stop(
        "bullish", 1.1000, 1.0950
    )
    checks["protected_swing_stop"] = (
        bull_stop.price == 1.0950
    )

    # Body stop must pass the 50% test.
    refined = refine_stop_using_opposing_run(
        direction="bullish",
        entry_price=110,
        swing_stop=90,
        opposing_run_high=120,
        opposing_run_low=80,
        body_stop=95,
    )
    checks["body_stop_refinement"] = (
        refined.method == "refined_candle_body"
        and refined.opposing_run_midpoint == 100
    )

    # Failed body stop retains the swing stop.
    rejected = refine_stop_using_opposing_run(
        direction="bullish",
        entry_price=110,
        swing_stop=90,
        opposing_run_high=120,
        opposing_run_low=80,
        body_stop=105,
    )
    checks["body_stop_rejection"] = (
        rejected.method == "protected_swing"
        and rejected.price == 90
    )

    # Positional entry requires all confirmations.
    pos = evaluate_positional_entry(
        htf_candle_open=1.1,
        htf_candle_type="C3",
        htf_closure_confirmed=True,
        lower_tf_cisd_confirmed=True,
        protected_swing_confirmed=True,
        protected_swing_price=1.095,
    )
    checks["positional_entry"] = pos["allowed"]

    # Market order preferred if it already gives 2R.
    market = choose_order_type(
        "bullish", 100, 95, 110, 2.0
    )
    checks["market_order"] = market.order_type == "market"

    # Limit order only when market entry fails and limit improves R:R.
    limit = choose_order_type(
        "bullish", 100, 95, 108, 2.0, 98
    )
    checks["limit_order"] = limit.order_type == "limit"

    # No trade when neither entry works.
    wait = choose_order_type(
        "bullish", 100, 95, 108, 2.0, 99.5
    )
    checks["wait_for_continuation"] = (
        wait.order_type == "wait_for_new_continuation"
    )

    # Position size uses supplied instrument value.
    size = calculate_position_size(
        account_equity=10000,
        risk_fraction=0.01,
        entry_price=100,
        stop_price=95,
        value_per_price_unit=1,
        unit_increment=0.01,
        minimum_units=0.01,
    )
    checks["position_sizing"] = (
        size.valid and abs(size.estimated_loss - 100) < 1e-8
    )

    # Projection direction.
    projection = project_manipulation_leg(
        100, 110, "bullish", (-2.0,), "fibonacci"
    )
    checks["bullish_projection"] = (
        projection[0]["price"] > 110
    )

    # Backtest evaluation.
    metrics = evaluate_backtest(
        pd.DataFrame({"net_r": [2.0, -1.0, 1.0, -1.0]})
    )
    checks["backtest_metrics"] = (
        metrics["trade_count"] == 4
        and abs(metrics["net_r"] - 1.0) < 1e-8
    )

    # Stop management cannot trail without a confirmed swing and HTF wick.
    management = manage_open_trade(
        direction="bullish",
        current_stop=90,
        current_price=105,
        target_price=120,
        new_protected_swing=100,
        new_protected_swing_confirmed=True,
        higher_timeframe_wick_formed=False,
    )
    checks["no_early_trailing"] = (
        management["proposed_stop"] == 90
    )

    failed = [name for name, passed in checks.items() if not passed]

    return {
        "passed": len(checks) - len(failed),
        "total": len(checks),
        "failed": failed,
        "checks": checks,
        "all_passed": not failed,
    }


if __name__ == "__main__":
    result = run_self_tests()
    print("\nQUANTFORGE SECTION 7 SELF-TESTS")
    print("=" * 40)
    for name, passed in result["checks"].items():
        print(f"{'PASS' if passed else 'FAIL'}  {name}")
    print("-" * 40)
    print(f"{result['passed']}/{result['total']} checks passed")

    if not result["all_passed"]:
        raise SystemExit(1)
