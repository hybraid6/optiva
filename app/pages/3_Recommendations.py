import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src.simulate import bed_gap, beds_in_use_after_stay_change, occupancy
from src.ui import footer, page_setup, region_picker

page_setup("Recommendations & simulator")
region = region_picker()

st.title("Recommendations & simulator")
st.caption(f"{region} · options ranked free up → reallocate → buy")

st.markdown("**Working draft: ICU what-if, using the illustrative Region 05 numbers.** "
            "Step 6 replaces the inputs with the region's forecast and adds the ranked options with cost and footprint.")

left, right = st.columns(2)
with left:
    staffed = st.number_input("Staffed ICU beds", value=50, min_value=1)
    in_use = st.number_input("Forecast beds in use", value=47.0, min_value=0.0)
    target = st.slider("Target occupancy (%)", 70, 95, 85) / 100
    old_stay = st.number_input("Average ICU stay now (days)", value=5.0, min_value=0.5, step=0.1)
with right:
    cut = st.slider("Free up: cut average stay by (%)", 0, 20, 0)
    extra = st.slider("Reallocate: staff idle beds (beds)", 0, 10, 0)

new_in_use = beds_in_use_after_stay_change(in_use, old_stay, old_stay * (1 - cut / 100))
new_staffed = staffed + extra

m1, m2, m3 = st.columns(3)
m1.metric("Occupancy now", f"{occupancy(in_use, staffed):.0%}")
m2.metric("Occupancy after", f"{occupancy(new_in_use, new_staffed):.0%}",
          f"{(occupancy(new_in_use, new_staffed) - occupancy(in_use, staffed)) * 100:+.0f} pts", delta_color="inverse")
m3.metric("Beds still to buy to hit target", f"{bed_gap(new_in_use, new_staffed, target):.1f}")

footer()
