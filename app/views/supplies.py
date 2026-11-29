"""4 · Supplies: stock position and actions now, the 2024 replay against the usual rule, and the safety-stock dial."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import ui
from src.charts import show, style
from src.inventory import ITEMS, forecast_windows, protection_weeks, replay, safety_shares
from src.metrics import FOOTPRINT_FACTORS, ITEM_NAMES, RULES
from src.recommend import supply_impact

R = ui.current_region()
wk = ui.latest_week()
ui.page_header("Supplies", f"{ui.esc(R.code)}, {ui.esc(R.country)} · order for the forecast, not for last year's peak")

item = st.segmented_control("Item", list(ITEMS), default="rapid_test_kit", format_func=lambda i: ITEM_NAMES[i], key="supply_item")
item = item or "rapid_test_kit"
p = ITEMS[item]

recs = ui.processed("supply_recommendations")
rec = recs[(recs["system_id"] == R.id) & (recs["item"] == item)].iloc[0]
flags = ui.region_flags(R.id)
name = ITEM_NAMES[item]
iflags = flags[(flags["area"] == "supplies") & flags["metric"].str.startswith(name)]

# ---------- Position now ----------
c = st.columns(4)
c[0].markdown(ui.kpi_card("Weeks of stock", f"{rec.cover_weeks:.1f}", f"On hand and on order · lead time {p['lead_time_weeks']} weeks", rec.level), unsafe_allow_html=True)
c[1].markdown(ui.kpi_card("On hand", f"{rec.on_hand:,.0f}", f"+ {rec.on_order:,.0f} on order"), unsafe_allow_html=True)
c[2].markdown(ui.kpi_card("Forecast use", f"{rec.forecast_weekly:,.0f} / week", f"Next 8 weeks · shelf life {p['shelf_life_weeks']} weeks"), unsafe_allow_html=True)
c[3].markdown(ui.kpi_card("Due to expire", f"{rec.expiring_units:,.0f}", f"In the next {RULES['expiry_window_weeks']} weeks at the forecast rate",
                          "act" if rec.expiring_units > 0.05 * max(rec.on_hand, 1) else "watch" if rec.expiring_units else "normal"), unsafe_allow_html=True)
st.write("")

left, right = st.columns([3, 2], gap="large")
with left:
    st.subheader("Why")
    shown = iflags[iflags["level"] != "normal"]
    if shown.empty:
        shown = iflags          # nothing flagged: show the checks that passed
    rows = "".join(f'<div class="opt-row"><div>{ui.pill(r.level)}</div><div class="txt">{ui.esc(r.reason)}</div></div>' for r in shown.itertuples())
    ui.card(rows, kind="tint")
with right:
    st.subheader("Actions now")
    saved = rec.order_now_usual - rec.order_now_optiva
    body = (f'{ui.tier_tag("free up", "Hold" if rec.order_now_optiva == 0 else "Order")} &nbsp;<b>{"Order nothing this cycle" if rec.order_now_optiva == 0 else f"Order {rec.order_now_optiva:,.0f}"}</b> '
            f'<span class="opt-muted">(the usual rule would order {rec.order_now_usual:,.0f})</span>')
    if saved > 0:
        imp = supply_impact(saved, item)
        body += f'<div class="opt-muted" style="margin-top:4px">{saved:,.0f} fewer units: {ui.usd(imp["cost_usd"])}, {ui.kg(imp["co2e_kg"])} not bought.</div>'
    tr = ui.processed("supply_transfers")
    out_ = tr[(tr["from_system_id"] == R.id) & (tr["item"] == item)]
    in_ = tr[(tr["to_system_id"] == R.id) & (tr["item"] == item)]
    for _, t in out_.iterrows():
        body += f'<div style="margin-top:8px">{ui.tier_tag("reallocate", "Transfer")} &nbsp;Send <b>{int(t["units"]):,}</b> units due to expire to <b>{ui.esc(t["to"])}</b></div>'
    for _, t in in_.iterrows():
        body += f'<div style="margin-top:8px">{ui.tier_tag("reallocate", "Transfer")} &nbsp;Take <b>{int(t["units"]):,}</b> short-dated units from <b>{ui.esc(t["from"])}</b> and order less</div>'
    if out_.empty and in_.empty:
        body += '<div class="opt-muted" style="margin-top:8px">No transfers needed for this item.</div>'
    ui.card(body, kind="accent")
    st.caption("If ordering now. Optiva's order = forecast use until the next delivery + safety stock − stock still usable before it expires.")

# ---------- Forecast ----------
st.subheader("Recent use and forecast")
sup = ui.weekly("supplies")
s = sup[(sup["system_id"] == R.id) & (sup["item"] == item)].sort_values("week_start")
fc = ui.processed("supply_forecasts")
lat = fc[(fc["system_id"] == R.id) & (fc["item"] == item) & (fc["kind"] == "latest")].sort_values("h")
recent = s[s["week_start"] >= "2024-01-01"]
fig = go.Figure()
fig.add_trace(go.Scatter(x=recent["week_start"], y=recent["demand_units"], name="Weekly use", mode="lines", line=dict(color=ui.INK, width=2)))
fig.add_trace(go.Scatter(x=[recent["week_start"].iloc[-1], *lat["target_week"]], y=[recent["demand_units"].iloc[-1], *lat["forecast"]],
                         name="Forecast, next 7 weeks", mode="lines+markers", line=dict(color=ui.TEAL, width=2.5), marker=dict(size=7)))
style(fig, height=280, y_title="Units per week")
fig.update_traces(hovertemplate="%{y:,.0f}")
show(fig, key="use_forecast")

# ---------- 2024 replay with the safety dial ----------
st.subheader("2024 replay: Optiva vs the usual rule")
st.markdown('<span class="opt-muted">Both rules start on 1 January 2024 from the same stock and face the same weekly use. '
            'Optiva orders with the forecasts made each week from data up to that week.</span>', unsafe_allow_html=True)
level = st.select_slider("Safety stock covers this share of 2023 forecast misses", options=[0.90, 0.95, 0.975, 0.99, 0.995], value=0.99,
                         format_func=lambda v: f"{v:.1%}", help="Higher = fewer shortfalls, more stock held. Sized from 2023 only; 2024 is the test year.")


@st.cache_data(show_spinner=False)
def shares(lvl: float) -> dict:
    f = ui.processed("supply_forecasts")
    return safety_shares(f[f["kind"] == "validation_2023"], lvl)


@st.cache_data(show_spinner=False)
def run_replay(system_id: int, item: str, lvl: float):
    sup = ui.weekly("supplies")
    s = sup[(sup["system_id"] == system_id) & (sup["item"] == item)].sort_values("week_start")
    widx = ui.weeks_index()
    start = widx[pd.Timestamp("2024-01-01")]
    f = ui.processed("supply_forecasts")
    bt = f[(f["kind"] == "backtest_2024") & (f["origin"] >= "2024-01-01") & (f["system_id"] == system_id) & (f["item"] == item)]
    windows = forecast_windows(bt, widx, protection_weeks(ITEMS[item]["lead_time_weeks"]))
    u, o = replay(s["demand_units"].to_numpy(), item, windows, shares(lvl)[item], start)
    weeks = s["week_start"].to_numpy()[start:]
    return pd.DataFrame(u).assign(week_start=weeks, use=s["demand_units"].to_numpy()[start:]), pd.DataFrame(o).assign(week_start=weeks)


u, o = run_replay(R.id, item, level)
fig = go.Figure()
fig.add_trace(go.Bar(x=u["week_start"], y=u["use"], name="Weekly use", marker=dict(color="#E5E7EB"), hovertemplate="%{y:,.0f}"))
fig.add_trace(go.Scatter(x=u["week_start"], y=u["stock_end"], name="Stock, usual rule", mode="lines", line=dict(color=ui.GREY, width=2.5), hovertemplate="%{y:,.0f}"))
fig.add_trace(go.Scatter(x=o["week_start"], y=o["stock_end"], name="Stock, Optiva", mode="lines", line=dict(color=ui.TEAL, width=2.5), hovertemplate="%{y:,.0f}"))
for df, nm in [(u, "usual rule"), (o, "Optiva")]:
    e = df[df["expired"] > 0]
    if len(e):
        fig.add_trace(go.Scatter(x=e["week_start"], y=e["stock_start"], mode="markers", name=f"Written off, {nm}",
                                 marker=dict(size=10, color=ui.STATUS["act"]["fill"], symbol="x" if nm == "Optiva" else "circle",
                                             line=dict(color="white", width=1)),
                                 customdata=e["expired"], hovertemplate="%{customdata:,.0f} written off"))
style(fig, height=340, y_title="Units")
fig.update_layout(bargap=0.1)
show(fig, key="replay_chart")

tot = pd.DataFrame({
    "Usual rule": [u["stock_end"].mean() / u["use"].mean(), u["expired"].sum(), u["unmet"].sum(), u["ordered"].sum()],
    "Optiva": [o["stock_end"].mean() / u["use"].mean(), o["expired"].sum(), o["unmet"].sum(), o["ordered"].sum()],
}, index=["Weeks of stock (average)", "Units written off", "Units short (demand not met)", "Units ordered"])
m = st.columns(4)
for col, (label, fmt) in zip(m, [("Weeks of stock (average)", "{:.1f}"), ("Units written off", "{:,.0f}"),
                                 ("Units short (demand not met)", "{:,.0f}"), ("Units ordered", "{:,.0f}")]):
    uv, ov = tot.loc[label, "Usual rule"], tot.loc[label, "Optiva"]
    col.markdown(ui.kpi_card(label, fmt.format(ov), f"Optiva · usual rule {fmt.format(uv)}"), unsafe_allow_html=True)
notes = []
if o["expired"].sum() > 0:
    notes.append("Optiva's write-offs in 2024 are stock bought under the usual rule before the switch.")
notes.append("Optiva trades a small risk of running out for far less stock; the slider sets that trade-off.")
st.caption(" ".join(notes))

ui.footer()
