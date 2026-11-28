import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src.ui import footer, page_setup, region_picker

page_setup("Strain & forecast")
region = region_picker()

st.title("Strain & forecast")
st.caption(region)
st.markdown(
    "**Coming in Steps 5–7.** For each flagged issue: the metric, its value, the threshold or benchmark, "
    "the period, the reason it was flagged, and the 4-week forecast against the target."
)

footer()
