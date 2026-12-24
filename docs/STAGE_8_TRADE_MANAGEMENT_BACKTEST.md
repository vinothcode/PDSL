# Stage 8 — Trade Management and Backtesting

## Source rules
Precision Markets, *The Trading Bible – Supply/Demand & Liquidity Concepts*:
- Page 3: check high-impact news; do not trade news. If already in a position, risk should be off (partials or stop at breakeven).
- Page 5: account for spread; add spread difference to stop loss for sells; for buys, front-run entry slightly. No exact buy offset is stated.
- Page 39: EURUSD stop below 2.5 pips: close 20% at 4R and leave remaining position and stop open. EURUSD stop above 2.5 pips: move stop to entry when first opposing 1M supply/demand is broken.
- Page 42: one or two partial exits may be taken; smaller-timeframe weak highs/lows may be targets for quicker payout.
- Page 46: backtest repeatedly and maintain discipline.

## Implemented
- EURUSD management selection for stop <2.5 pips and >2.5 pips.
- At exactly 2.5 pips returns UNSPECIFIED — DO NOT GUESS.
- Other instruments (including Gold) return UNSPECIFIED — DO NOT GUESS.
- News risk event asks for manual choice between partials and breakeven.
- Spread instructions are returned without inventing a numeric buy-entry offset.
- Annotated backtest replay rejects incomplete Stage 7 sequences and replays supplied management events.

## Backtesting boundary
The book recommends repeated backtesting but does not define a mechanical OHLC event-detection algorithm, dataset, slippage model, commissions model, sizing method, or statistical report. This stage therefore consumes chart-reviewed trade annotations. It does not claim to discover setups or produce historically validated performance from raw candles. The supplied R result and 1M zone-break facts are annotations.

## Unspecified — do not guess
- Exact management for a 2.5-pip EURUSD stop.
- Management rules for Gold and other instruments.
- Exact buy spread front-run amount.
- Whether/when partials are taken for the >2.5-pip case beyond the news-risk instruction.
- Exact stop placement, position sizing, slippage and commission modelling.
- Automatic detection of news, opposing 1M zone breaks, targets, and trade outcomes.
