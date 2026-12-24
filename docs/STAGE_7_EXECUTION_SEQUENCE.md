# Stage 7 — Complete 4H → 15M → 1M Execution Sequence

## Source basis
Precision Markets, *The Trading Bible – Supply/Demand & Liquidity Concepts*, pages 16–17 and 40–42.

## Book sequence (bullish worked example, p.40)
1. 4H bullish trend while price is in discount.
2. Identify the 4H demand POI and wait for price to tap it.
3. The 15M completes CHoCH after tapping 4H demand.
4. Identify the 15M demand that caused the 15M CHoCH.
5. Wait for 1M CHoCH and a 1M flip.
6. Execute according to the plan.
7. Use the weak 15M high as the target.

The example says both 4H and 15M legs are in discount and illustrates entry during London Killzone. Pages 16–17 define 4H as macro, 15M as micro, and 1M as execution only. The 1M chart is not for continuous analysis. If the specified setup does not occur, do not enter.

## Implemented
- A fail-closed ordered checklist for the bullish example.
- Missing any required component returns NO TRADE and identifies the first missing step.
- The target is explicitly recorded as the weak 15M high; the target price must be supplied.
- Kill-zone presence is recorded as context, not a hard gate, because the book's worked example does not establish it as a universal mandatory condition.
- No trade order is sent and no position size is calculated.

## Unspecified — do not guess
- The book's worked example is bullish; an automated bearish mirror sequence is not inferred here.
- Automatic detection of the 4H trend, discount legs, POIs, POI tap, 15M/1M CHoCH, 1M flip, and weak 15M target.
- The exact mechanical 1M flip confirmation algorithm.
- Entry price, stop placement, lot size, spread adjustment, and execution mechanics are not newly invented by this stage; management rules are handled separately in Stage 8.
- Whether every trade must occur in a kill-zone.

## Scope
This stage validates explicitly marked chart facts in the book's order. It is a sequence gate, not an autonomous chart-reading engine or order execution system.
