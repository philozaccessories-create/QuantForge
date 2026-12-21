import sys
import csv
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "risk")
)

from adaptive_risk_engine_v02 import (
    AdaptiveRiskEngine,
    RiskPolicy,
    AccountRules,
    load_account_profile,
)

ROOT = Path.home() / "QuantForge"


def parse_time(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError(f"Timezone missing: {value}")
    return dt


def load_trades(path):
    required = {
        "trade_id", "symbol", "entry_time_utc", "exit_time_utc",
        "entry_day", "exit_day", "net_r_multiple", "base_risk_units",
    }

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing columns: {sorted(missing)}")

        trades = []
        for row in reader:
            trade = {
                "trade_id": row["trade_id"],
                "symbol": row["symbol"],
                "entry": parse_time(row["entry_time_utc"]),
                "exit": parse_time(row["exit_time_utc"]),
                "entry_day": row["entry_day"],
                "exit_day": row["exit_day"],
                "result_r": float(row["net_r_multiple"]),
                "base_risk": float(row["base_risk_units"]),
            }

            if trade["exit"] <= trade["entry"]:
                raise ValueError(f"Invalid trade duration: {trade['trade_id']}")
            if trade["base_risk"] <= 0:
                raise ValueError(f"Invalid risk units: {trade['trade_id']}")

            trades.append(trade)

    ids = [t["trade_id"] for t in trades]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate trade IDs.")

    return trades


def run_adapter(trades, account_rules, policy=None):
    policy = policy or RiskPolicy()
    engine = AdaptiveRiskEngine(policy, account_rules)

    events = []
    for trade in trades:
        events.append((trade["entry"], 1, trade))
        events.append((trade["exit"], 0, trade))

    events.sort(key=lambda event: (event[0], event[1]))

    open_positions = {}
    results = []

    for timestamp, event_type, trade in events:
        trade_id = trade["trade_id"]

        # Exit events are processed before entries at identical timestamps.
        if event_type == 0:
            position = open_positions.pop(trade_id, None)
            if position is None:
                continue

            result = engine.record_trade(
                r_multiple=trade["result_r"],
                trade_day=trade["exit_day"],
                multiplier_at_entry=position["effective_multiplier"],
            )

            results.append({
                "trade_id": trade_id,
                "symbol": trade["symbol"],
                "status": "CLOSED",
                "effective_multiplier": position["effective_multiplier"],
                "risk_units_at_entry": position["risk_units"],
                "realized_r": result["realized_r"],
                "daily_r": result["daily_r"],
                "cumulative_r": result["cumulative_r"],
                "block_reasons": [],
            })
            continue

        current_open_risk = sum(
            p["risk_units"] for p in open_positions.values()
        )

        multiplier = engine.state.risk_multiplier
        proposed_risk = trade["base_risk"] * multiplier

        decision = engine.approve_trade(
            trade_day=trade["entry_day"],
            current_open_risk_r=current_open_risk,
            proposed_trade_risk_r=proposed_risk,
        )

        if not decision["approved"]:
            results.append({
                "trade_id": trade_id,
                "symbol": trade["symbol"],
                "status": "BLOCKED",
                "effective_multiplier": multiplier,
                "risk_units_at_entry": proposed_risk,
                "realized_r": 0.0,
                "daily_r": engine.state.daily_r,
                "cumulative_r": engine.state.cumulative_r,
                "block_reasons": decision["reasons"],
            })
            continue

        open_positions[trade_id] = {
            "risk_units": proposed_risk,
            "effective_multiplier": proposed_risk,
        }

    if open_positions:
        raise ValueError("Input contains trades without processed exits.")

    return {
        "account_profile": account_rules.profile_name,
        "planned_trades": len(trades),
        "executed_trades": sum(r["status"] == "CLOSED" for r in results),
        "blocked_trades": sum(r["status"] == "BLOCKED" for r in results),
        "net_r": engine.state.cumulative_r,
        "maximum_drawdown_r": engine.state.max_drawdown_r,
        "results": results,
        "final_state": engine.snapshot(),
    }


def self_test():
    fixed = RiskPolicy(
        initial_multiplier=1.0,
        min_multiplier=1.0,
        max_multiplier=1.0,
        win_step=0.0,
        loss_action="hold",
        loss_factor=1.0,
        max_consecutive_losses=None,
    )

    def trade(tid, entry, exit, result):
        return {
            "trade_id": tid,
            "symbol": "EURUSD",
            "entry": parse_time(entry),
            "exit": parse_time(exit),
            "entry_day": "2026-12-21",
            "exit_day": "2026-12-21",
            "result_r": result,
            "base_risk": 1.0,
        }

    overlapping = [
        trade("A", "2026-12-21T08:00:00Z", "2026-12-21T12:00:00Z", 1),
        trade("B", "2026-12-21T09:00:00Z", "2026-12-21T13:00:00Z", 1),
        trade("C", "2026-12-21T10:00:00Z", "2026-12-21T14:00:00Z", 1),
    ]

    report = run_adapter(
        overlapping,
        AccountRules(profile_name="exposure_test", max_open_risk_r=2),
        fixed,
    )
    assert report["executed_trades"] == 2
    assert report["blocked_trades"] == 1
    print("PASS: Combined open exposure")

    sequential = [
        trade("A", "2026-12-21T08:00:00Z", "2026-12-21T09:00:00Z", 1),
        trade("B", "2026-12-21T10:00:00Z", "2026-12-21T11:00:00Z", -1),
    ]

    report = run_adapter(
        sequential, AccountRules(profile_name="unrestricted"), fixed
    )
    assert report["executed_trades"] == 2
    assert report["net_r"] == 0
    print("PASS: Chronological trade processing")

    daily = [
        trade("A", "2026-12-21T08:00:00Z", "2026-12-21T09:00:00Z", -2),
        trade("B", "2026-12-21T10:00:00Z", "2026-12-21T11:00:00Z", 1),
    ]

    report = run_adapter(
        daily,
        AccountRules(profile_name="daily_test", max_daily_loss_r=2),
        fixed,
    )
    assert report["executed_trades"] == 1
    assert report["blocked_trades"] == 1
    print("PASS: Daily loss restriction")

    adaptive = RiskPolicy(
        initial_multiplier=1.0,
        min_multiplier=0.25,
        max_multiplier=2.0,
        win_step=0.25,
        loss_action="reduce",
        loss_factor=0.5,
    )

    report = run_adapter(
        sequential, AccountRules(profile_name="progression_test"), adaptive
    )
    assert report["results"][0]["effective_multiplier"] == 1.0
    assert report["results"][1]["effective_multiplier"] == 1.25
    print("PASS: Entry-time risk multiplier")

    try:
        parse_time("2026-12-21T08:00:00")
        raise AssertionError("Naive timestamp accepted.")
    except ValueError:
        pass
    print("PASS: Timezone validation")

    print("\nBACKTEST RISK ADAPTER SELF-TEST PASSED")
    print("Tests: 5")


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--input-csv")
    parser.add_argument("--profile")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    if not args.input_csv:
        parser.error("Provide --input-csv or --self-test.")

    trades = load_trades(args.input_csv)
    rules = load_account_profile(args.profile)
    report = run_adapter(trades, rules)

    output = ROOT / "reports/backtesting"
    output.mkdir(parents=True, exist_ok=True)

    json_path = output / "backtest_risk_results_v01.json"
    csv_path = output / "backtest_risk_results_v01.csv"

    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    columns = [
        "trade_id", "symbol", "status", "effective_multiplier",
        "risk_units_at_entry", "realized_r", "daily_r",
        "cumulative_r", "block_reasons",
    ]

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for row in report["results"]:
            row["block_reasons"] = " | ".join(row["block_reasons"])
            writer.writerow({k: row.get(k) for k in columns})

    print("BACKTEST RISK ADAPTER COMPLETED")
    print(f"Account: {report['account_profile']}")
    print(f"Executed: {report['executed_trades']}")
    print(f"Blocked: {report['blocked_trades']}")
    print(f"Net result: {report['net_r']:.2f}R")
    print(f"JSON: {json_path}")
    print(f"CSV: {csv_path}")


if __name__ == "__main__":
    main()
