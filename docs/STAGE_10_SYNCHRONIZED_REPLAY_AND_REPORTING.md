# Stage 10 — Synchronized IST Chart Replay and Historical Trade Review

## Status
Stage 10 is the primary Streamlit workspace. Charts, annotations and replay timestamps use India Standard Time (Asia/Kolkata, UTC+05:30). Naive CSV timestamps are interpreted as IST; timezone-aware timestamps are converted to IST. Displayed timestamps and exports use IST.

## Synchronized charts and replay
Upload separate OHLC CSV files for 4H, 15M and 1M. One shared replay cursor filters all three charts and annotations to the same instant. The cursor advances through 1M candle timestamps. At each position, candles later than the cursor are hidden. This is synchronized navigation, not automatic event detection.

## Manual annotation policy
BOS, CHoCH, flip, liquidity sweep, inducement, supply/demand/POI, protected/targeted points, entry, exit, stop, target and management events must be manually annotated. The application does not identify these events automatically.

## Historical execution ledger
A separate ledger accepts explicit ENTRY and EXIT fill rows, direction, fill price, quantity and fees. Partial exits are supported. The simulator calculates realized gross P&L and net P&L after supplied fees. It does not create fills, infer quantity, assume spread, commission, slippage or contract multipliers. Supply actual fill prices inclusive of any slippage/spread effect and actual fees. Missing inputs prevent a complete net result.

## Performance report
The report summarizes completed and partially closed ledger trades: count, wins/losses, win rate, gross P&L, fees, net P&L, profit factor and peak-to-trough drawdown in supplied trade order. It does not calculate expectancy in R, annualized return or account percentage return because risk sizing, starting equity and universal instrument multipliers are not specified.

## Book management
Stage 8 rules remain source-specific. EURUSD's <2.5-pip / >2.5-pip examples remain EURUSD-only; exactly 2.5 pips and Gold/other instruments remain UNSPECIFIED — DO NOT GUESS. Management events must be explicitly recorded. The ledger calculates supplied fills; it does not decide when a book management trigger occurred.

## Timezone and kill zones
The application timezone is fixed IST. The book gives London time as UTC+1: London Kill Zone 07:00–10:00 and New York Kill Zone 13:00–16:00, represented as 11:30–14:30 IST and 17:30–20:30 IST. This is a literal fixed UTC+1 conversion, not daylight-saving conversion.

## Validation boundary
No automatic detection is enabled. MT4 execution remains disabled. Historical ledger reporting is not proof of strategy validity; verify data, annotations and costs and run the test suite before relying on results.

## Yahoo Finance data source (application addition)
Stage 10 can request EURUSD=X (EUR/USD) or GC=F (Gold futures) through yfinance. It requests 1-minute (7d), 15-minute (60d) and 1-hour (730d) candles, then derives 4-hour candles by resampling the 1-hour series. These are requested periods, not guarantees; Yahoo may restrict or omit intraday history. The common replay window is limited by the shortest interval, usually the 1-minute series. Timezone-aware timestamps are converted to IST.

Yahoo candles are reference market data, not broker fills. Yahoo does not supply the user's actual broker spread, commissions, slippage, swap or contract specifications. Use actual broker records for cost-accurate performance reporting. This integration is a data-source feature, not a trading rule from the book. Manual broker CSV upload remains available, and annotations are optional; replay can begin with an empty annotation table.
