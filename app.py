from pathlib import Path
import sys
import json
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "python"))
import psdl_engine as engine

st.set_page_config(page_title="PSDL Trading Lab", page_icon="📈", layout="wide")
st.title("📈 PSDL Trading Lab")
st.caption("Supply–Demand • Liquidity Sweep • CHoCH • Multi-timeframe Backtesting")
st.warning("Research/backtesting only. Yahoo Finance data is not broker-grade execution data. No live orders are placed.")

with st.sidebar:
    st.header("Market & data")
    source = st.radio("Data source", ["Yahoo Finance", "Upload CSV"], index=0)
    symbol = st.selectbox("Instrument", ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "USDCHF", "XAUUSD"])
    ticker_override = st.text_input("Yahoo ticker override (optional)", value="")
    if source == "Yahoo Finance":
        interval = st.selectbox("Candle interval", ["1m", "2m", "5m", "15m", "30m", "60m", "1d"], index=0)
        period_options = ["1d", "5d", "7d"] if interval == "1m" else (["1d", "5d", "7d", "1mo", "60d"] if interval in ["2m", "5m", "15m", "30m"] else ["5d", "1mo", "3mo", "6mo", "1y", "2y", "5y"])
        period = st.selectbox("History period", period_options, index=len(period_options)-1)
        st.caption("Yahoo intraday history is restricted. 1-minute data is generally limited to 7 days; 2–30 minute data to about 60 days.")
        st.caption("XAUUSD uses GC=F (COMEX Gold futures), not your broker's spot XAUUSD feed.")
        uploaded = None
    else:
        uploaded = st.file_uploader("Upload OHLC CSV", type=["csv"])
        interval, period = "CSV", "CSV"

    st.header("Risk & execution assumptions")
    start_balance = st.number_input("Starting balance", min_value=100.0, value=10000.0, step=500.0)
    risk_percent = st.number_input("Risk per trade (%)", min_value=0.1, max_value=5.0, value=0.5, step=0.1)
    min_rr = st.number_input("Minimum risk:reward", min_value=1.0, max_value=10.0, value=3.0, step=0.5)
    spread_points = st.number_input("Assumed spread (points)", min_value=0.0, value=12.0, step=1.0)
    point = st.number_input("Point size", min_value=0.000001, value=(0.01 if symbol == "XAUUSD" else 0.00001), format="%.6f")
    use_session = st.checkbox("Apply London session filter (UTC 07:00–16:00)", value=True)
    run = st.button("Run PSDL backtest", type="primary", use_container_width=True)

if run:
    try:
        with st.spinner("Loading market data and running multi-timeframe backtest..."):
            if source == "Yahoo Finance":
                data = engine.fetch_yfinance(symbol, period=period, interval=interval, ticker_override=ticker_override.strip() or None)
                data_source = f"Yahoo Finance · {ticker_override.strip() or engine.YF_TICKERS[symbol]} · {period} · {interval}"
            else:
                if uploaded is None:
                    st.error("Please upload a CSV file first.")
                    st.stop()
                data = engine.load_data(uploaded)
                data_source = f"Uploaded CSV · {uploaded.name}"

            cfg = engine.Config(
                risk_percent=float(risk_percent), min_rr=float(min_rr), fallback_rr=float(min_rr),
                start_balance=float(start_balance), point=float(point),
                assumed_spread_points=float(spread_points),
                session_filter=bool(use_session),
            )
            trades, equity, final_balance = engine.run_backtest(data, cfg)

        st.success(f"Loaded {len(data):,} candles · {data.index.min()} to {data.index.max()}")
        st.caption(f"Data source: {data_source}")
        if len(trades):
            wins = trades[trades.r_multiple > 0]
            losses = trades[trades.r_multiple <= 0]
            gross_profit = float(wins.pnl.sum())
            gross_loss = float(abs(losses.pnl.sum()))
            dd = float(((equity.balance.cummax() - equity.balance) / equity.balance.cummax()).max() * 100) if len(equity) else 0.0
            pf = gross_profit / gross_loss if gross_loss else None
            c1,c2,c3,c4,c5 = st.columns(5)
            c1.metric("Trades", f"{len(trades)}")
            c2.metric("Win rate", f"{len(wins)/len(trades)*100:.1f}%")
            c3.metric("Profit factor", f"{pf:.2f}" if pf is not None else "—")
            c4.metric("Net P&L", f"{trades.pnl.sum():,.2f}")
            c5.metric("Max drawdown", f"{dd:.2f}%")
            st.subheader("Equity curve")
            if len(equity):
                eq = equity.copy()
                eq["time"] = pd.to_datetime(eq["time"])
                st.plotly_chart(px.line(eq, x="time", y="balance", title="Backtest balance"), use_container_width=True)
            st.subheader("Trade log")
            st.dataframe(trades, use_container_width=True, hide_index=True)
            st.download_button("Download trades CSV", trades.to_csv(index=False).encode("utf-8"), f"{symbol}_trades.csv", "text/csv")
            if len(equity):
                st.download_button("Download equity CSV", equity.to_csv(index=False).encode("utf-8"), f"{symbol}_equity.csv", "text/csv")
            summary = {
                "symbol": symbol, "data_source": data_source, "candles": len(data), "trades": len(trades),
                "win_rate_pct": round(len(wins)/len(trades)*100, 2), "profit_factor": pf,
                "net_pnl": float(trades.pnl.sum()), "final_balance": float(final_balance),
                "avg_r": float(trades.r_multiple.mean()), "max_drawdown_pct": dd,
            }
        else:
            summary = {"symbol": symbol, "data_source": data_source, "candles": len(data), "trades": 0,
                       "message": "No qualifying setups. This is a valid result; do not loosen filters just to force trades."}
            st.info(summary["message"])
        with st.expander("Backtest summary JSON"):
            st.json(summary)
        st.download_button("Download summary JSON", json.dumps(summary, indent=2).encode(), f"{symbol}_summary.json", "application/json")
    except Exception as exc:
        st.exception(exc)
else:
    st.markdown("### Workflow")
    st.markdown("1. Choose Yahoo Finance or upload MT4 OHLC data.\n2. Select instrument, timeframe and history period.\n3. Set risk, spread and minimum RR assumptions.\n4. Run the backtest and inspect trades, equity and downloadable reports.")
    st.info("The strategy engine uses higher-timeframe context, M15 liquidity sweep/CHoCH setups, and the selected data interval for execution checks. Validate results against broker data before any live use.")
