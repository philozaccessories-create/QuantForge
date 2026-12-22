"""
QUANTFORGE — SECTION 8 INTEGRATED ENGINE
Power of Three, session models and specialised frameworks.

Sources:
#4  ICT Power of Three / AMD
#5  Trading the Invalidation of Daily Bias
#8  Premium and Discount
#12 Weekly Profile — Thursday Counter
#50 Stop Overcomplicating Trading
#53 London Fractal Model
#68 UNCLASSIFIED — Dropbox PDF exceeds text extraction limit
#73 Four-Hour Power of Three
#93 Reversal Sequence / PD Arrays
#99 2027 Fractal Model Checklist

This module evaluates supplied, already-confirmed observations.
It does not independently detect market structure from raw OHLC data.
"""

from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional


SOURCE_REGISTER = {
    "#4": {
        "title": "ICT Power of Three Explained for Traders",
        "role": "General accumulation-manipulation-distribution framework",
        "rules": [
            "Accumulation forms a range.",
            "Manipulation runs liquidity outside the range and returns.",
            "Distribution is the expansion after manipulation.",
            "AMD can appear across timeframes.",
            "Session alignment is contextual, not guaranteed."
        ],
    },
    "#5": {
        "title": "Trading the Invalidation of Daily Bias",
        "role": "Daily-bias invalidation",
        "rules": [
            "A valid original setup must exist.",
            "Tradable invalidation requires an opposing setup or EQ failure.",
            "EQ failure requires a close through EQ and failed reclaim.",
            "Consolidation or slow drift alone is not invalidation.",
            "A new continuation structure is required before entry."
        ],
    },
    "#8": {
        "title": "Premium and Discount Trading Explained for Traders",
        "role": "Range-based trade location",
        "rules": [
            "Use a relevant swing high and low to define the range.",
            "The 50 percent level is equilibrium.",
            "Above equilibrium is premium; below is discount.",
            "Ranges can be nested.",
            "Prefer longs in discount and shorts in premium when supported by PD arrays."
        ],
    },
    "#12": {
        "title": "Weekly Profile for Daily Bias — Thursday Counter",
        "role": "Weekly time-and-price profile",
        "rules": [
            "Monday to Wednesday expand in one direction.",
            "No meaningful opposing swing should form during that expansion.",
            "Thursday reverses against the early-week move.",
            "Friday may continue the new direction.",
            "Weekly open, current-week extremes and failure swings are possible targets."
        ],
    },
    "#50": {
        "title": "Stop Overcomplicating Trading (Here's the Fix)",
        "role": "Simplified multi-timeframe process",
        "rules": [
            "Start with higher-timeframe bias.",
            "Confirm direction with CISD.",
            "Align Candle 3 continuation across timeframes.",
            "Use protected swings for execution and invalidation.",
            "Avoid stacking unnecessary concepts."
        ],
    },
    "#53": {
        "title": "How to Trade London Using TTrades Fractal Model",
        "role": "London-session fractal execution",
        "rules": [
            "Establish daily bias.",
            "Allow the daily wick to form.",
            "Use H4 to identify the swing and wick.",
            "Use M15 CISD and protected swing confirmation.",
            "Trade continuation toward the higher-timeframe draw.",
            "The clock alone does not validate a setup."
        ],
    },
    "#68": {
        "title": "UNCLASSIFIED — Understanding20T-spot20TTrades20PDF.pdf",
        "role": "Source retrieval blocked",
        "status": "NOT_CLASSIFIED",
        "rules": [],
        "limitation": (
            "Dropbox text extraction rejected the 5.77 MB PDF because it "
            "exceeds the 5 MB extraction limit. Its topic has not been verified."
        ),
    },
    "#73": {
        "title": "Trading the 4-Hour Power of 3 Strategy",
        "role": "Four-hour AMD model",
        "rules": [
            "Candle 1 can establish accumulation.",
            "Candle 2 can form manipulation.",
            "Candle 3 can deliver distribution.",
            "A shallow opposing wick may allow same-candle expansion.",
            "A deep opposing run generally shifts expectation to Candle 3.",
            "Use M15 confirmation for the H4 swing and continuation."
        ],
    },
    "#93": {
        "title": "TTrades Reversal Sequence: Blending PD Arrays for Entries",
        "role": "Ordered reversal confirmation",
        "rules": [
            "Liquidity purge or sweep.",
            "FVG inversion or reclaim.",
            "CISD confirmation.",
            "FVG formation.",
            "Breaker structure.",
            "OTE, premium/discount and SMT are possible confluences."
        ],
    },
    "#99": {
        "title": "The Only Trading Strategy You Need For 2027",
        "role": "Consolidated strategy checklist",
        "rules": [
            "Establish daily bias.",
            "Wait for the intraday reversal and daily wick.",
            "Align the fractal model.",
            "Enter on continuation.",
            "H4/M15 or H1/M5 can be used.",
            "Move up a timeframe if the lower timeframe does not provide a trustworthy entry."
        ],
    },
}


@dataclass
class RangePosition:
    valid: bool
    equilibrium: Optional[float]
    position: str
    direction_aligned: bool
    source: str = "#8"


@dataclass
class Decision:
    name: str
    status: str
    direction: Optional[str]
    reason: str
    sources: List[str]
    details: Dict[str, Any]


def _valid_direction(value: Optional[str]) -> bool:
    return value in ("bullish", "bearish")


def _opposite(direction: str) -> str:
    return "bearish" if direction == "bullish" else "bullish"


def premium_discount(
    range_low: float,
    range_high: float,
    price: float,
    trade_direction: str,
) -> RangePosition:
    """Classify price against the midpoint of one explicitly selected range."""

    if range_high <= range_low:
        return RangePosition(False, None, "invalid_range", False)

    if not _valid_direction(trade_direction):
        return RangePosition(False, None, "invalid_direction", False)

    eq = (range_high + range_low) / 2.0

    if price > eq:
        position = "premium"
    elif price < eq:
        position = "discount"
    else:
        position = "equilibrium"

    aligned = (
        (trade_direction == "bullish" and position == "discount")
        or (trade_direction == "bearish" and position == "premium")
    )

    return RangePosition(
        valid=True,
        equilibrium=eq,
        position=position,
        direction_aligned=aligned,
    )


def evaluate_amd(
    accumulation_range_defined: bool,
    liquidity_run_outside_range: bool,
    price_returned_inside_range: bool,
    distribution_displacement_confirmed: bool,
) -> Decision:
    """General AMD phase model from #4, refined by #73."""

    if not accumulation_range_defined:
        phase = "range_not_established"
        reason = "No valid accumulation range has been supplied."
    elif not liquidity_run_outside_range:
        phase = "accumulation"
        reason = "A range exists, but the liquidity run has not been confirmed."
    elif not price_returned_inside_range:
        phase = "possible_manipulation"
        reason = "Price has run outside the range but has not returned inside."
    elif not distribution_displacement_confirmed:
        phase = "manipulation_complete_waiting_for_distribution"
        reason = "Price returned inside; distribution is not yet confirmed."
    else:
        phase = "distribution"
        reason = "The return inside the range is followed by confirmed expansion."

    return Decision(
        name="power_of_three",
        status=phase,
        direction=None,
        reason=reason,
        sources=["#4", "#73"],
        details={
            "accumulation_range_defined": accumulation_range_defined,
            "liquidity_run_outside_range": liquidity_run_outside_range,
            "price_returned_inside_range": price_returned_inside_range,
            "distribution_displacement_confirmed": distribution_displacement_confirmed,
        },
    )


def evaluate_bias_invalidation(
    original_bias: str,
    valid_original_setup: bool,
    opposing_setup_formed: bool,
    eq_close_through: bool,
    failed_reclaim_of_eq: bool,
) -> Decision:
    """
    Tradable invalidation requires one of the two conditions in #5.
    A breach of EQ without a failed reclaim is not enough.
    """

    if not _valid_direction(original_bias):
        return Decision(
            "daily_bias_invalidation", "invalid_input", None,
            "Original bias must be bullish or bearish.",
            ["#5"], {}
        )

    if not valid_original_setup:
        return Decision(
            "daily_bias_invalidation", "no_valid_original_bias", None,
            "There is no valid original setup to invalidate.",
            ["#5"], {}
        )

    opposing = opposing_setup_formed
    eq_failure = eq_close_through and failed_reclaim_of_eq

    if opposing or eq_failure:
        new_direction = _opposite(original_bias)
        reason_parts = []
        if opposing:
            reason_parts.append("an opposing setup formed")
        if eq_failure:
            reason_parts.append("EQ was closed through and not reclaimed")

        return Decision(
            "daily_bias_invalidation",
            "tradable_invalidation_wait_for_new_continuation",
            new_direction,
            " and ".join(reason_parts)
            + ". The new direction still needs continuation confirmation.",
            ["#5", "#99"],
            {
                "original_bias": original_bias,
                "opposing_setup_formed": opposing,
                "eq_close_through": eq_close_through,
                "failed_reclaim_of_eq": failed_reclaim_of_eq,
                "entry_authorised": False,
            },
        )

    return Decision(
        "daily_bias_invalidation",
        "original_bias_not_invalidated",
        original_bias,
        "Neither a confirmed opposing setup nor a failed EQ reclaim exists.",
        ["#5"],
        {
            "opposing_setup_formed": opposing,
            "eq_close_through": eq_close_through,
            "failed_reclaim_of_eq": failed_reclaim_of_eq,
            "entry_authorised": False,
        },
    )


def evaluate_thursday_counter(
    weekday: str,
    early_week_direction: str,
    no_meaningful_opposing_swing: bool,
    thursday_reversal_confirmed: bool,
    thursday_range_ltf_confirmation: bool,
    smt_confirmation: bool = False,
) -> Decision:
    """Weekly Thursday Counter profile from #12."""

    if not _valid_direction(early_week_direction):
        return Decision(
            "thursday_counter", "invalid_input", None,
            "Early-week direction must be bullish or bearish.",
            ["#12"], {}
        )

    if weekday.lower() not in ("thursday", "friday"):
        return Decision(
            "thursday_counter", "not_in_profile_window", None,
            "This profile is evaluated on Thursday or Friday.",
            ["#12"], {"weekday": weekday}
        )

    if not no_meaningful_opposing_swing:
        return Decision(
            "thursday_counter", "profile_not_confirmed", None,
            "A meaningful opposing swing formed during the early-week move.",
            ["#12"], {}
        )

    counter_direction = _opposite(early_week_direction)

    if weekday.lower() == "thursday":
        if not thursday_reversal_confirmed:
            return Decision(
                "thursday_counter", "watching_for_thursday_reversal", None,
                "Early-week expansion exists, but Thursday reversal is not confirmed.",
                ["#12"], {}
            )

        if thursday_range_ltf_confirmation:
            status = "thursday_reversal_confirmed"
            reason = "Thursday reversal has lower-timeframe confirmation."
        elif smt_confirmation:
            status = "thursday_reversal_with_smt_context"
            reason = "SMT supports the reversal context; entry confirmation is still required."
        else:
            status = "thursday_reversal_seen_wait_for_confirmation"
            reason = "Thursday reversal is present, but lower-timeframe confirmation is missing."

        return Decision(
            "thursday_counter", status, counter_direction, reason,
            ["#12"], {
                "possible_targets": [
                    "weekly_open",
                    "current_week_high_or_low",
                    "failure_swing",
                ],
                "friday_continuation_possible": True,
                "entry_authorised": bool(thursday_range_ltf_confirmation),
            }
        )

    if thursday_reversal_confirmed and thursday_range_ltf_confirmation:
        return Decision(
            "thursday_counter", "friday_continuation_confirmed",
            counter_direction,
            "Friday continuation is confirmed inside Thursday's range.",
            ["#12"], {
                "possible_targets": [
                    "weekly_open",
                    "current_week_high_or_low",
                    "failure_swing",
                ],
                "entry_authorised": True,
            }
        )

    return Decision(
        "thursday_counter", "friday_wait_for_continuation",
        counter_direction,
        "Thursday counter exists, but Friday continuation is not confirmed.",
        ["#12"], {"entry_authorised": False}
    )


def evaluate_london_model(
    daily_bias: str,
    daily_wick_formed: bool,
    h4_wick_formed: bool,
    m15_cisd_confirmed: bool,
    m15_protected_swing_confirmed: bool,
    m15_continuation_confirmed: bool,
    smt_confirmation: bool = False,
) -> Decision:
    """London profile: daily -> H4 -> M15, from #53."""

    if not _valid_direction(daily_bias):
        return Decision(
            "london_fractal_model", "invalid_input", None,
            "Daily bias must be bullish or bearish.",
            ["#53"], {}
        )

    checks = {
        "daily_wick_formed": daily_wick_formed,
        "h4_wick_formed": h4_wick_formed,
        "m15_cisd_confirmed": m15_cisd_confirmed,
        "m15_protected_swing_confirmed": m15_protected_swing_confirmed,
        "m15_continuation_confirmed": m15_continuation_confirmed,
    }

    missing = [name for name, passed in checks.items() if not passed]

    if missing:
        status = "wait_for_structure"
        reason = "London entry conditions are incomplete: " + ", ".join(missing)
    else:
        status = "london_continuation_confirmed"
        reason = (
            "Daily direction, daily wick, H4 structure, M15 protected swing "
            "and M15 continuation are aligned."
        )

    return Decision(
        "london_fractal_model", status, daily_bias, reason,
        ["#53", "#50", "#99"],
        {
            **checks,
            "smt_confirmation": smt_confirmation,
            "smt_is_optional_context": True,
            "session_clock_is_not_a_validity_trigger": True,
            "entry_authorised": not missing,
        }
    )


def evaluate_h4_po3(
    directional_bias: str,
    opposing_run: str,
    same_candle_protected_swing: bool,
    m15_cisd_confirmed: bool,
    m15_continuation_confirmed: bool,
) -> Decision:
    """
    H4 PO3 from #73.

    opposing_run must be 'shallow', 'deep', or 'unknown'.
    """

    if not _valid_direction(directional_bias):
        return Decision(
            "h4_power_of_three", "invalid_input", None,
            "Directional bias must be bullish or bearish.",
            ["#73"], {}
        )

    if opposing_run not in ("shallow", "deep", "unknown"):
        return Decision(
            "h4_power_of_three", "invalid_input", None,
            "Opposing run must be shallow, deep or unknown.",
            ["#73"], {}
        )

    if opposing_run == "unknown":
        status = "wait_for_run_classification"
        reason = "The size of the opposing run has not been classified."
        entry = False
        expectation = "undetermined"
    elif opposing_run == "deep":
        status = "wait_for_candle_three"
        reason = (
            "A deep opposing run does not support assuming same-candle expansion. "
            "Wait for the next candle's expansion structure."
        )
        entry = False
        expectation = "candle_three_expansion"
    else:
        ready = (
            same_candle_protected_swing
            and m15_cisd_confirmed
            and m15_continuation_confirmed
        )
        status = (
            "same_candle_expansion_confirmed"
            if ready else "wait_for_same_candle_confirmation"
        )
        reason = (
            "Shallow wick and lower-timeframe confirmation support same-candle expansion."
            if ready else
            "Shallow wick exists, but protected swing, CISD or continuation is missing."
        )
        entry = ready
        expectation = "same_candle_expansion"

    return Decision(
        "h4_power_of_three", status, directional_bias, reason,
        ["#73", "#4"],
        {
            "opposing_run": opposing_run,
            "same_candle_protected_swing": same_candle_protected_swing,
            "m15_cisd_confirmed": m15_cisd_confirmed,
            "m15_continuation_confirmed": m15_continuation_confirmed,
            "expansion_expectation": expectation,
            "entry_authorised": entry,
        }
    )


REVERSAL_SEQUENCE = [
    "liquidity_purge",
    "fvg_inversion",
    "cisd",
    "fvg",
    "breaker",
]


def evaluate_reversal_sequence(
    confirmed_events: List[str],
    optional_confluences: Optional[List[str]] = None,
) -> Decision:
    """
    Ordered reversal progression from #93.
    Events must arrive in the documented order.
    Optional confluences do not replace missing sequence stages.
    """

    optional_confluences = optional_confluences or []
    supplied = list(confirmed_events)

    progress = 0
    sequence_error = None

    for event in supplied:
        if event not in REVERSAL_SEQUENCE:
            continue

        expected = REVERSAL_SEQUENCE[progress] if progress < len(REVERSAL_SEQUENCE) else None

        if event == expected:
            progress += 1
        else:
            sequence_error = (
                "Out-of-order event: expected "
                + str(expected) + " but received " + event
            )
            break

    complete = progress == len(REVERSAL_SEQUENCE) and sequence_error is None

    return Decision(
        "pd_array_reversal_sequence",
        "sequence_confirmed" if complete else (
            "sequence_order_error" if sequence_error else "sequence_incomplete"
        ),
        None,
        "All documented reversal stages are confirmed in order."
        if complete else (
            sequence_error or
            "The reversal sequence is incomplete. Do not substitute optional confluence."
        ),
        ["#93"],
        {
            "required_sequence": REVERSAL_SEQUENCE,
            "confirmed_progress": progress,
            "next_required_event": (
                None if complete else REVERSAL_SEQUENCE[progress]
            ),
            "optional_confluences": optional_confluences,
            "recognised_optional_confluences": [
                item for item in optional_confluences
                if item in ("smt", "premium_discount", "ote_0.705")
            ],
            "entry_authorised": complete,
        }
    )


def evaluate_2027_checklist(
    daily_bias_confirmed: bool,
    intraday_reversal_confirmed: bool,
    fractal_model_aligned: bool,
    continuation_confirmed: bool,
    execution_profile: str,
    lower_timeframe_entry_available: bool = True,
) -> Decision:
    """
    Consolidated four-stage process from #99.
    execution_profile: 'overnight' or 'new_york'
    """

    if execution_profile not in ("overnight", "new_york"):
        return Decision(
            "strategy_2027", "invalid_input", None,
            "Execution profile must be overnight or new_york.",
            ["#99"], {}
        )

    if execution_profile == "overnight":
        timeframe_pair = "H4_M15"
    else:
        timeframe_pair = "H1_M5"

    checks = {
        "daily_bias_confirmed": daily_bias_confirmed,
        "intraday_reversal_confirmed": intraday_reversal_confirmed,
        "fractal_model_aligned": fractal_model_aligned,
        "continuation_confirmed": continuation_confirmed,
    }

    missing = [key for key, value in checks.items() if not value]

    if missing:
        status = "wait_for_checklist"
        reason = "The strategy checklist is incomplete: " + ", ".join(missing)
        entry = False
    elif not lower_timeframe_entry_available:
        status = "move_up_timeframe_or_wait"
        reason = (
            "The lower timeframe has not supplied a trustworthy entry. "
            "Move up one timeframe or wait; do not force an entry."
        )
        entry = False
    else:
        status = "strategy_entry_conditions_confirmed"
        reason = (
            "Daily bias, intraday reversal, fractal alignment and continuation "
            "are all confirmed."
        )
        entry = True

    return Decision(
        "strategy_2027", status, None, reason,
        ["#99", "#50", "#53"],
        {
            **checks,
            "execution_profile": execution_profile,
            "suggested_timeframe_pair": timeframe_pair,
            "lower_timeframe_entry_available": lower_timeframe_entry_available,
            "entry_authorised": entry,
        }
    )


def build_simplified_checklist(
    daily_bias: bool,
    structure_confirmation: bool,
    candle_three_continuation: bool,
    protected_swing: bool,
) -> Decision:
    """Process-control checklist from #50."""

    checks = {
        "higher_timeframe_bias": daily_bias,
        "structure_confirmation": structure_confirmation,
        "candle_three_continuation": candle_three_continuation,
        "protected_swing": protected_swing,
    }
    missing = [key for key, value in checks.items() if not value]

    return Decision(
        "simplified_process",
        "checklist_complete" if not missing else "checklist_incomplete",
        None,
        "All four process checks are complete."
        if not missing else "Still required: " + ", ".join(missing),
        ["#50"],
        {"checks": checks, "entry_authorised": not missing}
    )


def evaluate_section8(snapshot: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main Section 8 entry point.
    Pass a dictionary containing any of the named sections below.
    Missing sections are skipped rather than guessed.
    """

    report: Dict[str, Any] = {
        "engine": "QuantForge Section 8",
        "source_register": SOURCE_REGISTER,
        "decisions": {},
        "source_68_status": "UNCLASSIFIED_NOT_IMPLEMENTED",
    }

    if "amd" in snapshot:
        report["decisions"]["amd"] = asdict(
            evaluate_amd(**snapshot["amd"])
        )

    if "bias_invalidation" in snapshot:
        report["decisions"]["bias_invalidation"] = asdict(
            evaluate_bias_invalidation(**snapshot["bias_invalidation"])
        )

    if "premium_discount" in snapshot:
        report["decisions"]["premium_discount"] = asdict(
            premium_discount(**snapshot["premium_discount"])
        )

    if "thursday_counter" in snapshot:
        report["decisions"]["thursday_counter"] = asdict(
            evaluate_thursday_counter(**snapshot["thursday_counter"])
        )

    if "london" in snapshot:
        report["decisions"]["london"] = asdict(
            evaluate_london_model(**snapshot["london"])
        )

    if "h4_po3" in snapshot:
        report["decisions"]["h4_po3"] = asdict(
            evaluate_h4_po3(**snapshot["h4_po3"])
        )

    if "reversal_sequence" in snapshot:
        report["decisions"]["reversal_sequence"] = asdict(
            evaluate_reversal_sequence(**snapshot["reversal_sequence"])
        )

    if "strategy_2027" in snapshot:
        report["decisions"]["strategy_2027"] = asdict(
            evaluate_2027_checklist(**snapshot["strategy_2027"])
        )

    if "simplified_process" in snapshot:
        report["decisions"]["simplified_process"] = asdict(
            build_simplified_checklist(**snapshot["simplified_process"])
        )

    report["implementation_notes"] = [
        "Section 8 evaluates supplied observations; it does not detect raw-price events.",
        "Section 8 does not place orders or override Section 7 risk controls.",
        "Source #68 is excluded until its actual subject is verified.",
        "A confirmed setup is not proof of profitability.",
        "Session times must be normalised by the upstream timezone-aware data layer.",
    ]

    return report


def run_self_tests() -> bool:
    tests = []

    # 1. AMD cannot reach distribution before the manipulation returns.
    amd = evaluate_amd(True, True, False, True)
    tests.append(("amd_requires_return", amd.status == "possible_manipulation"))

    # 2. Completed AMD.
    amd = evaluate_amd(True, True, True, True)
    tests.append(("amd_distribution", amd.status == "distribution"))

    # 3. EQ breach alone does not invalidate.
    inv = evaluate_bias_invalidation(
        "bullish", True, False, True, False
    )
    tests.append(("eq_breach_without_failed_reclaim", inv.status == "original_bias_not_invalidated"))

    # 4. Opposing setup creates invalidation but does not authorise entry.
    inv = evaluate_bias_invalidation(
        "bullish", True, True, False, False
    )
    tests.append((
        "opposing_setup_requires_new_continuation",
        inv.direction == "bearish"
        and inv.details["entry_authorised"] is False
    ))

    # 5. Longs in discount.
    pd = premium_discount(90, 110, 94, "bullish")
    tests.append(("long_discount", pd.position == "discount" and pd.direction_aligned))

    # 6. Shorts in premium.
    pd = premium_discount(90, 110, 106, "bearish")
    tests.append(("short_premium", pd.position == "premium" and pd.direction_aligned))

    # 7. Thursday reversal needs confirmation for entry.
    thu = evaluate_thursday_counter(
        "Thursday", "bullish", True, True, False, False
    )
    tests.append((
        "thursday_reversal_waits_for_confirmation",
        thu.status == "thursday_reversal_seen_wait_for_confirmation"
        and thu.details["entry_authorised"] is False
    ))

    # 8. London requires the full daily/H4/M15 chain.
    london = evaluate_london_model(
        "bullish", True, True, True, True, True
    )
    tests.append((
        "london_full_alignment",
        london.status == "london_continuation_confirmed"
    ))

    # 9. Deep opposing H4 run waits for Candle 3.
    h4 = evaluate_h4_po3("bullish", "deep", True, True, True)
    tests.append(("deep_run_waits_for_candle_three", h4.status == "wait_for_candle_three"))

    # 10. Shallow H4 run needs protected swing and M15 confirmation.
    h4 = evaluate_h4_po3("bullish", "shallow", True, True, True)
    tests.append(("shallow_run_same_candle", h4.details["entry_authorised"]))

    # 11. Reversal sequence must be ordered.
    seq = evaluate_reversal_sequence(REVERSAL_SEQUENCE)
    tests.append(("reversal_sequence_complete", seq.status == "sequence_confirmed"))

    # 12. Out-of-order reversal stages are rejected.
    seq = evaluate_reversal_sequence(["cisd", "liquidity_purge"])
    tests.append(("reversal_sequence_order_enforced", seq.status == "sequence_order_error"))

    # 13. 2027 checklist selects overnight H4/M15.
    strat = evaluate_2027_checklist(True, True, True, True, "overnight")
    tests.append((
        "strategy_2027_overnight",
        strat.details["suggested_timeframe_pair"] == "H4_M15"
        and strat.details["entry_authorised"]
    ))

    # 14. 2027 checklist selects New York H1/M5.
    strat = evaluate_2027_checklist(True, True, True, True, "new_york")
    tests.append((
        "strategy_2027_new_york",
        strat.details["suggested_timeframe_pair"] == "H1_M5"
    ))

    # 15. Missing lower-timeframe entry must not force a trade.
    strat = evaluate_2027_checklist(
        True, True, True, True, "new_york", False
    )
    tests.append((
        "move_up_timeframe_when_entry_missing",
        strat.status == "move_up_timeframe_or_wait"
        and not strat.details["entry_authorised"]
    ))

    # 16. Simplified process requires all four checks.
    simple = build_simplified_checklist(True, True, True, True)
    tests.append(("simplified_process_complete", simple.details["entry_authorised"]))

    # 17. Unknown #68 must remain explicitly unclassified.
    tests.append((
        "source_68_not_fabricated",
        SOURCE_REGISTER["#68"]["status"] == "NOT_CLASSIFIED"
    ))

    print("\nQUANTFORGE SECTION 8 SELF-TESTS")
    print("=" * 48)

    passed = 0
    for name, result in tests:
        print(("PASS " if result else "FAIL ") + name)
        passed += int(bool(result))

    print("-" * 48)
    print(f"{passed}/{len(tests)} checks passed")

    return passed == len(tests)


if __name__ == "__main__":
    success = run_self_tests()
    raise SystemExit(0 if success else 1)
