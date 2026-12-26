from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

# Existing QuantForge engines. A missing or broken engine is reported,
# rather than silently replaced with a different implementation.
from quantforge_integrated_pd_array_engine import (
    build_pd_array_suite,
    detect_cisd_events,
)
from price_delivery_engine import build_ml_feature_frame
from quantforge.confluence.section6_integrated_engine_v02 import (
    build_currency_strength,
)
from quantforge.risk.section7_integrated_engine import (
    evaluate_backtest,
)
from quantforge.profiles.section8_integrated_engine import (
    premium_discount,
)
from quantforge.entries.section9_integrated_engine import (
    evaluate_a_plus_checklist,
)

NY = "America/New_York"


def log(message):
    print(f"[QuantForge] {message}", flush=True)


def load_one_csv(path, timeframe, assume_timezone):
    raw = pd.read_csv(path, sep=None, engine="python")
    raw.columns = [str(c).strip().lower() for c in raw.columns]

    # Accept common timestamp column names.
    time_col = next(
        (c for c in ("timestamp_utc", "timestamp", "datetime", "time", "date")
         if c in raw.columns),
        None,
    )

    if time_col is None:
        raise ValueError(f"{path.name}: no timestamp/date column found.")

    if time_col == "date" and "time" in raw.columns:
        stamps = pd.to_datetime(
            raw["date"].astype(str) + " " + raw["time"].astype(str),
            errors="coerce",
        )
    else:
        stamps = pd.to_datetime(raw[time_col], errors="coerce")

    if stamps.isna().any():
        raise ValueError(f"{path.name}: invalid timestamps found.")

    if stamps.dt.tz is None:
        if not assume_timezone:
            raise ValueError(
                f"{path.name}: timestamps have no timezone. "
                "Use --assume-timezone UTC only if the source timestamps "
                "really are UTC. Do not guess your MT5 server timezone."
            )
        stamps = stamps.dt.tz_localize(
            assume_timezone, ambiguous="raise", nonexistent="raise"
        )

    stamps = stamps.dt.tz_convert("UTC")

    for col in ("open", "high", "low", "close"):
        if col not in raw.columns:
            raise ValueError(f"{path.name}: missing {col}.")
        raw[col] = pd.to_numeric(raw[col], errors="coerce")

    frame = raw[["open", "high", "low", "close"]].copy()
    frame.index = pd.DatetimeIndex(stamps, name="timestamp_utc")
    frame = frame.dropna().sort_index()

    if frame.index.has_duplicates:
        raise ValueError(f"{path.name}: duplicate timestamps.")

    if len(frame) < 100:
        raise ValueError(f"{path.name}: fewer than 100 valid candles.")

    if (
        (frame.high < frame.low)
        | (frame.high < frame.open)
        | (frame.high < frame.close)
        | (frame.low > frame.open)
        | (frame.low > frame.close)
    ).any():
        raise ValueError(f"{path.name}: invalid OHLC relationships.")

    source_interval = frame.index.to_series().diff().dropna().median()
    target_interval = pd.Timedelta(timeframe)

    if source_interval > target_interval:
        raise ValueError(
            f"{path.name}: source data is {source_interval}, which is "
            f"slower than requested {target_interval}. Cannot create "
            "lower-timeframe candles from higher-timeframe data."
        )

    # Resample in UTC. All internal timestamps remain UTC.
    frame = frame.resample(
        target_interval, label="left", closed="left"
    ).agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }).dropna()

    return frame


def load_market_data(data_dir, timeframe, assume_timezone):
    frames = {}

    for path in sorted(Path(data_dir).rglob("*.csv")):
        match = re.search(r"([A-Z]{6})", path.stem.upper())
        if not match:
            continue

        pair = match.group(1)

        try:
            frames[pair] = load_one_csv(
                path, timeframe, assume_timezone
            )
            log(f"Loaded {pair}: {len(frames[pair]):,} candles")
        except Exception as exc:
            warnings.warn(f"Skipping {path}: {exc}")

    if not frames:
        raise RuntimeError(
            f"No usable six-letter FX-pair CSVs found in {data_dir}."
        )

    return frames


def make_daily_data(frame):
    local = frame.tz_convert(NY)

    daily = local.resample(
        "1D", label="left", closed="left"
    ).agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }).dropna()

    # A daily candle is not usable until the next NY calendar day.
    available = daily.index + pd.DateOffset(days=1)
    daily.index = daily.index.tz_convert("UTC")
    daily["available_at"] = available.tz_convert("UTC")

    return daily


def daily_context(daily, timestamp, direction):
    known = daily[daily.available_at <= timestamp]

    if known.empty:
        return None

    row = known.iloc[-1]
    candle_range = float(row.high - row.low)

    if candle_range <= 0:
        return None

    body_direction = (
        "bullish" if row.close > row.open
        else "bearish" if row.close < row.open
        else "neutral"
    )

    if direction == "bullish":
        wick_ratio = (
            min(row.open, row.close) - row.low
        ) / candle_range
        target = float(row.high)
    else:
        wick_ratio = (
            row.high - max(row.open, row.close)
        ) / candle_range
        target = float(row.low)

    return {
        "bias": body_direction,
        "wick_ratio": float(wick_ratio),
        "target": target,
        "daily_bar_time": row.name,
    }


def session_code(timestamp):
    hour = timestamp.tz_convert(NY).hour

    if hour >= 20 or hour < 2:
        return 1       # Asia
    if 2 <= hour < 8:
        return 2       # London / pre-New York
    if 8 <= hour < 12:
        return 3       # New York
    return 0


def currency_strength_at(frames, timestamp, lookback=24):
    """Use Section 6 on trailing data only. Never pass future candles."""
    pair_data = {}

    for pair, frame in frames.items():
        history = frame.loc[frame.index <= timestamp].tail(lookback)

        if len(history) < 3:
            continue

        history = history.copy()
        history["available_at_utc"] = (
            history.index + pd.Timedelta("1min")
        )
        pair_data[pair] = history

    if len(pair_data) < 2:
        return 0.0

    try:
        result = build_currency_strength(pair_data)

        if result.empty:
            return 0.0

        scores = result.set_index("currency")["strength"].to_dict()

        # Positive means the base currency is stronger than the quote.
        pair = None
        # The caller calculates its own pair difference below.
        return scores

    except Exception as exc:
        warnings.warn(f"Section 6 strength unavailable at {timestamp}: {exc}")
        return 0.0


def make_candidates(pair, frame, all_frames, timeframe):
    log(f"Building strategy signals for {pair}")

    suite = build_pd_array_suite(frame)
    cisd = detect_cisd_events(frame, timeframe=timeframe)
    price_features = build_ml_feature_frame(frame)
    daily = make_daily_data(frame)

    swings = suite["swings"]
    sweeps = suite["liquidity_sweeps"]
    fvgs = suite["fvgs"]

    required_sweep_cols = {
        "event_time", "available_at", "direction", "sweep_extreme"
    }
    if not required_sweep_cols.issubset(sweeps.columns):
        raise RuntimeError(f"{pair}: unexpected liquidity-sweep output.")

    required_swing_cols = {
        "pivot_time", "available_at", "price", "type"
    }
    if not required_swing_cols.issubset(swings.columns):
        raise RuntimeError(f"{pair}: unexpected swing output.")

    if not cisd.empty:
        cisd = cisd.sort_values("available_at")

    duration = pd.Timedelta(timeframe)
    candidates = []
    used_events = set()

    for _, event in cisd.iterrows():
        direction = event.direction
        signal_time = event.event_time
        available_at = event.available_at

        if direction not in ("bullish", "bearish"):
            continue

        # A sweep must happen before the CISD and be recent.
        recent = sweeps[
            (sweeps.direction == direction)
            & (sweeps.event_time <= signal_time)
            & (sweeps.available_at <= signal_time)
            & (sweeps.event_time >= signal_time - 12 * duration)
        ]

        if recent.empty:
            continue

        sweep = recent.iloc[-1]
        candidate_id = f"{pair}_{signal_time.value}_{direction}"

        if candidate_id in used_events:
            continue

        if signal_time not in frame.index:
            continue

        i = frame.index.get_loc(signal_time)
        if not isinstance(i, (int, np.integer)) or i < 50:
            continue

        bar = frame.iloc[i]
        close = float(bar.close)

        # A valid protected swing must be confirmed after the sweep.
        swing_type = "low" if direction == "bullish" else "high"

        protected = swings[
            (swings.type == swing_type)
            & (swings.available_at <= available_at)
            & (swings.pivot_time >= sweep.event_time)
        ]

        if protected.empty:
            continue

        protected_swing = protected.iloc[-1]
        stop = float(protected_swing.price)

        # A valid FVG in the intended direction must be available and
        # price must have interacted with it recently.
        poi = False

        if not fvgs.empty and {
            "available_at", "direction", "lower", "upper"
        }.issubset(fvgs.columns):
            recent_fvgs = fvgs[
                (fvgs.direction == direction)
                & (fvgs.available_at <= signal_time)
                & (fvgs.available_at >= signal_time - 12 * duration)
            ]

            recent_bars = frame.iloc[max(0, i - 3):i + 1]

            for _, zone in recent_fvgs.iterrows():
                touched = (
                    (recent_bars.low <= float(zone.upper))
                    & (recent_bars.high >= float(zone.lower))
                ).any()

                if touched:
                    poi = True
                    break

        if not poi:
            continue

        day = daily_context(daily, signal_time, direction)

        if day is None or day["bias"] != direction:
            continue

        # Daily wick threshold is an adjustable implementation setting,
        # not a numerical threshold claimed by the source material.
        if day["wick_ratio"] < 0.15:
            continue

        # Use the previous 48 completed execution candles as the
        # operational dealing range. Current signal candle excluded.
        range_data = frame.iloc[i - 48:i]

        if len(range_data) < 30:
            continue

        range_low = float(range_data.low.min())
        range_high = float(range_data.high.max())

        if range_high <= range_low:
            continue

        location = premium_discount(
            range_low, range_high, close, direction
        )

        if not location.valid or not location.direction_aligned:
            continue

        risk_distance = (
            close - stop if direction == "bullish"
            else stop - close
        )

        if risk_distance <= 0:
            continue

        target = float(day["target"])

        reward_distance = (
            target - close if direction == "bullish"
            else close - target
        )

        rr_at_signal = reward_distance / risk_distance

        if rr_at_signal < 2.0:
            continue

        # Continuation timing inside the current NY hour.
        local_time = signal_time.tz_convert(NY)
        elapsed = (
            local_time.minute * 60 + local_time.second
        ) / 3600.0

        timing = "middle" if elapsed < 0.75 else "late"

        body_ratio = (
            abs(float(bar.close - bar.open))
            / max(float(bar.high - bar.low), 1e-12)
        )

        # Section 9 applies the A+ entry checklist.
        decision = evaluate_a_plus_checklist(
            direction=direction,
            daily_bias_confirmed=True,
            intraday_reversal_confirmed=True,
            daily_wick_formed=True,
            htf_candle_two_closed_at_poi=True,
            ltf_cisd_confirmed=True,
            ltf_displacement_or_v_shape=body_ratio >= 0.60,
            candle_three_new_protected_swing=True,
            stop_can_use_protected_swing=True,
            two_r_before_or_at_htf_target=True,
            continuation_timing=timing,
            next_candle_continuation_confirmed=False,
            risk_gate_passed=True,
        )

        if not decision.entry_authorised:
            continue

        # The CISD only becomes usable at available_at.
        # Enter at the first candle open at or after that time.
        entry_index = frame.index.searchsorted(
            available_at, side="left"
        )

        if entry_index >= len(frame):
            continue

        # Section 6: trailing currency strength, never future data.
        strength = currency_strength_at(
            all_frames, signal_time
        )

        if isinstance(strength, dict):
            base = pair[:3]
            quote = pair[3:]
            rs_difference = float(
                strength.get(base, 0.0) - strength.get(quote, 0.0)
            )
        else:
            rs_difference = 0.0

        # Section 3: price-delivery features, calculated from past bars.
        raw_features = price_features.loc[signal_time]
        features = {}

        for key, value in raw_features.items():
            if isinstance(value, (int, float, np.integer, np.floating)):
                if pd.notna(value):
                    features[f"feat_{key}"] = float(value)

        features.update({
            "feat_daily_bias": 1.0 if direction == "bullish" else -1.0,
            "feat_sweep_age_bars": float(
                (signal_time - sweep.event_time) / duration
            ),
            "feat_body_ratio": body_ratio,
            "feat_range_position": (
                (close - range_low) / (range_high - range_low)
            ),
            "feat_fvg_present": 1.0,
            "feat_session": float(session_code(signal_time)),
            "feat_currency_strength_difference": rs_difference,
            "feat_rr_at_signal": float(rr_at_signal),
            "feat_pip_size": 0.01 if pair.endswith("JPY") else 0.0001,
        })

        candidates.append({
            "candidate_id": candidate_id,
            "pair": pair,
            "direction": direction,
            "signal_time": signal_time,
            "available_at": available_at,
            "entry_index": int(entry_index),
            "stop": stop,
            "target": target,
            "sweep_extreme": float(sweep.sweep_extreme),
            "protected_swing": stop,
            "rr_at_signal": float(rr_at_signal),
            "source_ids": "#42|#87|#106|#6|#8|#14|#29",
            **features,
        })

        used_events.add(candidate_id)

    log(
        f"{pair}: {len(candidates)} qualified candidates; "
        f"{len(sweeps)} sweeps, {len(cisd)} CISD events, "
        f"{len(fvgs)} FVG records."
    )

    return candidates, suite


def simulate(frame, candidates, pair, spread_pips, slippage_pips,
             commission_pips, cost_multiplier=1.0, entry_delay=0,
             max_hold_bars=288):

    if not candidates:
        return pd.DataFrame()

    pip = 0.01 if pair.endswith("JPY") else 0.0001
    total_cost_price = (
        spread_pips + 2 * slippage_pips + commission_pips
    ) * pip * cost_multiplier

    trades = []
    last_exit_index = -1

    for candidate in sorted(
        candidates, key=lambda x: x["entry_index"]
    ):
        entry_i = candidate["entry_index"] + entry_delay

        if entry_i >= len(frame) or entry_i <= last_exit_index:
            continue

        entry = float(frame.open.iloc[entry_i])
        stop = float(candidate["stop"])
        target = float(candidate["target"])
        direction = candidate["direction"]

        risk = (
            entry - stop if direction == "bullish"
            else stop - entry
        )

        if risk <= 0:
            continue

        if direction == "bullish" and target <= entry:
            continue
        if direction == "bearish" and target >= entry:
            continue

        gross_r = None
        exit_i = None
        exit_reason = None
        end_i = min(len(frame), entry_i + max_hold_bars)

        for j in range(entry_i, end_i):
            candle = frame.iloc[j]

            if direction == "bullish":
                stop_hit = float(candle.low) <= stop
                target_hit = float(candle.high) >= target
            else:
                stop_hit = float(candle.high) >= stop
                target_hit = float(candle.low) <= target

            # Conservative rule: if both hit in one candle, assume stop first.
            if stop_hit:
                gross_r = -1.0
                exit_i = j
                exit_reason = "stop"
                break

            if target_hit:
                gross_r = abs(target - entry) / risk
                exit_i = j
                exit_reason = "target"
                break

        if exit_i is None:
            exit_i = end_i - 1
            close = float(frame.close.iloc[exit_i])
            gross_r = (
                (close - entry) / risk if direction == "bullish"
                else (entry - close) / risk
            )
            exit_reason = "time_or_data_end"

        cost_r = total_cost_price / risk
        net_r = float(gross_r - cost_r)

        trades.append({
            **candidate,
            "entry_time": frame.index[entry_i],
            "exit_time": frame.index[exit_i],
            "entry_price": entry,
            "exit_price": float(frame.close.iloc[exit_i])
                if exit_reason == "time_or_data_end"
                else (
                    stop if exit_reason == "stop"
                    else target
                ),
            "risk_distance": risk,
            "gross_r": float(gross_r),
            "cost_r": float(cost_r),
            "net_r": net_r,
            "exit_reason": exit_reason,
            "cost_multiplier": cost_multiplier,
            "entry_delay_bars": entry_delay,
        })

        last_exit_index = exit_i

    return pd.DataFrame(trades)


def metrics(trades, risk_fraction=0.01):
    if trades is None or trades.empty:
        return {
            "trades": 0, "win_rate": None, "average_r": None,
            "profit_factor": None, "total_r": 0.0,
            "max_drawdown_pct": None,
        }

    r = pd.to_numeric(trades.net_r).to_numpy(dtype=float)
    wins = r[r > 0]
    losses = r[r < 0]

    equity = np.cumprod(1.0 + risk_fraction * r)
    peaks = np.maximum.accumulate(equity)
    drawdowns = equity / peaks - 1.0

    return {
        "trades": int(len(r)),
        "win_rate": float((r > 0).mean()),
        "average_r": float(np.mean(r)),
        "profit_factor": (
            float(wins.sum() / abs(losses.sum()))
            if len(losses) and losses.sum() != 0
            else None
        ),
        "total_r": float(r.sum()),
        "max_drawdown_pct": float(abs(drawdowns.min()) * 100),
    }


def monte_carlo(trades, iterations=1000, risk_fraction=0.01):
    if trades is None or len(trades) < 10:
        return {"status": "insufficient_trades"}

    values = trades.net_r.to_numpy(dtype=float)
    rng = np.random.default_rng(42)
    drawdowns = []

    for _ in range(iterations):
        sample = rng.choice(values, size=len(values), replace=True)
        equity = np.cumprod(1.0 + risk_fraction * sample)
        peaks = np.maximum.accumulate(equity)
        drawdowns.append(
            float(abs((equity / peaks - 1.0).min()) * 100)
        )

    return {
        "iterations": iterations,
        "median_max_drawdown_pct": float(np.percentile(drawdowns, 50)),
        "95th_percentile_max_drawdown_pct": float(
            np.percentile(drawdowns, 95)
        ),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--timeframe", default="5min")
    parser.add_argument("--assume-timezone", default=None)
    parser.add_argument("--spread-pips", type=float, default=0.8)
    parser.add_argument("--slippage-pips", type=float, default=0.1)
    parser.add_argument("--commission-pips", type=float, default=0.0)
    parser.add_argument("--ml-threshold", type=float, default=0.55)
    parser.add_argument("--min-oos-trades", type=int, default=30)
    args = parser.parse_args()

    if min(
        args.spread_pips, args.slippage_pips, args.commission_pips
    ) < 0:
        raise ValueError("Trading costs cannot be negative.")

    frames = load_market_data(
        args.data_dir, args.timeframe, args.assume_timezone
    )

    report_dir = ROOT / "reports" / (
        "strategy_lab_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    )
    report_dir.mkdir(parents=True, exist_ok=True)

    all_candidates = []
    engine_inventory = {}

    for pair, frame in frames.items():
        candidates, suite = make_candidates(
            pair, frame, frames, args.timeframe
        )
        all_candidates.extend(candidates)

        engine_inventory[pair] = {
            "candles": len(frame),
            "swings": len(suite["swings"]),
            "sweeps": len(suite["liquidity_sweeps"]),
            "fvgs": len(suite["fvgs"]),
            "order_blocks": len(suite["order_blocks"]),
            "breakers": len(suite["breaker_blocks"]),
            "unicorns": len(suite["unicorn_setups"]),
        }

    if not all_candidates:
        raise RuntimeError(
            "No trades qualified. Check data quality, timeframe, "
            "and strategy conditions. No win rate can be calculated."
        )

    candidates = pd.DataFrame(all_candidates)
    candidates.to_csv(report_dir / "qualified_candidates.csv", index=False)

    # One chronological cutoff shared by all currency pairs.
    all_times = pd.DatetimeIndex(
        sorted(set(
            timestamp
            for frame in frames.values()
            for timestamp in frame.index
        ))
    )
    cutoff = all_times[int(len(all_times) * 0.70)]

    log(f"Chronological training/test boundary: {cutoff}")
    log("Running hard-coded strategy backtests.")

    all_trade_frames = []

    for pair, frame in frames.items():
        pair_candidates = candidates[
            candidates.pair == pair
        ].to_dict("records")

        trades = simulate(
            frame, pair_candidates, pair,
            args.spread_pips, args.slippage_pips,
            args.commission_pips,
        )

        if not trades.empty:
            all_trade_frames.append(trades)

    if not all_trade_frames:
        raise RuntimeError("No completed trades were produced.")

    all_trades = pd.concat(all_trade_frames, ignore_index=True)
    all_trades.to_csv(report_dir / "all_rule_trades.csv", index=False)

    # Section 7 evaluates the actual simulated R results.
    section7_metrics = evaluate_backtest(
        all_trades[["net_r", "exit_time"]].rename(
            columns={"exit_time": "timestamp"}
        )
    )

    # Only trades whose entry is after the cutoff count as out-of-sample.
    train = all_trades[
        all_trades.exit_time < cutoff
    ].copy()

    test = all_trades[
        all_trades.entry_time >= cutoff
    ].copy()

    test.to_csv(report_dir / "oos_rule_trades.csv", index=False)

    rule_oos_metrics = metrics(test)

    # Train one pooled model using only outcomes completed before cutoff.
    feature_cols = sorted(
        c for c in all_trades.columns if c.startswith("feat_")
    )

    ml_status = "not_run"
    ml_model = None
    ml_test = pd.DataFrame()

    try:
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.impute import SimpleImputer
        from sklearn.pipeline import Pipeline

        if len(train) >= 80 and train.gross_r.nunique() >= 2:
            X_train = train[feature_cols]
            y_train = (train.gross_r > 0).astype(int)

            ml_model = Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("forest", RandomForestClassifier(
                    n_estimators=300,
                    max_depth=5,
                    min_samples_leaf=8,
                    class_weight="balanced",
                    random_state=42,
                    n_jobs=-1,
                )),
            ])

            ml_model.fit(X_train, y_train)

            if not test.empty:
                test = test.copy()
                test["ml_probability"] = ml_model.predict_proba(
                    test[feature_cols]
                )[:, 1]

                ml_test = test[
                    test.ml_probability >= args.ml_threshold
                ].copy()

                ml_status = "trained_and_tested"
        else:
            ml_status = (
                "not_enough_pre_test_trades_or_only_one_outcome_class"
            )

    except ImportError:
        ml_status = "scikit_learn_not_installed"
    except Exception as exc:
        ml_status = f"training_failed: {exc}"

    ml_test.to_csv(report_dir / "oos_ml_trades.csv", index=False)

    rule_metrics = metrics(test)
    ml_metrics = metrics(ml_test)

    log("Running stress tests.")

    stress_rows = []
    pair_rows = []

    for pair, frame in frames.items():
        pair_candidates = candidates[
            (candidates.pair == pair)
            & (candidates.available_at >= cutoff)
        ].to_dict("records")

        pair_stress = {}

        for multiplier in (1.0, 1.5, 2.0):
            stressed = simulate(
                frame, pair_candidates, pair,
                args.spread_pips, args.slippage_pips,
                args.commission_pips,
                cost_multiplier=multiplier,
            )

            result = metrics(stressed)
            pair_stress[f"cost_{multiplier}x"] = result

            stress_rows.append({
                "pair": pair,
                "test": f"cost_{multiplier}x",
                **result,
            })

        delayed = simulate(
            frame, pair_candidates, pair,
            args.spread_pips, args.slippage_pips,
            args.commission_pips,
            cost_multiplier=1.0,
            entry_delay=1,
        )

        delay_metrics = metrics(delayed)
        pair_stress["one_bar_entry_delay"] = delay_metrics

        stress_rows.append({
            "pair": pair,
            "test": "one_bar_entry_delay",
            **delay_metrics,
        })

        base = pair_stress["cost_1.0x"]
        double = pair_stress["cost_2.0x"]

        eligible = (
            double["trades"] >= args.min_oos_trades
            and double["average_r"] is not None
            and double["average_r"] > 0
            and double["profit_factor"] is not None
            and double["profit_factor"] > 1.05
        )

        robust_score = (
            min(base["average_r"], double["average_r"])
            if eligible else None
        )

        pair_rows.append({
            "pair": pair,
            "eligible_for_five_pair_pool": bool(eligible),
            "robust_score": robust_score,
            "oos_trades": base["trades"],
            "oos_win_rate": base["win_rate"],
            "oos_average_r": base["average_r"],
            "oos_profit_factor": base["profit_factor"],
            "double_cost_average_r": double["average_r"],
            "double_cost_profit_factor": double["profit_factor"],
            "delayed_entry_average_r": delay_metrics["average_r"],
        })

    stress_df = pd.DataFrame(stress_rows)
    ranking = pd.DataFrame(pair_rows)

    if not ranking.empty:
        ranking = ranking.sort_values(
            ["eligible_for_five_pair_pool", "robust_score"],
            ascending=[False, False],
            na_position="last",
        )

    selected = ranking[
        ranking.eligible_for_five_pair_pool
    ].head(5) if not ranking.empty else pd.DataFrame()

    stress_df.to_csv(report_dir / "stress_tests.csv", index=False)
    ranking.to_csv(report_dir / "pair_ranking.csv", index=False)
    selected.to_csv(report_dir / "selected_five_pairs.csv", index=False)

    monte_carlo_result = monte_carlo(test)

    summary = {
        "system": "QuantForge Integrated Strategy Lab",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "data_directory": str(Path(args.data_dir).resolve()),
        "timeframe": args.timeframe,
        "training_test_cutoff_utc": str(cutoff),
        "pairs_tested": list(frames.keys()),
        "engine_inventory": engine_inventory,
        "hard_coded_rule_oos": rule_metrics,
        "ml_status": ml_status,
        "ml_threshold": args.ml_threshold,
        "ml_assisted_oos": ml_metrics,
        "section7_full_trade_evaluation": section7_metrics,
        "monte_carlo_oos": monte_carlo_result,
        "selected_five_pairs": (
            selected.pair.tolist() if not selected.empty else []
        ),
        "selection_warning": (
            "Pairs are eligible only if they pass the minimum trade count, "
            "positive average R and profit-factor requirements at double "
            "the assumed trading costs. This is historical screening, "
            "not proof of future profitability."
        ),
        "cost_assumptions": {
            "spread_pips": args.spread_pips,
            "slippage_pips_per_side": args.slippage_pips,
            "commission_pips_round_trip": args.commission_pips,
        },
        "source_and_parameter_notes": [
            "CISD, sweep, swing and FVG observations are taken from the existing PD-array engine.",
            "Price-delivery features are taken from the existing price-delivery engine.",
            "Currency strength is calculated from trailing data through Section 6.",
            "Premium/discount is evaluated through Section 8.",
            "A+ entry conditions are checked through Section 9.",
            "Trade-result statistics are evaluated through Section 7.",
            "The 0.15 daily-wick threshold, 0.60 displacement threshold, "
            "48-bar dealing range and 12-bar sweep window are implementation "
            "settings, not numerical rules claimed by the source documents.",
            "When stop and target are both touched in one candle, the stop is assumed first.",
            "The ML model is trained only on trades completed before the chronological test boundary.",
        ],
    }

    with open(report_dir / "summary.json", "w") as file:
        json.dump(summary, file, indent=2, default=str)

    print("\n" + "=" * 65)
    print("QUANTFORGE — INTEGRATED BACKTEST RESULTS")
    print("=" * 65)
    print("\nRULE-BASED OUT-OF-SAMPLE")
    print(json.dumps(rule_metrics, indent=2))
    print("\nMACHINE-LEARNING OUT-OF-SAMPLE")
    print("Status:", ml_status)
    print(json.dumps(ml_metrics, indent=2))
    print("\nMONTE CARLO DRAWDOWN TEST")
    print(json.dumps(monte_carlo_result, indent=2))
    print("\nPAIR RANKING")
    print(ranking.to_string(index=False))
    print("\nSELECTED PAIRS THAT PASSED THE CURRENT TESTS")
    print(selected.to_string(index=False))
    print("\nREPORTS SAVED TO:")
    print(report_dir)
    print("=" * 65)


if __name__ == "__main__":
    main()
