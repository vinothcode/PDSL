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
    st.write("Upload separate historical OHLC files for each timeframe and one manually marked annotation file. The app does not infer chart events.")
    st.markdown("**Each OHLC CSV:** timestamp, open, high, low, close.")
    st.markdown("**Annotation CSV:** trade_id, timeframe, timestamp, annotation_type, price, zone_low, zone_high, zone_start, zone_end, direction, label, notes.")
    st.caption("Types: BOS, CHoCH, flip, liquidity_sweep, inducement, supply_zone, demand_zone, POI, entry, stop_loss, target, management_event, protected/targeted highs/lows and structure_level.")
    col4,col15,col1=st.columns(3)
    with col4: file4=st.file_uploader("4H candles CSV",type=["csv"],key="stage10_4h")
    with col15: file15=st.file_uploader("15M candles CSV",type=["csv"],key="stage10_15m")
    with col1: file1=st.file_uploader("1M candles CSV",type=["csv"],key="stage10_1m")
    annotation_file=st.file_uploader("Manually marked annotations CSV",type=["csv"],key="stage10_annotations")
    if annotation_file and any([file4,file15,file1]):
        try:
            from python.historical_chart_replay import load_candles,load_annotations,build_replay_figure,available_trade_ids
            annotations=load_annotations(pd.read_csv(annotation_file))
            files={"4H":file4,"15M":file15,"1M":file1}
            candles_by_tf={tf:load_candles(pd.read_csv(f)) for tf,f in files.items() if f is not None}
            c1,c2,c3=st.columns(3)
            c1.metric("Annotation rows",len(annotations))
            c2.metric("Trades",len(available_trade_ids(annotations)))
            c3.metric("Candle timeframes",len(candles_by_tf))
            trade_options=["ALL"]+available_trade_ids(annotations)
            selected_trade=st.selectbox("Select trade",trade_options)
            for timeframe in ["4H","15M","1M"]:
                subset=annotations[annotations["timeframe"]==timeframe]
                if timeframe not in candles_by_tf:
                    st.info(f"Upload the {timeframe} candle CSV to display this chart.")
                elif subset.empty:
                    st.info(f"No {timeframe} annotations supplied.")
                else:
                    st.plotly_chart(build_replay_figure(candles_by_tf[timeframe],annotations,timeframe,selected_trade),
                                    use_container_width=True,key=f"replay_{timeframe}")
            st.subheader("Selected trade annotations")
            view=annotations if selected_trade=="ALL" else annotations[annotations["trade_id"].astype(str)==selected_trade]
            st.dataframe(view.sort_values(["timeframe","timestamp"]),use_container_width=True)
            st.download_button("Download filtered annotations",view.to_csv(index=False).encode("utf-8"),
                               file_name="filtered_trade_annotations.csv",mime="text/csv")
        except Exception as exc:
            st.error(f"Could not render replay: {exc}")
    else:
        st.info("Upload at least one timeframe's candles and the annotation CSV to begin replay.")
    st.download_button("Download annotation example CSV",(ROOT/"templates"/"historical_chart_annotations.csv").read_bytes(),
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
