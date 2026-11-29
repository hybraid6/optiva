"""5 · Impact: what Optiva's decisions save in money, waste and CO2e, with low and high factor values."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import ui
from src.charts import show, style
from src.inventory import ITEMS
from src.metrics import ITEM_NAMES

R = ui.current_region()
ui.page_header("Impact", "Operational, financial and environmental results of Optiva's decisions, priced with published factors")

c1, c2 = st.columns([1, 1])
scope = c1.segmented_control("Scope", ["This region", "All regions"], default="All regions", key="impact_scope") or "All regions"
case = c2.segmented_control("Factor values", ["Low", "Central", "High"], default="Central", key="impact_case",
                            help="Low and high use each factor's published range (About & method).") or "Central"
f = ui.factors_case(case.lower())
mine = scope == "This region"
st.caption(f"{'Region ' + R.code if mine else 'All 212 regions'} · {case.lower()} factor values. Synthetic scenario; factors from published studies.")

# ---------- Supplies ----------
st.subheader("Supplies: ordering by forecast in 2024")
summ = ui.processed("ordering_summary_2024")
if mine:
    summ = summ[summ["system_id"] == R.id]
g = summ.groupby(["item", "policy"])[["demand", "ordered", "expired", "unmet", "avg_stock", "end_inventory"]].sum()
rows = []
for item in ITEMS:
    us, op = g.loc[(item, "usual")], g.loc[(item, "optiva")]
    cost, co2, waste = f[f"{item}_cost_usd"], f[f"{item}_co2e_kg"], f[f"{item}_waste_kg"]
    weeks = us["demand"] / 53
    rows.append({"Item": ITEM_NAMES[item], "item": item,
                 "Weeks of stock, usual": us["avg_stock"] / weeks, "Weeks of stock, Optiva": op["avg_stock"] / weeks,
                 "Written off, usual": us["expired"], "Written off, Optiva": op["expired"],
                 "Write-offs avoided (USD)": (us["expired"] - op["expired"]) * cost,
                 "Waste avoided (kg)": (us["expired"] - op["expired"]) * waste,
                 "CO2e of write-offs avoided (kg)": (us["expired"] - op["expired"]) * co2,
                 "Stock freed (USD)": (us["avg_stock"] - op["avg_stock"]) * cost,
                 "Bought less (USD)": (us["ordered"] - op["ordered"]) * cost,
                 "CO2e of units not bought (kg)": (us["ordered"] - op["ordered"]) * co2,
                 "Units short, Optiva": op["unmet"] - us["unmet"], "Use": us["demand"]})
t = pd.DataFrame(rows)
k = st.columns(4)
k[0].markdown(ui.kpi_card("Write-offs avoided", ui.usd(t["Write-offs avoided (USD)"].sum()),
                          f'{(t["Written off, usual"] - t["Written off, Optiva"]).sum():,.0f} units not thrown away'), unsafe_allow_html=True)
k[1].markdown(ui.kpi_card("Waste avoided", ui.kg(t["Waste avoided (kg)"].sum(), "waste"),
                          f'and {ui.kg(t["CO2e of write-offs avoided (kg)"].sum())} embodied in the write-offs'), unsafe_allow_html=True)
k[2].markdown(ui.kpi_card("Stock freed", ui.usd(t["Stock freed (USD)"].sum()), "less money tied up in stock on average"), unsafe_allow_html=True)
short_pct = 100 * t["Units short, Optiva"].sum() / t["Use"].sum()
k[3].markdown(ui.kpi_card("Trade-off: units short", f'{t["Units short, Optiva"].sum():,.0f}',
                          f"{short_pct:.3f}% of use, against none under the usual rule"), unsafe_allow_html=True)
st.write("")

cl, cr = st.columns(2, gap="large")
with cl:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=t["Item"], y=t["Weeks of stock, usual"], name="Usual rule", marker=dict(color=ui.GREY),
                         text=t["Weeks of stock, usual"].round(1), textposition="outside", hovertemplate="%{y:.1f} weeks"))
    fig.add_trace(go.Bar(x=t["Item"], y=t["Weeks of stock, Optiva"], name="Optiva", marker=dict(color=ui.TEAL),
                         text=t["Weeks of stock, Optiva"].round(1), textposition="outside", hovertemplate="%{y:.1f} weeks"))
    style(fig, height=300, y_title="Average weeks of stock", hovermode="closest")
    fig.update_layout(bargap=0.35, bargroupgap=0.08, title=dict(text="Stock held", x=0, y=0.98, font=dict(size=13)), margin=dict(t=56))
    fig.update_traces(cliponaxis=False)
    show(fig, key="impact_stock")
with cr:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=t["Item"], y=t["Written off, usual"], name="Usual rule", marker=dict(color=ui.GREY), hovertemplate="%{y:,.0f} units"))
    fig.add_trace(go.Bar(x=t["Item"], y=t["Written off, Optiva"], name="Optiva", marker=dict(color=ui.TEAL), hovertemplate="%{y:,.0f} units"))
    style(fig, height=300, y_title="Units written off in 2024", hovermode="closest")
    fig.update_layout(bargap=0.35, bargroupgap=0.08, title=dict(text="Stock written off", x=0, y=0.98, font=dict(size=13)), margin=dict(t=56))
    show(fig, key="impact_expired")

with st.expander("By item"):
    show_cols = ["Item", "Weeks of stock, usual", "Weeks of stock, Optiva", "Written off, usual", "Written off, Optiva",
                 "Write-offs avoided (USD)", "Waste avoided (kg)", "Stock freed (USD)", "Bought less (USD)", "CO2e of units not bought (kg)", "Units short, Optiva"]
    st.dataframe(t[show_cols], hide_index=True, column_config={c: st.column_config.NumberColumn(format="%.1f" if "Weeks" in c else "%,.0f")
                                                                for c in show_cols[1:]})
    st.caption("'Bought less' in 2024 is mostly a one-off run-down of excess stock; write-offs avoided recur whenever the usual rule over-orders. "
               "CO₂e of supplies is the embodied footprint of units not bought or not wasted (test kits: plastic only, so understated).")

# ---------- ICU ----------
st.subheader("ICU: freeing up capacity instead of buying it")
plans = ui.processed("icu_recommendations")
if mine:
    plans = plans[plans["system_id"] == R.id]
if plans.empty:
    st.info(f"{R.code} is not forecast above the ICU target this week, so there is no ICU plan to price. Switch the scope to all regions.")
else:
    bd = plans["beds_free_up"] * 7 * 4
    plan_cost = (-bd * f["avoidable_day_cost_share"] * f["icu_bed_day_cost_usd"]
                 + plans["beds_reallocate"] * 7 * 4 * f["icu_bed_day_cost_usd"] * f["icu_staff_cost_share"] * f["redeployment_premium"]
                 + plans["beds_buy"] * f["new_icu_bed_capital_usd"]).sum()
    plan_co2 = (-bd * (f["icu_bed_day_co2e_kg"] - f["ward_bed_day_co2e_kg"]) + plans["beds_buy"] * f["new_icu_bed_embodied_co2e_kg"]).sum()
    plan_waste = (-bd * (f["icu_bed_day_waste_kg"] - f["ward_bed_day_waste_kg"])).sum()
    buy_beds = plans["buy_only_beds"].sum()
    k = st.columns(4)
    k[0].markdown(ui.kpi_card("Regions above target", f"{len(plans)}", f"they would need {buy_beds:,.0f} more staffed beds between them"), unsafe_allow_html=True)
    k[1].markdown(ui.kpi_card("Optiva plan, 4 weeks", ui.usd(plan_cost, signed=True),
                              f"{ui.kg(plan_co2, signed=True)} · {ui.kg(plan_waste, 'waste', signed=True)}"), unsafe_allow_html=True)
    k[2].markdown(ui.kpi_card("Beds bought by the plan", f"{plans['beds_buy'].sum():,.0f}",
                              f"stay cuts of {plans['stay_cut_pct'].min():.1f}–{plans['stay_cut_pct'].max():.1f}% close the gaps"), unsafe_allow_html=True)
    k[3].markdown(ui.kpi_card("Buying the gaps instead", ui.usd(buy_beds * f["new_icu_bed_capital_usd"]),
                              f"{buy_beds:,.0f} beds · {ui.kg(buy_beds * f['new_icu_bed_embodied_co2e_kg'])} · "
                              f"{buy_beds * f['nurse_wte_per_icu_bed']:,.0f} nurses to hire"), unsafe_allow_html=True)
    tbl = plans[["system_code", "icu_peak_forecast_pct", "stay_cut_pct", "beds_free_up", "beds_reallocate", "beds_buy", "buy_only_beds"]].copy()
    tbl.columns = ["Region", "ICU forecast (%)", "Stay cut (%)", "Fewer beds in use", "Beds reallocated", "Beds bought", "Beds to buy instead"]
    for col in ["Beds reallocated", "Beds bought", "Beds to buy instead"]:
        tbl[col] = tbl[col].round().astype(int)
    st.write("")
    st.dataframe(tbl, hide_index=True, column_config={
        **{c: st.column_config.NumberColumn(format="%.1f") for c in ["ICU forecast (%)", "Stay cut (%)", "Fewer beds in use"]},
        **{c: st.column_config.NumberColumn(format="%d") for c in ["Beds reallocated", "Beds bought", "Beds to buy instead"]}})
    st.caption("Plan savings: bed-days moved from ICU to a ward (cost, CO₂e and waste per bed-day from published studies). "
               "Buying: capital and construction CO₂e are one-off; construction covers the bed space only.")

# ---------- Factors ----------
with st.expander("Factors used, with sources"):
    ft = ui.factor_table()[["factor", "value", "low", "high", "unit", "evidence", "source", "url"]]
    st.dataframe(ft, hide_index=True, column_config={"url": st.column_config.LinkColumn("link", display_text="source"),
                                                     "source": st.column_config.TextColumn(width="large")})

ui.footer()
