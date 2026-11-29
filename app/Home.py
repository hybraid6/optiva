"""Optiva app entry point. Run from the repo root:  streamlit run app/Home.py

This file sets up the page, the shared sidebar (region picker) and the navigation;
each screen lives in app/views/.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from src import ui

st.set_page_config(page_title="Optiva", page_icon="🩺", layout="wide", initial_sidebar_state="expanded")
ui.apply_style()
st.logo(str(Path(__file__).parent / "assets" / "logo.svg"), size="large")

P = {
    "overview": st.Page("views/overview.py", title="Weekly overview", icon=":material/dashboard:", default=True),
    "strain": st.Page("views/strain.py", title="Strain & forecast", icon=":material/monitoring:"),
    "recommendations": st.Page("views/recommendations.py", title="Recommendations", icon=":material/alt_route:"),
    "supplies": st.Page("views/supplies.py", title="Supplies", icon=":material/inventory_2:"),
    "impact": st.Page("views/impact.py", title="Impact", icon=":material/eco:"),
    "tracker": st.Page("views/tracker.py", title="Tracker", icon=":material/task_alt:"),
    "history": st.Page("views/history.py", title="History & benchmarks", icon=":material/history:"),
    "about": st.Page("views/about.py", title="About & method", icon=":material/info:"),
}
ui.PAGES.update(P)

nav = st.navigation({
    "Monitor": [P["overview"], P["strain"]],
    "Act": [P["recommendations"], P["supplies"]],
    "Measure": [P["impact"], P["tracker"]],
    "Context": [P["history"], P["about"]],
})
ui.sidebar()
nav.run()
