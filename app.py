import json
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent
RULES = json.loads((ROOT / "python" / "book_rules.json").read_text(encoding="utf-8"))

st.set_page_config(page_title="Trading Bible | Precision Markets Method", layout="wide")
st.title("Trading Bible")
st.caption("Faithful software implementation of the user-supplied Precision Markets book")
st.warning("Research / development build. This version does not generate trading signals or place orders.")
st.markdown("**Source policy:** Only rules explicitly supported by the book may be implemented. Unspecified details remain disabled; no external trading concepts are added.")
a, b, c = st.columns(3)
a.metric("Source rules catalogued", len(RULES["rules"]))
b.metric("Validated rule modules", sum(x["status"] == "implemented_and_validated" for x in RULES["rules"]))
c.metric("Signal status", "DISABLED")
st.subheader("Book rule register")
for topic in dict.fromkeys(r["topic"] for r in RULES["rules"]):
    with st.expander(topic, expanded=False):
        for rule in [x for x in RULES["rules"] if x["topic"] == topic]:
            st.markdown(f"**{rule['id']}** · {rule['status']} · pages {rule['source_pages']}")
            st.write(rule["rule"])
st.subheader("Current decision gate")
st.error("NO TRADE — the book's rules have not yet been fully implemented and validated. This is intentional; incomplete logic must not create a setup.")
st.subheader("Unspecified by the book")
st.write("See `docs/BOOK_RULES.md` for the complete list. These items must not be guessed or silently filled with general trading knowledge.")
st.caption("Source: The Trading Bible – Supply/Demand & Liquidity Concepts, Precision Markets. Page references are recorded in docs/BOOK_RULES.md.")
