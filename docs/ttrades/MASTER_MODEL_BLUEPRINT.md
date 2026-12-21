# QuantForge - TTrades Integrated Model

## Core principle
The market is not assumed to move in one direction or one phase.
The model must recognise reversals, continuations, consolidation,
expansion, retracement, manipulation, distribution and failed setups.

## 1. Market context
- Higher timeframe market structure
- Relevant swing highs and lows
- Protected swings
- Internal and external liquidity
- Dealing ranges
- Premium, discount and equilibrium
- Market phases
- Accumulation, manipulation and distribution (PO3/AMD)
- Daily and intraday profiles
- Timeframe alignment

## 2. Setup families
- Reversal
- Candle 2 reversal
- Candle 3 continuation
- Candle 4 continuation
- Trend continuation
- Order block continuation
- Breaker block continuation
- FVG continuation
- IFVG continuation
- Consolidation manipulation and reversal
- Confirmed breakout and retest
- Failed breakout / failure to manipulate

## 3. Entry confirmation
- CISD
- Intracandle CISD
- Higher timeframe candle closure
- Lower timeframe structural confirmation
- Protected swing formation
- FVG / IFVG reaction
- Order block / breaker block reaction
- SMT divergence
- Relative strength and weakness

## 4. Targets
- External liquidity
- Higher timeframe swing highs/lows
- Previous day/week highs/lows
- Fibonacci projections
- Standard deviation projections
- ADR context
- Multiple targets and partial exits

## 5. Important distinctions
- Reversal and continuation are different setup families.
- Traditional premium/discount positioning is not identical to
  expansion-phase equilibrium logic.
- SMT is confluence, not a standalone entry.
- PO3 is a market-phase framework, not a requirement that every
  trade must display a textbook AMD sequence.
- An FVG alone is not an entry.
- A CISD alone does not guarantee a reversal.
- A sweep does not automatically mean price must reverse.
- A failed setup may transition into another valid market condition.

## 6. Engineering rules
- No technical indicators.
- No future-data leakage.
- No look-ahead bias.
- Preserve UTC timestamps.
- Preserve source provenance for every rule.
- Separate source-verified rules from operational hypotheses.
- Keep all strategy families independently testable.
- Include realistic spread, commission and slippage in backtests.
- Never enable live execution based only on prototype results.

## 7. Source review
The authoritative source is:
Dropbox/TTrades/TTRADES - KNOWLEDGE BASE

The folder contains 111 files.
A complete source-by-source review and conflict register is required.
Do not claim a concept is fully implemented merely because a related
feature or calculation exists elsewhere in QuantForge.
