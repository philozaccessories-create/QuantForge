from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from cisd_core import find_cisd  # noqa: E402


PANDAS_RULE_MAP: dict[str, str] = {
    "1m": "1min",
    "3m": "3min",
    "5m": "5min",
    "15m": "15min",
    "30m": "30min",
    "1h": "1h",
    "4h": "4h",
    "1D": "1D",
    "1W": "W-MON",
}


@dataclass(frozen=True)
class CascadeProfile:
    name: str
    bias_tf: str
    mid_tf: str
    entry_tf: str
    max_hold_bars: int
    min_rr: float = 2.0
    require_mid_cisd: bool = False
    cisd_min_series: int = 1
    cisd_max_series: int = 20


PROFILES: dict[str, CascadeProfile] = {
    "position": CascadeProfile(
        name="position",
        bias_tf="1M",
        mid_tf="1W",
        entry_tf="1D",
        max_hold_bars=60,
        min_rr=2.0,
        require_mid_cisd=False,
    ),
    "swing": CascadeProfile(
        name="swing",
        bias_tf="1W",
        mid_tf="1D",
        entry_tf="4h",
        max_hold_bars=120,
        min_rr=2.0,
        require_mid_cisd=False,
    ),
    "expansion_intraday": CascadeProfile(
        name="expansion_intraday",
        bias_tf="1D",
        mid_tf="4h",
        entry_tf="15m",
        max_hold_bars=192,
        min_rr=2.0,
        require_mid_cisd=False,
    ),
    "standard_intraday": CascadeProfile(
        name="standard_intraday",
        bias_tf="1D",
        mid_tf="1h",
        entry_tf="5m",
        max_hold_bars=288,
        min_rr=2.0,
        require_mid_cisd=False,
    ),
    "scalp": CascadeProfile(
        name="scalp",
        bias_tf="1h",
        mid_tf="15m",
        entry_tf="1m",
        max_hold_bars=240,
        min_rr=2.0,
        require_mid_cisd=False,
    ),
}


@dataclass
class CascadeBundle:
    symbol: str
    profile: CascadeProfile
    source_tf: str
    bias_df: pd.DataFrame
    mid_df: pd.DataFrame
    entry_df: pd.DataFrame
    bias_cisd: list[dict[str, Any]]
    mid_cisd: list[dict[str, Any]]
    entry_cisd: list[dict[str, Any]]


def normalize_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if not isinstance(out.index, pd.DatetimeIndex):
        for col in ("timestamp_utc", "timestamp", "time", "datetime", "date"):
            if col in out.columns:
                out[col] = pd.to_datetime(out[col], utc=True, errors="coerce")
                out = out.dropna(subset=[col]).set_index(col)
                break
    if not isinstance(out.index, pd.DatetimeIndex):
        raise ValueError("DataFrame must have a DatetimeIndex or a recognizable timestamp column.")

    out.index = out.index.tz_localize("UTC") if out.index.tz is None else out.index.tz_convert("UTC")
    rename_map = {
        c: c.lower()
        for c in out.columns
        if c.lower() in {"open", "high", "low", "close", "volume", "tick_volume", "spread"}
    }
    out = out.rename(columns=rename_map)
    if "volume" not in out.columns and "tick_volume" in out.columns:
        out["volume"] = out["tick_volume"]

    required = ["open", "high", "low", "close"]
    missing = [c for c in required if c not in out.columns]
    if missing:
        raise ValueError(f"Missing required OHLC columns: {missing}")

    out = out[~out.index.duplicated(keep="last")].sort_index()
    return out.dropna(subset=required)


def resample_tf(df: pd.DataFrame, tf: str) -> pd.DataFrame:
    if tf not in PANDAS_RULE_MAP:
        raise ValueError(f"Unsupported timeframe '{tf}'. Valid: {sorted(PANDAS_RULE_MAP)}")
    rule = PANDAS_RULE_MAP[tf]
    agg: dict[str, str] = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }
    if "volume" in df.columns:
        agg["volume"] = "sum"
    if "spread" in df.columns:
        agg["spread"] = "mean"

    out = (
        df.resample(rule, label="left", closed="left")
        .agg(agg)
        .dropna(subset=["open", "high", "low", "close"])
    )
    return out


def infer_source_tf(df: pd.DataFrame) -> str:
    if len(df) < 2:
        return "5m"
    median_sec = float(df.index.to_series().diff().dt.total_seconds().dropna().median())
    if median_sec <= 90:
        return "1m"
    if median_sec <= 420:
        return "5m"
    if median_sec <= 1200:
        return "15m"
    if median_sec <= 5400:
        return "1h"
    return "1D"


def validate_profile_against_source(profile: CascadeProfile, source_tf: str) -> None:
    if profile.entry_tf == "1m" and source_tf != "1m":
        raise ValueError(
            f"Profile '{profile.name}' requires 1m source bars for entry_tf='1m', got '{source_tf}'."
        )


def build_cascade_bundle(
    df: pd.DataFrame,
    profile_name: str = "standard_intraday",
    symbol: str = "UNKNOWN",
) -> CascadeBundle:
    if profile_name not in PROFILES:
        raise ValueError(f"Unknown profile '{profile_name}'. Valid: {sorted(PROFILES)}")

    profile = PROFILES[profile_name]
    clean = normalize_ohlcv(df)
    source_tf = infer_source_tf(clean)
    validate_profile_against_source(profile, source_tf)

    bias_df = clean if source_tf == profile.bias_tf else resample_tf(clean, profile.bias_tf)
    mid_df = clean if source_tf == profile.mid_tf else resample_tf(clean, profile.mid_tf)
    entry_df = clean if source_tf == profile.entry_tf else resample_tf(clean, profile.entry_tf)

    kwargs = {"min_series": profile.cisd_min_series, "max_series": profile.cisd_max_series}
    return CascadeBundle(
        symbol=symbol.upper(),
        profile=profile,
        source_tf=source_tf,
        bias_df=bias_df,
        mid_df=mid_df,
        entry_df=entry_df,
        bias_cisd=find_cisd(bias_df, **kwargs),
        mid_cisd=find_cisd(mid_df, **kwargs),
        entry_cisd=find_cisd(entry_df, **kwargs),
    )


def load_cascade_bundle(
    parquet_path: str | Path,
    profile_name: str = "standard_intraday",
    symbol: str | None = None,
) -> CascadeBundle:
    path = Path(parquet_path).expanduser()
    sym = symbol or path.stem.replace("_M1", "")
    df = pd.read_parquet(path)
    return build_cascade_bundle(df, profile_name=profile_name, symbol=sym)


def closed_slice_asof(df, ts, tf: str):
    """Return rows whose candle close time (index + offset) is <= ts."""
    if df is None or getattr(df, "empty", True):
        return df
    offset = pd.tseries.frequencies.to_offset(tf)
    return df.loc[df.index + offset <= ts]
