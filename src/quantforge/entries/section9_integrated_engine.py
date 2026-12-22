"""
QUANTFORGE SECTION 9 — ENTRY CONFIRMATION AND SESSION REFINEMENTS

#42 Intracandle CISD (IC-CISD)
#87 A+ Entry Checklist — TTrades Fractal Model
#106 How to Trade Asia Using the TTrades Fractal Model

This module evaluates confirmed observations supplied by upstream engines.
It does not independently detect CISD, POIs, liquidity sweeps or protected
swings from raw prices. It does not execute orders.
"""

from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional


SOURCE_REGISTER = {
    "#42": {
        "title": "Intracandle CISD (IC-CISD) — Improve Your Entries",
        "role": "Higher-timeframe wick completion and entry refinement",
        "rules": [
            "Higher-timeframe candle opens and initially moves against intended direction.",
            "Lower-timeframe structure develops in the opposing direction.",
            "CISD breaks the opposing lower-timeframe structure.",
            "The wick is then treated as formed, subject to confirmation.",
            "A protected swing provides invalidation.",
            "Continuation is required before entry.",
            "Early IC-CISD leaves more room for expansion.",
            "Late IC-CISD may require waiting for the next candle.",
        ],
    },
    "#87": {
        "title": "A+ Entry Checklist — TTrades Fractal Model",
        "role": "Five-step setup qualification",
        "rules": [
            "Prerequisites: daily bias, intraday reversal and daily wick formation.",
            "Higher-timeframe Candle 2 closes at a point of interest.",
            "Lower-timeframe CISD confirms the delivery shift.",
            "A new protected swing forms a Candle 3 continuation.",
            "Entry stop is referenced to the protected swing.",
            "2R should be available before or in line with the higher-timeframe target.",
            "Trade management is simplified to -1R or +2R.",
            "If continuation forms late, wait for the next candle.",
            "SMT is optional confluence, not a replacement for the checklist.",
        ],
    },
    "#106": {
        "title": "How to Trade Asia Using the TTrades Fractal Model",
        "role": "Asia-session execution selector",
        "rules": [
            "Only trade Asia when the higher-timeframe framework supports expansion.",
            "A completed higher-timeframe reversal can create Candle 3 expansion expectation.",
            "A nearby draw on liquidity can also create an expansion opportunity.",
            "Method A: positional entry with an already-confirmed protected swing.",
            "Method B: H4 Candle 2 confirmation followed by M15 CISD and protected swing.",
            "Reversal days require additional confirmation.",
            "Protected swings define invalidation.",
            "Plan overnight risk and exits before entry; avoid reactive overmanagement.",
        ],
    },
}


@dataclass
class EntryDecision:
    name: str
    status: str
    direction: Optional[str]
    entry_authorised: bool
    reason: str
    sources: List[str]
    details: Dict[str, Any]


def valid_direction(direction: Optional[str]) -> bool:
    return direction in ("bullish", "bearish")


def evaluate_ic_cisd(
    higher_timeframe_bias: str,
    at_valid_point_of_interest: bool,
    liquidity_taken: bool,
    opposing_ltf_structure_formed: bool,
    cisd_confirmed_against_opposing_structure: bool,
    protected_swing_confirmed: bool,
    continuation_confirmed: bool,
    confirmation_timing: str = "early",
) -> EntryDecision:
    """
    #42: confirm the higher-timeframe wick before trading its body.

    confirmation_timing: early, middle, late, unknown
    """

    if not valid_direction(higher_timeframe_bias):
        return EntryDecision(
            "intracandle_cisd", "invalid_input", None, False,
            "Higher-timeframe bias must be bullish or bearish.",
            ["#42"], {}
        )

    if confirmation_timing not in ("early", "middle", "late", "unknown"):
        return EntryDecision(
            "intracandle_cisd", "invalid_input", higher_timeframe_bias, False,
            "Timing must be early, middle, late or unknown.",
            ["#42"], {}
        )

    checks = {
        "at_valid_point_of_interest": at_valid_point_of_interest,
        "liquidity_taken": liquidity_taken,
        "opposing_ltf_structure_formed": opposing_ltf_structure_formed,
        "cisd_confirmed_against_opposing_structure":
            cisd_confirmed_against_opposing_structure,
        "protected_swing_confirmed": protected_swing_confirmed,
        "continuation_confirmed": continuation_confirmed,
    }

    missing = [key for key, value in checks.items() if not value]

    if missing:
        return EntryDecision(
            "intracandle_cisd", "wait_for_confirmation",
            higher_timeframe_bias, False,
            "IC-CISD conditions are incomplete: " + ", ".join(missing),
            ["#42"],
            {
                "checks": checks,
                "confirmation_timing": confirmation_timing,
                "wick_confirmed": False,
            }
        )

    if confirmation_timing == "late":
        return EntryDecision(
            "intracandle_cisd", "wait_for_next_candle",
            higher_timeframe_bias, False,
            "Confirmation came late in the higher-timeframe candle. "
            "Wait for the next candle rather than chasing the remaining expansion.",
            ["#42", "#87"],
            {
                "checks": checks,
                "confirmation_timing": confirmation_timing,
                "wick_confirmed": True,
                "next_action": "wait_for_next_candle_structure",
            }
        )

    if confirmation_timing == "unknown":
        return EntryDecision(
            "intracandle_cisd", "timing_unverified",
            higher_timeframe_bias, False,
            "The timing of the confirmation is unknown; do not assume sufficient room remains.",
            ["#42"],
            {
                "checks": checks,
                "confirmation_timing": confirmation_timing,
                "wick_confirmed": True,
            }
        )

    return EntryDecision(
        "intracandle_cisd", "wick_and_continuation_confirmed",
        higher_timeframe_bias, True,
        "The wick has confirmation, a protected swing exists and continuation is confirmed.",
        ["#42"],
        {
            "checks": checks,
            "confirmation_timing": confirmation_timing,
            "wick_confirmed": True,
            "entry_authorised": True,
        }
    )


def evaluate_a_plus_checklist(
    direction: str,
    daily_bias_confirmed: bool,
    intraday_reversal_confirmed: bool,
    daily_wick_formed: bool,
    htf_candle_two_closed_at_poi: bool,
    ltf_cisd_confirmed: bool,
    ltf_displacement_or_v_shape: bool,
    candle_three_new_protected_swing: bool,
    stop_can_use_protected_swing: bool,
    two_r_before_or_at_htf_target: bool,
    continuation_timing: str = "early",
    next_candle_continuation_confirmed: bool = False,
    risk_gate_passed: bool = True,
) -> EntryDecision:
    """
    #87: five-step A+ checklist.

    risk_gate_passed must come from the risk engine.
    This module does not calculate position size or independently approve risk.
    """

    if not valid_direction(direction):
        return EntryDecision(
            "a_plus_entry_checklist", "invalid_input", None, False,
            "Direction must be bullish or bearish.", ["#87"], {}
        )

    if continuation_timing not in ("early", "middle", "late", "unknown"):
        return EntryDecision(
            "a_plus_entry_checklist", "invalid_input", direction, False,
            "Continuation timing must be early, middle, late or unknown.",
            ["#87"], {}
        )

    prerequisites = {
        "daily_bias_confirmed": daily_bias_confirmed,
        "intraday_reversal_confirmed": intraday_reversal_confirmed,
        "daily_wick_formed": daily_wick_formed,
    }

    five_steps = {
        "step_1_htf_candle_two_closure_at_poi":
            htf_candle_two_closed_at_poi,
        "step_2_ltf_cisd": ltf_cisd_confirmed,
        "step_3_candle_three_protected_swing":
            candle_three_new_protected_swing,
        "step_4_protected_swing_stop":
            stop_can_use_protected_swing,
        "step_4_two_r_before_or_at_htf_target":
            two_r_before_or_at_htf_target,
    }

    missing_prerequisites = [
        key for key, value in prerequisites.items() if not value
    ]
    missing_steps = [
        key for key, value in five_steps.items() if not value
    ]

    if missing_prerequisites or missing_steps:
        missing = missing_prerequisites + missing_steps
        return EntryDecision(
            "a_plus_entry_checklist", "not_a_plus_yet",
            direction, False,
            "Required conditions are missing: " + ", ".join(missing),
            ["#87", "#42"],
            {
                "prerequisites": prerequisites,
                "five_step_checks": five_steps,
                "ltf_displacement_or_v_shape": ltf_displacement_or_v_shape,
                "risk_gate_passed": risk_gate_passed,
                "missing": missing,
            }
        )

    if continuation_timing == "late" and not next_candle_continuation_confirmed:
        return EntryDecision(
            "a_plus_entry_checklist", "wait_for_next_candle",
            direction, False,
            "The continuation is late. Wait for a fresh continuation on the next candle.",
            ["#87", "#42"],
            {
                "prerequisites": prerequisites,
                "five_step_checks": five_steps,
                "continuation_timing": continuation_timing,
                "next_candle_continuation_confirmed": False,
            }
        )

    if continuation_timing == "unknown":
        return EntryDecision(
            "a_plus_entry_checklist", "timing_unverified",
            direction, False,
            "Continuation timing is unknown; entry is not authorised.",
            ["#87"], {"continuation_timing": continuation_timing}
        )

    if not risk_gate_passed:
        return EntryDecision(
            "a_plus_entry_checklist", "risk_gate_rejected",
            direction, False,
            "The setup checklist passed, but the risk engine rejected the trade.",
            ["#87", "Section 7"],
            {
                "prerequisites": prerequisites,
                "five_step_checks": five_steps,
                "risk_gate_passed": False,
            }
        )

    return EntryDecision(
        "a_plus_entry_checklist", "a_plus_conditions_confirmed",
        direction, True,
        "The prerequisites and entry checklist passed. The risk gate also passed.",
        ["#87", "#42", "Section 7"],
        {
            "prerequisites": prerequisites,
            "five_step_checks": five_steps,
            "ltf_displacement_or_v_shape": ltf_displacement_or_v_shape,
            "continuation_timing": continuation_timing,
            "next_candle_continuation_confirmed":
                next_candle_continuation_confirmed,
            "risk_gate_passed": True,
            "management_reference": {
                "loss_outcome": "-1R",
                "profit_outcome": "+2R",
                "source": "#87",
            },
        }
    )


def evaluate_asia_session(
    direction: str,
    higher_timeframe_bias_confirmed: bool,
    expansion_reason_present: bool,
    draw_on_liquidity_near_open: bool,
    completed_htf_reversal: bool,
    htf_candle_two_closed: bool,
    protected_swing_already_exists_before_open: bool,
    protected_swing_close_to_htf_open: bool,
    h4_candle_two_confirmed: bool,
    m15_cisd_confirmed: bool,
    m15_new_protected_swing: bool,
    reversal_day: bool = False,
    smt_confirmation: bool = False,
    h1_cisd_confirmation: bool = False,
    positional_risk_gate_passed: bool = True,
    confirmation_risk_gate_passed: bool = True,
) -> EntryDecision:
    """
    #106: choose between positional Asia entry and H4/M15 confirmation.

    Positional entry requires an already-established protected swing,
    a completed higher-timeframe framework and a nearby invalidation point.
    """

    if not valid_direction(direction):
        return EntryDecision(
            "asia_session", "invalid_input", None, False,
            "Direction must be bullish or bearish.", ["#106"], {}
        )

    if not higher_timeframe_bias_confirmed:
        return EntryDecision(
            "asia_session", "no_trade_no_htf_bias", direction, False,
            "Asia entries require a higher-timeframe directional framework.",
            ["#106"], {}
        )

    if not expansion_reason_present and not draw_on_liquidity_near_open:
        return EntryDecision(
            "asia_session", "no_expansion_reason", direction, False,
            "There is no completed reversal expectation or nearby liquidity draw.",
            ["#106"], {}
        )

    reversal_confirmations = {
        "smt": smt_confirmation,
        "h1_cisd": h1_cisd_confirmation,
        "h4_candle_two": h4_candle_two_confirmed,
    }

    if reversal_day:
        # The source asks for additional confirmation on reversal days.
        # Require at least two of these three independent confirmations.
        if sum(bool(x) for x in reversal_confirmations.values()) < 2:
            return EntryDecision(
                "asia_session", "reversal_needs_more_confirmation",
                direction, False,
                "Reversal day: additional confirmation is insufficient.",
                ["#106"],
                {"reversal_confirmations": reversal_confirmations}
            )

    positional_ready = (
        completed_htf_reversal
        and htf_candle_two_closed
        and protected_swing_already_exists_before_open
        and protected_swing_close_to_htf_open
    )

    if positional_ready and positional_risk_gate_passed:
        return EntryDecision(
            "asia_session", "positional_entry_conditions_confirmed",
            direction, True,
            "The higher-timeframe reversal is complete and a nearby protected "
            "swing already exists before the new candle opens.",
            ["#106", "#28", "Section 7"],
            {
                "selected_method": "positional",
                "invalidation_reference": "existing_protected_swing",
                "expansion_reason_present": expansion_reason_present,
                "draw_on_liquidity_near_open": draw_on_liquidity_near_open,
                "reversal_confirmations": reversal_confirmations,
                "risk_gate_passed": True,
                "overnight_management": "predefine_stop_and_target",
            }
        )

    if positional_ready and not positional_risk_gate_passed:
        return EntryDecision(
            "asia_session", "positional_risk_rejected",
            direction, False,
            "The positional setup is structurally ready, but the risk engine rejected it.",
            ["#106", "Section 7"],
            {"selected_method": "positional", "risk_gate_passed": False}
        )

    confirmation_ready = (
        h4_candle_two_confirmed
        and m15_cisd_confirmed
        and m15_new_protected_swing
    )

    if confirmation_ready and confirmation_risk_gate_passed:
        return EntryDecision(
            "asia_session", "h4_m15_entry_conditions_confirmed",
            direction, True,
            "The H4 Candle 2 and M15 CISD/protected-swing confirmation route is complete.",
            ["#106", "#42", "Section 7"],
            {
                "selected_method": "h4_m15_confirmation",
                "invalidation_reference": "new_m15_protected_swing",
                "reversal_confirmations": reversal_confirmations,
                "risk_gate_passed": True,
                "overnight_management": "predefine_stop_and_target",
            }
        )

    if confirmation_ready and not confirmation_risk_gate_passed:
        return EntryDecision(
            "asia_session", "h4_m15_risk_rejected",
            direction, False,
            "The H4/M15 structure is confirmed, but the risk engine rejected the trade.",
            ["#106", "Section 7"],
            {"selected_method": "h4_m15_confirmation", "risk_gate_passed": False}
        )

    return EntryDecision(
        "asia_session", "wait_for_asia_confirmation",
        direction, False,
        "Neither the positional route nor the H4/M15 confirmation route is complete.",
        ["#106", "#42"],
        {
            "positional_route_ready": positional_ready,
            "h4_m15_route_ready": confirmation_ready,
            "reversal_confirmations": reversal_confirmations,
        }
    )


def evaluate_section9(snapshot: Dict[str, Any]) -> Dict[str, Any]:
    """Run whichever Section 9 evaluations are supplied."""

    decisions = {}

    if "ic_cisd" in snapshot:
        decisions["ic_cisd"] = asdict(
            evaluate_ic_cisd(**snapshot["ic_cisd"])
        )

    if "a_plus" in snapshot:
        decisions["a_plus"] = asdict(
            evaluate_a_plus_checklist(**snapshot["a_plus"])
        )

    if "asia" in snapshot:
        decisions["asia"] = asdict(
            evaluate_asia_session(**snapshot["asia"])
        )

    return {
        "engine": "QuantForge Section 9",
        "decisions": decisions,
        "source_register": SOURCE_REGISTER,
        "implementation_notes": [
            "This module consumes confirmed upstream observations.",
            "Section 7 must approve risk before any order is sent.",
            "Section 8 provides session and directional context.",
            "No session clock by itself authorises a trade.",
            "A qualified setup is not proof of profitability.",
        ],
    }


def run_self_tests() -> bool:
    tests = []

    # 1. IC-CISD waits if there is no POI.
    x = evaluate_ic_cisd(
        "bullish", False, True, True, True, True, True
    )
    tests.append(("ic_cisd_requires_poi", not x.entry_authorised))

    # 2. IC-CISD waits if opposing structure is absent.
    x = evaluate_ic_cisd(
        "bullish", True, True, False, True, True, True
    )
    tests.append(("ic_cisd_requires_opposing_structure", not x.entry_authorised))

    # 3. IC-CISD confirms a timely bullish continuation.
    x = evaluate_ic_cisd(
        "bullish", True, True, True, True, True, True, "early"
    )
    tests.append(("ic_cisd_early_confirmation", x.entry_authorised))

    # 4. Late IC-CISD waits for the next candle.
    x = evaluate_ic_cisd(
        "bullish", True, True, True, True, True, True, "late"
    )
    tests.append(("ic_cisd_late_waits", x.status == "wait_for_next_candle"))

    # 5. A+ checklist rejects missing daily bias.
    x = evaluate_a_plus_checklist(
        "bullish", False, True, True, True, True, True,
        True, True, True
    )
    tests.append(("a_plus_requires_daily_bias", not x.entry_authorised))

    # 6. A+ checklist passes when all checks and risk gate pass.
    x = evaluate_a_plus_checklist(
        "bullish", True, True, True, True, True, True,
        True, True, True
    )
    tests.append(("a_plus_full_checklist", x.entry_authorised))

    # 7. A+ checklist rejects a failed risk gate.
    x = evaluate_a_plus_checklist(
        "bullish", True, True, True, True, True, True,
        True, True, True, risk_gate_passed=False
    )
    tests.append(("a_plus_risk_gate", x.status == "risk_gate_rejected"))

    # 8. Late A+ entry waits for next candle.
    x = evaluate_a_plus_checklist(
        "bullish", True, True, True, True, True, True,
        True, True, True, continuation_timing="late"
    )
    tests.append(("a_plus_late_waits", x.status == "wait_for_next_candle"))

    # 9. Asia does not trade without HTF bias.
    x = evaluate_asia_session(
        "bullish", False, True, True, True, True,
        True, True, True, True, True
    )
    tests.append(("asia_requires_htf_bias", not x.entry_authorised))

    # 10. Asia does not trade without a reason for expansion.
    x = evaluate_asia_session(
        "bullish", True, False, False, False, False,
        False, False, False, False, False
    )
    tests.append(("asia_requires_expansion_reason", x.status == "no_expansion_reason"))

    # 11. Positional Asia method requires an existing protected swing.
    x = evaluate_asia_session(
        "bullish", True, True, False, True, True,
        False, True, False, False, False
    )
    tests.append(("asia_positional_needs_existing_swing", not x.entry_authorised))

    # 12. Valid positional Asia route.
    x = evaluate_asia_session(
        "bullish", True, True, False, True, True,
        True, True, False, False, False
    )
    tests.append(("asia_positional_route", x.status == "positional_entry_conditions_confirmed"))

    # 13. Valid H4/M15 Asia route.
    x = evaluate_asia_session(
        "bullish", True, True, False, False, False,
        False, False, True, True, True
    )
    tests.append(("asia_h4_m15_route", x.status == "h4_m15_entry_conditions_confirmed"))

    # 14. Reversal day needs additional confirmations.
    x = evaluate_asia_session(
        "bullish", True, True, False, False, False,
        False, False, True, True, True,
        reversal_day=True, smt_confirmation=False,
        h1_cisd_confirmation=False
    )
    tests.append(("asia_reversal_extra_confirmation", x.status == "reversal_needs_more_confirmation"))

    # 15. Failed risk gate blocks Asia entry.
    x = evaluate_asia_session(
        "bullish", True, True, False, False, False,
        False, False, True, True, True,
        confirmation_risk_gate_passed=False
    )
    tests.append(("asia_risk_gate", x.status == "h4_m15_risk_rejected"))

    print("\nQUANTFORGE SECTION 9 SELF-TESTS")
    print("=" * 48)
    passed = 0

    for name, result in tests:
        print(("PASS " if result else "FAIL ") + name)
        passed += int(bool(result))

    print("-" * 48)
    print(f"{passed}/{len(tests)} checks passed")
    return passed == len(tests)


if __name__ == "__main__":
    raise SystemExit(0 if run_self_tests() else 1)
