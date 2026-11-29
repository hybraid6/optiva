"""7 · History & benchmarks: the 2018-2024 pandemic story from the challenge data, plus strain, recovery and efficiency."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import ui
from src.charts import show, style
from src.data import performance_view

R = ui.current_region()
ui.page_header("History & benchmarks", f"{ui.esc(R.code)}, {ui.esc(R.country)} · quarterly challenge data, 2018–2024")

t, regions = ui.tables()


@st.cache_data(show_spinner=False)
def perf() -> pd.DataFrame:
    return performance_view(ui.tables()[0])


p = perf()
dates = t["date"]
phases = dates[dates["pandemic_phase"].isin(["Acute Pandemic", "Recovery"])]

# ---------- Benchmarks ----------
strain = ui.processed("strain_scores")
rec = ui.processed("recovery_labels")
eff = ui.processed("efficiency_scores")
last_q = strain["date_id"].max()
s_now = strain[strain["date_id"] == last_q].sort_values("strain_score", ascending=False).reset_index(drop=True)
me_s = s_now[s_now["system_id"] == R.id].iloc[0]
pos = int(s_now.index[s_now["system_id"] == R.id][0]) + 1
me_r = rec[rec["system_id"] == R.id].iloc[0]
eff_sorted = eff.sort_values("efficiency", ascending=False).reset_index(drop=True)
me_e = eff_sorted[eff_sorted["country_name"] == R.country]

band = {"act": "act", "watch": "watch", "normal": "normal"}.get(me_s["band"], "normal")
k = st.columns(3)
k[0].markdown(ui.kpi_card(f"Strain score, {me_s.year_quarter}", f"{me_s.strain_score:+.2f}",
                          f"#{pos} most strained of 212 regions · ICU, A&E, waits, vacancy and burnout", band), unsafe_allow_html=True)
rec_level = {"Recovered": "normal", "Partly recovered": "watch", "Not recovered": "act"}.get(me_r["label"], "watch")
k[1].markdown(ui.kpi_card("Recovery by 2024", me_r["label"],
                          f"A&E {me_r.ae_2024:.1f}% vs {me_r.ae_2019:.1f}% in 2019 · wait {me_r.wait_2024:.1f} vs {me_r.wait_2019:.1f} weeks", rec_level),
              unsafe_allow_html=True)
if len(me_e):
    e = me_e.iloc[0]
    k[2].markdown(ui.kpi_card(f"{R.country}: efficiency", f"{e.efficiency:+.2f}",
                              f"#{int(me_e.index[0]) + 1} of 32 countries · outcomes vs what spending and staff predict"), unsafe_allow_html=True)
st.write("")

# ---------- Quarterly charts ----------
METRICS = [("icu_occupancy_pct", "ICU occupancy (%)"), ("ed_4hr_pct", "A&E seen within 4 hours (%)"),
           ("elective_wait_weeks", "Median elective wait (weeks)"), ("health_spend_per_capita_usd", "Health spending per person (USD)")]
cols = st.columns(2, gap="large")
for i, (metric, label) in enumerate(METRICS):
    region = p[p["system_id"] == R.id].sort_values("date_id")
    country = p[p["country_name"] == R.country].groupby("date_id")[metric].mean()
    allr = p.groupby("date_id")[metric].mean()
    fig = go.Figure()
    for _, ph in phases.groupby("pandemic_phase", observed=True):
        fig.add_vrect(x0=ph["quarter_start_date"].min(), x1=ph["quarter_end_date"].max(),
                      fillcolor="#FEF3C7" if ph["pandemic_phase"].iloc[0] == "Acute Pandemic" else "#E0F2F1", line_width=0, layer="below",
                      annotation_text=ph["pandemic_phase"].iloc[0], annotation_position="top left", annotation_font=dict(size=10, color=ui.MUTED))
    x = dates.set_index("date_id")["quarter_start_date"]
    fig.add_trace(go.Scatter(x=x.loc[allr.index], y=allr, name="All regions", mode="lines", line=dict(color=ui.GREY, width=1.5)))
    fig.add_trace(go.Scatter(x=x.loc[country.index], y=country, name=f"{R.country} average", mode="lines",
                             line=dict(color=ui.TEAL_LIGHT, width=1.5, dash="dot")))
    fig.add_trace(go.Scatter(x=x.loc[region["date_id"]], y=region[metric], name=R.code, mode="lines", line=dict(color=ui.TEAL, width=2.5)))
    style(fig, height=300, legend=(i == 0))
    fig.update_traces(hovertemplate="%{y:,.1f}")
    fig.update_layout(title=dict(text=label, x=0, y=0.99 if i == 0 else 0.98, font=dict(size=13)), margin=dict(t=60 if i == 0 else 40))
    with cols[i % 2]:
        show(fig, key=f"hist_{metric}")

# ---------- Most strained ----------
st.subheader(f"Most strained regions, {me_s.year_quarter}")
top = s_now.head(10)[["system_code", "country_name", "strain_score", "band"]].copy()
top.columns = ["Region", "Country", "Strain score", "Band"]
st.dataframe(top, hide_index=True, column_config={"Strain score": st.column_config.NumberColumn(format="%+.2f")})
st.caption("Strain score = average of five standardised indicators (notebook 03); act ≥ 1.0, watch 0.5–1.0. "
           "This is the quarterly benchmark view; the weekly flags on the other pages use the synthetic operational data.")

ui.footer()
