"""3 · Recommendations & simulator: ICU options ranked free up -> reallocate -> buy, the plan, and a what-if."""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from src import ui
from src.charts import FONT, show, style
from src.metrics import FACTORS, RULES
from src.recommend import donor_spare_beds, icu_mix, icu_options, icu_plan

R = ui.current_region()
wk = ui.latest_week()
snap = ui.icu_snapshot()
me = snap[snap["system_id"] == R.id].iloc[0]

ui.page_header("Recommendations & simulator",
               f"{ui.esc(R.code)}, {ui.esc(R.country)} · ICU options ranked <b>free up → reallocate → buy</b>, with cost and footprint over the next 4 weeks")

# ---------- Settings ----------
with st.expander("Settings", icon=":material/tune:"):
    s1, s2, s3 = st.columns(3)
    target = s1.slider("Target ICU occupancy (%)", 75, 92, 85, help="Default 85%. Flags and the bed gap use this target.")
    max_cut = s2.slider("Largest stay cut Optiva may suggest (%)", 0, 15, int(RULES["stay_cut_pct"]),
                        help="Default 10%, below the 12.8% of ICU time lost to avoidable discharge delays in a published cohort.")
    premium = s3.slider("Staff premium for redeployed nurses (%)", 0, 50, int(100 * FACTORS["redeployment_premium"]),
                        help="Team assumption for overtime and travel, default 25%.")
f = {**FACTORS, "redeployment_premium": premium / 100}

staffed, equipped, in_use = float(me.staffed_icu_beds), float(me.icu_beds), float(me.beds_in_use_fc)
donors = donor_spare_beds(snap, R.id, target)
gap = max(0.0, in_use / (target / 100) - staffed)
peak = float(me.icu_peak)

c = st.columns(4)
c[0].markdown(ui.kpi_card("Forecast peak occupancy", f"{peak:.1f}%", f"Next 4 weeks · target {target}%",
                          "act" if peak > target else "watch" if peak > target * 0.95 else "normal"), unsafe_allow_html=True)
c[1].markdown(ui.kpi_card("Staffed ICU beds", f"{staffed:,.0f}", f"{equipped - staffed:,.0f} more equipped but unstaffed"), unsafe_allow_html=True)
c[2].markdown(ui.kpi_card("Extra staffed beds needed", f"{math.ceil(gap - 1e-9):,.0f}",
                          f"To run at {target}% with {in_use:,.0f} beds in use at the forecast peak"), unsafe_allow_html=True)
c[3].markdown(ui.kpi_card("Spare nurses nearby", f"{donors:,.0f} beds' worth",
                          f"Other {ui.esc(R.country)} regions forecast below {target}%"), unsafe_allow_html=True)
st.write("")

if gap <= 0:
    st.success(f"No ICU action needed: the forecast peak of {peak:.1f}% is within the {target}% target. "
               "The options and the simulator below still show what each lever would do.")

# ---------- The plan ----------
plan = icu_plan(staffed, equipped, in_use, donors, target, max_cut, f=f)
if gap > 0:
    st.subheader("Optiva's plan")
    hours = plan["stay_cut_pct"] / 100 * float(me.avg_icu_stay_days) * 24
    parts = []
    if plan["beds_free_up"] > 0:
        parts.append(f'{ui.tier_tag("free up")} shorten the average stay by <b>{plan["stay_cut_pct"]:.1f}%</b> '
                     f'(about {hours:.0f} hours of a {me.avg_icu_stay_days:.1f}-day stay), so {plan["beds_free_up"]:.0f} fewer beds are in use at the peak')
    if plan["beds_reallocate"] > 0:
        parts.append(f'{ui.tier_tag("reallocate")} staff <b>{plan["beds_reallocate"]:.0f}</b> idle beds with '
                     f'{plan["nurses_moved"]:.0f} nurses from nearby regions')
    if plan["beds_buy"] > 0:
        parts.append(f'{ui.tier_tag("buy")} add <b>{plan["beds_buy"]:.0f}</b> beds (needs {plan["nurses_to_hire"]:.0f} more nurses)')
    left, right = st.columns([3, 2], gap="large")
    with left:
        ui.card("".join(f'<div style="margin:4px 0 8px 0">{p}</div>' for p in parts)
                + f'<div class="opt-grid"><div>Occupancy after<br><b>{plan["occupancy_after_pct"]:.1f}%</b></div>'
                  f'<div>Cost<br><b>{ui.usd(plan["cost_usd"], signed=True)}</b></div>'
                  f'<div>CO₂e<br><b>{ui.kg(plan["co2e_kg"], signed=True)}</b></div>'
                  f'<div>Waste<br><b>{ui.kg(plan["waste_kg"], "waste", signed=True)}</b></div></div>', kind="accent")
    with right:
        ui.card(f'<div class="opt-muted">If the gap were met by buying beds</div>'
                f'<div class="opt-grid"><div>Beds<br><b>{plan["buy_only_beds"]}</b></div>'
                f'<div>Capital<br><b>{ui.usd(plan["buy_only_cost_usd"])}</b></div>'
                f'<div>Construction<br><b>{ui.kg(plan["buy_only_co2e_kg"])}</b></div>'
                f'<div>Nurses to hire<br><b>{plan["buy_only_nurses_to_hire"]:.0f}</b></div></div>'
                f'<div class="opt-muted" style="margin-top:8px">Months to years before the beds open; construction CO₂e covers the bed space only.</div>',
                kind="tint")

# ---------- Each option on its own ----------
st.subheader("Each option on its own")
opts = icu_options(staffed, equipped, in_use, donors, target, max_cut, f=f)
cols = st.columns(3, gap="medium")
for col, o in zip(cols, opts):
    with col:
        ui.card(f'{ui.tier_tag(o.tier)} &nbsp;<span class="opt-muted">{o.time_to_effect} · {o.evidence}</span>'
                f'<div class="opt-big" style="margin-top:8px">{ui.esc(o.name)}</div>'
                f'<div class="opt-muted" style="margin-top:4px">{ui.esc(o.effect)}</div>'
                f'<div class="opt-grid"><div>Beds gained<br><b>{o.beds:,.0f}</b></div><div>Cost<br><b>{ui.usd(o.cost_usd, signed=True)}</b></div>'
                f'<div>CO₂e<br><b>{ui.kg(o.co2e_kg, signed=True)}</b></div>'
                f'<div>Nurses<br><b>{o.nurses_wte:,.0f}{" moved" if o.tier == "reallocate" else " to hire" if o.tier == "buy" else ""}</b></div></div>')
        with st.expander("Assumptions"):
            for a in o.assumptions:
                st.markdown(f"- {a}")

fig = make_subplots(rows=1, cols=3, subplot_titles=("ICU beds gained", "Cost (USD m)", "CO₂e (tonnes)"), horizontal_spacing=0.08)
names = [o.tier.capitalize() for o in opts]
for i, (field, scale) in enumerate([("beds", 1), ("cost_usd", 1e6), ("co2e_kg", 1e3)], start=1):
    vals = [getattr(o, field) / scale for o in opts]
    fig.add_trace(go.Bar(y=names, x=vals, orientation="h", marker=dict(color=[ui.TIER_COLOURS[o.tier] for o in opts]),
                         text=[f"{v:,.1f}" if abs(v) < 100 else f"{v:,.0f}" for v in vals], textposition="outside",
                         cliponaxis=False, showlegend=False, hovertemplate="%{y}: %{x:,.1f}<extra></extra>"), row=1, col=i)
style(fig, height=260, legend=False, hovermode="closest")
fig.update_yaxes(autorange="reversed", showgrid=False)
fig.update_yaxes(showticklabels=False, col=2)
fig.update_yaxes(showticklabels=False, col=3)
fig.update_xaxes(zeroline=True, zerolinecolor="#9CA3AF", showgrid=True, gridcolor="#EEF0F0")
fig.update_annotations(font=dict(family=FONT, size=12, color=ui.INK))
fig.update_layout(margin=dict(t=30, r=30))
show(fig, key="options_chart")
st.caption("Running effects are over the 4-week forecast window; capital and construction CO₂e are one-off. Negative = saving.")

# ---------- Simulator ----------
st.subheader("What-if simulator")
st.markdown('<span class="opt-muted">Combine the levers yourself. Effects use the same formulas and factors as the options above.</span>',
            unsafe_allow_html=True)
a, b, cc = st.columns(3)
cut = a.slider("Free up: shorten the average stay by (%)", 0.0, 15.0, float(round(min(plan["stay_cut_pct"], 15.0), 2)), 0.01,
               format="%.2f", help="Starts at Optiva's plan, so the results below match it.")
max_reopen = int(max(0, min(equipped - staffed, donors)))
reopen = b.slider("Reallocate: staff idle beds", 0, max(max_reopen, 1), 0, disabled=max_reopen == 0,
                  help="Limited by idle equipped beds and by nurses other regions can spare.")
new = cc.slider("Buy: add new beds", 0, int(max(10, math.ceil(gap) * 2)), 0)
mix = icu_mix(staffed, in_use, cut, reopen if max_reopen else 0, new, f=f)
level = "act" if round(mix["occupancy_after_pct"], 1) > target else "normal"
m = st.columns(5)
m[0].markdown(ui.kpi_card("Occupancy after", f'{mix["occupancy_after_pct"]:.1f}%', f'from {mix["occupancy_now_pct"]:.1f}% · target {target}%', level), unsafe_allow_html=True)
saving = mix["running_cost_usd"] < 0
m[1].markdown(ui.kpi_card("Saving, 4 weeks" if saving else "Running cost, 4 weeks", ui.usd(abs(mix["running_cost_usd"])),
                          "ICU days moved to a ward" if saving else "extra staff and running costs"), unsafe_allow_html=True)
m[2].markdown(ui.kpi_card("Capital (one-off)", ui.usd(mix["capital_usd"]), f'{new} new beds'), unsafe_allow_html=True)
m[3].markdown(ui.kpi_card("CO₂e avoided" if mix["co2e_kg"] < 0 else "CO₂e added", ui.kg(abs(mix["co2e_kg"]), ""),
                          "over 4 weeks, plus construction of any new beds"), unsafe_allow_html=True)
m[4].markdown(ui.kpi_card("Nurses", f'{mix["nurses_moved"] + mix["nurses_to_hire"]:,.0f}',
                          f'{mix["nurses_moved"]:,.0f} moved · {mix["nurses_to_hire"]:,.0f} to hire'), unsafe_allow_html=True)

st.write("")
if st.button("Add this mix to the tracker", icon=":material/add_task:"):
    tracker = st.session_state.setdefault("tracker_added", [])
    tier = "buy" if new else "reallocate" if reopen and max_reopen else "free up"
    what = [x for x in [f"shorten ICU stays by {cut:.1f}%" if cut else "", f"staff {reopen} idle beds" if reopen and max_reopen else "",
                        f"add {new} beds" if new else ""] if x]
    tracker.append({"system_code": R.code, "action": ("ICU: " + ", ".join(what)) if what else "ICU: monitor",
                    "tier": tier, "metric": "ICU occupancy (%)", "baseline": round(peak, 1), "target": float(target),
                    "owner": "ICU lead", "start_date": wk + pd.Timedelta(weeks=1), "review_date": wk + pd.Timedelta(weeks=5),
                    "actual": None, "status": "Planned", "note": "Added from the simulator"})
    st.success("Added. Open the Tracker to set an owner and review date.")

ui.footer()
