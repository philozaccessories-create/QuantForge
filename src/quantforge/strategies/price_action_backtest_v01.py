from pathlib import Path
import json
import warnings

import numpy as np
import pandas as pd


ROOT = Path.home() / "QuantForge"

SYMBOLS = ["EURUSD", "GBPUSD", "USDJPY", "EURAUD", "EURCAD"]

# All values below are provisional research hypotheses.
CONFIG = {
    "timeframe": "5min",
    "liquidity_lookback": 20,
    "body_lookback": 20,
    "displacement_multiple": 1.5,
    "target_r": 2.0,
    "max_wait_bars": 48,
    "max_trade_bars": 288,
    "max_trades_per_symbol": 10000,
    "entry_level": "CE",
    "same_bar_sl_tp": "stop_first",
    "spread_cost_enabled": False,
}

OUTPUT = ROOT / "data/backtesting/price_action_v01"


def load_symbol(symbol):
    """Load existing canonical data; EURUSD uses the known MT5 raw CSV."""

    if symbol == "EURUSD":
        path = (
            Path.home()
            / "Library/Application Support/net.metaquotes.wine.metatrader5/"
            / "drive_c/Program Files/MetaTrader 5/MQL5/Files/"
            / "mt5_collector/EURUSD/m1_bars.csv"
        )

        if not path.exists():
            raise FileNotFoundError(f"EURUSD MT5 source not found: {path}")

        # Malformed rows are excluded, never reconstructed.
        df = pd.read_csv(path, on_bad_lines="skip")

    else:
        folder = ROOT / "data/canonical" / symbol
        files = sorted(folder.glob("*.parquet"))

        if not files:
            raise FileNotFoundError(
                f"No canonical Parquet dataset found for {symbol}"
            )

        # Select the most recently modified available dataset.
        path = max(files, key=lambda p: p.stat().st_mtime)
        df = pd.read_parquet(path)

    required = ["open", "high", "low", "close"]

    if "timestamp_utc" not in df.columns:
        raise ValueError(f"{symbol}: timestamp_utc column missing")

    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{symbol}: missing OHLC columns: {missing}")

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True, errors="coerce"
    )

    for col in required:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["timestamp_utc"] + required)
    df = df.sort_values("timestamp_utc")
    df = df.drop_duplicates("timestamp_utc", keep="first")

    # Reject invalid OHLC rows without silently repairing them.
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
    """Aggregate M1 data into five-minute OHLC bars."""

    bars = m1.resample(
        CONFIG["timeframe"],
        label="left",
        closed="left"
    ).agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    })

    bars = bars.dropna()
    return bars


def generate_setups(bars):
    """
    Price-action event detection.

    Long:
      - Current low sweeps the preceding range low.
      - Current candle closes back above that range low.
      - Bullish displacement.
      - Bullish three-candle FVG.

    Short: inverse conditions.

    This is an experimental operational definition, not a
    confirmed transcription of the complete TTrades model.
    """

    df = bars.copy()

    body = (df["close"] - df["open"]).abs()
    prior_body = body.shift(1).rolling(
        CONFIG["body_lookback"]
    ).median()

    prior_high = df["high"].shift(1).rolling(
        CONFIG["liquidity_lookback"]
    ).max()

    prior_low = df["low"].shift(1).rolling(
        CONFIG["liquidity_lookback"]
    ).min()

    # Three-candle FVG: first and third candle wicks do not overlap.
    bullish_fvg = df["low"] > df["high"].shift(2)
    bearish_fvg = df["high"] < df["low"].shift(2)

    displacement = (
        body >= prior_body * CONFIG["displacement_multiple"]
    )

    bullish_sweep = (
        (df["low"] < prior_low)
        & (df["close"] > prior_low)
        & (df["close"] > df["open"])
    )

    bearish_sweep = (
        (df["high"] > prior_high)
        & (df["close"] < prior_high)
        & (df["close"] < df["open"])
    )

    df["long_setup"] = (
        bullish_sweep & displacement & bullish_fvg
    )

    df["short_setup"] = (
        bearish_sweep & displacement & bearish_fvg
    )

    df["sweep_low"] = df["low"]
    df["sweep_high"] = df["high"]

    df["fvg_low"] = np.where(
        df["long_setup"],
        df["high"].shift(2),
        np.where(df["short_setup"], df["high"], np.nan)
    )

    df["fvg_high"] = np.where(
        df["long_setup"],
        df["low"],
        np.where(df["short_setup"], df["low"].shift(2), np.nan)
    )

    df["fvg_ce"] = (
        df["fvg_low"] + df["fvg_high"]
    ) / 2

    return df


def backtest_symbol(symbol, bars):
    df = generate_setups(bars)
    trades = []

    i = CONFIG["liquidity_lookback"] + CONFIG["body_lookback"] + 3

    while i < len(df) - 2:
        row = df.iloc[i]

        if not (row["long_setup"] or row["short_setup"]):
            i += 1
            continue

        side = "BUY" if row["long_setup"] else "SELL"
        entry = float(row["fvg_ce"])
        stop = float(row["sweep_low"] if side == "BUY"
                     else row["sweep_high"])

        risk = abs(entry - stop)

        if not np.isfinite(risk) or risk <= 0:
            i += 1
            continue

        target = (
            entry + CONFIG["target_r"] * risk
            if side == "BUY"
            else entry - CONFIG["target_r"] * risk
        )

        # Entry can only occur on a later bar.
        entry_idx = None
        search_end = min(
            i + CONFIG["max_wait_bars"] + 1,
            len(df)
        )

        for j in range(i + 1, search_end):
            future = df.iloc[j]

            if future["low"] <= entry <= future["high"]:
                entry_idx = j
                break

        if entry_idx is None:
            i += 1
            continue

        exit_idx = None
        exit_price = None
        status = None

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

            # If both are touched in one candle, conservatively
            # assume the stop happened first.
            if hit_stop:
                exit_idx = k
                exit_price = stop
                status = "STOP"
                break

            if hit_target:
                exit_idx = k
                exit_price = target
                status = "TARGET"
                break

        if exit_idx is None:
            exit_idx = end - 1
            exit_price = float(df.iloc[exit_idx]["close"])
            status = "TIME_EXIT"

        gross = (
            exit_price - entry
            if side == "BUY"
            else entry - exit_price
        )

        r_multiple = gross / risk

        trades.append({
            "symbol": symbol,
            "side": side,
            "setup_time_utc": df.index[i],
            "entry_time_utc": df.index[entry_idx],
            "exit_time_utc": df.index[exit_idx],
            "entry_price": entry,
            "exit_price": exit_price,
            "stop_price": stop,
            "target_price": target,
            "initial_risk": risk,
            "gross_pnl_price": gross,
            "r_multiple_gross": r_multiple,
            "exit_reason": status,
        })

        if len(trades) >= CONFIG["max_trades_per_symbol"]:
            break

        # Do not reuse the same trade period for overlapping trades.
        i = max(exit_idx + 1, i + 1)

    return pd.DataFrame(trades)


def summarise(trades):
    if trades.empty:
        return {
            "trades": 0,
            "win_rate_pct": None,
            "profit_factor": None,
            "expectancy_r": None,
            "total_r_gross": 0.0,
        }

    wins = trades.loc[trades["r_multiple_gross"] > 0, "r_multiple_gross"]
    losses = trades.loc[trades["r_multiple_gross"] < 0, "r_multiple_gross"]

    gross_profit = wins.sum()
    gross_loss = abs(losses.sum())

    pf = (
        gross_profit / gross_loss
        if gross_loss > 0 else None
    )

    return {
        "trades": int(len(trades)),
        "win_rate_pct": round(
            100 * (trades["r_multiple_gross"] > 0).mean(), 2
        ),
        "profit_factor": round(float(pf), 4) if pf is not None else None,
        "expectancy_r": round(
            float(trades["r_multiple_gross"].mean()), 4
        ),
        "total_r_gross": round(
            float(trades["r_multiple_gross"].sum()), 4
        ),
    }


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    all_trades = []
    report = {}

    print("\nQUANTFORGE — PRICE ACTION BACKTEST v0.1")
    print("No technical indicators. OHLC price-action rules only.")
    print("All results are gross, before transaction costs.\n")

    for symbol in SYMBOLS:
        print(f"Processing {symbol}...")

        try:
            m1 = load_symbol(symbol)
            bars = make_bars(m1)

            trades = backtest_symbol(symbol, bars)

            if not trades.empty:
                trades.to_csv(
                    OUTPUT / f"{symbol}_trades.csv",
                    index=False
                )
                all_trades.append(trades)

            report[symbol] = {
                "bars": int(len(bars)),
                "first_bar_utc": str(bars.index.min()),
                "last_bar_utc": str(bars.index.max()),
                **summarise(trades),
            }

            print(report[symbol])

        except Exception as exc:
            report[symbol] = {"error": str(exc)}
            print(f"{symbol} FAILED: {exc}")

    if all_trades:
        combined = pd.concat(all_trades, ignore_index=True)
        combined = combined.sort_values("entry_time_utc")

        combined.to_csv(
            OUTPUT / "combined_trades.csv",
            index=False
        )

        report["PORTFOLIO"] = summarise(combined)

    report["configuration"] = CONFIG
    report["methodology"] = {
        "strategy": "Liquidity sweep + displacement + FVG midpoint retest",
        "indicators_used": False,
        "costs_included": False,
        "rules_are_provisional": True,
        "ohlc_only": True,
        "same_bar_stop_target": "stop_first",
    }

    with open(OUTPUT / "summary.json", "w") as f:
        json.dump(report, f, indent=2, default=str)

    print("\n==============================")
    print("BACKTEST COMPLETE")
    print("==============================")
    print(f"Results: {OUTPUT}")
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
