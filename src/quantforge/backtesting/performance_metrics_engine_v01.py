"""
QuantForge Performance Metrics Engine v0.1

Analyzes completed trades.
Input PnL should already include execution costs.
R-multiple should use the actual initial trade risk.

No trading edge or profitability is assumed.
"""

from pathlib import Path
from datetime import datetime, timezone
import argparse
import json
import pandas as pd
import numpy as np


def calculate_metrics(
    trades: pd.DataFrame,
    starting_equity: float = None
):
    required = {"net_pnl"}
    missing = required - set(trades.columns)

    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df = trades.copy()
    df["net_pnl"] = pd.to_numeric(df["net_pnl"], errors="coerce")
    df = df.dropna(subset=["net_pnl"])

    if df.empty:
        raise ValueError("No valid completed trades found.")

    if "r_multiple" in df.columns:
        df["r_multiple"] = pd.to_numeric(
            df["r_multiple"], errors="coerce"
        )

    if "timestamp_utc" in df.columns:
        df["timestamp_utc"] = pd.to_datetime(
            df["timestamp_utc"], utc=True, errors="coerce"
        )
        df = df.sort_values(
            "timestamp_utc", kind="stable", na_position="last"
        )

    pnl = df["net_pnl"].to_numpy(dtype=float)

    wins = pnl[pnl > 0]
    losses = pnl[pnl < 0]
    breakeven = pnl[pnl == 0]

    gross_profit = float(wins.sum())
    gross_loss = float(abs(losses.sum()))
    net_profit = float(pnl.sum())

    profit_factor = (
        gross_profit / gross_loss
        if gross_loss > 0
        else None
    )

    win_rate = len(wins) / len(pnl) * 100
    expectancy = float(pnl.mean())

    # Equity curve and drawdown.
    if starting_equity is not None and starting_equity <= 0:
        raise ValueError("Starting equity must be positive.")

    initial = starting_equity if starting_equity is not None else 0.0
    equity = initial + np.cumsum(pnl)
    peaks = np.maximum.accumulate(
        np.concatenate(([initial], equity))
    )[1:]

    drawdowns = peaks - equity
    max_drawdown = float(drawdowns.max())

    if starting_equity is not None:
        peak_curve = np.maximum.accumulate(
            np.concatenate(([initial], equity))
        )[1:]
        drawdown_pct = np.divide(
            drawdowns,
            peak_curve,
            out=np.zeros_like(drawdowns),
            where=peak_curve > 0
        ) * 100
        max_drawdown_pct = float(drawdown_pct.max())
    else:
        max_drawdown_pct = None

    # Streaks in chronological trade order.
    longest_win_streak = 0
    longest_loss_streak = 0
    current_win_streak = 0
    current_loss_streak = 0

    for value in pnl:
        if value > 0:
            current_win_streak += 1
            current_loss_streak = 0
        elif value < 0:
            current_loss_streak += 1
            current_win_streak = 0
        else:
            current_win_streak = 0
            current_loss_streak = 0

        longest_win_streak = max(
            longest_win_streak, current_win_streak
        )
        longest_loss_streak = max(
            longest_loss_streak, current_loss_streak
        )

    result = {
        "trade_count": int(len(pnl)),
        "winning_trades": int(len(wins)),
        "losing_trades": int(len(losses)),
        "breakeven_trades": int(len(breakeven)),
        "win_rate_pct": round(win_rate, 4),
        "gross_profit": round(gross_profit, 6),
        "gross_loss": round(gross_loss, 6),
        "net_profit": round(net_profit, 6),
        "profit_factor": (
            round(profit_factor, 6)
            if profit_factor is not None else None
        ),
        "expectancy_per_trade": round(expectancy, 6),
        "average_win": (
            round(float(wins.mean()), 6) if len(wins) else None
        ),
        "average_loss": (
            round(float(losses.mean()), 6) if len(losses) else None
        ),
        "largest_win": (
            round(float(wins.max()), 6) if len(wins) else None
        ),
        "largest_loss": (
            round(float(losses.min()), 6) if len(losses) else None
        ),
        "max_drawdown": round(max_drawdown, 6),
        "max_drawdown_pct": (
            round(max_drawdown_pct, 4)
            if max_drawdown_pct is not None else None
        ),
        "longest_win_streak": int(longest_win_streak),
        "longest_loss_streak": int(longest_loss_streak),
    }

    # R-multiple metrics are calculated independently.
    if "r_multiple" in df.columns:
        r = df["r_multiple"].dropna()
        if len(r):
            result["r_multiple"] = {
                "valid_trade_count": int(len(r)),
                "average_r": round(float(r.mean()), 6),
                "median_r": round(float(r.median()), 6),
                "total_r": round(float(r.sum()), 6),
                "average_winning_r": (
                    round(float(r[r > 0].mean()), 6)
                    if (r > 0).any() else None
                ),
                "average_losing_r": (
                    round(float(r[r < 0].mean()), 6)
                    if (r < 0).any() else None
                ),
            }

    return result


def self_test():
    # Illustrative closed trades, not actual strategy results.
    sample = pd.DataFrame({
        "timestamp_utc": pd.date_range(
            "2026-01-01", periods=8, freq="D", tz="UTC"
        ),
        "net_pnl": [100, -50, 150, -50, 0, 100, -50, 100],
        "r_multiple": [2, -1, 3, -1, 0, 2, -1, 2],
    })

    result = calculate_metrics(
        sample,
        starting_equity=5000
    )

    assert result["trade_count"] == 8
    assert result["winning_trades"] == 4
    assert result["losing_trades"] == 3
    assert result["breakeven_trades"] == 1
    assert result["win_rate_pct"] == 50.0
    assert result["net_profit"] == 300.0
    assert result["profit_factor"] == 3.0
    assert result["expectancy_per_trade"] == 37.5
    assert result["max_drawdown"] == 50.0
    assert result["r_multiple"]["total_r"] == 6.0

    print("SELF-TEST PASSED")
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str)
    parser.add_argument("--starting-equity", type=float)
    parser.add_argument("--output", type=str)
    args = parser.parse_args()

    if not args.input:
        self_test()
        return

    input_path = Path(args.input).expanduser()
    if not input_path.is_file():
        raise FileNotFoundError(input_path)

    trades = pd.read_csv(input_path)
    result = calculate_metrics(
        trades,
        starting_equity=args.starting_equity
    )

    report = {
        "engine": "PERFORMANCE_METRICS_ENGINE",
        "version": "v0.1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_file": str(input_path),
        "starting_equity": args.starting_equity,
        "metrics": result,
        "limitations": [
            "Input must contain completed trades.",
            "net_pnl must already include spread, slippage and commission.",
            "R-multiple must use actual initial risk.",
            "Trade order should be chronological.",
            "Metrics do not establish statistical significance or future profitability."
        ]
    }

    output_path = (
        Path(args.output).expanduser()
        if args.output
        else Path.home() / "QuantForge/reports/backtesting"
             / f"performance_metrics_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2))

    print("METRICS GENERATED")
    print(json.dumps(result, indent=2))
    print("REPORT:", output_path)


if __name__ == "__main__":
    main()
