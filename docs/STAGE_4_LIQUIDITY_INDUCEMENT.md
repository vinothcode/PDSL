# Stage 4 — Liquidity and Inducement

## Source basis
Precision Markets, *The Trading Bible – Supply/Demand & Liquidity Concepts*, pages 31–34.

## Book rules
1. Liquidity is associated with resting orders and stop losses around marked market points; diagrams show equal highs/lows and trendline liquidity (p.31).
2. A sweep followed by an opposite-direction impulse can be a confluence when it is with trend and supported by other confluences (p.31).
3. In a range, buy-side and sell-side liquidity may be swept 2–4 times before the intended move; this is an observation, not a fixed trigger (p.32).
4. An order block preceded by a liquidity sweep is described as stronger than one without a sweep (p.32).
5. Inducement is liquidity dropped before an order block/POI (p.33).
6. Intact inducement improves the POI's chance of holding (p.34).
7. If inducement is swept and a new high/low is created without touching the POI, the POI's chance of holding on a later return is much lower (p.34).
8. An aggressive impulse with no inducement is described as lower probability (p.34).

## Implemented
- Record buy-side equal highs and sell-side equal lows.
- Exact price equality is testable; visually grouped near-equal points require manual grouping because no tolerance is given.
- Record observed excursion beyond a marked liquidity level. The caller supplies the observed extreme.
- Record whether an opposite impulse followed. This is potential confluence only, not a signal.
- Record sweep count; 2–4 is reported only as the book's observation.
- Classify inducement as intact, swept without POI touch, not present, or uncertain from explicitly supplied sequence facts.

## Unspecified — do not guess
- Equal-high/low tolerance and automatic pivot identification.
- Whether a sweep is defined by wick or body close.
- Mechanical impulse, trend alignment, aggressiveness, or new-extreme detection.
- Automated inducement sequence discovery from raw candles.
- No trade entry, stop, target, sizing, or execution is generated.

## Scope
This stage records/assesses explicitly marked liquidity and inducement facts. Stage 5 addresses protected and targeted highs/lows.
