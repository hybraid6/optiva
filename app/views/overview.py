"""1 · Weekly overview: where the region stands this week, what needs attention and the next step."""

import pandas as pd
import streamlit as st

from src import brief, ui
from src.metrics import ITEM_NAMES
from src.recommend import OPTION_LIBRARY

R = ui.current_region()
wk = ui.latest_week()
levels = ui.area_levels().set_index("system_id")
lv = levels.loc[R.id]

ui.page_header("Weekly overview", f"{ui.esc(R.code)} · {ui.esc(R.area_type)} region, {ui.esc(R.country)} · week of {wk:%d %B %Y}")

n_act = int(lv["act_areas"])
top_l, top_r = st.columns([4, 1], vertical_alignment="center")
top_l.markdown(f'{ui.pill(lv["overall"], "Overall: " + ui.STATUS[lv["overall"]]["label"])} &nbsp; '
               f'<span class="opt-muted">{n_act} of 5 areas need action this week</span>', unsafe_allow_html=True)
open_brief = top_r.button("Weekly brief", icon=":material/description:", type="primary",
                          help="A one-page note for the board, built from the numbers on these pages.")
st.write("")

# ---------- KPI cards ----------
dem = ui.weekly("demand")
cap = ui.weekly("capacity")
d = dem[dem["system_id"] == R.id].sort_values("week_start")
c = cap[cap["system_id"] == R.id].sort_values("week_start").iloc[-1]
last = d.iloc[-1]
base19 = d[d["week_start"].dt.year == 2019]
flags = ui.region_flags(R.id)
icu_fc = flags[(flags["area"] == "icu") & flags["metric"].str.startswith("Forecast")]["value"].iloc[0]
ae4, ae19 = d["ae_4hr_pct"].tail(4).mean(), base19["ae_4hr_pct"].mean()
w4, w19 = d["elective_median_wait_weeks"].tail(4).mean(), base19["elective_median_wait_weeks"].mean()
sup = ui.processed("supply_recommendations")
sup = sup[sup["system_id"] == R.id].copy()
sup["rank"] = sup["level"].map({"normal": 0, "watch": 1, "act": 2})
top_item = sup.sort_values(["rank", "expiring_units", "cover_weeks"], ascending=False).iloc[0]

cards = [
    ("ICU occupancy", f"{last.icu_occupancy_pct:.1f}%",
     f"Forecast peak <b>{icu_fc:.1f}%</b> in the next 4 weeks · target 85%", lv["icu"]),
    ("A&E 4-hour", f"{ae4:.1f}%", f"4-week average · {ae19:.1f}% in 2019", lv["ae"]),
    ("Elective wait", f"{w4:.1f} weeks", f"Median, 4-week average · {w19:.1f} in 2019", lv["waits"]),
    ("Staff vacancy", f"{c.vacancy_rate_pct:.1f}%",
     f"Burnout {c.burnout_index:.0f}/100 · {int(c.icu_beds - c.staffed_icu_beds)} equipped ICU beds unstaffed", lv["staff"]),
    ("Supplies", f"{top_item.cover_weeks:.1f} weeks",
     f"{ITEM_NAMES[top_item['item']]} in stock and on order"
     + (f" · <b>{int(top_item.expiring_units):,}</b> due to expire" if top_item.expiring_units else ""), lv["supplies"]),
]
cols = st.columns(5)
for col, (label, value, sub, level) in zip(cols, cards):
    col.markdown(ui.kpi_card(label, value, sub, level), unsafe_allow_html=True)

st.write("")
left, right = st.columns([3, 2], gap="large")

# ---------- What needs attention ----------
with left:
    st.subheader("What needs attention")
    issues = flags[flags["level"] != "normal"]
    if issues.empty:
        st.success("Nothing flagged this week.")
    else:
        rows = "".join(f'<div class="opt-row"><div>{ui.pill(r.level)}</div><div class="area">{ui.AREA_NAMES[r.area]}</div>'
                       f'<div class="txt">{ui.esc(r.reason)}</div></div>' for r in issues.itertuples())
        ui.card(rows)
    st.caption("Every flag states its rule and numbers. Rules and thresholds: About & method.")

# ---------- Recommended next step ----------
with right:
    st.subheader("Recommended next step")
    plans = ui.processed("icu_recommendations")
    plan = plans[plans["system_id"] == R.id]
    if not plan.empty:
        p = plan.iloc[0]
        hours = p.stay_cut_pct / 100 * p.avg_icu_stay_days * 24
        steps = []
        if p.beds_free_up > 0:
            steps.append(f"shorten the average ICU stay by <b>{p.stay_cut_pct:.1f}%</b> (about {hours:.0f} hours per stay)")
        if p.beds_reallocate > 0:
            steps.append(f"staff <b>{p.beds_reallocate:.0f}</b> idle beds with nurses from nearby regions")
        if p.beds_buy > 0:
            steps.append(f"add <b>{p.beds_buy:.0f}</b> beds")
        ui.card(
            f'{ui.tier_tag("free up")} &nbsp;<span class="opt-muted">ICU forecast {p.icu_peak_forecast_pct:.1f}%, gap of {p.gap_beds:.0f} beds</span>'
            f'<div class="opt-big" style="margin-top:8px">To get back to 85%: {", then ".join(steps)}.</div>'
            f'<div class="opt-grid"><div>4-week effect<br><b>{ui.usd(p.cost_usd, signed=True)}</b></div>'
            f'<div>Footprint<br><b>{ui.kg(p.co2e_kg, signed=True)}</b></div>'
            f'<div>Buying the gap instead<br><b>{p.buy_only_beds:.0f} beds · {ui.usd(p.buy_only_cost_usd)}</b></div>'
            f'<div>…and<br><b>{ui.kg(p.buy_only_co2e_kg)} · {p.buy_only_nurses_to_hire:.0f} nurses</b></div></div>',
            kind="accent")
        ui.link("recommendations", "Compare options and run the simulator", icon=":material/arrow_forward:")
    else:
        acts = [a for a in ["supplies", "waits", "ae", "staff", "icu"] if lv[a] == "act"]
        lib = {"supplies": "supply_risk", "waits": "elective_backlog", "ae": "ae_pressure", "staff": "staff_shortage", "icu": "icu_pressure"}
        if acts:
            a = acts[0]
            opts = OPTION_LIBRARY[lib[a]]
            body = (f'<div class="opt-muted">{ui.AREA_NAMES[a]} is at <b>act</b>. Options to consider, in order:</div>'
                    + "".join(f'<div style="margin-top:8px">{ui.tier_tag(t)} &nbsp;{ui.esc("; ".join(o))}</div>' for t, o in opts.items()))
            ui.card(body, kind="accent")
            ui.link("supplies" if a == "supplies" else "strain", "See the detail", icon=":material/arrow_forward:")
        else:
            ui.card(f'<div class="opt-big">No area needs action this week.</div>'
                    f'<div class="opt-muted" style="margin-top:6px">ICU is forecast at {icu_fc:.1f}% against an 85% target. '
                    f'Keep watching the flags marked <b>watch</b>.</div>', kind="accent")

# ---------- Weekly brief ----------
@st.dialog("Weekly brief", width="large")
def show_brief(b: brief.Brief) -> None:
    st.markdown(brief.to_html_fragment(b), unsafe_allow_html=True)
    st.download_button("Download (.html, print to PDF)", brief.to_html_page(b).encode("utf-8"),
                       file_name=f"optiva_brief_{b.region}_{wk:%Y-%m-%d}.html", mime="text/html", icon=":material/download:")
    with st.expander("Plain text to paste into an email"):
        st.code(brief.to_text(b), language=None, wrap_lines=True)


if open_brief:
    plan_row = plans[plans["system_id"] == R.id]
    b = brief.build(
        R.code, f"{R.area_type}, {R.country}", wk, {a: lv[a] for a in ui.AREAS}, d, cap[cap["week_start"] == wk], R.id, icu_fc,
        plan_row.iloc[0].to_dict() if len(plan_row) else None, sup, ui.processed("supply_transfers"),
        st.session_state.get("tracker_current", ui.tracker_seed()))
    show_brief(b)

# ---------- Regions that need attention ----------
st.write("")
st.subheader("Regions that need attention")
snap = ui.icu_snapshot()[["system_id", "system_code", "country_name", "icu_peak"]]
rank = levels.reset_index().merge(snap, on="system_id").sort_values(["act_areas", "icu_peak"], ascending=False)
top = rank.head(10)
if R.id not in set(top["system_id"]):
    top = pd.concat([top, rank[rank["system_id"] == R.id]])
head = "".join(f"<th>{h}</th>" for h in ["Region", "Country", "Overall", "ICU forecast", "ICU", "A&E", "Waits", "Staff", "Supplies", "Act areas"])
body = "".join(
    f'<tr class="{"me" if r.system_id == R.id else ""}"><td><b>{ui.esc(r.system_code)}</b></td><td>{ui.esc(r.country_name)}</td>'
    f'<td>{ui.pill(r.overall)}</td><td>{r.icu_peak:.1f}%</td>'
    + "".join(f"<td>{ui.pill(getattr(r, a))}</td>" for a in ui.AREAS) + f"<td>{r.act_areas}</td></tr>"
    for r in top.itertuples())
st.markdown(f'<table class="opt-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>', unsafe_allow_html=True)
st.caption("Ranked by the number of areas at act, then by forecast ICU occupancy. Your selected region is highlighted.")

with st.expander("All 212 regions"):
    full = rank[["system_code", "country_name", "overall", "icu_peak", *ui.AREAS, "act_areas"]].copy()
    for col in ["overall", *ui.AREAS]:
        full[col] = full[col].map(lambda v: ui.STATUS[v]["label"])
    full.columns = ["Region", "Country", "Overall", "ICU forecast (%)", "ICU", "A&E", "Waits", "Staff", "Supplies", "Act areas"]
    st.dataframe(full, hide_index=True, column_config={"ICU forecast (%)": st.column_config.NumberColumn(format="%.1f")})

ui.footer()
