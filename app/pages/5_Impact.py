import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src.ui import footer, page_setup, region_picker

page_setup("Impact")
region = region_picker()

st.title("Impact")
st.caption(region)
st.markdown(
    "**Coming in Step 7.** Three groups on one screen:\n\n"
    "- **Operational:** capacity coverage, ICU occupancy against target, elective wait, stockout days\n"
    "- **Environmental:** expired units avoided, clinical waste avoided (kg), CO₂ avoided (kg CO₂e)\n"
    "- **Financial:** procurement spend avoided, cost of each option"
)

footer()
