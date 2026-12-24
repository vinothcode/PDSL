# Stage 10 — Historical Chart Visualization and Synchronized IST Replay

Stage 10 is the primary application workspace. The Streamlit interface uses one shared replay cursor across 4H, 15M and 1M charts. Candle-by-candle navigation advances through the uploaded 1M candle timestamps; all three charts and annotations are cut off at the same instant.

## Timezone
The application uses India Standard Time (IST, Asia/Kolkata, UTC+05:30). Naive CSV timestamps are interpreted as IST. Timezone-aware timestamps are converted to IST. Displayed cursor time and annotation exports are IST.

The book's stated UTC+1 kill-zone times are shown as fixed IST conversions: London 07:00–10:00 UTC+1 becomes 11:30–14:30 IST; New York 13:00–16:00 UTC+1 becomes 17:30–20:30 IST. This is not daylight-saving conversion.

## Inputs
Upload three separate OHLC CSV files, each with timestamp, open, high, low, close, plus the manually marked annotation CSV. Supported annotations include BOS, CHoCH, flip, liquidity_sweep, inducement, supply_zone, demand_zone, POI, entry, exit, stop_loss, target, management_event, protected/targeted highs/lows, structure_level and premium_discount_midpoint.

## No automatic detection
All market events remain manually reviewed and annotated. The replay only visualizes supplied facts and hides future candles/events at the selected cursor. It does not infer BOS, CHoCH, POI, liquidity, inducement, entry or exit.

## Historical execution and reporting
The separate historical execution ledger accepts explicit ENTRY/EXIT fills, direction, fill price, quantity and fees. Partial exits are supported. Gross and net realized P&L, win/loss count, win rate, profit factor and drawdown are calculated from supplied ledger rows. Actual fill prices must reflect spread/slippage and fees must be supplied. No fill, quantity, cost or instrument multiplier is invented.

Run one instrument and one P&L currency per ledger. Reported P&L/drawdown are in supplied price-value units, not account percentage or R. Expectancy in R, annualized return and account return require risk size, starting equity and instrument contract/currency details that are not specified by the book and remain out of scope until explicitly defined.

## Book management boundary
The Stage 8 EURUSD <2.5-pip / >2.5-pip examples remain EURUSD-only. Exactly 2.5 pips and Gold/other instruments remain UNSPECIFIED — DO NOT GUESS. The execution ledger calculates only explicit fills; it does not decide when management triggers occur.

## Execution safety
Automatic detection remains disabled. MT4 execution remains disabled pending historical validation. The ledger report is a calculation of supplied historical fills, not proof that the strategy is profitable or validated.


## Yahoo Finance FX pair catalogue
Stage 9 and Stage 10 provide a searchable catalogue of currency pairs generated from a broad list of 40 fiat currency codes, together with commonly used FX pairs. Yahoo's FX ticker format is `BASEQUOTE=X` (for example, `EURUSD=X`). A custom pair may be entered as `EURUSD`, `EUR/USD` or `EURUSD=X`. The generated catalogue is a candidate list, not a guarantee that Yahoo lists every cross or provides every intraday interval for it. The app checks availability when the download is attempted and reports unavailable symbols/intervals; it does not substitute or fabricate candles. Gold futures remain separately available as `GC=F`.
