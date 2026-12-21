# QuantForge Source Model Specification v0.1

Created UTC: 2026-12-21T04:47:33.603992+00:00

## Governing principle

The source documents are the primary guides for model behaviour. QuantForge may challenge a source rule with evidence, but must not silently replace it. Every rule must retain its source, status, implementation version and validation evidence.

## Rule register

### PHASE-001 — Price phase cycle

**Category:** market_behaviour

Represent consolidation, expansion, retracement and reversal as distinct market behaviours and transitions. Preserve the source-defined sequences; do not force every move into a single trend label.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_PHASES_ALL, TT_PHASE_CONSOLIDATION, TT_PHASE_EXPANSION, TT_PHASE_RETRACEMENT

### BIAS-001 — Daily closure bias

**Category:** directional_bias

A close beyond the previous day's high or low supports continuation in that direction. A sweep that fails to close beyond the prior boundary can support a reversal interpretation.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_FRACTAL_PLAYBOOK, TT_TOP_DOWN

**Caveat:** The exact treatment of borderline closes and session boundaries needs formal specification.

### FRACTAL-001 — Top-down timeframe alignment

**Category:** timeframe_context

Higher timeframe establishes direction; intermediate timeframe confirms structure and CISD; lower timeframe refines execution. Require alignment rather than treating a lower-timeframe signal in isolation.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_FRACTAL_PLAYBOOK, TT_TOP_DOWN, TT_TIMEFRAME_ALIGNMENT

### SWING-001 — Candle numbering

**Category:** swing_structure

Represent Candle 1 as preceding the swing, Candle 2 as the swing candle, and Candle 3 as the following candle. Swing direction and closure type must be recorded separately.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_FRACTAL_PLAYBOOK, TT_CANDLE3

### CLOSE-001 — Candle 2 reversal closure

**Category:** confirmation

A candle sweeps the previous candle's high or low and closes back inside the previous candle's range. This is a potential reversal closure, not an automatic trade entry.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_FRACTAL_PLAYBOOK, TT_CANDLE3

**Caveat:** The full Candle 2 guide still needs extraction and reconciliation.

### CLOSE-002 — Candle 3 closure

**Category:** confirmation

When Candle 2 does not provide the required reversal closure, Candle 3 may confirm when it closes beyond the body of Candle 2 in the intended direction. The source also describes an equilibrium-based Candle 4 reaction.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_CANDLE3

**Caveat:** Do not infer a Candle 3 signal from body overlap alone; retain the source's sweep and context conditions.

### CISD-001 — Change in State of Delivery

**Category:** confirmation

CISD is based on price displacing and closing through the opening price of the opposing series of candles. Store the exact candle sequence and confirmation close.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_MSS_CISD, TT_IC_CISD

**Caveat:** CISD is distinct from MSS. CISD may appear earlier; MSS requires a structural swing break and close.

### SWING-002 — Protected swing confirmation

**Category:** risk_structure

A protected swing forms when price reaches an important level and then closes through the candle sequence that created the move into that level. The resulting swing becomes a structural invalidation reference.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_STOP_PROTECTED, TT_IC_CISD

**Caveat:** Exact buffer and order placement beyond the swing remain configurable and source-dependent.

### POI-001 — Point-of-interest search priority

**Category:** setup_context

From the protected swing toward the current range, search first for a Fair Value Gap, then a relevant swing high/low, then a CISD retest. A POI identifies where to watch; it does not itself authorize entry.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_POI

**Caveat:** This priority is specific to the referenced TTrades framework; do not generalize it to unrelated strategies.

### ENTRY-001 — A+ Fractal entry checklist

**Category:** entry

Require higher-timeframe Candle 2 closure, ideally at a POI; lower-timeframe CISD, ideally with displacement or a V-shape; a new protected swing/continuation in Candle 3; then enter with the stop at that protected swing.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_A_PLUS, TT_FRACTAL_PLAYBOOK

**Caveat:** The checklist is a specific setup variant, not a universal entry rule for every model.

### STOP-001 — Protected-swing stop

**Category:** risk

For bullish trades, the protected low is the structural invalidation reference; for bearish trades, the protected high is the reference. A stop must represent invalidation, not an arbitrary distance.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_STOP_PROTECTED, TT_A_PLUS

### STOP-002 — Body-based stop alternative

**Category:** risk

The source allows a swing candle body as an alternative to the wick in some circumstances, acknowledging the increased chance of being stopped before structural invalidation.

**Evidence status:** `source_explicit_with_tradeoff`

**Implementation status:** `not_implemented`

**Sources:** TT_STOP_PROTECTED

**Caveat:** Do not implement as an automatic stop-tightening rule. The separate 50-percent opposing-run rule needs its own full source review.

### TARGET-001 — Higher-timeframe liquidity targets

**Category:** targets

Bullish trades look toward relevant higher-timeframe highs; bearish trades look toward relevant higher-timeframe lows. Already-cleared levels should not remain active targets.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_TARGETS, TT_IRL_ERL

### TARGET-002 — Internal and external liquidity

**Category:** targets

Treat Fair Value Gaps as internal liquidity and swing highs/lows as external liquidity. A reaction and valid closure at internal liquidity can frame a move toward external liquidity.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_IRL_ERL

### TARGET-003 — Multiple target management

**Category:** trade_management

The Fractal Model supports short-term targets for partial profit-taking and higher-timeframe targets for runners.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_TARGETS

### TARGET-004 — Fibonacci projection method

**Category:** projections

Use the source-defined manipulation leg and Candle 2 change in state of delivery as the projection anchor. Keep Fibonacci projection levels separate from standard-deviation projections.

**Evidence status:** `source_explicit_but_incomplete`

**Implementation status:** `not_implemented`

**Sources:** TT_FIB

**Caveat:** Exact custom Fibonacci levels require visual inspection of the PDF page; do not invent or substitute levels.

### TARGET-005 — Standard-deviation projection method

**Category:** projections

Maintain a separate standard-deviation projection method using its own manipulation-leg anchors and source-defined projection zones.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_STDDEV, TT_STDDEV_AMD

**Caveat:** Preserve the source's -2/-2.5 reaction area and -4 expansion reference; verify exact anchor definitions during implementation.

### EXIT-001 — A+ checklist fixed-R variant

**Category:** trade_management

The A+ checklist describes a simple -1R loss / +2R win management variant, with 2R ideally reached before or in line with the higher-timeframe target.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_A_PLUS

**Caveat:** This is one explicit model variant, not a universal exit rule.

### EXIT-002 — Time-based expansion exit

**Category:** trade_management

When an expansion is developing, the higher-timeframe candle close can be used as a potential exit instead of automatically closing at a fixed 2R. Candle behaviour must still be monitored for reversal.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_TIME_EXIT

**Caveat:** The exit is conditional; it is not an instruction to hold every trade until candle close.

### EXIT-003 — SMT profit-taking

**Category:** trade_management

When the correlated, stronger asset reaches its target before the traded, weaker asset, that event can be used as an exit-timing signal to protect unrealised profit.

**Evidence status:** `source_explicit`

**Implementation status:** `not_implemented`

**Sources:** TT_SMT_EXIT

**Caveat:** Requires a defined and validated correlated-instrument mapping.

### ENTRY-002 — Expansion entry time and range filter

**Category:** entry_filter

Before entering an expansion, assess how much time remains in the higher-timeframe candle and how much of its range has already been consumed. Prefer entries near the higher-timeframe open after the wick has formed.

**Evidence status:** `source_explicit_but_partial`

**Implementation status:** `not_implemented`

**Sources:** TT_TIME_RANGE, TT_IC_CISD

### RISK-001 — Position sizing

**Category:** risk

Position sizing must be based on the selected risk amount and the actual structural stop distance, with instrument-specific contract and tick-value calculations.

**Evidence status:** `pending_source_extraction`

**Implementation status:** `not_implemented`

**Sources:** TT_POSITION_SIZE

**Caveat:** Do not implement numerical sizing assumptions until the position-sizing source has been extracted and checked.

### TEST-001 — Source-model backtesting

**Category:** validation

Backtests must evaluate the defined source model, preserve the entry/stop/target/exit logic, and distinguish in-sample from out-of-sample evidence.

**Evidence status:** `pending_source_extraction`

**Implementation status:** `not_implemented`

**Sources:** TT_BACKTEST

**Caveat:** Backtesting methodology document still needs extraction. Realistic spread, commission and slippage remain mandatory QuantForge engineering requirements.

## Important policy distinctions

- The fixed 2R checklist, time-based exits, liquidity targets, Fibonacci projections and standard-deviation projections are separate policies.
- Fibonacci and standard-deviation projection methods must never be merged into one formula.
- A point of interest is not an entry signal; confirmation is a separate event.
- A protected swing is a structural invalidation reference, not a generic fixed-distance stop.
- Future information such as next-state labels or forward outcomes must never enter live model features.

## Research still required

- Complete the remaining source-document extractions.
- Inspect image-based Fibonacci levels and other diagram-only rules.
- Extract position sizing and backtesting methodology.
- Reconcile any contradictory rules without silently choosing one.
- Add page/section-level citations to every rule before production implementation.
