import json
from datetime import timedelta
from pathlib import Path
import tempfile
import pandas as pd
import streamlit as st
from python.yahoo_market_data import download_yahoo_timeframes, empty_annotations, FX_PAIRS, yahoo_instrument_label

ROOT = Path(__file__).resolve().parent
RULES = json.loads((ROOT / "python" / "book_rules.json").read_text(encoding="utf-8"))

st.set_page_config(page_title="Trading Bible | Precision Markets Method", layout="wide")
st.title("Trading Bible")
st.caption("Stage 10 is the primary workspace | All application times: IST (Asia/Kolkata, UTC+05:30)")
st.warning("Research / development only. No automatic chart-event detection, live signals or MT4 orders.")
st.markdown("**Source policy:** The book is the sole authority for trading logic. Unspecified rules remain disabled.")

tabs = st.tabs(["Stage 10 · Synchronized Replay", "Historical Performance", "Stage 9 · Analyzer", "Book Rule Register"])

with tabs[0]:
    st.header("Stage 10 — Synchronized Historical Chart Replay")
    st.write("Download candles automatically from Yahoo Finance, or optionally upload your own OHLC files.")
    st.warning("Yahoo intraday history is limited and provider-controlled. The 1M interval limits the common replay window. 4H candles are derived from 1H data.")
    asset_choice = st.selectbox("Yahoo instrument", ["EURUSD", "GOLD_FUTURES"] + FX_PAIRS, format_func=lambda x: "Gold futures (GC=F)" if x == "GOLD_FUTURES" else yahoo_instrument_label(x), key="s10_yahoo_pair")
    custom_pair = st.text_input("Or enter another Yahoo FX pair (optional)", placeholder="e.g. EURUSD or USDINR", key="s10_custom_pair").strip().upper()
    asset = custom_pair if custom_pair else asset_choice
    if st.button("Download Yahoo candles and load replay", type="primary"):
        try:
            with st.spinner("Downloading Yahoo candles..."):
                downloaded, details = download_yahoo_timeframes(asset)
            st.session_state["s10_yahoo_candles"] = downloaded
            st.session_state["s10_yahoo_info"] = details
            st.success("Yahoo candles downloaded.")
        except Exception as exc:
            st.error(f"Yahoo download failed: {exc}")
    if "s10_yahoo_candles" in st.session_state:
        for tf, detail in st.session_state["s10_yahoo_info"].items():
            st.write(f"- {tf}: {detail}")
    st.divider()
    st.write("Optional: upload your own 4H, 15M and 1M OHLC files.")
    st.caption("Naive timestamps in CSV are interpreted as IST. Timezone-aware timestamps are converted to IST. Book kill zones displayed in IST: London 11:30–14:30; New York 17:30–20:30 (fixed conversion from the book’s UTC+1 times).")
    c4, c15, c1 = st.columns(3)
    with c4: file4 = st.file_uploader("4H candles CSV", type=["csv"], key="s10_4h")
    with c15: file15 = st.file_uploader("15M candles CSV", type=["csv"], key="s10_15m")
    with c1: file1 = st.file_uploader("1M candles CSV", type=["csv"], key="s10_1m")
    annotation_file = st.file_uploader("Manually reviewed chart annotations CSV", type=["csv"], key="s10_annotations")
    yahoo_ready = "s10_yahoo_candles" in st.session_state
    upload_ready = all([file4, file15, file1])
    if yahoo_ready or upload_ready:
        try:
            from python.historical_chart_replay import load_candles, load_annotations, build_replay_figure, available_trade_ids
            from python.stage10_replay_engine import normalize_candles_ist, normalize_annotations_ist, synchronized_snapshot
            if yahoo_ready:
                candles = {tf: normalize_candles_ist(load_candles(df)) for tf, df in st.session_state["s10_yahoo_candles"].items()}
            else:
                candles = {
                    "4H": normalize_candles_ist(load_candles(pd.read_csv(file4))),
                    "15M": normalize_candles_ist(load_candles(pd.read_csv(file15))),
                    "1M": normalize_candles_ist(load_candles(pd.read_csv(file1))),
                }
            annotations = normalize_annotations_ist(load_annotations(pd.read_csv(annotation_file))) if annotation_file else normalize_annotations_ist(empty_annotations())
            min_time = max(df.timestamp.min() for df in candles.values())
            max_time = min(df.timestamp.max() for df in candles.values())
            one_minute = candles["1M"]
            replay_times = one_minute[(one_minute.timestamp >= min_time) & (one_minute.timestamp <= max_time)].timestamp
            if replay_times.empty:
                st.error("The three uploaded timeframe files do not have an overlapping time range.")
            else:
                trade_options = ["ALL"] + available_trade_ids(annotations)
                selected_trade = st.selectbox("Trade filter", trade_options)
                selected_index = st.slider("Candle-by-candle replay · shared IST cursor", 0, len(replay_times)-1,
                                            len(replay_times)-1, 1)
                cursor = replay_times.iloc[selected_index]
                st.metric("Replay time (IST)", cursor.strftime("%d-%b-%Y %H:%M"))
                visible_candles, visible_annotations = synchronized_snapshot(candles, annotations, cursor)
                if selected_trade != "ALL":
                    visible_annotations = visible_annotations[visible_annotations.trade_id.astype(str) == selected_trade]
                for timeframe in ["4H", "15M", "1M"]:
                    st.subheader(f"{timeframe} chart")
                    if visible_candles[timeframe].empty:
                        st.info(f"No completed {timeframe} candle at this replay cursor.")
                    else:
                        fig = build_replay_figure(visible_candles[timeframe], visible_annotations, timeframe, selected_trade)
                        fig.update_layout(title=f"{timeframe} · As of {cursor.strftime('%d-%b-%Y %H:%M')} IST")
                        st.plotly_chart(fig, use_container_width=True, key=f"s10_{timeframe}_chart")
                st.subheader("Visible annotations")
                st.dataframe(visible_annotations.sort_values(["timestamp", "timeframe"]), use_container_width=True)
                st.download_button("Download visible annotations (IST)", visible_annotations.to_csv(index=False).encode("utf-8"),
                                   "visible_annotations_IST.csv", "text/csv")
        except Exception as exc:
            st.error(f"Replay could not be rendered: {exc}")
    else:
        st.info("Download Yahoo candles above, or upload all three timeframe candle files. Annotation CSV is optional.")
    st.download_button("Download chart annotation template",
        (ROOT / "templates" / "historical_chart_annotations.csv").read_bytes(),
        "historical_chart_annotations.csv", "text/csv")

with tabs[1]:
    st.header("Historical Execution Ledger and Performance Report")
    st.write("This simulator calculates results only from fills that you explicitly provide. It never invents entries, exits, quantity or costs.")
    st.caption("Use one instrument and one P&L currency per ledger. Include actual fees; use actual fill prices that already reflect spread/slippage.")
    st.download_button("Download execution ledger template",
        (ROOT / "templates" / "historical_execution_ledger.csv").read_bytes(),
        "historical_execution_ledger.csv", "text/csv")
    ledger_file = st.file_uploader("Upload execution ledger CSV", type=["csv"], key="execution_ledger")
    if ledger_file:
        try:
            from python.stage10_replay_engine import simulate_execution_ledger, performance_report
            ledger = pd.read_csv(ledger_file)
            result = simulate_execution_ledger(ledger)
            report = performance_report(result)
            a,b,c,d = st.columns(4)
            a.metric("Closed / partial trades", report["trades"])
            b.metric("Win rate", "—" if report["win_rate_pct"] is None else f'{report["win_rate_pct"]:.2f}%')
            c.metric("Net P&L", f'{report["net_pnl"]:.4f}')
            d.metric("Profit factor", "—" if report["profit_factor"] is None else f'{report["profit_factor"]:.3f}')
            e,f,g = st.columns(3)
            e.metric("Gross P&L", f'{report["gross_pnl"]:.4f}')
            f.metric("Fees", f'{report["fees"]:.4f}')
            g.metric("Max drawdown", "—" if report["max_drawdown"] is None else f'{report["max_drawdown"]:.4f}')
            st.dataframe(result, use_container_width=True)
            st.download_button("Download trade results", result.to_csv(index=False).encode("utf-8"),
                               "historical_trade_results.csv", "text/csv")
            st.caption("Metrics are in the ledger's price-value units. This is not account return or R-multiple reporting. Do not combine different instruments/currencies in one ledger.")
        except Exception as exc:
            st.error(f"Ledger could not be calculated: {exc}")

with tabs[2]:
    st.header("Stage 9 — Yahoo Historical Chart Review and Analyzer")
    st.write("Use Yahoo Finance candles to review historical price action, then record the book-defined facts for Stage 9. Yahoo candles do not automatically establish BOS, POI, inducement, CHoCH, flip or entry conditions.")
    s9_choice = st.selectbox("Stage 9 Yahoo instrument", ["EURUSD", "GOLD_FUTURES"] + FX_PAIRS, format_func=lambda x: "Gold futures (GC=F)" if x == "GOLD_FUTURES" else yahoo_instrument_label(x), key="s9_asset")
    s9_custom_pair = st.text_input("Or enter another Yahoo FX pair (optional)", placeholder="e.g. EURUSD or USDINR", key="s9_custom_pair").strip().upper()
    s9_asset = s9_custom_pair if s9_custom_pair else s9_choice
    if st.button("Download Yahoo history for Stage 9", key="s9_download"):
        try:
            with st.spinner("Downloading Yahoo historical candles..."):
                s9_data, s9_info = download_yahoo_timeframes(s9_asset)
            st.session_state["s9_yahoo_candles"] = s9_data
            st.session_state["s9_yahoo_info"] = s9_info
            st.session_state["s9_yahoo_asset"] = s9_asset
            st.success("Historical candles loaded for manual review.")
        except Exception as exc:
            st.error(f"Yahoo historical download failed: {exc}")
    if "s9_yahoo_candles" in st.session_state:
        st.caption(f"Loaded instrument: {st.session_state['s9_yahoo_asset']} · All chart timestamps in IST")
        for tf, detail in st.session_state["s9_yahoo_info"].items():
            st.write(f"- {tf}: {detail}")
        from python.historical_chart_replay import build_replay_figure
        s9_candles = st.session_state["s9_yahoo_candles"]
        for tf in ["4H", "15M", "1M"]:
            st.subheader(f"{tf} historical price chart")
            st.plotly_chart(build_replay_figure(s9_candles[tf], empty_annotations(), tf),
                            use_container_width=True, key=f"s9_{tf}_chart")
        st.warning("Yahoo's 1M history is short (requested 7 days); 15M is requested for 60 days. Stage 9's 1M sequence review can only be completed where 1M candles are available. Missing history must not be reconstructed or guessed.")
    template_path = ROOT / "templates" / "historical_trade_annotations.csv"
    st.download_button("Download Stage 9 analysis template", template_path.read_bytes(),
                       "historical_trade_annotations.csv", "text/csv")
    if "s9_yahoo_candles" in st.session_state:
        if st.button("Create blank Stage 9 review rows from Yahoo dates", key="s9_template_dates"):
            dates = sorted(pd.to_datetime(st.session_state["s9_yahoo_candles"]["15M"]["timestamp"]).dt.strftime("%Y-%m-%d").unique())
            header = pd.read_csv(template_path, nrows=0).columns.tolist()
            skeleton = pd.DataFrame([{c: "" for c in header} for _ in dates])
            skeleton["trade_id"] = [f"REVIEW-{day}" for day in dates]
            skeleton["date"] = dates
            skeleton["instrument"] = st.session_state["s9_yahoo_asset"]
            st.session_state["s9_review_template"] = skeleton
        if "s9_review_template" in st.session_state:
            st.dataframe(st.session_state["s9_review_template"], use_container_width=True)
            st.download_button("Download blank historical review rows", st.session_state["s9_review_template"].to_csv(index=False).encode("utf-8"), "stage9_yahoo_review_template.csv", "text/csv")
            st.caption("These are blank review rows, not detected trades or signals. Fill them only after manually reviewing the charts against the book.")
    uploaded = st.file_uploader("Upload completed manually reviewed historical trades CSV", type=["csv"], key="stage9_csv")
    if uploaded:
        try:
            from python.historical_chart_analyzer import analyze_csv, summarize_results
            with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tmp:
                tmp.write(uploaded.getvalue()); input_path = Path(tmp.name)
            results = analyze_csv(input_path); summary = summarize_results(results)
            a,b,c,d = st.columns(4)
            a.metric("Trades", summary["total"]); b.metric("Sequence complete", summary["sequence_complete"])
            c.metric("No trade", summary["no_trade"]); d.metric("Manual / invalid", summary["unspecified_or_manual"] + summary["invalid"])
            frame = pd.DataFrame(results); st.dataframe(frame, use_container_width=True)
            st.download_button("Download Stage 9 results", frame.to_csv(index=False).encode("utf-8"),
                               "trading_bible_historical_analysis.csv", "text/csv")
        except Exception as exc:
            st.error(f"Historical analysis failed: {exc}")

with tabs[3]:
    st.header("Book Rule Register")
    a,b,c = st.columns(3)
    a.metric("Rules catalogued", len(RULES["rules"]))
    b.metric("Validated rule modules", sum(x["status"] == "implemented_and_validated" for x in RULES["rules"]))
    c.metric("MT4 execution", "DISABLED")
    for topic in dict.fromkeys(r["topic"] for r in RULES["rules"]):
        with st.expander(topic):
            for rule in [x for x in RULES["rules"] if x["topic"] == topic]:
                st.markdown(f'**{rule["id"]}** · {rule["status"]} · pages {rule["source_pages"]}')
                st.write(rule["rule"])
    st.error("NO LIVE SIGNALS OR ORDERS — source-derived rules and historical validation are not yet approved for execution.")
