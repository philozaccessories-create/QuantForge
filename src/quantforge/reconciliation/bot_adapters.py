from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from .canonical_model import ProtectedSwingRecord, ProtectedSwingStatus
from .reconciled_pipeline import EngineAdapters

QUARANTINED_PAIRS: frozenset[str] = frozenset({"USDJPY"})


@dataclass(frozen=True)
class BotGuardConfig:
    poi_proximity_min_pips: float = 10.0
    poi_proximity_max_pips: float = 20.0
    post_news_risk_cap_r: float = 0.50
    allow_mt5_execution: bool = False  # Signal + paper-ledger only


def pip_size_for_instrument(instrument: str) -> float:
    return 0.01 if instrument.upper().endswith("JPY") else 0.0001


def check_pair_and_poi_guards(
    *,
    instrument: str,
    spot_price: float,
    poi_mid_price: float,
    in_red_folder_pause: bool,
    in_post_news_window: bool,
    base_risk_r: float,
    guard: BotGuardConfig = BotGuardConfig(),
) -> tuple[bool, str, float]:
    pair = instrument.upper()
    if pair in QUARANTINED_PAIRS:
        return (False, f"QUARANTINED_PAIR:{pair}", 0.0)
    if in_red_folder_pause:
        return (False, "FOREX_FACTORY_RED_FOLDER_PAUSE", 0.0)

    pip = pip_size_for_instrument(pair)
    dist_pips = abs(spot_price - poi_mid_price) / pip
    if not (guard.poi_proximity_min_pips <= dist_pips <= guard.poi_proximity_max_pips):
        return (False, f"POI_PROXIMITY_OUT_OF_BAND:{dist_pips:.1f}_PIPS", 0.0)

    effective_risk_r = (
        min(base_risk_r, guard.post_news_risk_cap_r) if in_post_news_window else base_risk_r
    )
    return (True, "OK", effective_risk_r)


def compute_confidence_score(
    *,
    bias_aligned: bool,
    poi_matched: bool,
    protected_swing_ready: bool,
    timing_early: bool,
    adr_ok: bool,
    smt_confirmed: bool = False,
) -> float:
    score = 0.0
    score += 0.25 if bias_aligned else 0.0
    score += 0.25 if poi_matched else 0.0
    score += 0.20 if protected_swing_ready else 0.0
    score += 0.15 if timing_early else 0.0
    score += 0.10 if adr_ok else 0.0
    score += 0.05 if smt_confirmed else 0.0
    return round(score, 4)


def normalize_paper_ledger_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        for col in ("status", "exit_time_est", "route", "reason"):
            val = item.get(col)
            item[col] = "" if val is None else str(val)
        normalized.append(item)
    return normalized


def build_quantforge_adapters(
    *,
    process_file_fn: Any,
    evaluate_section9_fn: Any,
    build_trade_plan_fn: Any,
    default_available_at: datetime,
) -> EngineAdapters:
    def _protected_swing_adapter(payload: object) -> list[ProtectedSwingRecord]:
        raw = process_file_fn(payload)
        if not isinstance(raw, list):
            return []
        records: list[ProtectedSwingRecord] = []
        for idx, entry in enumerate(raw):
            if isinstance(entry, ProtectedSwingRecord):
                records.append(entry)
            elif isinstance(entry, dict):
                records.append(
                    ProtectedSwingRecord(
                        swing_id=str(entry.get("swing_id", f"ps_{idx}")),
                        direction=str(entry.get("direction", "BULLISH")).upper(),
                        invalidation_price=float(entry["invalidation_price"]),
                        origin_method=str(entry.get("origin_method", "FVG_REACTION")),
                        poi_id=entry.get("poi_id"),
                        cisd_confirmed_at=entry.get("cisd_confirmed_at"),
                        available_at=entry.get("available_at", default_available_at),
                        status=ProtectedSwingStatus(str(entry.get("status", "PROTECTED"))),
                    )
                )
        return records

    def _section9_adapter(snapshot: dict[str, object]) -> dict[str, object]:
        out = evaluate_section9_fn(snapshot)
        if isinstance(out, dict):
            return out
        return {"authorized": bool(getattr(out, "authorized", False)), "reason": "section9_object"}

    def _section7_adapter(payload: dict[str, object]) -> dict[str, object]:
        out = build_trade_plan_fn(payload)
        if isinstance(out, dict):
            return out
        return {"rr": float(getattr(out, "rr", 0.0))}

    return EngineAdapters(
        protected_swing_fn=_protected_swing_adapter,
        section9_fn=_section9_adapter,
        section7_fn=_section7_adapter,
    )
