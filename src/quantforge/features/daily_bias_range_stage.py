from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Sequence

BiasDirection = Literal["BULLISH", "BEARISH", "NEUTRAL", "TRANSITIONAL"]
ZoneKind = Literal["SUPPORT", "RESISTANCE"]
ZoneInteraction = Literal[
    "NONE",
    "APPROACHING",
    "ENTERING",
    "REACTING",
    "PENETRATING",
    "BROKEN",
    "ACCEPTED_BEYOND",
    "RETESTING_ROLE_REVERSED",
]
SwingTier = Literal["NONE", "ST", "IT", "LT"]


@dataclass(frozen=True)
class SRZoneSnapshot:
    zone_id: str
    kind: ZoneKind
    low: float
    high: float
    strength: Literal["MINOR", "INTERMEDIATE", "MAJOR"] = "INTERMEDIATE"
    role_reversed: bool = False
    state: ZoneInteraction = "NONE"


@dataclass(frozen=True)
class CandleRangeInput:
    prev_high: float
    prev_low: float
    prev_close: float
    prev_open: float
    current_price: float | None = None
    doji_threshold: float = 0.0


@dataclass(frozen=True)
class DailyBiasPipelineResult:
    structure_bias: BiasDirection
    sr_gate_bias: BiasDirection
    candle_range_bias: Literal["BULLISH", "BEARISH", "NEUTRAL"]
    final_daily_bias: BiasDirection
    range_midpoint: float
    range_width: float
    opposing_zones: tuple[SRZoneSnapshot, ...]
    alignment: Literal["ALIGNED", "CONFLICTING", "SUPPRESSED", "NEUTRAL"]
    supporting_evidence: tuple[str, ...]
    conflicting_evidence: tuple[str, ...]
    invalidation_conditions: tuple[str, ...]


def derive_candle_range_bias(candle: CandleRangeInput) -> tuple[Literal["BULLISH", "BEARISH", "NEUTRAL"], float, float]:
    """Stage 3: Derive directional lean strictly from the previous candle's range."""
    width = max(candle.prev_high - candle.prev_low, 0.0)
    midpoint = candle.prev_low + (0.5 * width)
    body = candle.prev_close - candle.prev_open

    if width == 0.0 or abs(body) <= candle.doji_threshold:
        return "NEUTRAL", midpoint, width

    if candle.current_price is not None:
        if candle.current_price > midpoint and body > 0:
            return "BULLISH", midpoint, width
        if candle.current_price < midpoint and body < 0:
            return "BEARISH", midpoint, width

    return ("BULLISH" if body > 0 else "BEARISH"), midpoint, width


def evaluate_daily_bias_stages(
    *,
    structure_bias: BiasDirection,
    highest_tier_broken: SwingTier = "NONE",
    consolidation_active: bool = False,
    zones: Sequence[SRZoneSnapshot] = (),
    candle: CandleRangeInput,
    legacy_bias: BiasDirection | None = None,
) -> DailyBiasPipelineResult:
    """
    Order of operations (timeframes intentionally excluded):
      1. Market structure premise
      2. Support & resistance zone gate
      3. Previous candle range bias overlay
    """
    supporting: list[str] = []
    conflicting: list[str] = []
    invalidations: list[str] = []

    if structure_bias in ("BULLISH", "BEARISH"):
        supporting.append(f"Structure bias is {structure_bias} (max break: {highest_tier_broken}).")
    else:
        conflicting.append(f"Structure bias is {structure_bias}.")

    opposing_zones = tuple(
        z
        for z in zones
        if z.state in ("APPROACHING", "ENTERING", "REACTING", "RETESTING_ROLE_REVERSED")
        and (
            (structure_bias == "BULLISH" and z.kind == "RESISTANCE")
            or (structure_bias == "BEARISH" and z.kind == "SUPPORT")
        )
    )
    has_major_opposition = any(z.strength == "MAJOR" for z in opposing_zones)

    if consolidation_active and highest_tier_broken in ("NONE", "ST"):
        sr_gate_bias: BiasDirection = "TRANSITIONAL" if structure_bias in ("BULLISH", "BEARISH") else "NEUTRAL"
        conflicting.append("Consolidation active without IT/LT break.")
    elif has_major_opposition and highest_tier_broken in ("NONE", "ST"):
        sr_gate_bias = "TRANSITIONAL"
        conflicting.append("Opposing MAJOR S/R zone active ahead of candle-range check.")
    elif structure_bias in ("BULLISH", "BEARISH"):
        sr_gate_bias = structure_bias
        if opposing_zones:
            supporting.append("Minor/intermediate opposing zone; structure remains intact.")
    else:
        sr_gate_bias = structure_bias

    candle_bias, midpoint, width = derive_candle_range_bias(candle)
    if candle_bias == "BULLISH":
        supporting.append(f"Prior candle range leans BULLISH (mid={midpoint:.5f}).")
    elif candle_bias == "BEARISH":
        supporting.append(f"Prior candle range leans BEARISH (mid={midpoint:.5f}).")
    else:
        conflicting.append("Prior candle range is NEUTRAL/doji.")

    if sr_gate_bias in ("NEUTRAL", "UNCLEAR"):
        final_bias: BiasDirection = sr_gate_bias
        alignment: Literal["ALIGNED", "CONFLICTING", "SUPPRESSED", "NEUTRAL"] = "NEUTRAL"
    elif sr_gate_bias == "TRANSITIONAL":
        if candle_bias == structure_bias and highest_tier_broken in ("IT", "LT"):
            final_bias = candle_bias
            alignment = "ALIGNED"
        else:
            final_bias = "TRANSITIONAL"
            alignment = "SUPPRESSED"
            conflicting.append("Candle range cannot override S/R/consolidation suppression.")
    else:
        if candle_bias == "NEUTRAL":
            final_bias = sr_gate_bias
            alignment = "ALIGNED"
        elif candle_bias == sr_gate_bias:
            final_bias = sr_gate_bias
            alignment = "ALIGNED"
        else:
            final_bias = "TRANSITIONAL"
            alignment = "CONFLICTING"
            conflicting.append(f"Candle range ({candle_bias}) conflicts with {sr_gate_bias} gate.")

    if legacy_bias is not None and legacy_bias != final_bias:
        conflicting.append(f"Shadow diff vs legacy bias: {legacy_bias} -> {final_bias}.")

    if final_bias == "BULLISH":
        invalidations.append("Acceptance below major support or opposing IT/LT break.")
    elif final_bias == "BEARISH":
        invalidations.append("Acceptance above major resistance or opposing IT/LT break.")
    else:
        invalidations.append("Wait for structure/S/R resolution before committing bias.")

    return DailyBiasPipelineResult(
        structure_bias=structure_bias,
        sr_gate_bias=sr_gate_bias,
        candle_range_bias=candle_bias,
        final_daily_bias=final_bias,
        range_midpoint=midpoint,
        range_width=width,
        opposing_zones=opposing_zones,
        alignment=alignment,
        supporting_evidence=tuple(supporting),
        conflicting_evidence=tuple(conflicting),
        invalidation_conditions=tuple(invalidations),
    )
