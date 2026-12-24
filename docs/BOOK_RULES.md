# Trading Bible — Source Rule Specification

**Sole source:** *The Trading Bible – Supply/Demand & Liquidity Concepts*, Precision Markets, 46-page PDF supplied by the user.

**Authority rule:** This records the book's method only. No general trading knowledge is added. Where the book does not define an exact algorithm, threshold, or parameter, mark it **UNSPECIFIED — DO NOT GUESS**.

## 1. Foundations
- Price-action method; the book says no indicators other than the inside bar (p.2).
- Check high-impact news and avoid trading during it. If already in a trade, reduce risk / consider partial or break-even management as described (p.3). Exact blackout interval and calendar provider are unspecified.
- Spread and broker costs matter; account for them in entries and stops (p.5). No universal spread formula is specified.
- Focus on one pair initially, possibly two; EURUSD is mentioned as an example due to tight spreads (p.4), not a mandatory restriction.
- London time is given as UTC+1. London Kill Zone 07:00–10:00; New York Kill Zone 13:00–16:00 (p.6). DST conversion details are unspecified.

## 2. Premium and discount
- Use the 50% midpoint of the relevant impulse leg (pp.7, 20–24).
- Prefer buys in discount and sells in premium, subject to POI and execution conditions.
- Exact swing-selection algorithm is not fully formalized; do not substitute an external swing algorithm.

## 3. Market structure and expectational orderflow
- HTF BOS is confirmed by candle-body close, not wick (p.11).
- On 1M and seconds timeframes, wicks count for breaks (p.11, p.36).
- Trend confirmation requires two highs or two lows as described. First BOS alone leaves trend unconfirmed; either direction remains possible until confirmation (p.11).
- Confirmed trend remains until a qualifying candle-body close breaks it (p.19).
- Daily overrides 4H; 4H overrides 15M (p.19).
- D1/4H/15M analysis: 4H macro, 15M micro; Daily gives 4H context (p.16).
- 1M is for execution, not continuous analysis (p.17).
- If no clean 15M POI, book mentions cycling 10M–30M (p.16); exact selection procedure unspecified.

## 4. Supply, demand and POI
- Demand: top of body of last down candle to bottom wick before bullish momentum.
- Supply: top wick to bottom of body of last up candle before bearish momentum (p.26).
- If wick is larger than body, pull just the wick; if unsure, use the basic method (p.21).
- The relevant candle is the candle before momentum; ranges, pivots and wicks can be relevant (p.21, p.26).
- Momentum is required; best POIs create new structure (p.26).
- Enter on mitigation (p.26); exact fill/tolerance unspecified.
- Prefer unmitigated POIs (p.45).

## 5. Liquidity and inducement
- Observe liquidity including equal highs/lows. Sweep followed by opposite impulse can support an idea when aligned with trend and other confluences (p.31).
- Range expansion may sweep buy-side or sell-side liquidity 2–4 times. Assess equal highs/lows, engulfing candle and aggressiveness of reaction (p.32); numeric thresholds unspecified.
- Inducement is liquidity dropped before an order block / POI (p.33).
- Intact inducement strengthens a POI. If swept and a new extreme forms without touching the POI, the POI is weaker. Aggressive impulse without inducement is lower probability (p.34).
- Exact inducement detection/scoring is unspecified.

## 6. Protected and targeted highs/lows
- A low that makes a new high is a strong/protected low; a high that makes a new low is a strong/protected high (p.35).
- Failure to continue making a new high makes the low weak/targeted; failure to continue making a new low makes the high weak/targeted (p.35).
- Take orders from strong points and profits at weak points (p.35).
- HTF break requires body close; 1M and below wick breaks count (p.36). Exact pivot algorithm unspecified.

## 7. Flip zones and CHoCH
- S2D/D2S flips can provide continuation; a flip alone is insufficient (p.37).
- Countertrend trades require CHoCH paired with HTF POI (15M and above) (p.37).
- CHoCH is described as liquidity sweep followed by opposite-direction movement, paired with HTF POI (p.38).
- A flip does not necessarily require a sweep and may be continuation after leaving a POI (p.38).
- Flip and CHoCH are distinct concepts. Exact confirmation rules are not fully formalized.

## 8. Execution example
The book's example (p.40): 4H bullish trend and discount → tap 4H demand → 15M CHoCH → identify 15M demand that caused CHoCH → wait for 1M CHoCH and 1M flip → execute → target weak 15M highs. This example does not authorize inventing missing trigger calculations.

## 9. Management
- EURUSD-specific example: SL under 2.5 pips: take 20% at 4R and leave remainder open (p.39).
- SL over 2.5 pips: move SL to entry once first opposing 1M supply/demand is broken (p.39).
- Do not generalize these examples automatically to Gold or other symbols.
- Partial exits may be used; smaller-timeframe weak highs/lows can provide quicker payout (p.42).
- Capital protection is emphasized (p.39). Universal position sizing and minimum RR are not specified.

## 10. Reaction points
- Aggressive V-shaped recovery can indicate reversal; repeated failed reactions can indicate supply holding, confirmed by demand breaks / CHoCH / flip (pp.43–44).
- Numerical definition of aggressive reaction or failure count is unspecified.

## 11. Checklist (p.45)
**Daily:** structure; premium/discount. Daily is not necessary for intraday execution, but assess 4H relative to Daily.

**4H:** structure; premium/discount; POIs, especially those creating new structure.

**15M:** structure; premium/discount; swing points; unmitigated areas; POIs (preferably creating new structure with inducement intact); inducement; liquidity; CHoCH.

The book states “Structure is king” and remains valid until a candle-body close breaks it.

## 12. Backtesting and discipline
Backtest repeatedly; follow a plan and SOP; maintain discipline (p.46). No-trade is valid when book conditions are absent.

## 13. Unspecified — do not invent
- Exact swing/pivot algorithm.
- Numeric momentum threshold.
- Exact engulfing/reaction-strength threshold.
- Exact inducement detection and scoring.
- Exact POI mitigation fill/tolerance.
- Exact flip confirmation candle rule.
- Exact CHoCH algorithm beyond conceptual description.
- Universal stop formula beyond book examples.
- Universal risk percentage, position sizing, or minimum RR.
- Automated news source and blackout interval.
- Broker-specific spread conversion and timezone/DST implementation.
- Exact handling of gaps, missing candles and ambiguous structure.

Any behavior depending on these must remain disabled or require explicit user-approved interpretation clearly labeled as an addition, never as a book rule.
