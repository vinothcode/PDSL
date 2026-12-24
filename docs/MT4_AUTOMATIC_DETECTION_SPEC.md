# MT4 automatic detection — implementation notes

## Scope
This EA is a first automatic MT4 implementation of the Trading Bible price-action sequence. Harmonic-pattern detection and drawing are intentionally excluded. It uses no EMA, RSI, MACD, ATR, or other indicator signals.

## Book-derived sequence
- H4 trend and premium/discount context.
- H4 supply/demand POI touch.
- M15 liquidity sweep and CHoCH, with a causative POI.
- M1 execution structure break and POI retest.
- Target is the identified weak/targeted M15 swing.
- H4/M15 structure breaks use candle closes; M1 execution break can use a wick.
- No forced trades; missing context/target means no entry.

## Explicit software interpretations (not rules prescribed by the book)
- Swing points use a symmetric pivot depth (input `PivotDepth`, default 2). Pivots are only used after right-side confirmation.
- Trend is approximated by the latest two confirmed swing highs and lows (HH+HL or LH+LL).
- Premium/discount uses the midpoint of the latest confirmed H4 pivot high/low.
- The POI is the last opposing candle found before the detected impulse context.
- Liquidity sweep is approximated by a wick beyond the second recent pivot level and a close back inside; a small 2-point tolerance is coded.
- CHoCH is approximated by a closed M15 candle beyond the latest opposing pivot; M1 uses a wick break.
- M1 POI revisit is a mechanical retest proxy, not a fully modelled S2D/D2S state machine.
- Stop is placed beyond the M15 execution POI boundary by `StopBufferPoints`. The book does not specify universal stop placement.
- Fixed lots default to 0.01. The book does not specify position sizing.
- Bearish logic is a symmetric software interpretation of the worked bullish example.
- One open trade per symbol/magic number.

## Trade management limitations
- EURUSD with initial stop below 2.5 pips: partial close default 20% at 4R.
- The book's EURUSD rule for stops above 2.5 pips requires a first opposing M1 supply/demand break. This EA deliberately does not guess that event yet, so it leaves the initial stop unchanged.
- Exactly 2.5 pips is unspecified and receives no special management.
- Other symbols receive no EURUSD-specific management.
- The book does not prescribe universal RR or trailing stops.

## Execution and data
- Run Strategy Tester on M1 with adequate M1 history; H4 and M15 are read from MT4's timeframe series.
- Use Every tick / real ticks where available. Tester quality depends on broker history and spread modelling.
- Ask/Bid quotes include the broker's current spread. `MaxSpreadPoints=0` disables an additional spread gate.
- MT4 does not provide a reliable built-in economic calendar. `ManualNewsPause` is a manual switch, not an automatic news filter.
- Kill-zone times are not imposed as a hard entry gate.
- Draws H4/M15 POI rectangles, H4 midpoint and entry/SL/TP lines. Harmonic patterns are not drawn.

## Inputs to review before testing
- Lots, PivotDepth, ScanBars, StopBufferPoints, spread gate, long/short enable.
- Test each symbol separately. The EURUSD-specific management must not be generalized to Gold or other symbols.

## Validation status
This source has not been compiled in MetaEditor or run in OctaFX MT4 Strategy Tester from this development environment. Compile first, resolve any broker/build-specific diagnostics, then run visual and non-visual tests and inspect the Journal and report. This is a software interpretation prototype, not proof of profitability.
