# QuantForge Section 9 — Source Register

## #42 — Intracandle CISD (IC-CISD): Improve Your Entries

**Contains:** A method for confirming higher-timeframe wick formation from
lower-timeframe price action. Price first moves against the intended direction,
lower-timeframe opposing structure forms, CISD breaks that structure, a
protected swing becomes available, and continuation is then sought.

**Model contribution:** Intracandle wick-completion and entry-timing filter.
Early confirmation leaves more room for expansion. Late confirmation may
require waiting for the next higher-timeframe candle.

**Connections:** Refines the CISD/structure engines and supplies confirmation
to the A+ checklist in #87 and Asia H4/M15 route in #106.

## #87 — A+ Entry Checklist: TTrades Fractal Model

**Contains:** Prerequisites of daily bias, intraday reversal and daily wick.
Five entry steps: higher-timeframe Candle 2 closure at a POI; lower-timeframe
CISD; new protected swing during Candle 3; stop at protected swing and 2R
before or in line with the higher-timeframe target; simplified -1R/+2R
management. Late continuation can be deferred to the next candle.

**Model contribution:** Setup qualification gate. It prevents incomplete
patterns from being passed to execution.

**Connections:** Uses #42's wick/CISD confirmation and Section 7's stop,
position-sizing and risk controls. It must not override the risk engine.

## #106 — How to Trade Asia Using the TTrades Fractal Model

**Contains:** Two Asia execution methods: positional entry when a completed
higher-timeframe framework and protected swing already exist before the new
candle opens; or H4 Candle 2 confirmation followed by M15 CISD and a new
protected swing. Asia requires a reason to expect expansion. Reversal days
need extra confirmation. Overnight risk and exits should be planned in advance.

**Model contribution:** Asia-session execution selector. It chooses between
the positional and H4/M15 confirmation routes.

**Connections:** H4/M15 route consumes #42 confirmation; both routes use
Section 7 risk checks. Session context complements Section 8's London and
Power of Three models.

## Implementation boundary

The engine consumes confirmed observations from upstream modules. It does
not independently detect raw-price CISD, liquidity, POIs or protected swings.
It does not place orders. A passing setup is not proof of profitability.
