"""2 · Strain & forecast: why each area is flagged, the 4-week ICU forecast and the 2024 flag history."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import ui
from src.charts import show, style
from src.metrics import RULES

R = ui.current_region()
wk = ui.latest_week()
TARGET = 85.0
ui.page_header("Strain & forecast", f"{ui.esc(R.code)}, {ui.esc(R.country)} · why each area is flagged, and what is coming")

flags = ui.region_flags(R.id)


def reasons(area: str) -> None:
    f = flags[flags["area"] == area]
    rows = "".join(f'<div class="opt-row"><div>{ui.pill(r.level)}</div><div class="txt">{ui.esc(r.reason)}</div></div>' for r in f.itertuples())
    ui.card(rows, kind="tint")


@st.cache_data(show_spinner=False)
def warning_accuracy() -> pd.DataFrame:
    fc = ui.processed("icu_forecasts")
    ev = fc[(fc["kind"] == "backtest_2024") & (fc["target_week"].dt.year == 2024)]
    rows = []
    for h, g in ev.groupby("h"):
        event = g["actual"] > TARGET
        for name, pred in [("Optiva forecast", g["forecast"]), ("Occupancy now", g["occupancy_at_origin"])]:
            warn = pred > TARGET
            rows.append({"Weeks ahead": h, "Method": name, "Weeks above 85% caught (%)": 100 * (warn & event).sum() / event.sum(),
                         "Act flags that came true (%)": 100 * (warn & event).sum() / max(warn.sum(), 1)})
    return pd.DataFrame(rows)


tab_icu, tab_ae, tab_staff, tab_hist = st.tabs(["ICU forecast", "A&E and elective waits", "Staff", "Flag history (2024)"])

# ---------- ICU ----------
with tab_icu:
    dem = ui.weekly("demand")
    d = dem[(dem["system_id"] == R.id) & (dem["week_start"] >= "2023-07-01")].sort_values("week_start")
    fc = ui.processed("icu_forecasts")
    latest = fc[(fc["system_id"] == R.id) & (fc["kind"] == "latest")].sort_values("h")
    past = fc[(fc["system_id"] == R.id) & (fc["kind"] == "backtest_2024") & (fc["h"] == 4)].sort_values("target_week")
    show_past = st.toggle("Show the 4-week-ahead forecasts made during 2024", value=False,
                          help="Each point is the forecast made 4 weeks earlier, using data up to that week only.")
    fig = go.Figure()
    x0, x1 = d["week_start"].min(), latest["target_week"].max()
    fig.add_shape(type="rect", x0=x0, x1=x1, y0=TARGET * (1 - RULES["watch_margin"]), y1=TARGET, fillcolor=ui.STATUS["watch"]["bg"],
                  line_width=0, layer="below")
    fig.add_hline(y=TARGET, line=dict(color=ui.STATUS["act"]["ink"], width=1, dash="dash"),
                  annotation_text="Target 85%", annotation_position="top left", annotation_font=dict(size=11, color=ui.STATUS["act"]["ink"]))
    fig.add_trace(go.Scatter(x=d["week_start"], y=d["icu_occupancy_pct"], name="Actual", mode="lines",
                             line=dict(color=ui.INK, width=2), hovertemplate="%{y:.1f}%"))
    if show_past:
        fig.add_trace(go.Scatter(x=past["target_week"], y=past["forecast"], name="Forecast made 4 weeks earlier", mode="lines",
                                 line=dict(color=ui.TEAL_LIGHT, width=1.5, dash="dot"), hovertemplate="%{y:.1f}%"))
    bridge_x = [d["week_start"].iloc[-1], *latest["target_week"]]
    bridge_y = [d["icu_occupancy_pct"].iloc[-1], *latest["forecast"]]
    fig.add_trace(go.Scatter(x=bridge_x, y=bridge_y, name="Forecast, next 4 weeks", mode="lines+markers",
                             line=dict(color=ui.TEAL, width=2.5), marker=dict(size=8), hovertemplate="%{y:.1f}%"))
    style(fig, height=360, y_title="ICU occupancy (% of staffed beds)")
    show(fig, key="icu_chart")
    st.caption("Shaded band: within 5% of the target (watch). Forecasts come from the gradient-boosting model in notebook 05.")
    reasons("icu")

    with st.expander("How reliable is this warning?"):
        acc = warning_accuracy()
        piv = acc.pivot_table(index="Weeks ahead", columns="Method", values=["Weeks above 85% caught (%)", "Act flags that came true (%)"]).round(0)
        piv.columns = [f"{a} · {b}" for a, b in piv.columns]
        st.dataframe(piv.reset_index(), hide_index=True)
        st.caption("2024 backtest, all regions: each forecast used only data up to the week it was made. "
                   "The forecast's edge over 'occupancy is high now' grows with the warning time.")

# ---------- A&E and waits ----------
with tab_ae:
    dem = ui.weekly("demand")
    d = dem[dem["system_id"] == R.id].sort_values("week_start").copy()
    d["ae4"] = d["ae_4hr_pct"].rolling(4).mean()
    d["w4"] = d["elective_median_wait_weeks"].rolling(4).mean()
    b19 = d[d["week_start"].dt.year == 2019]
    c1, c2 = st.columns(2, gap="large")
    for col, (series, base_col, title, higher_worse, unit) in zip(
            [c1, c2], [("ae4", "ae_4hr_pct", "A&E seen within 4 hours (%)", False, "%"),
                       ("w4", "elective_median_wait_weeks", "Median elective wait (weeks)", True, " weeks")]):
        base = b19[base_col].mean()
        sign = 1 if higher_worse else -1
        fig = go.Figure()
        for pct, lv in [(RULES["baseline_watch_pct"], "watch"), (RULES["baseline_act_pct"], "act")]:
            fig.add_hline(y=base * (1 + sign * pct / 100), line=dict(color=ui.STATUS[lv]["fill"], width=1, dash="dot"),
                          annotation_text=f"{pct:.0f}% worse than 2019 ({ui.STATUS[lv]['label'].lower()})",
                          annotation_position="top right" if higher_worse else "bottom left", annotation_font=dict(size=10, color=ui.MUTED))
        fig.add_hline(y=base, line=dict(color=ui.GREY, width=1.5), annotation_text=f"2019 level {base:.1f}",
                      annotation_position="bottom right" if higher_worse else "top right", annotation_font=dict(size=10, color=ui.MUTED))
        fig.add_trace(go.Scatter(x=d["week_start"], y=d[series], mode="lines", name="4-week average", line=dict(color=ui.TEAL, width=2),
                                 hovertemplate="%{y:.1f}" + unit))
        style(fig, height=320, legend=False)
        fig.update_layout(title=dict(text=title, font=dict(size=13, color=ui.INK), x=0, y=0.98))
        fig.update_layout(margin=dict(t=40))
        with col:
            show(fig, key=f"chart_{series}")
            reasons("ae" if series == "ae4" else "waits")

# ---------- Staff ----------
with tab_staff:
    cap = ui.weekly("capacity")
    now = cap[cap["week_start"] == wk]
    me = now[now["system_id"] == R.id].iloc[0]
    c1, c2 = st.columns(2, gap="large")
    for col, (metric, title) in zip([c1, c2], [("vacancy_rate_pct", "Vacancy rate (%)"), ("burnout_index", "Burnout index (0-100)")]):
        fig = go.Figure(go.Histogram(x=now[metric], nbinsx=30, marker=dict(color="#D1D5DB", line=dict(color="white", width=1)),
                                     name="All regions", hovertemplate="%{x}: %{y} regions<extra></extra>"))
        for pct, lv in [(RULES["benchmark_watch_pctile"], "watch"), (RULES["benchmark_act_pctile"], "act")]:
            fig.add_vline(x=float(np.percentile(now[metric], pct)), line=dict(color=ui.STATUS[lv]["fill"], width=1, dash="dot"))
        fig.add_vline(x=float(me[metric]), line=dict(color=ui.TEAL, width=3),
                      annotation_text=f"{R.code}: {me[metric]:.1f}", annotation_position="top", annotation_font=dict(color=ui.TEAL, size=11))
        style(fig, height=300, legend=False, hovermode="closest", y_title="Regions")
        fig.update_layout(title=dict(text=title, font=dict(size=13, color=ui.INK), x=0, y=0.98), margin=dict(t=40), bargap=0.05)
        with col:
            show(fig, key=f"staff_{metric}")
    st.caption("Dotted lines: the 75th (watch) and 90th (act) percentiles across all 212 regions this week. "
               "Staff data is annual, so these move slowly.")
    reasons("staff")

# ---------- Flag history ----------
with tab_hist:
    wkly = ui.processed("strain_flags_weekly")
    h = wkly[wkly["system_id"] == R.id].sort_values("week_start")
    areas = ["icu", "ae", "waits", "staff"]
    z = np.array([[ {"normal": 0, "watch": 1, "act": 2}[v] for v in h[a]] for a in areas])
    text = np.array([[ui.STATUS[v]["label"] for v in h[a]] for a in areas])
    scale = [[0, ui.STATUS["normal"]["fill"]], [0.33, ui.STATUS["normal"]["fill"]], [0.34, ui.STATUS["watch"]["fill"]],
             [0.66, ui.STATUS["watch"]["fill"]], [0.67, ui.STATUS["act"]["fill"]], [1, ui.STATUS["act"]["fill"]]]
    fig = go.Figure(go.Heatmap(z=z, x=h["week_start"], y=[ui.AREA_NAMES[a] for a in areas], text=text, zmin=0, zmax=2,
                               colorscale=scale, showscale=False, xgap=2, ygap=4,
                               hovertemplate="%{y}, week of %{x|%d %b}: %{text}<extra></extra>"))
    style(fig, height=230, legend=False, hovermode="closest")
    fig.update_yaxes(autorange="reversed", gridcolor="white")
    show(fig, key="flag_history")
    legend = " &nbsp; ".join(ui.pill(lv) for lv in ["normal", "watch", "act"])
    counts = " · ".join(f"{ui.AREA_NAMES[a]} {int((h[a] == 'act').sum())}" for a in areas)
    st.markdown(f'{legend} &nbsp; <span class="opt-muted">Weeks at act in 2024: {counts}</span>', unsafe_allow_html=True)
    st.caption("Supplies are flagged for the latest week only (see Supplies).")

ui.footer()
