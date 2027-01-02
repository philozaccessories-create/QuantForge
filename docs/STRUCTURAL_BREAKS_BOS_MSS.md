# QuantForge structural breaks: BOS and MSS

## Definitions

QuantForge treats a structural break as a **completed candle close** through a previously confirmed structural swing. A wick through a swing is not enough.

- **BOS (Break of Structure):** the close breaks the relevant swing in the direction of the established structure. It is continuation evidence.
- **MSS (Market Structure Shift):** the close breaks the opposing structural swing against the established direction. It is evidence that delivery/structure may have changed direction.
- **CISD (Change in State of Delivery):** remains a separate candle-delivery event. It is not renamed as MSS and is not inferred from a structural break.

Source provenance in the QuantForge concept registry: #3 (MSS versus CISD), #56 (Basic Market Structure), and #71 (Advanced Market Structure). The numerical event rules below are the current mechanical implementation and remain subject to chart/backtest validation.

## How the engine establishes the prior direction

Only swings confirmed by the time the break candle opens are eligible. The engine de-duplicates repeated ST/IT/LT representations of the same pivot and uses the latest two confirmed highs and lows:

| Latest two highs | Latest two lows | Structural state |
|---|---|---|
| Higher high | Higher low | Bullish |
| Lower high | Lower low | Bearish |
| Mixed, equal, or insufficient | Any | Transitioning / unknown |

This prevents a break from being labelled BOS or MSS when the preceding structure does not establish a coherent direction.

The source research also associates MSS with displacement. The current structural classifier records the close-through event but does not yet require a universal numerical displacement threshold: the source corpus does not establish one consistent MSS-specific formula. Displacement should therefore be measured and ablated as a separate confluence feature before it becomes a mandatory gate. The existing 1.0 ATR displacement setting in the liquidity engine is documented for order-block detection and is not silently reused as an MSS rule.

## Event classification

| Prior state | Broken swing | Close direction | Classification |
|---|---|---|---|
| Bullish | Latest confirmed swing high | Above | Bullish BOS |
| Bullish | Latest confirmed swing low | Below | Bearish MSS |
| Bearish | Latest confirmed swing low | Below | Bearish BOS |
| Bearish | Latest confirmed swing high | Above | Bullish MSS |
| Unknown | Either | Either | INITIAL_BREAK, not a quality pass |
| Transitioning / both sides broken | Both/unclear | Either | AMBIGUOUS, not a quality pass |

Each event stores its broken pivot, price, prior trend, new trend, event time and availability time. Availability is the break candle close, preventing the event from being used before confirmation.

## Signal-quality integration

The decision pipeline now applies this rule after the existing HTF closure and LTF CISD evidence:

1. A same-direction BOS is accepted as structural continuation corroboration.
2. A same-direction MSS is accepted only when the MSS has a preceding, same-direction CISD relationship inside the configured lookback.
3. An unlinked MSS, an initial break, an ambiguous break, or no qualifying structural event fails the structural quality filter.
4. This filter contributes to a research signal candidate only. It does not enable broker execution.

The MSS/CISD link is evaluated using event availability timestamps. A CISD must be available no later than the MSS confirmation close; the lookback is measured in the configured LTF bars.

## Implemented files

- `structure_break_engine.py`: canonical BOS/MSS/initial/ambiguous event classifier.
- `market_structure_confirmation_engine.py`: exposes `structural_events`, `bos`, and `mss` separately and links MSS to CISD.
- `quantforge_decision_pipeline_v2.py`: makes BOS or CISD-confirmed MSS an active signal-quality gate.
- `tests/test_structure_break_engine.py`: synthetic classification and availability tests.

## Validation status and limitations

The four synthetic tests are committed but have not been executed in a repository CI environment. The repository currently has no `.github/workflows/` workflow. Before treating the filter as validated, run the tests locally and then backtest the event classification across multiple pairs/timeframes with spread, slippage, and walk-forward/out-of-sample controls.

The current implementation uses the two most recent confirmed highs and lows from the existing root `market_structure_engine.py` to establish the structural state. The newer `src/quantforge/features/nested_swing_hierarchy.py` detector is present in the repository but is not yet the source of pivots for this integrated classifier; its confirmation timestamps need an explicit candle-close availability adapter before safe integration. It is intentionally not substituted without that validation.

The classifier is timeframe-agnostic, but the current decision pipeline applies it to H1 structure and links reversal MSS to M5 CISD. Mixed swing sequences do not produce BOS/MSS classifications. A future refinement can incorporate explicitly protected swing identity and the validated nested ST/IT/LT hierarchy without weakening the no-look-ahead requirement.
