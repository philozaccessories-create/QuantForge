# QuantForge repository deduplication and archival plan

## Audit scope

Reviewed the live `main` branch commit history (31 unique commits, 2026-12-06 through 2026-12-31) and the recursive repository tree. The commit history is a linear development history; the duplicates are primarily parallel/superseded source-file generations, not duplicate commit objects.

## Proposed superseded source moves

The script `scripts/archive_superseded_versions.py` defaults to dry-run and moves files with `git mv` into `archive/superseded/`. Before moving, it checks tracked code and configuration files for active references to each candidate. Blocked files must not be moved until those references are resolved.

| Candidate | Preferred active version | Reason |
|---|---|---|
| `liquidity_dealing_range_engine_pre_hrlr_ob_fix.py` | `liquidity_dealing_range_engine.py` | Explicit pre-fix snapshot |
| `fvg_poi_engine_v01.py` | `fvg_poi_engine_v02.py` | Later POI implementation adds substantially more validation and lifecycle fields |
| `validate_fvg_output_v01.py` | `validate_fvg_output_v02.py` | Later validator checks expanded FVG schema |
| `behaviour_validation_engine_v01.py` | `behaviour_validation_engine_v02.py` | Later validation generation |
| `multi_timeframe_structure_engine_v01.py`, `v01_1.py`, `v02.py` | `multi_timeframe_structure_engine_v03.py` | v03 uses resolved canonical inputs and has the later multi-timeframe workflow |
| `protected_swing_engine_v01.py`, `v02.py`, `v03.py` | `protected_swing_engine_v04.py` | v04 has the later C2/C3, prior-POI, CISD sequencing and lifecycle implementation |
| `structure_hierarchy_engine_v01.py` | `structure_hierarchy_engine_v02.py` | Same pipeline generation, later corrected hierarchy implementation |
| `adaptive_risk_engine_v01.py` | `adaptive_risk_engine_v02.py` | Later policy/account-rule architecture |
| `section6_integrated_engine_v01.py` | `section6_integrated_engine_v02.py` | Later corrected integrated Section 6 implementation |

## Explicitly retained

- `fvg_lifecycle_engine_v01.py`: a separate lifecycle engine, not simply the v01 POI detector.
- `market_structure_engine.py`: currently used by the integrated confirmation engine.
- `src/quantforge/features/nested_swing_hierarchy.py`: the 2026-12-31 ST→IT→LT nested swing implementation; it is a different implementation and should be reconciled before replacing the root structure engine.
- `market_structure_confirmation_engine.py`, `quantforge_decision_pipeline_v2.py`, `quantforge_signal_engine_v1.py`: different integration roles; do not archive based on filenames alone.
- Timestamped reports, validation outputs and datasets: preserve as research evidence, even when later runs exist.

## Operating procedure

From the repository root:

```bash
python scripts/archive_superseded_versions.py
python scripts/archive_superseded_versions.py --apply
git status --short
```

The script refuses to move candidates referenced by other Python files. After a move, run the relevant self-tests and backtests before committing the archive operation. The move preserves Git history; it does not erase prior commits.
