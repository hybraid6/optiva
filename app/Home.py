"""Optiva: weekly overview (app entry point). Run with:  streamlit run app/Home.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from src.ui import footer, get_data, page_setup, region_picker

page_setup("Weekly overview")
region = region_picker()
_, perf = get_data()

st.title("Weekly overview")
st.caption(f"{region} · serve more patients without consuming more")

rows = perf[perf["system_name"] == region].sort_values("date_id")
last, prev = rows.iloc[-1], rows.iloc[-2]

c1, c2, c3, c4 = st.columns(4)
c1.metric("ICU occupancy", f"{last.icu_occupancy_pct:.1f}%",
          f"{last.icu_occupancy_pct - prev.icu_occupancy_pct:+.1f} pts", delta_color="inverse")
c2.metric("A&E seen within 4 hours", f"{last.ed_4hr_pct:.1f}%",
          f"{last.ed_4hr_pct - prev.ed_4hr_pct:+.1f} pts")
c3.metric("Median elective wait", f"{last.elective_wait_weeks:.1f} weeks",
          f"{last.elective_wait_weeks - prev.elective_wait_weeks:+.1f}", delta_color="inverse")
c4.metric("Health spend per person", f"${last.health_spend_per_capita_usd:,.0f}")

st.info(f"Placeholder: latest quarterly challenge-data values ({last.year_quarter}, change vs previous quarter). "
        "In Step 7 this screen switches to the weekly synthetic data, with normal / watch / act flags and the issue list.")

footer()
