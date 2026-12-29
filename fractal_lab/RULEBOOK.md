# Fractal Lab: ideology and rulebook (v0.1)

## Ideology
1. **One analyzer, every timeframe.** Weekly, daily and 1h are asked the same questions by the same code.
2. **A model inside a model.** The larger timeframe supplies location and direction; the smaller supplies timing. This is a hypothesis to test, not a fact.
3. **Closed candles only.** Nothing is used before the moment it could have been known.
4. **Nothing earns a place by being in a video or a report.** It stays only if ablation shows it helps on data it was not chosen on.
5. **Measure before filtering.** Every 5m CISD is a candidate; components are labels, so each can be switched on or off.

## Source key
TT = TTrades report. MM = market maker model transcript. YOU = your narrative. QF = a choice made here that no source fixes.

## Rules
| Column | Definition | Source |
|---|---|---|
| trigger | 5m close through the open of the opposing candle series | TT (series handling QF) |
| stop | 1 pip beyond the series extreme | TT, buffer QF |
| swings | ST: 3 candles. IT: ST with a lesser ST each side. LT: ST reacting from a higher-timeframe FVG | TT; LT flanks simplified to 3 candles QF |
| *_trend | last close through an IT swing (ST until one exists); a pullback does not flip it | QF |
| d1_not_ranging | a close in the last 5 days broke the 5 days before them | QF |
| *_poi | untraded-through FVG touched in the last 3 bars (FVG only) | TT/MM, window QF |
| d1_took_ith | an intermediate high (low for shorts) taken in the last 10 days | YOU, window QF |
| d1_inside_prev | daily close within the previous day's range | YOU |
| *_closure | C2: sweeps prior candle, closes inside it. C3: after a sweep, closes past C2's body | TT, C3 reading QF |
| d1_lt_protected | long-term low (high) still unbroken by close | TT |
| h1_sweep | the last or prior 1h candle swept the one before | TT |
| h1_relevant_sweep | last 3 hours swept the 3-day extreme and closed back | TT, adapted |
| nested_model | last 1h candle is C2/C3 and contained a same-way 5m CISD; entry is a later CISD | TT + MM |
| po3 | this hour traded past its open against you, then back through it | YOU/MM, QF |
| m5_displacement | FVG printed in the last 3 candles | MM |
| killzone | 02-05 or 07-10 New York | QF |
| draw target | nearest untaken daily short-term high/low | YOU/MM |
| sd2 / sd4 | 2 or 4 times the manipulation leg beyond its origin | YOU/MM, leg measurement QF |

Note: nested_model already requires h1_closure, so removing h1_closure from CORE changes nothing.

## Testing protocol
- Data: at least 1 year of 5m bars per pair; 2 or more is better.
- Split by time: 60% develop, 20% confirm, 20% holdout (locked until `--holdout`, used once).
- One open position at a time. Stop wins if stop and target share a bar. Cost is charged in R.
- Targets under 2R are skipped.
- Keep a component only if: avg R improves in BOTH develop and confirm, at least 100 trades in develop, and removing it from the stack makes the stack worse.
- `beats_random` near 1.0 is encouraging, but with about 50 variants some will reach 0.95 by luck.
- `ci95` is the rough +/- on avg R (overlap and clustering make the real uncertainty wider).
- After a component passes: demo forward test before any challenge.

## Not built yet
PSP/SMT, order blocks and breakers, inverse FVGs, FVG-rebalanced IT swings, 3-candle relevance filter for daily swings, news filter, weekly as a target, Telegram wiring.
