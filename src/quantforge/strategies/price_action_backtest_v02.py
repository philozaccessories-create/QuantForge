from pathlib import Path
import json

import numpy as np
import pandas as pd


ROOT = Path.home() / "QuantForge"
OUTPUT = ROOT / "data/backtesting/price_action_v02"

SYMBOLS = ["EURUSD", "GBPUSD", "USDJPY", "EURAUD", "EURCAD"]

CONFIG = {
    "timeframe": "5min",
    "liquidity_lookback": 20,
    "body_lookback": 20,
    "displacement_multiple": 1.5,
    "max_displacement_wait": 12,
    "max_retest_wait": 48,
    "max_trade_bars": 288,
    "target_r": 2.0,
    "max_trades_per_symbol": 10000,
    "same_bar_stop_target": "stop_first",
}


def load_symbol(symbol):
    if symbol == "EURUSD":
        path = (
            Path.home()
            / "Library/Application Support/net.metaquotes.wine.metatrader5/"
            / "drive_c/Program Files/MetaTrader 5/MQL5/Files/"
            / "mt5_collector/EURUSD/m1_bars.csv"
        )

        if not path.exists():
            raise FileNotFoundError(path)

        df = pd.read_csv(path, on_bad_lines="skip")
    else:
        folder = ROOT / "data/canonical" / symbol
        files = list(folder.glob("*.parquet"))

        if not files:
            raise FileNotFoundError(f"No Parquet data for {symbol}")

        path = max(files, key=lambda p: p.stat().st_mtime)
        df = pd.read_parquet(path)

    required = ["timestamp_utc", "open", "high", "low", "close"]
    missing = [c for c in required if c not in df.columns]

    if missing:
        raise ValueError(f"{symbol}: missing columns {missing}")

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True, errors="coerce"
    )

    for col in ["open", "high", "low", "close"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=required)
    df = df.sort_values("timestamp_utc")
    df = df.drop_duplicates("timestamp_utc", keep="first")

    valid = (
        (df["high"] >= df["low"])
        & (df["high"] >= df["open"])
        & (df["high"] >= df["close"])
        & (df["low"] <= df["open"])
        & (df["low"] <= df["close"])
    )

    df = df.loc[valid].copy()
    df = df.set_index("timestamp_utc")

    return df


def make_bars(m1):
    return (
        m1.resample("5min", label="left", closed="left")
        .agg({
            "open": "first",
            "high": "max",
            "low": "min",
            "close": "last",
        })
        .dropna()
    )


def prepare_events(bars):
    df = bars.copy()

    body = (df["close"] - df["open"]).abs()

    prior_body_median = body.shift(1).rolling(
        CONFIG["body_lookback"]
    ).median()

    prior_high = df["high"].shift(1).rolling(
        CONFIG["liquidity_lookback"]
    ).max()

    prior_low = df["low"].shift(1).rolling(
        CONFIG["liquidity_lookback"]
    ).min()

    df["bull_sweep"] = (
        (df["low"] < prior_low)
        & (df["close"] > prior_low)
    )

    df["bear_sweep"] = (
        (df["high"] > prior_high)
        & (df["close"] < prior_high)
    )

    df["bull_displacement"] = (
        (df["close"] > df["open"])
        & (body >= prior_body_median * CONFIG["displacement_multiple"])
    )

    df["bear_displacement"] = (
        (df["close"] < df["open"])
        & (body >= prior_body_median * CONFIG["displacement_multiple"])
    )

    # FVG confirmed on the third candle.
    # The middle candle is the displacement candle.
    df["bull_fvg"] = df["low"] > df["high"].shift(2)
    df["bear_fvg"] = df["high"] < df["low"].shift(2)

    return df


def find_setup(df, sweep_idx, side):
    """Find a later displacement candle and its confirmed FVG."""

    n = len(df)
    last = min(
        sweep_idx + CONFIG["max_displacement_wait"] + 1,
        n - 1
    )

    for middle_idx in range(sweep_idx + 1, last):
        middle = df.iloc[middle_idx]
        confirmation_idx = middle_idx + 1

        if confirmation_idx >= n:
            break

        confirmation = df.iloc[confirmation_idx]

        if side == "BUY":
            if not middle["bull_displacement"]:
                continue
            if not confirmation["bull_fvg"]:
                continue

            zone_low = float(df.iloc[middle_idx - 1]["high"])
            zone_high = float(confirmation["low"])

        else:
            if not middle["bear_displacement"]:
                continue
            if not confirmation["bear_fvg"]:
                continue

            zone_low = float(confirmation["high"])
            zone_high = float(df.iloc[middle_idx - 1]["low"])

        if not np.isfinite(zone_low + zone_high):
            continue

        if zone_high <= zone_low:
            continue

        return {
            "middle_idx": middle_idx,
            "confirmation_idx": confirmation_idx,
            "zone_low": zone_low,
            "zone_high": zone_high,
            "ce": (zone_low + zone_high) / 2,
        }

    return None


def simulate_trade(df, setup, sweep_idx, side, sweep_extreme):
    entry = setup["ce"]
    stop = sweep_extreme
    risk = abs(entry - stop)

    if not np.isfinite(risk) or risk <= 0:
        return None

    target = (
        entry + CONFIG["target_r"] * risk
        if side == "BUY"
        else entry - CONFIG["target_r"] * risk
    )

    confirmation_idx = setup["confirmation_idx"]
    entry_idx = None

    search_end = min(
        confirmation_idx + CONFIG["max_retest_wait"] + 1,
        len(df)
    )

    # Do not enter before the FVG is confirmed.
    for j in range(confirmation_idx + 1, search_end):
        candle = df.iloc[j]

        if candle["low"] <= entry <= candle["high"]:
            entry_idx = j
            break

    if entry_idx is None:
        return None

    exit_idx = None
    exit_price = None
    exit_reason = None

    end = min(
        entry_idx + CONFIG["max_trade_bars"],
        len(df)
    )

    for k in range(entry_idx, end):
        candle = df.iloc[k]

        if side == "BUY":
            hit_stop = candle["low"] <= stop
            hit_target = candle["high"] >= target
        else:
            hit_stop = candle["high"] >= stop
            hit_target = candle["low"] <= target

        if hit_stop:
            exit_idx = k
            exit_price = stop
            exit_reason = "STOP"
            break

        if hit_target:
            exit_idx = k
            exit_price = target
            exit_reason = "TARGET"
            break

    if exit_idx is None:
        exit_idx = end - 1
        exit_price = float(df.iloc[exit_idx]["close"])
        exit_reason = "TIME_EXIT"

    gross = (
        exit_price - entry
        if side == "BUY"
        else entry - exit_price
    )

    return {
        "side": side,
        "sweep_time_utc": df.index[sweep_idx],
        "displacement_time_utc": df.index[setup["middle_idx"]],
        "fvg_confirmed_time_utc": df.index[confirmation_idx],
        "entry_time_utc": df.index[entry_idx],
        "exit_time_utc": df.index[exit_idx],
        "fvg_low": setup["zone_low"],
        "fvg_high": setup["zone_high"],
        "entry_price": entry,
        "stop_price": stop,
        "target_price": target,
        "exit_price": exit_price,
        "initial_risk": risk,
        "gross_pnl_price": gross,
        "r_multiple_gross": gross / risk,
        "exit_reason": exit_reason,
    }


def backtest_symbol(symbol, bars):
    df = prepare_events(bars)

    trades = []
    counts = {
        "bull_sweeps": int(df["bull_sweep"].sum()),
        "bear_sweeps": int(df["bear_sweep"].sum()),
        "bull_displacements": int(df["bull_displacement"].sum()),
        "bear_displacements": int(df["bear_displacement"].sum()),
        "bull_fvgs": int(df["bull_fvg"].sum()),
        "bear_fvgs": int(df["bear_fvg"].sum()),
        "setups_found": 0,
        "retests_found": 0,
    }

    i = (
        CONFIG["liquidity_lookback"]
        + CONFIG["body_lookback"]
        + 3
    )

    while i < len(df) - 3:
        row = df.iloc[i]

        if row["bull_sweep"]:
            side = "BUY"
            sweep_extreme = float(row["low"])
        elif row["bear_sweep"]:
            side = "SELL"
            sweep_extreme = float(row["high"])
        else:
            i += 1
            continue

        setup = find_setup(df, i, side)

        if setup is None:
            i += 1
            continue

        counts["setups_found"] += 1

        trade = simulate_trade(
            df, setup, i, side, sweep_extreme
        )

        if trade is None:
            i += 1
            continue

        counts["retests_found"] += 1
        trade["symbol"] = symbol
        trades.append(trade)

        if len(trades) >= CONFIG["max_trades_per_symbol"]:
            break

        i = max(
            df.index.get_loc(trade["exit_time_utc"]) + 1,
            i + 1
        )

    return pd.DataFrame(trades), counts


def summary(trades):
    if trades.empty:
        return {
            "trades": 0,
            "win_rate_pct": None,
            "profit_factor": None,
            "expectancy_r": None,
            "total_r_gross": 0.0,
        }

    r = trades["r_multiple_gross"]
    wins = r[r > 0].sum()
    losses = abs(r[r < 0].sum())

    return {
        "trades": int(len(trades)),
        "win_rate_pct": round(float((r > 0).mean() * 100), 2),
        "profit_factor": round(float(wins / losses), 4) if losses else None,
        "expectancy_r": round(float(r.mean()), 4),
        "total_r_gross": round(float(r.sum()), 4),
    }


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    report = {}
    all_trades = []

    print("\nQUANTFORGE PRICE-ACTION BACKTEST v0.2")
    print("Sequential sweep -> displacement -> FVG -> retest")
    print("No technical indicators. Gross results before costs.\n")

    for symbol in SYMBOLS:
        print(f"\nProcessing {symbol}")

        try:
            raw = load_symbol(symbol)
            bars = make_bars(raw)

            trades, counts = backtest_symbol(symbol, bars)

            if not trades.empty:
                trades.to_csv(
                    OUTPUT / f"{symbol}_trades.csv",
                    index=False
                )
                all_trades.append(trades)

            report[symbol] = {
                "bars": len(bars),
                "first_bar_utc": str(bars.index.min()),
                "last_bar_utc": str(bars.index.max()),
                "event_counts": counts,
                **summary(trades),
            }

            print(json.dumps(report[symbol], indent=2, default=str))

        except Exception as exc:
            report[symbol] = {"error": str(exc)}
            print(f"FAILED: {exc}")

    if all_trades:
        combined = pd.concat(all_trades, ignore_index=True)
        combined = combined.sort_values("entry_time_utc")
        combined.to_csv(OUTPUT / "combined_trades.csv", index=False)
        report["PORTFOLIO"] = summary(combined)

    report["configuration"] = CONFIG
    report["methodology"] = {
        "technical_indicators": False,
        "strategy_rules_provisional": True,
        "transaction_costs_included": False,
        "same_bar_stop_target": "stop_first",
        "entry_after_fvg_confirmation": True,
    }

    with open(OUTPUT / "summary.json", "w") as f:
        json.dump(report, f, indent=2, default=str)

    print("\nBACKTEST FINISHED")
    print(f"Results saved to: {OUTPUT}")
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
