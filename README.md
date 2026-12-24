# PSDL Trading Lab

Streamlit research/backtesting interface for the Precision Supply–Demand & Liquidity (PSDL) strategy prototype.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Community Cloud
Connect this repository, select the main branch, and set **Main file path** to `app.py`.

## Project package
The complete source bundle (Streamlit app, Python engine, MT4 EA, requirements and setup guide) is available in the companion ZIP linked in the ChatGPT conversation. Extract its contents into this repository if you want to deploy directly from GitHub.

## Data notes
Yahoo Finance symbols: EURUSD=X, GBPUSD=X, JPY=X, AUDUSD=X, CAD=X, CHF=X; XAUUSD uses GC=F (COMEX futures proxy, not broker spot Gold). Yahoo intraday history is restricted. Prefer MT4-exported OHLC data for broker-specific validation.

## Risk and limitations
Research prototype only. The strategy uses simplified mechanical proxies for discretionary supply/demand, liquidity and market structure. Python/MT4 parity is not established. Spread, slippage, commission, broker contract specifications and timezone may materially affect results. No live orders are sent by the Streamlit app. Demo-test the EA before any live consideration.
