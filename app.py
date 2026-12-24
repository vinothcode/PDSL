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
st.warning("Research / development build. Annotation-driven historical review only; no live signals or orders.")
st.markdown("**Source policy:** The book is the sole authority for trading logic. Unspecified detection rules remain disabled.")

tabs = st.tabs(["Historical Chart Analyzer", "Book Rule Register"])
with tabs[0]:
    st.subheader("Stage 9 — Integrated Historical Chart Analyzer")
    st.write("Upload a CSV of manually reviewed historical chart annotations. This tool does not infer structure, POIs, liquidity, CHoCH or flips from raw candles.")
    template_path = ROOT / "templates" / "historical_trade_annotations.csv"
    st.download_button("Download annotation CSV template", template_path.read_bytes(),
                       file_name="historical_trade_annotations.csv", mime="text/csv")
    uploaded = st.file_uploader("Upload annotated historical trades (CSV)", type=["csv"])
    if uploaded is not None:
        try:
            from python.historical_chart_analyzer import analyze_csv, summarize_results
            with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tmp:
                tmp.write(uploaded.getvalue())
                input_path = Path(tmp.name)
            results = analyze_csv(input_path)
            summary = summarize_results(results)
            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Trades", summary["total"])
            c2.metric("Sequence complete", summary["sequence_complete"])
            c3.metric("No trade", summary["no_trade"])
            c4.metric("Manual / unspecified", summary["unspecified_or_manual"] + summary["invalid"])
            frame = pd.DataFrame(results)
            st.dataframe(frame, use_container_width=True)
            st.download_button("Download analysis results", frame.to_csv(index=False).encode("utf-8"),
                               file_name="trading_bible_historical_analysis.csv", mime="text/csv")
            st.caption("A complete sequence means the annotated Stage 7 conditions are present; it is not proof of a profitable trade.")
        except Exception as exc:
            st.error(f"Could not analyze this CSV: {exc}")

with tabs[1]:
    st.subheader("Book rule register")
    a,b,c = st.columns(3)
    a.metric("Source rules catalogued", len(RULES["rules"]))
    b.metric("Validated rule modules", sum(x["status"] == "implemented_and_validated" for x in RULES["rules"]))
    c.metric("Live order status", "DISABLED")
    for topic in dict.fromkeys(r["topic"] for r in RULES["rules"]):
        with st.expander(topic, expanded=False):
            for rule in [x for x in RULES["rules"] if x["topic"] == topic]:
                st.markdown(f"**{rule['id']}** · {rule['status']} · pages {rule['source_pages']}")
                st.write(rule["rule"])
    st.error("NO LIVE SIGNALS — incomplete or manually annotated rules must not generate orders.")
