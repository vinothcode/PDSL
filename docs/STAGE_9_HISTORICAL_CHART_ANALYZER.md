# Stage 9 — Integrated Historical Chart Analyzer

## Purpose
Join the book-derived review register (Stages 1–6), Stage 7's bullish 4H→15M→1M sequence gate, and Stage 8's instrument-specific management replay into one historical trade-by-trade audit.

## Operating mode
Annotation-driven, not automatic OHLC detection. The analyst reviews historical charts and records the book-derived facts in `templates/historical_trade_annotations.csv`. The analyzer validates the supplied facts, produces a result CSV, and reports a summary.

## Review register
The CSV records whether Daily, 4H, 15M, liquidity/inducement, protected/targeted swing, and CHoCH/flip reviews were completed. These fields are audit metadata, not invented extra entry filters. A missing review is reported transparently.

## Sequence and management
- Bullish worked example only: Stage 7 sequence.
- If the sequence is incomplete, result is NO TRADE and Stage 8 management is not evaluated.
- If complete, the weak 15M high is recorded as target.
- Stage 8 EURUSD management is applied only where its exact stop-loss conditions are defined.
- Gold/other instruments and exactly 2.5 pip EURUSD stops remain UNSPECIFIED — DO NOT GUESS.
- Sell/bearish sequence is not mirrored because the source book's integrated worked example does not define a mechanical bearish mirror.

## Outputs
- One audit record per annotated trade.
- Summary counts: total, sequence complete, no trade, unspecified/manual, invalid.
- CSV export suitable for review.

## Not implemented
Raw OHLC swing discovery, impulse selection, POI detection, liquidity sweep/inducement detection, CHoCH/flip detection, target detection, order fill simulation, spread/slippage/commission calculation, lot sizing, and performance metrics such as win rate or profit factor. The book does not provide exact mechanical definitions for these operations. No such values are fabricated.


## Yahoo Finance historical review integration
Stage 9 can load Yahoo EURUSD=X or GC=F candles for visual historical review. It displays 4H, 15M and 1M price charts in IST and can generate a blank review-row CSV for each date represented in the downloaded 15M history. The analyst must manually review the charts and complete every book-fact field before submitting the CSV to the Stage 9 analyzer. Blank rows are not trades, detected setups or signals.

Yahoo intraday retention is provider-controlled. The downloader requests 1M/7d, 15M/60d and 1H/730d; therefore 1M confirmation is available only where Yahoo returns it (typically the recent short window). The 4H series is resampled from 1H. Do not infer missing 1M events from 15M/4H candles. Stage 9 remains annotation-driven: the book does not specify mechanical OHLC algorithms for automatic detection of structure, zones, liquidity, inducement, CHoCH, flip or execution events.
