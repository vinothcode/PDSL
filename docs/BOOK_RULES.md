# Trading Bible — Source Rule Specification

**Sole source:** *The Trading Bible – Supply/Demand & Liquidity Concepts*, Precision Markets, 46-page PDF supplied by the user.

**Authority rule:** This specification records the book's method. It does not add general trading knowledge. Where the book does not define an exact algorithm, threshold, or parameter, the item is marked **UNSPECIFIED — DO NOT GUESS**.

## 1. Foundations and operating constraints

- The book presents a price-action method and says it uses no indicators other than the inside bar (p.2).
- Check high-impact news and avoid trading during high-impact news. If already in a trade, reduce risk / consider partial or break-even management as described (p.3). The book does not provide an automated calendar provider or exact blackout window.
- Spread and broker costs matter; entries and stops must account for spread (p.5). The book does not define a universal spread formula.
- The book recommends focusing on one pair initially, possibly two, and mentions EURUSD as an example because of tight spreads (p.4). This is guidance, not a mandatory instrument restriction.
- London time is given as UTC+1. London Kill Zone: 07:00–10:00; New York Kill Zone: 13:00–16:00 (p.6). Daylight-saving/time-zone conversion behavior is not fully specified.

## 2. Pricing: premium and discount

- Use the 50% midpoint of the relevant impulse leg to distinguish premium and discount (pp.7, 20–24).
- Prefer buys in discount and sells in premium, subject to the book's POI and execution conditions.
- The exact swing-selection algorithm for every market condition is not fully formalized in the book. Do not substitute an external swing algorithm.

## 3. Market structure and expectational orderflow

- Higher-timeframe BOS is confirmed by candle-body close, not wick (p.11).
- On 1-minute and seconds timeframes, wicks count for breaks (p.11; also p.36).
- Trend confirmation requires two highs or two lows as described by the book. The first BOS alone leaves trend unconfirmed; either direction remains possible until confirmation (p.11).
- A confirmed trend remains in force until a qualifying candle-body close breaks it (p.19).
- Timeframe hierarchy: Daily overrides 4H; 4H overrides 15M (p.19).
- Daily, 4H and 15M are used for analysis; 4H is macro structure and 15M is micro structure. Daily supplies context for 4H pricing and trend-end context (p.16).
- 1M is for execution, not continuous market analysis (p.17).
- If no clean 15M POI is present, the book mentions cycling 10M–30M (p.16); the exact selection procedure is unspecified.

## 4. Supply and demand / POI selection

- Demand: from the top of the body of the last down candle to the bottom wick before bullish momentum.
- Supply: from the top wick to the bottom of the body of the last up candle before bearish momentum (p.26).
- If the wick is larger than the body, the book says to pull just the wick; if unsure, use the described basic method (p.21).
- The relevant candle is the candle before momentum; ranges, pivots and wicks can all be relevant (p.21, p.26).
- Momentum is required for an order block / supply-demand zone to qualify. The best POIs create new structure (p.26).
- Enter on mitigation of the POI (p.26). Exact mitigation fill rules and any tolerance are not specified.
- Prefer unmitigated POIs (p.45).

## 5. Liquidity and inducement

- Be aware of liquidity, including equal highs/lows and resting orders. A sweep followed by an impulse in the opposite direction can support a trade idea when aligned with trend and other confluences (p.31).
- Range expansion may sweep buy-side or sell-side liquidity 2–4 times before the move. Assess equal highs/lows, engulfing candle and aggressiveness of reaction (p.32). The book does not define a numeric engulfing or aggressiveness threshold.
- Inducement is liquidity dropped before an order block / POI (p.33).
- A POI with inducement still intact is considered stronger. If inducement is swept and a new extreme is created without touching the POI, the POI's likelihood of holding is lower. An aggressive impulse with no inducement is also lower probability (p.34).
- Exact inducement detection and scoring formula are not specified. Do not invent one.

## 6. Protected and targeted highs/lows

- A low that makes a new high is a strong / protected low; a high that makes a new low is a strong / protected high (p.35).
- If price fails to continue making a new high, the low is weak / targeted. If price fails to continue making a new low, the high is weak / targeted (p.35).
- Take orders from strong points and take profits at weak points (p.35).
- HTF break requires candle-body close; on 1M and below, wick breaks count (p.36).
- The exact pivot-identification algorithm is not fully specified.

## 7. Flip zones and CHoCH

- S2D / D2S flip zones can provide continuation; a flip alone is not sufficient (p.37).
- Countertrend trades require CHoCH paired with a higher-timeframe POI (15M and above) (p.37).
- CHoCH is described with a liquidity sweep followed by movement in the opposite direction, paired with an HTF POI (p.38).
- A flip does not necessarily require a liquidity sweep and may be continuation after leaving a POI (p.38).
- Keep flip and CHoCH as distinct concepts; do not collapse them into one signal.
- Exact candle/price rules for flip confirmation and CHoCH are not fully formalized.

## 8. Execution sequence from the book's example

The book's example (p.40) describes:
1. 4H bullish trend and price in discount.
2. Price taps 4H demand.
3. 15M CHoCH occurs.
4. Identify the 15M demand that caused the CHoCH.
5. Wait for 1M CHoCH and 1M flip.
6. Execute from the 1M setup.
7. Target weak 15M highs.

This is an example sequence, not permission to invent missing exact trigger calculations. The book also discusses London Kill Zone context in the example.

## 9. Trade management

- The book gives an EURUSD-specific example: when stop loss is under 2.5 pips, take 20% at 4R and leave the remainder open (p.39).
- When stop loss is over 2.5 pips, move stop to entry once the first opposing 1M supply/demand is broken (p.39).
- These are book examples and must not be generalized automatically to Gold or other symbols.
- Partial exits may be used; targeting nearer weak highs/lows on smaller timeframes can provide quicker payout (p.42).
- Protecting capital is emphasized (p.39).
- The book does not provide a universal position-sizing formula or universal RR floor.

## 10. Reaction points

- Aggressive V-shaped recovery can indicate reversal; repeated failed reactions can indicate supply holding, confirmed by demand breaks / CHoCH / flip (pp.43–44).
- No numerical definition of aggressive reaction or number of failures is specified.

## 11. Book checklist (p.45)

### Daily
- Structure.
- Premium / discount.
- Daily is not necessary for intraday execution, but assess 4H relative to Daily.

### 4H
- Structure.
- Premium / discount.
- POIs, especially those that create new structure.

### 15M
- Structure.
- Premium / discount.
- Swing points.
- Unmitigated areas.
- POIs, especially those that create new structure and have inducement intact.
- Inducement.
- Liquidity.
- CHoCH.

The book states: “Structure is king” and remains valid until a candle-body close breaks it.

## 12. Backtesting and discipline

- Backtest repeatedly; follow a plan and SOP; maintain discipline (p.46).
- A no-trade outcome is valid when the book's conditions are absent.

## 13. Explicitly unspecified — do not invent

- Exact swing/pivot algorithm.
- Numeric momentum threshold.
- Exact engulfing / reaction-strength threshold.
- Exact inducement detection algorithm and scoring.
- Exact POI mitigation fill/tolerance.
- Exact flip confirmation candle rule.
- Exact CHoCH algorithm beyond the conceptual description.
- Universal stop placement formula beyond the book's examples.
- Universal risk percentage, position sizing, or minimum RR.
- Automated news source and blackout interval.
- Broker-specific spread conversion and timezone/DST implementation.
- Exact handling of gaps, missing candles, and ambiguous structure.

Any software behavior depending on these items must remain disabled or require a user-approved interpretation clearly labeled as an addition—not as a book rule.
