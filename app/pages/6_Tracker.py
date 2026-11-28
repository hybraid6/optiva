import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st

from src.ui import footer, page_setup, region_picker

page_setup("Tracker")
region = region_picker()

st.title("Intervention tracker")
st.caption(region)
st.markdown("**Working draft.** Entries last for this browser session only; Step 7 stores them in SQLite, "
            "seeded with demo actions.")

st.session_state.setdefault("actions", [])

with st.form("new_action", clear_on_submit=True):
    action = st.text_input("Action", placeholder="Cut ICU stay 10% + move 3 nurses")
    c1, c2, c3 = st.columns(3)
    metric = c1.text_input("Metric", value="ICU occupancy (%)")
    baseline = c2.number_input("Baseline", value=94.0)
    target = c3.number_input("Target", value=85.0)
    c4, c5 = st.columns(2)
    owner = c4.text_input("Owner", placeholder="ICU lead")
    review = c5.date_input("Review date")
    if st.form_submit_button("Record action") and action:
        st.session_state["actions"].append({
            "Region": region, "Action": action, "Metric": metric, "Baseline": baseline,
            "Target": target, "Owner": owner, "Review date": review, "Actual": None, "Status": "Planned",
        })

if st.session_state["actions"]:
    st.dataframe(pd.DataFrame(st.session_state["actions"]), use_container_width=True, hide_index=True)

footer()
