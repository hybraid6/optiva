"""The weekly brief: a note a manager can skim in seconds, assembled from Optiva's numbers.

It is a template, not AI-written text: every figure comes straight from the flags, the ICU plan,
the supply actions and the tracker, so it cannot state anything the data does not.
"""

import html
from dataclasses import dataclass, field

import pandas as pd

from src.metrics import ITEM_NAMES, rank_phrase, times_phrase
from src.recommend import OPTION_LIBRARY

AREA_NAMES = {"icu": "ICU", "ae": "A&E", "waits": "Elective waits", "staff": "Staff", "supplies": "Supplies"}
LEVEL_WORD = {"normal": "NORMAL", "watch": "WATCH", "act": "ACT"}
COLOURS = {"normal": ("#166534", "#DCFCE7"), "watch": ("#92400E", "#FEF3C7"), "act": ("#991B1B", "#FEE2E2")}
SINGULAR = {"infusion_set": "infusion set", "lab_reagent_kit": "lab reagent kit", "rapid_test_kit": "rapid test kit"}
LIBRARY_KEY = {"waits": "elective_backlog", "ae": "ae_pressure", "staff": "staff_shortage", "icu": "icu_pressure", "supplies": "supply_risk"}


@dataclass
class Brief:
    region: str
    place: str
    week: str
    overall: str
    n_act: int
    headline: str
    issues: list = field(default_factory=list)     # (level, area, short text), act first
    watch: str = ""                                # one line summarising the watch areas
    actions: list = field(default_factory=list)    # at most 3 one-line actions
    tracker: str = ""


def _usd(x: float) -> str:
    a = abs(x)
    return f"USD {a / 1e6:,.1f}m" if a >= 1e6 else f"USD {a / 1e3:,.0f}k" if a >= 1e3 else f"USD {a:,.0f}"


def _t(kg: float) -> str:
    return f"{abs(kg) / 1e3:,.0f} t CO₂e" if abs(kg) >= 1e4 else f"{abs(kg) / 1e3:,.1f} t CO₂e"


def supply_summary(items: pd.DataFrame) -> str:
    """One line for the flagged supply items, grouped by problem: expiring, low stock, overstock."""
    out = []
    exp = items[items["expiring_units"] > 0]
    out += [f"{ITEM_NAMES[r['item']]}: {int(r['expiring_units']):,} units due to expire in 8 weeks" for _, r in exp.iterrows()]
    rest = items[items["expiring_units"] == 0]
    low = rest[rest["cover_weeks"] <= 8]
    out += [f"{ITEM_NAMES[r['item']]}: only {r['cover_weeks']:.1f} weeks of stock" for _, r in low.iterrows()]
    over = rest[rest["cover_weeks"] > 8]
    if len(over):
        names = [ITEM_NAMES[i].lower() for i in over["item"]]
        names = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
        lo, hi = over["cover_weeks"].min(), over["cover_weeks"].max()
        weeks = f"{lo:.1f}" if abs(hi - lo) < 0.05 else f"{lo:.1f}–{hi:.1f}"
        out.append(f"{names[0].upper() + names[1:]} overstocked ({weeks} weeks of stock)")
    return "; ".join(out)


def build(code: str, place: str, week: pd.Timestamp, levels: dict, demand: pd.DataFrame, cap_now: pd.DataFrame,
          system_id: int, icu_peak: float, plan: dict | None, supplies: pd.DataFrame, transfers: pd.DataFrame,
          tracker: pd.DataFrame | None, target: float = 85.0) -> Brief:
    """levels: {area: level} for the five areas; demand: the region's weekly rows; cap_now: capacity for all regions
    in the latest week; plan: the region's ICU plan (src.recommend.icu_plan) or None; supplies: the region's
    supply_recommendations rows; transfers: all suggested transfers; tracker: the tracker table or None."""
    d = demand.sort_values("week_start")
    b19 = d[d["week_start"].dt.year == 2019]
    ae4, ae19 = d["ae_4hr_pct"].tail(4).mean(), b19["ae_4hr_pct"].mean()
    w4, w19 = d["elective_median_wait_weeks"].tail(4).mean(), b19["elective_median_wait_weeks"].mean()
    me = cap_now[cap_now["system_id"] == system_id].iloc[0]
    # Staff: describe whichever of vacancy and burnout ranks worse among all regions
    vac_rank = int((cap_now["vacancy_rate_pct"] < me["vacancy_rate_pct"]).sum())
    burn_rank = int((cap_now["burnout_index"] < me["burnout_index"]).sum())
    if burn_rank > vac_rank:
        staff_line = f"Burnout {me['burnout_index']:.0f} out of 100, {rank_phrase(me['burnout_index'], cap_now['burnout_index'])}"
    else:
        staff_line = f"Vacancy rate {me['vacancy_rate_pct']:.1f}%, {rank_phrase(me['vacancy_rate_pct'], cap_now['vacancy_rate_pct'])}"
    waits_x = f"{times_phrase(w4 / w19)} the 2019 level" if w4 / w19 >= 1.5 else f"{100 * (w4 - w19) / w19:.0f}% above 2019"

    sup = supplies.copy()
    sup["rank"] = sup["level"].map({"normal": 0, "watch": 1, "act": 2})

    text = {
        "icu": (f"ICU forecast {icu_peak:.1f}% vs {target:.0f}% target" if icu_peak > target * 0.95
                else f"ICU occupancy up 3 weeks in a row (forecast {icu_peak:.1f}%)"),
        "ae": f"A&E 4-hour {ae4:.1f}% ({100 * (ae19 - ae4) / ae19:.0f}% below 2019)" if ae4 < ae19 else f"A&E 4-hour {ae4:.1f}% (at or above 2019)",
        "waits": f"Elective wait {w4:.1f} weeks, {waits_x}",
        "staff": staff_line,
    }
    flagged_sup = sup[sup["level"] != "normal"].sort_values("rank", ascending=False)

    issues, watch = [], []
    for area in ["icu", "supplies", "waits", "ae", "staff"]:
        lv = levels[area]
        if lv == "normal":
            continue
        if area == "supplies":
            line = supply_summary(flagged_sup[flagged_sup["level"] == lv])
        else:
            line = text[area]
        (issues if lv == "act" else watch).append((lv, area, line))

    # Actions: at most three, free up first
    actions = []
    if plan is not None and plan.get("gap_beds", 0) > 0:
        hours = plan["stay_cut_pct"] / 100 * plan["avg_icu_stay_days"] * 24
        a = (f"Shorten ICU stays by {plan['stay_cut_pct']:.1f}% (about {hours:.0f} hours each) to get back to {target:.0f}%: "
             f"saves {_usd(-plan['cost_usd'])} and {_t(plan['co2e_kg'])} over 4 weeks. "
             f"Buying instead: {plan['buy_only_beds']} beds, {_usd(plan['buy_only_cost_usd'])}.")
        if plan.get("beds_reallocate", 0) > 0:
            a += f" Also staff {plan['beds_reallocate']:.0f} idle beds with nurses from nearby regions."
        actions.append(a)
    out = transfers[transfers["from_system_id"] == system_id]
    if len(out):
        top = out.sort_values("units", ascending=False)
        dest = ", ".join(f"{int(r['units']):,} to {r['to']}" for _, r in top.head(2).iterrows())
        actions.append(f"Send {ITEM_NAMES[top.iloc[0]['item']].lower()} due to expire to regions that will use them in time: {dest}.")
    from src.metrics import FOOTPRINT_FACTORS
    sav = sup.assign(saved=(sup["order_now_usual"] - sup["order_now_optiva"]) * sup["item"].map(lambda i: FOOTPRINT_FACTORS[i]["cost_usd"]))
    sav = sav.sort_values("saved", ascending=False)
    if len(sav) and sav.iloc[0]["saved"] > 0 and len(actions) < 3:
        r = sav.iloc[0]
        name = SINGULAR[r["item"]]
        if r["order_now_optiva"] == 0:
            actions.append(f"Pause {name} orders this cycle: stock already covers the forecast "
                           f"(the usual rule would order {int(r['order_now_usual']):,}).")
        else:
            actions.append(f"Order {int(r['order_now_optiva']):,} {name}s, not the {int(r['order_now_usual']):,} the usual rule would order.")
    for lv, area, _ in issues:
        if len(actions) >= 3:
            break
        if area in ("waits", "ae", "staff"):
            opt = OPTION_LIBRARY[LIBRARY_KEY[area]]["free up"][0]
            actions.append(f"{AREA_NAMES[area]}: {opt[0].lower() + opt[1:]}.")

    # Headline: one sentence
    if plan is not None and plan.get("gap_beds", 0) > 0:
        headline = f"ICU will run over target; a {plan['stay_cut_pct']:.1f}% shorter stay fixes it without buying beds."
    elif levels["supplies"] == "act" and len(out):
        headline = f"{ITEM_NAMES[out.iloc[0]['item']]} are about to expire; move them to regions that will use them."
    elif issues:
        lead = issues[0][1]
        headline = {
            "waits": f"Elective waits need action: {w4:.1f} weeks, {waits_x}.",
            "ae": f"A&E needs action: {ae4:.1f}% seen within 4 hours, {100 * (ae19 - ae4) / ae19:.0f}% below 2019.",
            "staff": f"Staffing needs action: {staff_line[0].lower() + staff_line[1:]}.",
            "supplies": f"Supplies need action: {issues[0][2]}.",
            "icu": f"ICU needs action: forecast {icu_peak:.1f}% against the {target:.0f}% target.",
        }[lead]
        if len(issues) > 1:
            headline = headline[:-1] + f" (+{len(issues) - 1} more)."
    elif watch:
        headline = f"Nothing needs action this week; {len(watch)} area{'s' if len(watch) > 1 else ''} to watch."
    else:
        headline = "Nothing needs action this week."

    trk = ""
    if tracker is not None and len(tracker):
        t = tracker[tracker["system_code"] == code]
        if len(t):
            done = (t["status"] == "Completed").sum()
            trk = (f"{len(t)} actions: {done} completed, {(t['status'] == 'In progress').sum()} in progress, "
                   f"{(t['status'] == 'Planned').sum()} planned.")

    overall = "act" if issues else "watch" if watch else "normal"
    return Brief(code, place, f"{week:%d %b %Y}", overall, len(issues), headline, issues,
                 " · ".join(line if a in ("ae", "waits", "icu", "staff") else f"Supplies: {line}" for _, a, line in watch), actions[:3], trk)


def to_text(b: Brief) -> str:
    lines = [f"OPTIVA WEEKLY BRIEF · {b.region} ({b.place}) · week of {b.week}",
             f"Status: {LEVEL_WORD[b.overall]} ({b.n_act} of 5 areas need action)", "", b.headline, ""]
    if b.issues:
        lines.append("What's up")
        lines += [f"  • {line}" for _, _, line in b.issues]
    if b.watch:
        lines.append(f"  Watch: {b.watch}")
    if b.actions:
        lines += ["", "Do this week"] + [f"  {i}. {a}" for i, a in enumerate(b.actions, start=1)]
    if b.tracker:
        lines += ["", f"Tracker: {b.tracker}"]
    lines += ["", "Synthetic data (10Alytics Global Hackathon 2026). Numbers from the Optiva app; methods in docs/methodology.md."]
    return "\n".join(lines)


def _pill(level: str) -> str:
    ink, bg = COLOURS[level]
    return (f'<span style="color:{ink};background:{bg};border-radius:999px;padding:1px 9px;font-size:12px;'
            f'font-weight:700">{LEVEL_WORD[level]}</span>')


def to_html_fragment(b: Brief) -> str:
    """The brief as an HTML block (used in the app and inside the downloadable page)."""
    e = html.escape
    parts = [f'<div style="font-size:13px;color:#6B7280">{e(b.region)} · {e(b.place)} · week of {e(b.week)}</div>',
             f'<div style="margin:6px 0 4px 0">{_pill(b.overall)} <span style="color:#6B7280;font-size:13px">'
             f'{b.n_act} of 5 areas need action</span></div>',
             f'<div style="font-size:18px;font-weight:700;color:#1F2937;line-height:1.35;margin:8px 0 12px 0">{e(b.headline)}</div>']
    if b.issues or b.watch:
        parts.append('<div style="font-size:12px;font-weight:700;color:#6B7280;letter-spacing:.04em">WHAT\'S UP</div><ul style="margin:4px 0 10px 18px;padding:0">')
        parts += [f'<li style="margin:3px 0">{_pill(lv)} {e(line)}</li>' for lv, _, line in b.issues]
        if b.watch:
            parts.append(f'<li style="margin:3px 0;color:#6B7280">{_pill("watch")} {e(b.watch)}</li>')
        parts.append("</ul>")
    if b.actions:
        parts.append('<div style="font-size:12px;font-weight:700;color:#6B7280;letter-spacing:.04em">DO THIS WEEK</div><ol style="margin:4px 0 10px 18px;padding:0">')
        parts += [f'<li style="margin:4px 0">{e(a)}</li>' for a in b.actions]
        parts.append("</ol>")
    if b.tracker:
        parts.append(f'<div style="font-size:13px;color:#6B7280">Tracker: {e(b.tracker)}</div>')
    return '<div style="font-family:Inter,Segoe UI,Arial,sans-serif;color:#1F2937;font-size:14px;line-height:1.45">' + "".join(parts) + "</div>"


def to_html_page(b: Brief) -> str:
    """A standalone page to download, print or attach to an email."""
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>Optiva weekly brief · " + html.escape(b.region) + "</title></head>"
            "<body style='max-width:720px;margin:32px auto;padding:0 20px'>"
            "<div style='font-family:Inter,Segoe UI,Arial,sans-serif;font-weight:700;font-size:20px;color:#0F766E;margin-bottom:8px'>Optiva · Weekly brief</div>"
            + to_html_fragment(b) +
            "<p style='font-family:Inter,Segoe UI,Arial,sans-serif;font-size:11px;color:#9CA3AF;margin-top:24px;border-top:1px solid #E5E7EB;padding-top:8px'>"
            "Synthetic data: simulated for the 10Alytics Global Hackathon 2026; not real health-system performance. "
            "Generated from Optiva's flags, forecasts and published cost and footprint factors.</p></body></html>")
