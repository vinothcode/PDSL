# Stage 1 — Market Structure & Expectational Orderflow

## Source-derived behavior implemented
- Higher-timeframe structure breaks require candle-body close; wick-only breaks do not qualify.
- 1M and seconds-timeframe breaks count wicks.
- Confirmed trend remains in force until a qualifying body-close break.
- Expectational orderflow priority is Daily > 4H > 15M.
- The book's two-high/two-low confirmation concept is represented only as an explicitly marked input; swing discovery is not guessed.

## Deliberately not automated
The book does not give a mechanical swing/pivot identification formula or a complete algorithm for deciding which two highs/lows confirm trend. Therefore:
- The engine does not find pivots from arbitrary candle windows.
- It does not label HH/HL/LH/LL using an invented lookback.
- It does not guess which swing is protected.
- It does not generate entries from this module.

## Files
- `python/market_structure.py`: rule primitives.
- `tests/test_market_structure.py`: unit tests for explicitly stated rules.

Run tests:
```bash
python -m unittest discover -s tests -v
```

## Book references
Precision Markets, *The Trading Bible – Supply/Demand & Liquidity Concepts*: market structure and timeframe hierarchy, pp. 11, 16–19; protected/targeted break treatment, p. 36.
