# Trading Bible — Precision Markets Method

This repository is being rebuilt as a faithful software implementation of the user-supplied *The Trading Bible – Supply/Demand & Liquidity Concepts* by Precision Markets.

## Non-negotiable source policy
The book is the sole authority for trading logic. No external indicators, concepts, thresholds, filters, or assumptions are added. If the book does not specify an algorithm, it is marked **UNSPECIFIED — DO NOT GUESS**.

## Current build
- `docs/BOOK_RULES.md`: structured extraction of the book's rules and unspecified items.
- `python/book_rules.json`: machine-readable rule register with page references and implementation status.
- `python/trading_bible_engine.py`: fail-closed engine scaffold; returns `NO TRADE` until rules are implemented and validated.
- `app.py`: Streamlit rule-register interface.
- `mt4/Experts/TradingBible_Execution_EA.mq4`: disabled EA scaffold; no orders.

## Run
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Status
This is the first source-specification build, not a completed trading system. It intentionally does not produce entries, stops, targets, position sizes, or live orders. Ambiguous or unspecified book details must not be invented.

## Future user additions
Any separately requested constraint (for example, a minimum RR) must be labeled as a user addition and kept distinct from the book's rules.
