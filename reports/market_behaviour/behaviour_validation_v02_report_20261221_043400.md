# QUANTFORGE
# Behaviour Validation Engine v0.2 — Research Report

Run ID: 20261221_043400
Report generated (UTC): 2026-12-21T04:38:44.808170+00:00

## 1. Executive summary

- Total event-horizon observations generated: 414,011
- Reduced-overlap observations selected: 168,275
- Directional observations analysed: 168,217
- Instruments: AUDJPY, EURAUD, EURCAD
- Behaviour states: consolidation, continuation, expansion, retracement, transition
- Evaluation horizons: 5, 15, 30, 60 bars

- Overall directional accuracy: 48.23%
- Overall mean signed close return: -0.042 ATR

These are descriptive measurements of the current provisional behaviour labels and EMA-based direction classifier. They do not establish a profitable trading strategy.

==============================================================================
2. METHODOLOGY
==============================================================================
- Entry reference: close of the event candle.
- Measurement begins on the next candle.
- MFE: maximum favourable movement within the future window.
- MAE: maximum adverse movement within the future window.
- MFE and MAE are also divided by event-time ATR.
- Direction comes from the event-time trend_direction field.
- Directional accuracy measures whether the final future close is favourable to that direction.
- Horizons: 5, 15, 30 and 60 subsequent bars.
- Neutral-direction events are excluded from directional metrics.
- Reduced-overlap selection is performed separately for each symbol, behaviour state, direction and horizon.
- Transaction costs are not included.

==============================================================================
3. POOLED RESULTS BY BEHAVIOUR AND DIRECTION
==============================================================================

| Behaviour | Direction | Bars | N | Accuracy | Mean MFE | Mean MAE | Mean return | Median return |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| consolidation | bearish | 5 | 12,517 | 48.74% | 1.287 | 1.241 | 0.010 | -0.000 |
| consolidation | bearish | 15 | 7,661 | 49.21% | 2.421 | 2.265 | 0.011 | -0.000 |
| consolidation | bearish | 30 | 5,063 | 49.85% | 3.593 | 3.281 | 0.039 | -0.000 |
| consolidation | bearish | 60 | 3,241 | 48.16% | 5.281 | 4.615 | 0.115 | -0.194 |
| consolidation | bullish | 5 | 12,477 | 48.12% | 1.229 | 1.300 | -0.060 | -0.032 |
| consolidation | bullish | 15 | 7,616 | 48.70% | 2.267 | 2.469 | -0.090 | -0.049 |
| consolidation | bullish | 30 | 5,074 | 48.34% | 3.263 | 3.581 | -0.166 | -0.115 |
| consolidation | bullish | 60 | 3,242 | 46.36% | 4.741 | 5.299 | -0.207 | -0.414 |
| continuation | bearish | 5 | 3,647 | 45.90% | 1.227 | 1.279 | -0.077 | -0.091 |
| continuation | bearish | 15 | 2,554 | 47.38% | 2.350 | 2.322 | -0.143 | -0.168 |
| continuation | bearish | 30 | 2,187 | 47.92% | 3.475 | 3.298 | -0.110 | -0.148 |
| continuation | bearish | 60 | 1,790 | 45.47% | 5.143 | 4.731 | -0.278 | -0.532 |
| continuation | bullish | 5 | 3,705 | 48.56% | 1.210 | 1.245 | -0.036 | 0.000 |
| continuation | bullish | 15 | 2,540 | 50.51% | 2.244 | 2.262 | 0.052 | 0.059 |
| continuation | bullish | 30 | 2,183 | 48.88% | 3.189 | 3.349 | -0.097 | -0.059 |
| continuation | bullish | 60 | 1,778 | 48.09% | 4.522 | 5.108 | -0.223 | -0.164 |
| expansion | bearish | 5 | 13,402 | 48.84% | 1.405 | 1.354 | 0.005 | -0.000 |
| expansion | bearish | 15 | 7,973 | 48.05% | 2.575 | 2.526 | -0.043 | -0.079 |
| expansion | bearish | 30 | 5,212 | 49.02% | 3.719 | 3.512 | -0.085 | -0.072 |
| expansion | bearish | 60 | 3,285 | 49.10% | 5.407 | 4.891 | -0.048 | -0.092 |
| expansion | bullish | 5 | 13,387 | 48.57% | 1.327 | 1.403 | -0.052 | 0.000 |
| expansion | bullish | 15 | 8,027 | 48.92% | 2.510 | 2.548 | 0.009 | -0.049 |
| expansion | bullish | 30 | 5,265 | 48.57% | 3.762 | 3.699 | 0.067 | -0.109 |
| expansion | bullish | 60 | 3,326 | 46.84% | 5.220 | 5.538 | 0.107 | -0.335 |
| retracement | bearish | 5 | 924 | 46.43% | 1.133 | 1.305 | -0.201 | -0.036 |
| retracement | bearish | 15 | 804 | 44.40% | 2.078 | 2.333 | -0.315 | -0.247 |
| retracement | bearish | 30 | 762 | 45.14% | 3.166 | 3.749 | -0.542 | -0.301 |
| retracement | bearish | 60 | 693 | 45.60% | 5.101 | 4.877 | -0.306 | -0.645 |
| retracement | bullish | 5 | 746 | 47.32% | 1.206 | 1.282 | -0.084 | -0.036 |
| retracement | bullish | 15 | 662 | 49.85% | 2.562 | 2.385 | 0.167 | 0.000 |
| retracement | bullish | 30 | 629 | 47.06% | 3.481 | 3.552 | -0.281 | -0.256 |
| retracement | bullish | 60 | 580 | 46.03% | 4.971 | 5.558 | -0.453 | -0.623 |
| transition | bearish | 5 | 4,834 | 46.26% | 1.279 | 1.357 | -0.129 | -0.073 |
| transition | bearish | 15 | 3,297 | 46.68% | 2.378 | 2.385 | -0.181 | -0.199 |
| transition | bearish | 30 | 2,670 | 48.20% | 3.496 | 3.314 | -0.115 | -0.170 |
| transition | bearish | 60 | 2,031 | 45.59% | 5.199 | 4.691 | -0.234 | -0.490 |
| transition | bullish | 5 | 4,704 | 48.24% | 1.242 | 1.299 | -0.052 | 0.000 |
| transition | bullish | 15 | 3,175 | 48.44% | 2.405 | 2.389 | 0.060 | -0.050 |
| transition | bullish | 30 | 2,574 | 48.60% | 3.955 | 3.440 | 0.405 | -0.052 |
| transition | bullish | 60 | 1,980 | 46.87% | 5.508 | 5.244 | 0.184 | -0.279 |

==============================================================================
4. INSTRUMENT CONSISTENCY
==============================================================================

| Behaviour | Direction | Bars | Instruments | Positive instruments | Average symbol return | Lowest | Highest |
|---|---|---:|---:|---:|---:|---:|---:|
| consolidation | bearish | 5 | 3 | 2/3 | 0.010 | -0.011 | 0.022 |
| consolidation | bearish | 15 | 3 | 1/3 | 0.012 | -0.078 | 0.114 |
| consolidation | bearish | 30 | 3 | 2/3 | 0.039 | -0.151 | 0.205 |
| consolidation | bearish | 60 | 3 | 2/3 | 0.117 | -0.108 | 0.290 |
| consolidation | bullish | 5 | 3 | 0/3 | -0.060 | -0.076 | -0.041 |
| consolidation | bullish | 15 | 3 | 1/3 | -0.092 | -0.223 | 0.114 |
| consolidation | bullish | 30 | 3 | 1/3 | -0.170 | -0.422 | 0.228 |
| consolidation | bullish | 60 | 3 | 1/3 | -0.213 | -0.720 | 0.511 |
| continuation | bearish | 5 | 3 | 0/3 | -0.076 | -0.126 | -0.025 |
| continuation | bearish | 15 | 3 | 1/3 | -0.147 | -0.266 | 0.005 |
| continuation | bearish | 30 | 3 | 1/3 | -0.118 | -0.266 | 0.065 |
| continuation | bearish | 60 | 3 | 1/3 | -0.287 | -0.466 | 0.058 |
| continuation | bullish | 5 | 3 | 0/3 | -0.035 | -0.063 | -0.006 |
| continuation | bullish | 15 | 3 | 1/3 | 0.051 | -0.021 | 0.186 |
| continuation | bullish | 30 | 3 | 1/3 | -0.096 | -0.202 | 0.042 |
| continuation | bullish | 60 | 3 | 0/3 | -0.214 | -0.481 | -0.032 |
| expansion | bearish | 5 | 3 | 2/3 | 0.006 | -0.036 | 0.035 |
| expansion | bearish | 15 | 3 | 1/3 | -0.043 | -0.236 | 0.132 |
| expansion | bearish | 30 | 3 | 1/3 | -0.086 | -0.220 | 0.094 |
| expansion | bearish | 60 | 3 | 2/3 | -0.044 | -0.288 | 0.081 |
| expansion | bullish | 5 | 3 | 0/3 | -0.051 | -0.087 | -0.031 |
| expansion | bullish | 15 | 3 | 1/3 | 0.006 | -0.210 | 0.385 |
| expansion | bullish | 30 | 3 | 1/3 | 0.062 | -0.428 | 0.803 |
| expansion | bullish | 60 | 3 | 1/3 | 0.099 | -0.654 | 1.288 |
| retracement | bearish | 5 | 3 | 1/3 | -0.196 | -0.358 | 0.038 |
| retracement | bearish | 15 | 3 | 0/3 | -0.336 | -0.719 | -0.099 |
| retracement | bearish | 30 | 3 | 0/3 | -0.572 | -0.911 | -0.240 |
| retracement | bearish | 60 | 3 | 0/3 | -0.294 | -0.424 | -0.175 |
| retracement | bullish | 5 | 3 | 1/3 | -0.081 | -0.179 | 0.065 |
| retracement | bullish | 15 | 3 | 1/3 | 0.169 | -0.040 | 0.567 |
| retracement | bullish | 30 | 3 | 0/3 | -0.283 | -0.384 | -0.182 |
| retracement | bullish | 60 | 3 | 0/3 | -0.457 | -0.581 | -0.246 |
| transition | bearish | 5 | 3 | 0/3 | -0.128 | -0.213 | -0.073 |
| transition | bearish | 15 | 3 | 0/3 | -0.180 | -0.359 | -0.075 |
| transition | bearish | 30 | 3 | 1/3 | -0.117 | -0.401 | 0.122 |
| transition | bearish | 60 | 3 | 1/3 | -0.235 | -0.502 | 0.063 |
| transition | bullish | 5 | 3 | 0/3 | -0.050 | -0.093 | -0.012 |
| transition | bullish | 15 | 3 | 1/3 | 0.059 | -0.158 | 0.343 |
| transition | bullish | 30 | 3 | 1/3 | 0.398 | -0.181 | 1.396 |
| transition | bullish | 60 | 3 | 1/3 | 0.181 | -0.484 | 1.217 |

==============================================================================
5. PRELIMINARY OBSERVATIONS
==============================================================================
### Highest mean signed returns

- transition, bullish, 30 bars: 0.405 ATR; accuracy 48.60%; N=2,574.
- transition, bullish, 60 bars: 0.184 ATR; accuracy 46.87%; N=1,980.
- retracement, bullish, 15 bars: 0.167 ATR; accuracy 49.85%; N=662.
- consolidation, bearish, 60 bars: 0.115 ATR; accuracy 48.16%; N=3,241.
- expansion, bullish, 60 bars: 0.107 ATR; accuracy 46.84%; N=3,326.

### Lowest mean signed returns

- retracement, bearish, 30 bars: -0.542 ATR; accuracy 45.14%; N=762.
- retracement, bullish, 60 bars: -0.453 ATR; accuracy 46.03%; N=580.
- retracement, bearish, 15 bars: -0.315 ATR; accuracy 44.40%; N=804.
- retracement, bearish, 60 bars: -0.306 ATR; accuracy 45.60%; N=693.
- retracement, bullish, 30 bars: -0.281 ATR; accuracy 47.06%; N=629.

==============================================================================
6. LIMITATIONS
==============================================================================
- The five behaviour labels are provisional rule-based classifications.
- The EMA-based trend direction has not demonstrated predictive advantage yet.
- Reduced-overlap windows can still overlap across different behaviour-state or direction groups.
- The observations come from only three instruments.
- The instruments may share market-wide influences; they are not fully independent markets.
- MFE and MAE do not account for the order in which price reached favourable and adverse levels.
- No spread, commission, slippage or execution costs are included.
- The results have not yet been tested on a separate unseen period.
- The event selection and classification rules may introduce selection bias.

==============================================================================
7. RESEARCH CONCLUSIONS
==============================================================================
This experiment measures the behaviour of price after provisional state-entry events. It does not yet demonstrate that the current state labels or trend classifier can produce a repeatable trading edge.

A candidate behaviour should only advance toward strategy testing if its results are sufficiently consistent across instruments, time periods and independent samples, and remain meaningful after realistic trading costs.

The next research priorities are to validate the state definitions, test alternative causal direction/structure features, separate training and unseen evaluation periods, and build realistic execution-cost modelling.

==============================================================================
8. SOURCE FILES AND REPRODUCIBILITY
==============================================================================
- Run directory: `data/features/behaviour_validation_v02/20261221_043400`
- Event outcomes: `data/features/behaviour_validation_v02/20261221_043400/event_outcomes_v02.csv`
- Original validation summary: `data/features/behaviour_validation_v02/20261221_043400/validation_summary_v02.csv`
- Original v0.1 and v0.2 datasets were not modified.
- This report is generated from the saved v0.2 event outcomes.
