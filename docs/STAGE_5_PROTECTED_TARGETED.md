# Stage 5 — Protected and Targeted Highs/Lows

## Source basis
Precision Markets, *The Trading Bible – Supply/Demand & Liquidity Concepts*, pages 35–36.

## Book rules
1. A low that produces a new high is a strong/protected low; a high that produces a new low is a strong/protected high (p.35).
2. During successive new highs, when price fails to make another new high, the prior low becomes weak/targeted (p.35).
3. During successive new lows, when price fails to make another new low, the prior high becomes weak/targeted (p.35).
4. Orders are taken from strong points and profits are taken at weak points (p.36).
5. Protected levels break by candle-body close on HTF; on 1M or below, wick breaks count. The text specifically says 15M or above uses bodies because wicks are usually liquidity sweeps (p.36).

## Implemented
- Explicitly classify lows/highs from caller-supplied sequence facts.
- Classify a low as protected when it made a new high; classify a high as protected when it made a new low.
- Classify the prior low/high as targeted after the respective continuation sequence fails.
- Return unclassified when sequence facts are incomplete.
- Check protected-level breaks using body close on supported 15M+ timeframes and wick on M1/seconds.
- M2–M14 are reported unspecified.

## Unspecified — do not guess
- Automatic swing/pivot identification and the exact meaning/count of "consistently" making new highs/lows.
- Break handling for timeframes between 1M and 15M.
- Equality exactly at the protected level is not specified as a break; implementation requires strict beyond-level close/wick.
- This stage does not create entries, exits, stop-losses, targets, or orders.

## Scope
This module classifies explicitly supplied swing relationships and checks protected-point breaks. The caller must identify swings and provide sequence facts.
