# Stage 2 — Premium and Discount

## Source basis

Precision Markets, *The Trading Bible – Supply/Demand & Liquidity Concepts*, PDF pages 20–24 (pricing section), with timeframe context from pages 14–16 and 19.

## Rules transcribed into this stage

1. The book's pricing model uses a simple 0%, 50%, 100% fib setting. This implementation uses only the 50% midpoint; it does not introduce other Fibonacci levels.
2. Sell from premium and buy from discount (page 20).
3. In a bullish trend, draw the range from the start of the impulse to its end. The impulse must break structure and confirm trend continuation. Wait for discount (the lower 50%) before buying again (page 21).
4. In the bullish 4H example, shorts up to 50% are described as possible; shorts after 50% are lower probability. The book describes 15M becoming bearish during the retracement, which is expected to end with the 4H trend likely continuing (page 21).
5. In the 15M example, the book describes a short into the 50% zone, then looking for longs again once price taps discount. It explicitly says not to chase price and to accept no trade when the setup does not arrive (page 22).
6. In a bearish trend, draw the range from the start of the impulse to its end; structure must be broken. The book says not to look for another sell until price returns to premium (page 23).
7. Page 24 describes an advanced buy from the only unmitigated demand as valid up to the 50% zone minimum, with the sell coming from the extreme. This is retained as a source example, not converted into a general entry rule.

## Implemented calculation

The caller supplies:
- trend direction (bullish/bearish);
- impulse start price;
- impulse end price;
- current price;
- explicit confirmation that the impulse broke structure and confirmed trend continuation.

The module calculates:
- lower endpoint and upper endpoint (the 0%/100% range);
- 50% midpoint = (impulse start + impulse end) / 2;
- current price classification: below midpoint = discount, equal = equilibrium, above midpoint = premium.

The endpoint order is validated against the supplied trend. The module does not identify the impulse or confirm the structure break itself.

## Deliberately not automated

- **Impulse selection:** The book says start-to-end of the impulse but does not provide a mechanical swing/impulse discovery algorithm. The endpoints must be explicitly marked.
- **Structure-break confirmation:** Must be supplied by the Stage 1/source-based chart process; this module does not infer it.
- **Exact handling of the page 24 advanced example:** It remains descriptive; its execution details are not fully specified in this pricing section.
- **Price exactly at 50%:** Classified as equilibrium. The book names the 50% line equilibrium; it does not specify a separate trade action at exact equality.
- **Entry, stop, target, risk, order sizing:** Not produced by Stage 2.

## Important scope

Pricing classification is context, not a trade signal. A discount reading alone does not authorize a buy, and a premium reading alone does not authorize a sell. The book's separate market-structure, POI, liquidity, inducement, CHoCH and execution conditions remain required.

## Tests

Run:
```bash
python -m unittest discover -s tests -v
```
