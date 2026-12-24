# Stage 3 — Supply, Demand and POI Selection

## Source basis

Precision Markets, *The Trading Bible – Supply/Demand & Liquidity Concepts*, pages 25–27.

## Rules from the book

1. Demand is drawn from the top of the body of the last down candle to its bottom wick before the bullish momentum candle (p.26).
2. Supply is drawn from the top wick of the last up candle to the bottom of its body before the bearish momentum candle (p.26).
3. The relevant candle is the candle immediately before momentum, including when the structure appears as a range, pivot or wick (pp.26–27).
4. Momentum is required for a supply/demand zone to be considered an order block. The best order blocks create new structure (p.26).
5. The best POIs create new structure and have resting inducement intact (p.25).
6. Page 27 says that when the relevant supply/demand wick is larger than the body, the author may draw only the wick; if unsure, use the standard method above.

## Implemented

- Standard demand boundary: candle low to top of body.
- Standard supply boundary: bottom of body to candle high.
- Source candle direction is validated: down candle for demand, up candle for supply.
- Caller explicitly supplies the candle immediately before momentum.
- Caller explicitly confirms momentum and whether new structure was created.
- Caller explicitly marks whether inducement remains intact.
- The result is labelled `best_book_criteria` only if both new structure and intact inducement are confirmed.
- Optional unmitigated state is recorded as supplied; no mitigation detection is inferred.
- Wick-only mode is an explicit caller choice, not automatically inferred.

## Unspecified — do not guess

- The book does not define a numeric or algorithmic momentum threshold.
- It does not specify how to detect the start/end of momentum mechanically.
- It does not provide a swing/pivot algorithm for deciding that new structure was created.
- It does not give a numeric wick-versus-body comparison procedure. The caller must explicitly select wick-only mode if applying that page 27 exception.
- It does not define a complete automated mitigation/unmitigated detection rule in this section.
- It does not define a score or ranking among multiple POIs beyond the stated best-POI properties.

## Scope

This module draws and classifies POIs; it does not create entries, stops, targets, orders, or trades. A qualified zone is not by itself an execution signal. Stage 4 will address liquidity and inducement using only the relevant book pages.
