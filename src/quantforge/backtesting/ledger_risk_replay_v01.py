from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

PROJECT_ROOT = Path.home() / "QuantForge"
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from quantforge.risk.adaptive_risk_engine_v02 import (
    AccountRules,
    AdaptiveRiskEngine,
    RiskPolicy,
    load_account_profile,
)


REQUIRED_COLUMNS = {
    "trade_id",
    "symbol",
    "entry_time_utc",
    "exit_time_utc",
    "initial_risk",
    "net_pnl",
    "status",
}


def account_day(timestamp, timezone, rollover_hour):
    local_time = timestamp.tz_convert(timezone)
    adjusted = local_time - pd.Timedelta(hours=rollover_hour)
    return adjusted.date().isoformat()


def validate_input(df):
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing ledger columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("The trade ledger contains no trades.")

    if df["trade_id"].duplicated().any():
        raise ValueError("Duplicate trade IDs found.")

    if not df["status"].astype(str).str.lower().eq("closed").all():
        raise ValueError("Only closed ledger trades are supported.")

    for column in ("initial_risk", "net_pnl"):
        df[column] = pd.to_numeric(df[column], errors="raise")

        if not df[column].map(math.isfinite).all():
            raise ValueError(f"{column} contains non-finite values.")

    if (df["initial_risk"] <= 0).any():
        raise ValueError("Every trade must have positive initial_risk.")

    parsed_times = {}

    for column in ("entry_time_utc", "exit_time_utc"):
        values = []

        for value in df[column]:
            timestamp = pd.Timestamp(value)

            if timestamp.tzinfo is None:
                raise ValueError(
                    f"{column} contains a timezone-naive timestamp: {value}"
                )

            values.append(timestamp.tz_convert("UTC"))

        parsed_times[column] = values

    df["entry_time_utc"] = parsed_times["entry_time_utc"]
    df["exit_time_utc"] = parsed_times["exit_time_utc"]

    if (df["exit_time_utc"] <= df["entry_time_utc"]).any():
        raise ValueError("Every exit must occur after its entry.")

    return df


def run_replay(
    trades,
    risk_unit_money,
    timezone_name,
    rollover_hour,
    account_rules,
):
    if risk_unit_money <= 0:
        raise ValueError("risk_unit_money must be positive.")

    if not 0 <= rollover_hour <= 23:
        raise ValueError("rollover_hour must be between 0 and 23.")

    timezone = ZoneInfo(timezone_name)
    trades = validate_input(trades.copy())

    # Neutral strategy policy: this replay evaluates account restrictions.
    # It does NOT resize historical trades or alter their PnL.
    neutral_policy = RiskPolicy(
        initial_multiplier=1.0,
        min_multiplier=1.0,
        max_multiplier=1.0,
        win_step=0.0,
        loss_action="hold",
        loss_factor=1.0,
        reset_multiplier=1.0,
        breakeven_action="hold",
        max_consecutive_losses=None,
    )

    engine = AdaptiveRiskEngine(
        policy=neutral_policy,
        account_rules=account_rules,
    )

    trade_records = {
        str(row["trade_id"]): row.to_dict()
        for _, row in trades.iterrows()
    }

    results = {
        trade_id: {
            "trade_id": trade_id,
            "symbol": row["symbol"],
            "entry_decision": None,
            "decision_reasons": "",
            "entry_open_risk_r": row["initial_risk"] / risk_unit_money,
            "trade_r_multiple": row["net_pnl"] / row["initial_risk"],
            "account_r": row["net_pnl"] / risk_unit_money,
            "net_pnl": row["net_pnl"],
            "exit_processed": False,
        }
        for trade_id, row in trade_records.items()
    }

    events = []

    for trade_id, row in trade_records.items():
        events.append(
            (row["exit_time_utc"], 0, trade_id, "exit")
        )
        events.append(
            (row["entry_time_utc"], 1, trade_id, "entry")
        )

    # Exit events happen before entry events at identical timestamps.
    events.sort(key=lambda event: (event[0], event[1], event[2]))

    accepted_positions = {}
    blocked_positions = set()

    for timestamp, _, trade_id, event_type in events:
        row = trade_records[trade_id]
        result = results[trade_id]

        if event_type == "entry":
            current_open_risk = sum(accepted_positions.values())
            proposed_risk = row["initial_risk"] / risk_unit_money

            trade_day = account_day(
                timestamp, timezone, rollover_hour
            )

            decision = engine.approve_trade(
                trade_day=trade_day,
                current_open_risk_r=current_open_risk,
                proposed_trade_risk_r=proposed_risk,
            )

            result["entry_decision"] = (
                "APPROVED" if decision["approved"] else "BLOCKED"
            )
            result["decision_reasons"] = "; ".join(
                decision["reasons"]
            )

            if decision["approved"]:
                accepted_positions[trade_id] = proposed_risk
            else:
                blocked_positions.add(trade_id)

        else:
            if trade_id in blocked_positions:
                result["exit_processed"] = True
                continue

            if trade_id not in accepted_positions:
                raise RuntimeError(
                    f"Trade {trade_id} has no accepted entry."
                )

            # Release exposure before recording the completed trade.
            accepted_positions.pop(trade_id)

            exit_day = account_day(
                timestamp, timezone, rollover_hour
            )

            # account_r is already normalized to the explicit account
            # risk unit. Multiplier 1.0 prevents historical double-scaling.
            engine.record_trade(
                r_multiple=result["account_r"],
                trade_day=exit_day,
                multiplier_at_entry=1.0,
            )

            result["exit_processed"] = True

    output = pd.DataFrame(results.values())

    snapshot = engine.snapshot()

    summary = {
        "mode": "actual_ledger_account_replay",
        "input_trade_count": len(trades),
        "approved_trade_count": int(
            output["entry_decision"].eq("APPROVED").sum()
        ),
        "blocked_trade_count": int(
            output["entry_decision"].eq("BLOCKED").sum()
        ),
        "risk_unit_money": risk_unit_money,
        "account_timezone": timezone_name,
        "day_rollover_hour": rollover_hour,
        "accepted_net_pnl": float(
            output.loc[
                output["entry_decision"].eq("APPROVED"), "net_pnl"
            ].sum()
        ),
        "accepted_account_r": float(
            snapshot["state"]["cumulative_r"]
        ),
        "maximum_realized_drawdown_r": float(
            snapshot["state"]["max_drawdown_r"]
        ),
        "ending_daily_r": float(snapshot["state"]["daily_r"]),
        "account_profile": account_rules.profile_name,
        "limitations": [
            "Uses realized closed-trade PnL, not floating equity.",
            "Does not model intratrade drawdown or mark-to-market losses.",
            "Daily loss is attributed when a trade closes.",
            "Does not resize historical positions.",
            "Does not model pending orders, partial fills or broker execution.",
            "Account restrictions are only as accurate as the supplied profile.",
        ],
    }

    return output, summary, snapshot


def self_test():
    trades = pd.DataFrame([
        {
            "trade_id": "A",
            "symbol": "EURUSD",
            "entry_time_utc": "2026-01-05T09:00:00+00:00",
            "exit_time_utc": "2026-01-05T11:00:00+00:00",
            "initial_risk": 100.0,
            "net_pnl": 50.0,
            "status": "closed",
        },
        {
            "trade_id": "B",
            "symbol": "EURUSD",
            "entry_time_utc": "2026-01-05T10:00:00+00:00",
            "exit_time_utc": "2026-01-05T12:00:00+00:00",
            "initial_risk": 50.0,
            "net_pnl": 25.0,
            "status": "closed",
        },
    ])

    rules = AccountRules(
        profile_name="self_test",
        max_open_risk_r=1.0,
    )

    output, summary, _ = run_replay(
        trades=trades,
        risk_unit_money=100.0,
        timezone_name="UTC",
        rollover_hour=0,
        account_rules=rules,
    )

    first = output.loc[output["trade_id"] == "A"].iloc[0]
    second = output.loc[output["trade_id"] == "B"].iloc[0]

    assert first["entry_decision"] == "APPROVED"
    assert second["entry_decision"] == "BLOCKED"

    # $50 profit / $100 account R = +0.5R.
    # This proves the historical result was not multiplied again.
    assert abs(summary["accepted_account_r"] - 0.5) < 1e-9

    assert summary["approved_trade_count"] == 1
    assert summary["blocked_trade_count"] == 1

    print("PASS: Actual PnL is not multiplied again")
    print("PASS: Account R uses explicit monetary risk unit")
    print("PASS: Combined open-risk restriction")
    print("PASS: Blocked trades do not enter account results")
    print("LEDGER RISK REPLAY SELF-TEST PASSED")


def main():
    parser = argparse.ArgumentParser(
        description="Replay actual ledger trades through account restrictions."
    )

    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--input")
    parser.add_argument("--profile")
    parser.add_argument("--risk-unit-money", type=float)
    parser.add_argument("--account-timezone")
    parser.add_argument("--rollover-hour", type=int)
    parser.add_argument(
        "--output-dir",
        default=str(PROJECT_ROOT / "reports/backtesting"),
    )

    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    required = {
        "--input": args.input,
        "--risk-unit-money": args.risk_unit_money,
        "--account-timezone": args.account_timezone,
        "--rollover-hour": args.rollover_hour,
    }

    missing = [name for name, value in required.items() if value is None]

    if missing:
        parser.error("Required arguments missing: " + ", ".join(missing))

    input_path = Path(args.input).expanduser()

    if not input_path.exists():
        raise FileNotFoundError(input_path)

    trades = pd.read_csv(input_path)
    account_rules = load_account_profile(args.profile)

    output, summary, snapshot = run_replay(
        trades=trades,
        risk_unit_money=args.risk_unit_money,
        timezone_name=args.account_timezone,
        rollover_hour=args.rollover_hour,
        account_rules=account_rules,
    )

    output_dir = Path(args.output_dir).expanduser()
    output_dir.mkdir(parents=True, exist_ok=True)

    csv_path = output_dir / "ledger_risk_replay_v01.csv"
    json_path = output_dir / "ledger_risk_replay_v01.json"

    output.to_csv(csv_path, index=False)

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(
            {
                "summary": summary,
                "engine_snapshot": snapshot,
            },
            file,
            indent=4,
            default=str,
        )

    print("\nLEDGER RISK REPLAY COMPLETE")
    print(json.dumps(summary, indent=4))
    print(f"\nCSV: {csv_path}")
    print(f"JSON: {json_path}")


if __name__ == "__main__":
    main()
