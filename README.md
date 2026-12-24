# PSDL Trading Lab

A Streamlit research interface for the PSDL (Precision Supply–Demand & Liquidity) strategy prototype. It supports Yahoo Finance downloads and MT4 OHLC CSV uploads, multi-timeframe backtesting, trade/equity reports, and CSV/JSON downloads. The MT4 Expert Advisor source remains under `mt4/Experts/`.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. In Streamlit Community Cloud, choose **New app** and connect the repository.
3. Set the main file path to `app.py` and deploy.

No API key is required for Yahoo Finance public downloads. Streamlit deployment does not execute the MT4 EA; the EA must be installed separately in MetaTrader 4.

## Yahoo Finance symbols and limitations

- EURUSD: `EURUSD=X`
- GBPUSD: `GBPUSD=X`
- USDJPY: `JPY=X`
- AUDUSD: `AUDUSD=X`
- USDCAD: `CAD=X`
- USDCHF: `CHF=X`
- XAUUSD selection: `GC=F` (COMEX Gold futures proxy, **not** broker-specific spot XAUUSD)

Yahoo Finance limits intraday history. 1-minute data is generally limited to the latest 7 days; 2–30 minute intervals are generally limited to about 60 days. Availability can vary by ticker and Yahoo service response. Use MT4-exported data for broker-specific validation.

CSV uploads must contain `Time` (or `Datetime`/`Date`), `Open`, `High`, `Low`, `Close`, and optionally `Volume` columns.

## Important research limitations

This is an initial research prototype, not a verified or production-ready trading system. The strategy contains simplified mechanical proxies for discretionary supply/demand, liquidity and structure concepts. Python/MT4 parity has not been established. Spread, slippage, commission, contract specifications, timezone and Gold pricing may differ from a broker. Backtest outputs are not forecasts and do not guarantee future results. No live orders are sent by this Streamlit app.
