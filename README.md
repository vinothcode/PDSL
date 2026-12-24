# Trading Bible — Precision Markets Method

A source-faithful software project based on the user-supplied *The Trading Bible – Supply/Demand & Liquidity Concepts* by Precision Markets.

## Non-negotiable rule
The book is the sole authority for trading logic. No external indicators, concepts, thresholds, filters, or assumptions are added. If the book does not specify an algorithm, it is marked **UNSPECIFIED — DO NOT GUESS**.

## Current build
- `docs/BOOK_RULES.md`: structured extraction of the book's rules and unspecified items.
- `python/book_rules.json`: machine-readable rule register with page references and implementation status.
- `python/trading_bible_engine.py`: fail-closed engine scaffold; returns `NO TRADE` until rules are implemented and validated.
- `app.py`: Streamlit rule-register interface.
- `mt4/Experts/`: reserved for the MT4 implementation after Python rules are verified.

## Run
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Status and limitations
This is the first source-specification build, not a completed trading system. It intentionally does not produce entries, stops, targets, position sizes, or live orders. The book leaves several algorithmic details unspecified; those must not be invented.

## User-added constraints
No additional trading constraints have been activated in this source-only build. If the user later chooses a separate constraint (for example, a minimum RR), it must be labeled as a user addition and kept distinct from the book.


## Stage 1 — Market structure

Stage 1 source-derived primitives are in `python/market_structure.py`. It covers higher-timeframe body-close breaks, 1M/seconds wick breaks, persistence of confirmed trend until a qualifying HTF break, and Daily > 4H > 15M expectational-orderflow precedence. The two-high/two-low condition must be explicitly marked; no swing algorithm is invented. Tests are in `tests/test_market_structure.py`.

Run tests with `python -m unittest discover -s tests -v`.


## Stage 2 — Premium and Discount

Stage 2 is implemented in `python/premium_discount.py`. It uses only the book's 0%/50%/100% pricing range and the 50% midpoint. Callers must mark the impulse start/end and confirm the structure break; no impulse-discovery rule is invented. The module classifies price as premium, equilibrium or discount and does not generate entries. Tests are in `tests/test_premium_discount.py`.


## Stage 3 — Supply, Demand and POI Selection

Stage 3 is implemented in `python/supply_demand.py`. It draws demand and supply from the book's candle-before-momentum rules, validates the opposing candle direction, and labels a POI as best only when new structure and intact inducement are explicitly confirmed. Momentum/structure detection and mitigation status are not inferred. Tests are in `tests/test_supply_demand.py`.


## Stage 4 — Liquidity and Inducement

Stage 4 is implemented in `python/liquidity_inducement.py`. It records equal highs/lows, observed sweeps and opposite impulses, the book's 2–4 sweep observation, and inducement state. Approximate equality and chart-sequence facts must be explicitly marked; no detection threshold or candle sweep convention is invented. Tests are in `tests/test_liquidity_inducement.py`.


## Stage 5 — Protected and Targeted Highs/Lows

Stage 5 is implemented in `python/protected_targeted.py`. It classifies protected/targeted highs and lows from explicitly supplied swing-sequence facts and checks protected breaks using the book's 15M+ body-close and M1-or-below wick rules. M2–M14 and automatic swing discovery remain unspecified. Tests are in `tests/test_protected_targeted.py`.


## Stage 6 — Flip Zones and CHoCH

Stage 6 is implemented in `python/flip_choch.py`. It distinguishes S2D/D2S flips from CHoCH, blocks standalone flip entries, and checks CHoCH components: liquidity sweep, opposite-direction movement, and a 15M-or-higher POI. Chart-event discovery remains explicit input. Tests are in `tests/test_flip_choch.py`.


## Stage 7 — Complete 4H → 15M → 1M Execution Sequence

Stage 7 is implemented in \`python/execution_sequence.py\`. It validates the bullish worked example in order and returns NO TRADE if any required condition is missing. The target is the weak 15M high. Kill-zone presence is recorded as context, not a mandatory gate. Chart-event discovery, bearish mirror and execution sizing remain unspecified. Tests are in \`tests/test_execution_sequence.py\`.


## Stage 8 — Trade Management and Annotated Backtesting

Implemented in `python/trade_management.py`. The book's EURUSD management examples are preserved without generalizing to Gold or other instruments. Exactly 2.5 pips is unspecified. Backtest replay consumes reviewed annotations and blocks incomplete execution sequences; it does not detect trades from raw candles. See `docs/STAGE_8_TRADE_MANAGEMENT_BACKTEST.md`.


## Stage 9 — Integrated Historical Chart Analyzer

Run with `streamlit run app.py`. Upload `templates/historical_trade_annotations.csv` after filling it from reviewed historical charts. The analyzer audits the Stage 7 bullish sequence, applies Stage 8 management only when the sequence is complete, and exports a trade-by-trade CSV. It is annotation-driven; raw-candle detection and performance metrics are not fabricated.


## Stage 10 — Historical Chart Visualization and Trade Replay

The Streamlit app now has a Historical Chart Replay tab. Upload OHLC candles (`timestamp,open,high,low,close`) and manually marked annotations using `templates/historical_chart_annotations.csv`. The replay displays each chart against its matching timeframe candles, with POI zones, structure/CHoCH/flip markers, entry, stop, target and management annotations. No events are auto-detected. See `docs/STAGE_10_HISTORICAL_CHART_REPLAY.md`.


## Updated Stage 10 workspace (IST)
Stage 10 is the primary Streamlit interface. It now provides a shared IST replay cursor for the uploaded 4H, 15M and 1M candle files and advances candle-by-candle using 1M timestamps. All charts and annotations are filtered to the same replay instant. Naive timestamps are interpreted as IST; timezone-aware timestamps are converted to Asia/Kolkata.

Historical fill calculations use the explicit ledger template at templates/historical_execution_ledger.csv. Supply ENTRY/EXIT fill prices, direction, quantity and fees; partial exits are supported. The report calculates realized gross/net P&L, wins/losses, win rate, profit factor and drawdown. Use one instrument and one P&L currency per ledger. No fills, position sizes, fees, spread or slippage are inferred. This is not R-multiple or account-return reporting.

New module: python/stage10_replay_engine.py. Tests: tests/test_stage10_replay_engine.py. Documentation: docs/STAGE_10_SYNCHRONIZED_REPLAY_AND_REPORTING.md.

**Safety status:** automatic chart-event detection remains disabled. MT4 execution remains disabled. Stage 10 is a synchronized annotated replay and explicit-fill historical calculator, not a validated automated strategy. Run python -m unittest discover -s tests -v before relying on the code.
