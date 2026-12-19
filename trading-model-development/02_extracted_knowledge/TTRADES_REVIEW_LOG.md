# TTrades Knowledge-Base Review Log

**Last updated:** 2026-12-19  
**Source location:** Dropbox `/TTrades/TTRADES - KNOWLEDGE BASE`  
**Corpus inventory:** 111 PDF files confirmed  
**Review status:** The original eight-document deep review remains recorded below. A subsequent cross-library phase-evidence screening covered 109 of 111 PDFs; two oversized files could not be text-extracted. See [Phases of Price Cross-Library Review v0.1](PHASES_OF_PRICE_CROSS_LIBRARY_REVIEW_v0.1.md). The two inaccessible contents remain unreviewed.

## 1. Documents reviewed

### Market phases
1. *Phases of Price – Part 1: How to Identify and Trade Consolidations*
2. *Phases of Price – Part 2: How to Identify and Trade Expansion*
3. *Phases of Price – Part 3: How to Identify and Trade Retracements*
4. *Phases of Price – Putting it all Together*

### Fractal model and structure
5. *Understanding Candle 2 Closures in the Fractal Model*
6. *How to Trade Candle 3 in the Fractal Model*
7. *Using PSP to Confirm Swing Points (TTFM)*
8. *Protected Swings in Trading – Identify and Confirm*

The original PDFs remain in Dropbox. This repository records extracted research and project progress; it does not contain the full source corpus.

## 2. Consolidated findings

### Price phases
- **Expansion:** directional movement with relatively strong delivery and comparatively shallow pullbacks.
- **Retracement:** movement against the prevailing direction; may interact with a point of interest before continuation.
- **Consolidation:** price remains within a defined range. The reviewed material distinguishes continuation consolidations from reversal-context consolidations.
- **Reversal:** a change in directional delivery, potentially developing directly or after consolidation.

**Important modelling distinction:** continuation is not automatically a separate phase. It can describe the outcome of an expansion–retracement sequence or a range break.

### Fractal model
- Candle 2 reversal closure: price sweeps the prior candle's high/low and closes back inside its range.
- The reviewed material requires location/context at a higher-timeframe point of interest; a candle pattern alone is insufficient.
- Candle 3 is treated as a potential confirmation/continuation stage. The source distinguishes cases by Candle 2 wick size and strength of its move.
- PSP (Precision Swing Point) is presented as a difference in candle closures between correlated assets, not as price divergence. It is a confluence factor, not a standalone entry signal.
- Protected swings are described through two formation paths: liquidity sweep and FVG interaction followed by the required candle-series close. These should remain separate rule variants until tested.

## 3. Candidate rules extracted (not validated)

| ID | Candidate rule | Current status |
|---|---|---|
| R-001 | Candle 2 reversal requires a sweep and close back inside the previous candle range | Source-derived; needs formal parameters |
| R-002 | Candle 2 reversal must occur at a qualifying higher-timeframe POI | Source-derived; POI taxonomy needs formalisation |
| R-003 | Candle 3 may confirm continuation after a valid Candle 2 reversal | Source-derived; wick/strength conditions unresolved |
| R-004 | Protected swing forms through a qualifying sweep or FVG interaction and confirming close | Two variants retained; needs formalisation |
| R-005 | PSP is confluence within an already valid fractal setup, not a standalone trigger | Source-derived |
| R-006 | Lower-timeframe confirmation may be required before execution | Candidate; exact trigger and timeframe rules unresolved |

These are descriptions of what the reviewed TTrades material proposes. They are **not** proven profitable rules and have not yet passed backtesting.

## 4. Modelling cautions and unresolved items
- Define measurable thresholds for terms such as strong expansion, shallow retracement, large wick, and valid displacement.
- Specify how phase transitions are detected without using future candles.
- Define the exact POI hierarchy and the conditions under which each POI qualifies.
- Keep sweep-based and FVG-based protected swings distinct in the data labels.
- Separate source claims from our interpretation and from hypotheses requiring tests.
- Avoid merging different trading models into one universal strategy without evidence.

## 5. Next work
1. Continue reviewing and indexing the remaining source PDFs; do not treat the 111-file inventory as 111 completed reviews.
2. Build a formal phase-state and transition table with observable candle-based conditions.
3. Convert candidate rules into precise, testable definitions and identify required labels/parameters.
4. Test each rule independently on suitable historical data before combining rules into a strategy.

## 6. Evidence standard
Every extracted item should be tagged as one of:
- **FACT:** directly verifiable source content or data.
- **FINDING:** a conclusion supported by reviewed evidence.
- **THEORY:** an explanatory model that remains open to challenge.
- **HYPOTHESIS:** a proposition that requires testing.
- **CLAIM:** an assertion made by a source that has not yet been independently verified.

No win rate, profitability, or performance claim is implied by this review.


## 7. Cross-library phase screening — 2026-12-19

- Screened extracted text from 109 of the 111 PDFs for evidence about consolidation, expansion, retracement, reversal, and transitions.
- Added the dedicated cross-library report: `PHASES_OF_PRICE_CROSS_LIBRARY_REVIEW_v0.1.md`.
- Two PDFs were confirmed present in Dropbox but could not be extracted because they exceed the connected extraction service's 5 MiB limit:
  - `TTrades Fractal Model Indicator - Full Guide - TTrades.pdf` (27,025,819 bytes)
  - `Understanding20T-spot20TTrades20PDF.pdf` (6,047,674 bytes)
- This is a broad text-evidence screening, not a claim that every chart image has been visually interpreted or that any trading rule has been statistically validated.
