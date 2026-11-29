"""6 · Tracker: actions with baseline, target, owner, review date and the result."""

import pandas as pd
import streamlit as st

from src import ui

R = ui.current_region()
ui.page_header("Tracker", "Every action has a baseline, a target, an owner and a review date, so the team can see whether it worked")

COLS = ["system_code", "action", "tier", "metric", "baseline", "target", "owner", "start_date", "review_date", "actual", "status", "note"]


def seed() -> pd.DataFrame:
    s = ui.tracker_seed().copy()
    # Action 2's target comes from Step 6: Optiva's average order per 4-week cycle over the same months
    o = ui.processed("ordering_2024")
    gbr05 = ui.tables()[1].set_index("system_code").loc["GBR-R05", "system_id"]
    k = o[(o["system_id"] == gbr05) & (o["item"] == "rapid_test_kit") & (o["week_start"] >= "2024-09-01") & (o["week_start"] <= "2024-11-30")]
    if len(k):
        cover = {pol: g["stock_end"].mean() / g["demand_units"].mean() for pol, g in k.groupby("policy")}
        i = s["action_id"] == 2
        s.loc[i, "metric"] = "Rapid test kits: weeks of stock held"
        s.loc[i, "baseline"], s.loc[i, "target"] = round(cover["usual"], 1), round(cover["optiva"], 1)
        s.loc[i, "note"] = "Baseline and target from the Step 6 replay, Sep-Nov 2024: usual rule vs Optiva"
    return s[COLS]


ss = st.session_state
if "tracker_base" not in ss:
    ss["tracker_base"], ss["tracker_ver"] = seed(), 0
if f"tracker_editor_{ss['tracker_ver']}" not in ss and "tracker_current" in ss:
    ss["tracker_base"] = ss["tracker_current"]           # coming back from another page: keep the edits
added = ss.pop("tracker_added", [])
if added:
    ss["tracker_base"] = pd.concat([ss.get("tracker_current", ss["tracker_base"]), pd.DataFrame(added)[COLS]], ignore_index=True)
    ss["tracker_ver"] += 1                              # fresh editor, so earlier edits are not applied twice

kpis = st.container()
st.markdown('<span class="opt-muted">Edit any cell, or add a row at the bottom. Actions added from the simulator appear here.</span>', unsafe_allow_html=True)
edited = st.data_editor(
    ss["tracker_base"], num_rows="dynamic", hide_index=True, key=f"tracker_editor_{ss['tracker_ver']}",
    column_config={
        "system_code": st.column_config.TextColumn("Region", width="small"),
        "action": st.column_config.TextColumn("Action", width="large"),
        "tier": st.column_config.SelectboxColumn("Tier", options=["free up", "reallocate", "buy"]),
        "metric": st.column_config.TextColumn("Metric"),
        "baseline": st.column_config.NumberColumn("Baseline", format="%.1f"),
        "target": st.column_config.NumberColumn("Target", format="%.1f"),
        "owner": st.column_config.TextColumn("Owner"),
        "start_date": st.column_config.DateColumn("Start", format="DD MMM YYYY"),
        "review_date": st.column_config.DateColumn("Review", format="DD MMM YYYY"),
        "actual": st.column_config.NumberColumn("Actual", format="%.1f"),
        "status": st.column_config.SelectboxColumn("Status", options=["Planned", "In progress", "Completed"]),
        "note": st.column_config.TextColumn("Note", width="medium"),
    })
ss["tracker_current"] = edited

view = edited
done = view[view["status"] == "Completed"]
with kpis:
    k = st.columns(4)
    k[0].markdown(ui.kpi_card("Actions", f"{len(view)}", f"{(view['tier'] == 'free up').sum()} free up · {(view['tier'] == 'reallocate').sum()} reallocate · {(view['tier'] == 'buy').sum()} buy"), unsafe_allow_html=True)
    k[1].markdown(ui.kpi_card("In progress", f"{(view['status'] == 'In progress').sum()}", f"{(view['status'] == 'Planned').sum()} planned"), unsafe_allow_html=True)
    k[2].markdown(ui.kpi_card("Completed", f"{len(done)}", "reviewed against their target"), unsafe_allow_html=True)
    lower_better = lambda m: any(w in str(m).lower() for w in ["occupancy", "ordered", "wait", "expired", "stock"])
    met = [(r.actual <= r.target) if lower_better(r.metric) else (r.actual >= r.target)
           for r in done.itertuples() if pd.notna(r.actual) and pd.notna(r.target)]
    k[3].markdown(ui.kpi_card("Targets met", f"{sum(met)} of {len(met)}" if met else "–", "completed actions with a target"), unsafe_allow_html=True)
    st.write("")

c1, c2 = st.columns([1, 3])
c1.download_button("Download as CSV", edited.to_csv(index=False).encode("utf-8"), file_name="optiva_tracker.csv",
                   mime="text/csv", icon=":material/download:")
c2.caption("Edits last for this browser session; download the table to keep it. In production the tracker would sit in a shared database.")

st.info("A before-and-after comparison shows whether the metric moved, not that the action caused it. "
        "Action 1's fall in occupancy also reflects the usual spring drop in demand, so compare with similar regions or the same weeks last year before claiming credit.",
        icon=":material/info:")

ui.footer()
