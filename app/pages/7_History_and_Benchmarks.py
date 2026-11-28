import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src.ui import footer, get_data, page_setup, region_picker

page_setup("History & benchmarks")
region = region_picker()
_, perf = get_data()

st.title("History & benchmarks")
st.caption("The 2018–2024 story from the challenge data")

st.markdown("**Working draft: average ICU occupancy across all 212 regions, by quarter.** "
            "Steps 2–3 add the brief's five analysis areas and the strain, recovery and efficiency rankings.")

icu = perf.groupby("year_quarter")["icu_occupancy_pct"].mean().rename("ICU occupancy (%)")
st.line_chart(icu)

footer()
