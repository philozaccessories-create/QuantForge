# Structure engine deprecation register

Status: migration in progress
Canonical implementation: `src/quantforge/features/swing_hierarchy_engine_v03.py`

## Canonical — use for all new swing hierarchy work

- `swing_hierarchy_engine_v03.py`: authoritative BASE → ST → IT → LT detector and confirmation contract.

## Deprecated — do not use for new swing calculations

| Component | Status | Replacement / treatment |
|---|---|---|
| `structure_hierarchy_engine_v02.py` | DEPRECATED COMPATIBILITY ENTRY POINT | Delegates batch processing to the canonical v0.3 engine. Retained so existing scripts do not immediately break. |
| `nested_swing_hierarchy.py` | DEPRECATED COMPATIBILITY FACADE | Delegates to the canonical v0.3 engine. Legacy reversal thresholds and custom flank spans are rejected. |
| `market_structure_engine.py` | DEPRECATED LEGACY ENGINE | Existing callers may still import it, but its build function emits a DeprecationWarning. Migrate callers to the canonical engine. |
| `multi_timeframe_structure_engine_v03.py::detect_structure` | DEPRECATED DETECTOR | Emits a DeprecationWarning. Its resampling/alignment code is not automatically deprecated, but its local swing detector must not define structure. |

## Still active / not deprecated

- `structure_primitives_engine_v01.py`: retained as the current base-pivot feature producer and upstream data job. Its output is consumed by the v0.2 compatibility batch entry point, which now delegates hierarchy classification to v0.3.
- Multi-timeframe resampling and alignment utilities: retained for migration, but must consume canonical swing events rather than independently re-detect swings.

## Migration rule

Do not delete deprecated files yet. First migrate and test every caller, then remove compatibility wrappers in a separate cleanup change. A deprecation marker is not proof that all callers have stopped using a component. Search imports and run the full structure, daily-bias, protected-swing and decision-pipeline tests before removal.

## Runtime contract

Canonical events preserve pivot time/price separately from confirmation time. Downstream consumers must use only events whose confirmation index/time is at or before the decision time. Do not treat a pivot's historical location as the time it became knowable.
