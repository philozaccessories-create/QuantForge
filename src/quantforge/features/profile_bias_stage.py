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
    timeframe: str
    low: float
    high: float
    strength: Literal["MINOR", "INTERMEDIATE", "MAJOR"] = "INTERMEDIATE"
    role_reversed: bool = False
    state: ZoneInteraction = "NONE"


@dataclass(frozen=True)
class PeriodRangeInput:
    """Previous closed bar of the profile's highest timeframe (no lookahead)."""

    timeframe: str
    prev_high: float
    prev_low: float
    prev_open: float
    prev_close: float
    current_price: float | None = None
    doji_threshold: float = 0.0


@dataclass(frozen=True)
class ProfileBiasResult:
    profile_name: str
    htf_timeframe: str
    structure_bias: BiasDirection
    sr_gate_bias: BiasDirection
    period_range_bias: Literal["BULLISH", "BEARISH", "NEUTRAL"]
    final_bias: BiasDirection
    range_midpoint: float
    range_width: float
    opposing_zones: tuple[SRZoneSnapshot, ...]
    alignment: Literal["ALIGNED", "CONFLICTING", "SUPPRESSED", "NEUTRAL"]
    supporting_evidence: tuple[str, ...]
    conflicting_evidence: tuple[str, ...]
    invalidation_conditions: tuple[str, ...]


def derive_period_range_bias(
    bar: PeriodRangeInput,
) -> tuple[Literal["BULLISH", "BEARISH", "NEUTRAL"], float, float]:
    width = max(bar.prev_high - bar.prev_low, 0.0)
    midpoint = bar.prev_low + (0.5 * width)
    body = bar.prev_close - bar.prev_open

    if width == 0.0 or abs(body) <= bar.doji_threshold:
        return "NEUTRAL", midpoint, width

    if bar.current_price is not None:
        if bar.current_price > midpoint and body > 0:
            return "BULLISH", midpoint, width
        if bar.current_price < midpoint and body < 0:
            return "BEARISH", midpoint, width

    return ("BULLISH" if body > 0 else "BEARISH"), midpoint, width


def evaluate_profile_bias(
    *,
    profile_name: str,
    htf_timeframe: str,
    structure_bias: BiasDirection,
    highest_tier_broken: SwingTier = "NONE",
    consolidation_active: bool = False,
    zones: Sequence[SRZoneSnapshot] = (),
    prev_htf_bar: PeriodRangeInput,
    legacy_bias: BiasDirection | None = None,
) -> ProfileBiasResult:
    supporting: list[str] = []
    conflicting: list[str] = []
    invalidations: list[str] = []

    if structure_bias in ("BULLISH", "BEARISH"):
        supporting.append(
            f"{htf_timeframe} structure is {structure_bias} (max break: {highest_tier_broken})."
        )
    else:
        conflicting.append(f"{htf_timeframe} structure is {structure_bias}.")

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
        sr_gate_bias: BiasDirection = (
            "TRANSITIONAL" if structure_bias in ("BULLISH", "BEARISH") else "NEUTRAL"
        )
        conflicting.append(f"{htf_timeframe} consolidation active without IT/LT break.")
    elif has_major_opposition and highest_tier_broken in ("NONE", "ST"):
        sr_gate_bias = "TRANSITIONAL"
        conflicting.append(
            f"Opposing MAJOR {htf_timeframe} S/R zone active ahead of range check."
        )
    elif structure_bias in ("BULLISH", "BEARISH"):
        sr_gate_bias = structure_bias
        if opposing_zones:
            supporting.append("Minor/intermediate opposing zone; HTF structure intact.")
    else:
        sr_gate_bias = structure_bias

    range_bias, midpoint, width = derive_period_range_bias(prev_htf_bar)
    if range_bias == "BULLISH":
        supporting.append(f"Prev {htf_timeframe} range leans BULLISH (mid={midpoint:.5f}).")
    elif range_bias == "BEARISH":
        supporting.append(f"Prev {htf_timeframe} range leans BEARISH (mid={midpoint:.5f}).")
    else:
        conflicting.append(f"Prev {htf_timeframe} range is NEUTRAL/doji.")

    if sr_gate_bias in ("NEUTRAL", "UNCLEAR"):
        final_bias: BiasDirection = sr_gate_bias
        alignment: Literal["ALIGNED", "CONFLICTING", "SUPPRESSED", "NEUTRAL"] = "NEUTRAL"
    elif sr_gate_bias == "TRANSITIONAL":
        if range_bias == structure_bias and highest_tier_broken in ("IT", "LT"):
            final_bias = range_bias
            alignment = "ALIGNED"
        else:
            final_bias = "TRANSITIONAL"
            alignment = "SUPPRESSED"
            conflicting.append("Prev HTF range cannot override S/R/consolidation gate.")
    else:
        if range_bias in ("NEUTRAL", sr_gate_bias):
            final_bias = sr_gate_bias
            alignment = "ALIGNED"
        else:
            final_bias = "TRANSITIONAL"
            alignment = "CONFLICTING"
            conflicting.append(
                f"Prev {htf_timeframe} range ({range_bias}) conflicts with {sr_gate_bias}."
            )

    if legacy_bias is not None and legacy_bias != final_bias:
        conflicting.append(f"Shadow diff vs legacy: {legacy_bias} -> {final_bias}.")

    if final_bias == "BULLISH":
        invalidations.append(f"Acceptance below major {htf_timeframe} support or IT/LT break.")
    elif final_bias == "BEARISH":
        invalidations.append(f"Acceptance above major {htf_timeframe} resistance or IT/LT break.")
    else:
        invalidations.append(f"Wait for {htf_timeframe} structure/S/R resolution.")

    return ProfileBiasResult(
        profile_name=profile_name,
        htf_timeframe=htf_timeframe,
        structure_bias=structure_bias,
        sr_gate_bias=sr_gate_bias,
        period_range_bias=range_bias,
        final_bias=final_bias,
        range_midpoint=midpoint,
        range_width=width,
        opposing_zones=opposing_zones,
        alignment=alignment,
        supporting_evidence=tuple(supporting),
        conflicting_evidence=tuple(conflicting),
        invalidation_conditions=tuple(invalidations),
    )
