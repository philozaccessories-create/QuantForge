# TTrades Knowledge Base — Master Concept Index v0.1

**Date:** 2026-12-19  
**Source folder:** Dropbox `/TTrades/TTRADES - KNOWLEDGE BASE`  
**Inventory:** 111 PDFs  
**Text extraction:** 109 PDFs successfully extracted and screened; 2 oversized PDFs remain unextracted.  
**Purpose:** Organise source knowledge into a coherent research library for QuantForge. This is not an endorsement of every source claim and not a validated trading strategy.

## 1. How to use this document

This index organises the TTrades material by concept and by the job each concept performs. It is deliberately not a strategy checklist. The same concept may appear in several source documents, but it should be defined once in the knowledge library and only become an implementation rule after its definition is clear.

Evidence labels:
- **SOURCE DEFINITION:** a definition or procedure stated by TTrades.
- **CROSS-SOURCE SUPPORT:** the same idea appears in multiple documents.
- **SOURCE-SPECIFIC MODEL:** useful in a particular TTrades framework, but not a universal market law.
- **OPEN QUESTION:** definitions or rules vary and need reconciliation.
- **TEST REQUIRED:** must be measured before adoption.

## 2. Core architecture: separate five layers

| Layer | What it answers | Examples |
|---|---|---|
| Market state | What is price doing now on this timeframe? | Consolidation, expansion, retracement, reversal |
| Price event | What happened? | Sweep, manipulation, displacement, breakout, failed breakout |
| Confirmation | What proves the interpretation is becoming valid? | Candle closures, CISD, MSS, protected swing, PSP, SMT |
| Context | Where, when, and in what larger environment? | HTF bias, POI, IRL/ERL, EQ, ADR, session/weekly profile |
| Execution & risk | How is the idea traded and managed? | Entry, stop, target, position size, trailing, time exit |

**Design rule:** do not let a price event, a confirmation signal, or a location masquerade as a market phase. A liquidity sweep is not itself a reversal; an FVG is not a phase; CISD is not a market-state label.

## 3. Market states and transitions

### 3.1 Consolidation
**Source definition:** price remains internal between a defined high and low for a period, without taking either boundary. It often follows a large-range move or occurs at a higher-timeframe level.

Source distinctions:
- Continuation consolidation: forms mid-trend before the higher-timeframe objective has been reached.
- Reversal-context consolidation: forms near/after a higher-timeframe objective and may precede a reversal.
- Broadening formation: repeated excursions beyond both sides of a range that fail to hold, progressively widening the range.

Candidate observations:
- Range boundaries and duration.
- Candle overlap / declining directional efficiency.
- Repeated boundary sweeps and closes back inside.
- Whether the parent trend objective remains open.
- Whether the market accepts outside the range.

**Do not assume:** every pause is a valid consolidation, or every sweep from a range reverses.

### 3.2 Expansion
**Source definition:** one-sided directional movement, generally with large-range candles and shallow counter-moves.

Recurring observations:
- Large body relative to total candle range.
- Close near the directional extreme.
- Small opposing wick / shallow opposing run.
- Displacement and aligned protected swings.
- Progress toward a known higher-timeframe liquidity objective.

Expansion can follow a consolidation breakout or the end of a retracement. It can also be the first visible leg after a reversal.

**Do not assume:** one large candle proves an expansion state or guarantees continuation. Time elapsed, wick size, available range, and objective completion matter.

### 3.3 Retracement
**Source definition:** a slower, shallower move against the parent directional leg, often after expansion and often toward an FVG or other point of interest.

Recurring observations:
- Counter-directional movement relative to a named parent leg.
- Parent protected swing remains intact.
- Price may revisit FVG, order block, EQ, OTE, or internal liquidity.
- A confirmed protected swing / closure may mark the end of the retracement and resumption of expansion.

**Timeframe-relative rule:** a move can be a retracement on the daily chart and an expansion or consolidation on the 5-minute chart. Store state independently for each timeframe and link child states to parent legs.

**Do not assume:** every retracement reaches a POI or ends with continuation. Some expansions skip retracements; deep pullbacks can become reversals.

### 3.4 Reversal
**Part 4 source framing:** reversal occurs when expansion in one direction is met by expansion in the opposite direction.

Supporting signatures:
- A relevant prior high/low or other meaningful higher-timeframe level.
- Liquidity sweep / rejection.
- Strong opposing displacement or V-shaped response.
- Close through the opposing candle series (CISD) and/or structural shift.
- A protected swing that establishes a new directional boundary.

**Do not assume:** a wick, sweep, or lower-timeframe CISD alone confirms a higher-timeframe reversal.

### 3.5 Candidate state-transition map

| From | Event / evidence | Possible next state |
|---|---|---|
| Consolidation | Sweep and rejection back inside, then confirmed shift | Reversal candidate → expansion |
| Consolidation | Close beyond boundary, acceptance and displacement | Expansion |
| Expansion | Counter-directional pullback with parent swing intact | Retracement |
| Retracement | Reaction at POI and confirmed resumption | Expansion |
| Expansion | Strong opposing expansion plus structural confirmation | Reversal |
| Any | Conflicting or insufficient evidence | Transition / unknown |

Keep an explicit **transition / unknown** state. A forced four-way classification will create false certainty.

## 4. Market structure and swing hierarchy

### 4.1 Swing structure
The library describes:
- Basic swing highs/lows.
- Short-term highs/lows.
- Intermediate-term highs/lows, built from multiple short-term swings.
- Long-term highs/lows anchored to higher-timeframe reactions.

Basic trend descriptions:
- Bullish structure: higher highs and higher lows.
- Bearish structure: lower lows and lower highs.

A lower-timeframe structure break can be only a retracement inside a higher-timeframe trend. The engine must preserve timeframe and parent-swing relationships.

### 4.2 Protected swings
A protected swing is a high/low expected to hold if the current directional delivery continues.

Two distinct formation methods must remain separate:
1. **Sweep-based:** price sweeps a short-term low/high, then closes through the opposing candle series responsible for forming that swing.
2. **FVG-based:** price trades into an FVG, then closes through the relevant opposing candle series that formed the high/low.

Use the protected swing as:
- Structural evidence for continuation.
- An invalidation boundary.
- A reference for stop placement and trailing.

Anticipation is not confirmation. The close through the correct candle series is the confirmation described by the source.

### 4.3 Failure swings
Failure swings describe swing structures that leave an earlier high/low unswept. In the source's HRLR/LRLR framework, they may represent low-resistance liquidity targets. Another source describes a failed reversal when price retraces deeply into the original reversal area without taking out its extreme. These are related but distinct uses; do not merge them without a formal definition.

## 5. Liquidity, ranges and objectives

### 5.1 Internal and external range liquidity
The TTrades material explicitly maps:
- **IRL:** Fair Value Gaps within a range.
- **ERL:** Swing highs and swing lows outside/at the range extremes.

A recurring narrative is ERL → IRL → ERL: price reaches external liquidity, retraces into internal liquidity, then may seek the opposite external liquidity. This is a source framework, not a guaranteed sequence.

### 5.2 Buy-side / sell-side liquidity
- Buy-side liquidity generally rests above highs.
- Sell-side liquidity generally rests below lows.
- PDH/PDL, prior week highs/lows, session highs/lows, equal highs/lows and swing points can act as objectives.

### 5.3 HRLR and LRLR
The source's distinction:
- **LRLR:** failure-swing liquidity left available as a potential target.
- **HRLR:** liquidity already swept, which can be used as a protective/invalidation reference in that model.

Source-specific use: target LRLR; use HRLR for stops/invalidation. Validate the mapping against the exact instrument and setup before coding.

### 5.4 Range and dealing-range concepts
A dealing range is defined between the swing point being traded away from and the higher-timeframe swing that created it. The range can be split into:
- Premium: upper half.
- Discount: lower half.
- Equilibrium (EQ): 50% midpoint.

Multiple dealing ranges can overlap across timeframes. The model must record which range defines each EQ/premium/discount value; a generic “EQ” label without range identity is ambiguous.

## 6. Points of interest and price-delivery arrays

The source library includes:
- Fair Value Gap (FVG).
- Inversion Fair Value Gap (IFVG).
- Order Block (OB).
- Breaker Block.
- Mitigation Block.
- Propulsion Block.
- Optimal Trade Entry (OTE).
- CISD retest / opposing candle series.

### 6.1 Fair Value Gap
A three-candle imbalance where Candle 1's wick does not overlap Candle 3's wick, with directional displacement associated with the middle candle. A gap is a location to monitor, not a guaranteed reaction or entry.

### 6.2 Inversion FVG
An FVG is invalidated when price closes decisively through it; the gap may then flip its role (resistance to support or support to resistance). Some sources use the midpoint / consequent encroachment for retest refinement.

Avoid treating every inversion as a setup. The sources warn against weak displacement, overlapping gaps that are not closed through decisively, and sideways consolidation.

### 6.3 Order blocks
The source descriptions vary slightly, but broadly describe the last opposing candle or candle series before a displacement move / structure shift. The source also stresses higher-timeframe location and mean-threshold respect. A lower-timeframe opposing candle alone is not automatically a valid OB.

### 6.4 Breaker blocks
A failed structure zone that is later respected after a structural shift. The source gives bullish and bearish swing sequences and distinguishes breaker blocks from ordinary order blocks. Overlap with an FVG is described as a Unicorn setup.

### 6.5 Propulsion and mitigation blocks
Propulsion block: an order block formed directly off another order block, with a retracement into the original block and a new opposing candle/displacement sequence. The opening price and mean threshold are described as important.
Mitigation blocks appear in the corpus but require a more exact, reconciled definition before implementation.

### 6.6 OTE
The OTE zone is described around the 62%–79% retracement, with 70.5% emphasised in one guide. It should be treated as a range-location tool and only combined with structure / other POIs; the Fibonacci level alone is not confirmation.

### 6.7 Source-specific POI priority
One newer TTrades framework specifies:
1. FVG first.
2. If absent, the first relevant swing high/low between protected swing and current range.
3. If neither exists, CISD retest.

Other TTrades guides use OBs, breakers, OTE and additional arrays. Therefore the three-level order is a **specific POI-selection framework**, not a universal rule that invalidates every other array.

## 7. Confirmation and confluence

### 7.1 CISD
The basic CISD description is a close through the opening price of the opposing candle series:
- Bullish-to-bearish: close below the opening price of the relevant up-close series.
- Bearish-to-bullish: close above the opening price of the relevant down-close series.

Later material applies CISD to the full relevant series, not merely an arbitrary single candle. It is used to confirm a delivery shift, validate a swing, and create a protected swing.

**Critical qualifier:** some sources explicitly say CISD alone is insufficient without a valid higher-timeframe Candle 2 / Candle 3 closure or relevant context.

### 7.2 MSS / BOS
Market Structure Shift (MSS) and Break of Structure (BOS) describe structural breaks, often accompanied by displacement. They are related to CISD but not interchangeable:
- CISD: close through the relevant opposing candle series / opening-price reference.
- MSS/BOS: structural break of a meaningful swing.

Implementation must define swing significance and whether a wick or close is required.

### 7.3 Candle 2 and Candle 3 closures
Recurring source logic:
- Reversal closure: sweep the prior candle high/low and close back inside its range.
- Continuation closure: take the prior candle high/low and close beyond it.
- Candle 3 closure: if Candle 2 did not create the required reversal, Candle 3 may close beyond Candle 2's body / relevant level and set up Candle 4.

These definitions have source variations. See §12.

### 7.4 PSP and SMT
- **PSP:** difference in candle colour/closure between correlated assets while their overall structure is similar.
- **SMT:** divergence in price structure between correlated assets (e.g., one makes a new high/low while the other does not).

Both are described as confluence, not standalone trade triggers. PSP and SMT are different features and must not share one label.

### 7.5 Ideal Formation
An Ideal Formation occurs when a Candle 2 or Candle 3 closure also creates a protected swing by closing through the opposing candle series. A simple closure without a protected swing is not an Ideal Formation.

## 8. Bias, session and weekly context

### 8.1 Higher-timeframe bias
The corpus repeatedly recommends top-down analysis:
- Higher timeframe: bias / directional narrative.
- Intermediate timeframe: structure and confirmation.
- Lower timeframe: execution.

Common pairings in the source include Daily → 1H → 5M; Weekly → Daily → 1H/4H; 4H → 15M; 1H → 5M; 15M → 1M. These are examples, not fixed laws.

### 8.2 Daily profiles
Source-specific daily profiles include:
- London reversal / New York continuation.
- New York manipulation.
- New York reversal.
- Seek and Destroy.
- Asia session execution.

These profiles describe recurring session templates. They should be modelled as conditional hypotheses, not assumed to occur every day.

### 8.3 Weekly profiles
The source set includes:
- Classic expansion week.
- TGIF: early-week swing, midweek expansion to a higher-timeframe objective, then Friday retracement.
- Thursday counter: early-week expansion followed by a Thursday counter-move and possible Friday continuation.
- Intraweek reversal: early-week expansion, midweek consolidation, then a later reversal and continuation.

Weekly profiles need weekly-context labels and should not be treated as independent daily entry signals.

### 8.4 Time levels
The time-level guides discuss daily/4H opens and common session windows (including 00:00, 02:00, 06:00, 08:30, 09:30, 10:00, 14:00 and 18:00 in the source's stated time convention).

**QuantForge requirement:** normalise times to `America/New_York` and handle daylight-saving transitions. Do not hard-code the source's EST label as a fixed UTC offset year-round.

## 9. Range, volatility and projections

### 9.1 ADR
ADR measures the average daily high-low range over a selected lookback. The source uses it to ask how much of the day's range has already been consumed when PDH/PDL is reached.

A level being taken does not automatically imply continuation. Consider:
- Current range used versus ADR.
- Whether an objective remains open.
- Wick size / time already consumed.
- Whether the relevant target has already been reached.

### 9.2 Standard deviation projections
Used to project possible range objectives and frame expansion targets. These are target/context features, not phase definitions or guarantees.

### 9.3 Candle anatomy and wick size
Source descriptions:
- Directional/expansion candle: relatively large body, small opposing wick, close near directional extreme.
- Reversal candle: larger opposing wick, smaller body, often closes back toward open.
- Indecision candle: small body with wicks on both sides.

Wick proportions are potential measurable features, but the source's qualitative terms need numeric thresholds and out-of-sample testing.

## 10. Execution, trade management and risk

### 10.1 Entry methods
The corpus covers:
- Market entry after confirmation.
- Limit entry at a retest when a market entry no longer provides the required R:R.
- Positional entry at the higher-timeframe candle open, but only after the broader fractal model and protected swing are already valid.
- Lower-timeframe inversion / FVG / OB / protected-swing entries.

### 10.2 Stops and trailing
Protected swings are the primary structural invalidation reference. The source permits some stop refinements (e.g., candle-body stop) as a trade-off that increases the risk of being wicked out. Trailing should be tied to a newly confirmed protected swing, not every small pullback.

### 10.3 Targets and exits
Targets include:
- Untouched higher-timeframe swing highs/lows.
- PDH/PDL and prior week/session extremes.
- Opposite-side liquidity.
- Dealing-range objectives.
- ADR / standard-deviation projections.

The corpus includes fixed 2R management, partials/runners, time-based exits at higher-timeframe candle closes, and SMT-informed profit taking. These are alternative management modules, not one unified exit rule.

### 10.4 Position sizing
The source emphasises fixed dollar/percentage risk rather than fixed contract size when stop distances vary. Position size should derive from risk budget, stop distance, and instrument point/pip value. One source gives aggressive prop-drawdown risk suggestions; do not adopt those figures without independent risk testing.

## 11. Candidate data model for QuantForge

Store each timeframe independently and preserve provenance:
- `phase_state`: consolidation / expansion / retracement / reversal / transition / unknown
- `phase_direction`: bullish / bearish / neutral
- `parent_leg_id`, `parent_swing_id`, `timeframe_id`
- `range_id`, `range_high`, `range_low`, `range_eq`
- `swing_type`: short / intermediate / long
- `protected_swing_type`: sweep-based / FVG-based
- `protected_level`, `invalidation_status`
- `event_type`: sweep / manipulation / displacement / breakout / failed_breakout
- `poi_type`: FVG / IFVG / OB / breaker / mitigation / propulsion / OTE / CISD_retest
- `poi_reaction`, `poi_source_range_id`
- `cisd_confirmed`, `mss_confirmed`, `bos_confirmed`
- `candle2_type`, `candle3_type`, `ideal_formation`
- `smt_type`, `psp_type`
- `body_range_ratio`, `upper_wick_ratio`, `lower_wick_ratio`, `overlap_ratio`
- `atr_normalised_displacement`, `directional_efficiency`
- `adr_used_fraction`, `time_elapsed_fraction`
- `htf_bias`, `session_profile`, `weekly_profile`
- `evidence_ids`, `source_document_ids`, `label_confidence`

All labels must be computed using information available at that timestamp. Confirmation requiring candle close must only become available after the close. No future candles, hindsight swing confirmation, or revised labels may leak into historical decisions.

## 12. Conflicts and unresolved definitions

1. **Phase-series numbering / sequence:** the corpus contains Part 1–4 and a “Putting it all Together” document whose webpage calls it Part 5. The Part 5 narrative says “always start with expansion,” while Part 1 explicitly describes consolidation before expansion. Resolve this by modelling states and transitions, not by imposing one universal starting state.
2. **Candle 3 closure:** some sources describe Candle 3 closing beyond Candle 2's body; another describes closing beyond Candle 2's opening price/range. Define the exact reference candle, body/wick boundary, and required close direction before coding.
3. **CISD reference:** sources sometimes say close through the opposing candle series, sometimes specify the opening price of the first candle in that series. Formalise the exact series-selection and close threshold.
4. **MSS vs CISD:** related but distinct. Keep separate features and avoid using one as a synonym for the other.
5. **EQ range selection:** some guides use full candle wick-high to wick-low; other Fractal Model EQ rules choose full candle range or wick-to-close range depending on Candle 2 closure. Store the source range definition and the selected anchor points.
6. **POI priority:** FVG → swing high/low → CISD retest is one source's explicit selection order. Other documents use order blocks, breakers, OTE and other arrays. Preserve the source-specific policy as a configurable strategy rule.
7. **Protected swing:** two formation methods (sweep and FVG) are both explicitly valid. Do not collapse them into one undocumented algorithm.
8. **Session times:** source labels use EST in multiple places. QuantForge must use New York local time with DST handling and verify which session windows are strategy-specific.
9. **“Three-day rule,” “often,” and “high probability”:** these are qualitative source claims, not validated statistical effects.
10. **Risk recommendations:** position sizing suggestions in source material are not automatically suitable for QuantForge's drawdown constraints.

## 13. Research-to-engine pipeline

1. Keep every original PDF in the Knowledge Library and index its title, extraction status, topic tags, and source reliability.
2. Extract each distinct concept into a canonical definition with source references.
3. Record disagreements and alternate definitions before choosing a strategy-specific interpretation.
4. Convert only selected concepts into the Bot Strategy Library.
5. Specify each selected rule with inputs, timeframe, timing of availability, parameters, invalidation, and expected outputs.
6. Test labels for consistency and no-lookahead behaviour.
7. Backtest components independently, then combinations; report sample size, market regimes, costs, slippage, drawdown and uncertainty.
8. Keep source claims, our findings, hypotheses and measured results in separate evidence categories.

## 14. Source coverage and extraction limitations

- 111 PDFs were inventoried in the Dropbox folder.
- 109 PDFs were text-extracted and screened for concepts relevant to the TTrades knowledge base.
- Two files could not be extracted by the connected Dropbox text-extraction service because they exceed its 5 MiB limit:
  - `TTrades Fractal Model Indicator - Full Guide - TTrades.pdf` — 27,025,819 bytes.
  - `Understanding20T-spot20TTrades20PDF.pdf` — 6,047,674 bytes.
- Those two files are present in Dropbox but their contents remain unreviewed.
- Text extraction does not equal visual interpretation of every chart image. Diagram-dependent details should be checked before implementing exact geometry.
- No source win rate, profitability, or performance claim has been independently validated.

## 15. Immediate priorities

1. Formalise candle closure, CISD, swing and EQ definitions.
2. Build the canonical label schema and parameter registry.
3. Select one initial strategy model rather than trying to code every concept at once.
4. Acquire clean historical data and test labels/rules with realistic transaction costs.
5. Reprocess the two oversized PDFs when a larger-file route is available.
