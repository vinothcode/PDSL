import json
from pathlib import Path
import tempfile
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
RULES = json.loads((ROOT / "python" / "book_rules.json").read_text(encoding="utf-8"))

st.set_page_config(page_title="Trading Bible | Precision Markets Method", layout="wide")
st.title("Trading Bible")
st.caption("Faithful software implementation of the user-supplied Precision Markets book")
st.warning("Research / development build. Historical annotations only; no live signals or orders.")
st.markdown("**Source policy:** The book is the sole authority for trading logic. Unspecified detection rules remain disabled.")

tabs = st.tabs(["Historical Chart Replay", "Historical Analyzer", "Book Rule Register"])
with tabs[0]:
    st.subheader("Stage 10 — Historical Chart Visualization and Trade Replay")
    st.write("Upload actual OHLC candles and manually marked chart events. Each timeframe is displayed separately; the app does not detect events automatically.")
    st.markdown("**OHLC CSV columns:** `timestamp,open,high,low,close`.")
    st.markdown("**Annotation CSV columns:** `trade_id,timeframe,timestamp,annotation_type,price,zone_low,zone_high,zone_start,zone_end,direction,label,notes`.")
    st.caption("Supported annotation types include BOS, CHoCH, flip, liquidity_sweep, inducement, supply_zone, demand_zone, POI, entry, stop_loss, target, management_event, protected/targeted highs/lows and structure_level.")
    candle_file=st.file_uploader("Upload historical OHLC candles CSV",type=["csv"],key="stage10_candles")
    annotation_file=st.file_uploader("Upload manually marked annotations CSV",type=["csv"],key="stage10_annotations")
    if candle_file and annotation_file:
        try:
            from python.historical_chart_replay import load_candles, load_annotations, build_replay_figure, available_trade_ids
            candles=load_candles(pd.read_csv(candle_file))
            annotations=load_annotations(pd.read_csv(annotation_file))
            c1,c2,c3=st.columns(3)
            c1.metric("Candles",len(candles))
            c2.metric("Annotations",len(annotations))
            c3.metric("Trades",len(available_trade_ids(annotations)))
            trade_options=["ALL"]+available_trade_ids(annotations)
            selected_trade=st.selectbox("Select trade",trade_options)
            for timeframe in ["4H","15M","1M"]:
                subset=annotations[annotations["timeframe"]==timeframe]
                if subset.empty:
                    st.info(f"No {timeframe} annotations supplied. Upload the relevant timeframe annotations to display them.")
                else:
                    st.plotly_chart(build_replay_figure(candles,annotations,timeframe,selected_trade),
                                    use_container_width=True,key=f"replay_{timeframe}")
            st.subheader("Selected trade annotations")
            view=annotations if selected_trade=="ALL" else annotations[annotations["trade_id"].astype(str)==selected_trade]
            st.dataframe(view.sort_values(["timeframe","timestamp"]),use_container_width=True)
            st.download_button("Download filtered annotations",view.to_csv(index=False).encode("utf-8"),
                               file_name="filtered_trade_annotations.csv",mime="text/csv")
        except Exception as exc:
            st.error(f"Could not render replay: {exc}")
    else:
        st.info("Upload both CSV files to begin chart replay.")
    st.download_button("Download annotation example CSV", (ROOT/"templates"/"historical_chart_annotations.csv").read_bytes(),
                       file_name="historical_chart_annotations_example.csv",mime="text/csv")

with tabs[1]:
    st.subheader("Stage 9 — Integrated Historical Chart Analyzer")
    st.write("Upload a CSV of manually reviewed historical trade annotations.")
    template_path=ROOT/"templates"/"historical_trade_annotations.csv"
    st.download_button("Download Stage 9 analysis template",template_path.read_bytes(),
                       file_name="historical_trade_annotations.csv",mime="text/csv")
    uploaded=st.file_uploader("Upload annotated historical trades (CSV)",type=["csv"],key="stage9_csv")
    if uploaded is not None:
        try:
            from python.historical_chart_analyzer import analyze_csv,summarize_results
            with tempfile.NamedTemporaryFile(suffix=".csv",delete=False) as tmp:
                tmp.write(uploaded.getvalue()); input_path=Path(tmp.name)
            results=analyze_csv(input_path); summary=summarize_results(results)
            c1,c2,c3,c4=st.columns(4)
            c1.metric("Trades",summary["total"]); c2.metric("Sequence complete",summary["sequence_complete"])
            c3.metric("No trade",summary["no_trade"]); c4.metric("Manual / invalid",summary["unspecified_or_manual"]+summary["invalid"])
            frame=pd.DataFrame(results); st.dataframe(frame,use_container_width=True)
            st.download_button("Download analysis results",frame.to_csv(index=False).encode("utf-8"),
                               file_name="trading_bible_historical_analysis.csv",mime="text/csv")
        except Exception as exc: st.error(f"Could not analyze CSV: {exc}")

with tabs[2]:
    st.subheader("Book rule register")
    a,b,c=st.columns(3)
    a.metric("Source rules catalogued",len(RULES["rules"]))
    b.metric("Validated rule modules",sum(x["status"]=="implemented_and_validated" for x in RULES["rules"]))
    c.metric("Live order status","DISABLED")
    for topic in dict.fromkeys(r["topic"] for r in RULES["rules"]):
        with st.expander(topic,expanded=False):
            for rule in [x for x in RULES["rules"] if x["topic"]==topic]:
                st.markdown(f"**{rule['id']}** · {rule['status']} · pages {rule['source_pages']}")
                st.write(rule["rule"])
    st.error("NO LIVE SIGNALS — incomplete or manually annotated rules must not generate orders.")
