import json
from pathlib import Path

from adaptive_risk_engine_v02 import (
    AdaptiveRiskEngine,
    RiskPolicy,
    AccountRules,
)

policy = RiskPolicy(
    initial_multiplier=1.0,
    min_multiplier=1.0,
    max_multiplier=1.0,
    win_step=0.0,
    loss_action="hold",
    loss_factor=1.0,
    max_consecutive_losses=None,
)

results = []

def check(name, passed, detail):
    results.append({
        "test": name,
        "passed": bool(passed),
        "detail": detail,
    })
    print(f"{'PASS' if passed else 'FAIL'}: {name} — {detail}")


# TEST 1: Daily loss limit blocks further trades.
engine = AdaptiveRiskEngine(
    policy,
    AccountRules(profile_name="daily_test", max_daily_loss_r=2.0),
)

engine.record_trade(-1.0, "2026-12-21", 1.0)
engine.record_trade(-1.0, "2026-12-21", 1.0)

decision = engine.approve_trade("2026-12-21")
check(
    "Daily loss limit blocks trades",
    not decision["approved"],
    f"Daily result {engine.state.daily_r:.2f}R",
)


# TEST 2: Daily limit resets on a new day.
decision = engine.approve_trade("2026-12-22")
check(
    "Daily limit resets next day",
    decision["approved"] and engine.state.daily_r == 0.0,
    f"New-day daily result {engine.state.daily_r:.2f}R",
)


# TEST 3: Overall drawdown survives the daily reset.
engine = AdaptiveRiskEngine(
    policy,
    AccountRules(
        profile_name="drawdown_test",
        max_total_drawdown_r=5.0,
    ),
)

engine.record_trade(-2.0, "2026-12-21", 1.0)
engine.record_trade(-3.0, "2026-12-22", 1.0)

decision = engine.approve_trade("2026-12-23")
check(
    "Overall drawdown persists across days",
    not decision["approved"] and engine.state.max_drawdown_r == 5.0,
    f"Maximum drawdown {engine.state.max_drawdown_r:.2f}R",
)


# TEST 4: Combined open exposure above limit is blocked.
engine = AdaptiveRiskEngine(
    policy,
    AccountRules(
        profile_name="exposure_test",
        max_open_risk_r=2.0,
    ),
)

decision = engine.approve_trade(
    "2026-12-21",
    current_open_risk_r=1.5,
    proposed_trade_risk_r=1.0,
)
check(
    "Excess combined open exposure blocked",
    not decision["approved"],
    f"Combined exposure {decision['combined_open_risk_r']:.2f}R",
)


# TEST 5: Combined open exposure exactly at limit is allowed.
decision = engine.approve_trade(
    "2026-12-21",
    current_open_risk_r=1.0,
    proposed_trade_risk_r=1.0,
)
check(
    "Exposure exactly at limit allowed",
    decision["approved"],
    f"Combined exposure {decision['combined_open_risk_r']:.2f}R",
)


# Save validation report.
output = Path.home() / "QuantForge/reports/risk_management"
output.mkdir(parents=True, exist_ok=True)

report_path = output / "account_rules_validation_v01.json"

report = {
    "component": "Account Rules Validation v0.1",
    "tests_passed": sum(r["passed"] for r in results),
    "tests_failed": sum(not r["passed"] for r in results),
    "results": results,
}

report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

print("\nSUMMARY")
print(f"Passed: {report['tests_passed']}")
print(f"Failed: {report['tests_failed']}")
print(f"Report: {report_path}")

if report["tests_failed"]:
    raise SystemExit("VALIDATION FAILED")

print("VALIDATION PASSED")
