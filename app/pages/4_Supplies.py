import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from src.simulate import order_quantity
from src.ui import footer, page_setup, region_picker

page_setup("Supplies")
region = region_picker()

st.title("Supplies")
st.caption(f"{region} · order what the forecast needs, so less runs out and less expires")

st.markdown("**Working draft: order sizing, using the illustrative infusion-set numbers.** "
            "Step 5 replaces the weekly use with the consumption forecast.")

c1, c2 = st.columns(2)
with c1:
    weekly_use = st.number_input("Forecast use per week (units)", value=700, min_value=0)
    weeks = st.number_input("Lead time + review period (weeks)", value=4, min_value=1)
    on_hand = st.number_input("Usable stock on hand (units)", value=2400, min_value=0)
with c2:
    safety = st.number_input("Safety stock (units)", value=350, min_value=0)
    usual = st.number_input("Usual fixed order (units)", value=3000, min_value=0)

need = weekly_use * weeks
optiva = order_quantity(need, safety, on_hand)

m1, m2, m3 = st.columns(3)
m1.metric("Optiva order", f"{optiva:,} units")
m2.metric("Fewer units than the usual order", f"{usual - optiva:,}")
m3.metric("Left on the shelf at period end", f"{on_hand + optiva - need:,}",
          f"{(on_hand + optiva - need) - (on_hand + usual - need):+,} vs usual order", delta_color="inverse")

footer()
