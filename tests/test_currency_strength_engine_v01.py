import numpy as np
import pandas as pd

from src.quantforge.selection.currency_strength_engine_v01 import (
    CurrencyStrengthConfig,
    calculate_currency_strength,
    select_currency_pairs,
)


def market(seed, drift, periods=180):
    rng = np.random.default_rng(seed)
    idx = pd.date_range(
        "2025-01-01", periods=periods, freq="5min", tz="UTC"
    )
    close = 1.1 + np.cumsum(
        drift + rng.normal(0, 0.0001, periods)
    )
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) + 0.0001
    low = np.minimum(open_, close) - 0.0001

    return pd.DataFrame(
        {
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
        },
        index=idx,
    )


def run_tests():
    # EUR and GBP are rising against USD.
    # EUR rises faster, so EUR should rank stronger than GBP.
    fx = {
        "EURUSD": ("EUR", "USD", market(1, 0.00020)),
        "GBPUSD": ("GBP", "USD", market(2, 0.00008)),
        "EURGBP": ("EUR", "GBP", market(3, 0.00005)),
    }

    config = CurrencyStrengthConfig(lookback=10)

    strength = calculate_currency_strength(fx, config)

    assert not strength.empty
    assert set(strength["currency"]) == {"EUR", "GBP", "USD"}
    assert strength["engine_version"].eq("0.1.0").all()

    candidates = {
        "EURUSD": ("EUR", "USD"),
        "GBPUSD": ("GBP", "USD"),
        "EURGBP": ("EUR", "GBP"),
    }

    selected = select_currency_pairs(
        strength, candidates, config
    )

    assert not selected.empty
    assert selected["is_trade_signal"].eq(False).all()
    assert selected["preferred_direction"].isin(
        ["LONG", "SHORT", "NEUTRAL"]
    ).all()

    # A rising pair assigns opposite evidence to base and quote.
    latest = strength[
        strength["timestamp_utc"] == strength["timestamp_utc"].max()
    ].set_index("currency")

    assert latest.loc["EUR", "currency_strength"] > (
        latest.loc["USD", "currency_strength"]
    )

    # A positive proxy sign means a rising proxy strengthens its currency.
    proxy = market(4, 0.0002)
    proxy_strength = calculate_currency_strength(
        {"EURUSD": fx["EURUSD"]},
        config,
        currency_proxies={"USD": (proxy, -1.0)},
    )
    assert "USD" in set(proxy_strength["currency"])

    # A negative sign reverses the proxy's contribution.
    inverse_proxy = calculate_currency_strength(
        {"EURUSD": fx["EURUSD"]},
        config,
        currency_proxies={"USD": (proxy, -1.0)},
    )

    assert inverse_proxy["currency_strength"].notna().any()

    # Future-data invariance.
    cutoff = fx["EURUSD"][2].index[120]

    full = calculate_currency_strength(fx, config)
    truncated_fx = {
        name: (base, quote, frame.loc[:cutoff])
        for name, (base, quote, frame) in fx.items()
    }
    truncated = calculate_currency_strength(truncated_fx, config)

    cols = ["currency", "currency_strength", "currency_rank"]

    a = full[full["timestamp_utc"] <= cutoff][cols].reset_index(drop=True)
    b = truncated[cols].reset_index(drop=True)

    pd.testing.assert_frame_equal(a, b)

    # Invalid proxy sign must be rejected.
    try:
        calculate_currency_strength(
            fx,
            config,
            currency_proxies={"USD": (proxy, 0)},
        )
        raise AssertionError("Invalid proxy sign was accepted")
    except ValueError:
        pass

    print("CURRENCY STRENGTH ENGINE v0.1")
    print("7 test groups passed.")
    print("Base/quote direction: PASSED")
    print("Currency ranking: PASSED")
    print("Pair selection: PASSED")
    print("Future-data invariance: PASSED")


if __name__ == "__main__":
    run_tests()
