"""Recommendation options, ranked free up -> reallocate -> buy.

Within a tier, cheaper and lower-footprint options come first. Every option carries its effect,
cost, footprint and assumptions, and says whether its effect is calculated or assumed.
Factor values and sources: data/reference/footprint_factors.csv.
"""

import math
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.metrics import FACTORS, FOOTPRINT_FACTORS, ITEM_NAMES, RULES

TIER_ORDER = {"free up": 1, "reallocate": 2, "buy": 3}

# Options considered for each strain type. ICU pressure and supply risk are costed below;
# staff, A&E and elective-wait strain get these options as prompts for the team (not costed).
OPTION_LIBRARY = {
    "icu_pressure": {
        "free up": ["Shorter ICU stays through discharge planning"],
        "reallocate": ["Staff equipped but idle ICU beds with nurses from regions with spare capacity"],
        "buy": ["Add ICU beds"],
    },
    "staff_shortage": {
        "free up": ["Cut avoidable demand, e.g. readmissions and delayed discharges"],
        "reallocate": ["Move staff from regions with spare capacity", "Adjust shifts and skill mix"],
        "buy": ["Hire, or use agency staff"],
    },
    "ae_pressure": {
        "free up": ["Discharge before midday and same-day emergency care to free beds for admissions"],
        "reallocate": ["Redirect minor cases to urgent care and primary care"],
        "buy": ["Add A&E staff or assessment space"],
    },
    "elective_backlog": {
        "free up": ["Validate the waiting list and cut cancellations"],
        "reallocate": ["Send patients to regions or hospitals with shorter waits"],
        "buy": ["Add theatre sessions or buy capacity from other providers"],
    },
    "supply_risk": {
        "free up": ["Use stock nearing expiry first, and order only what the forecast needs"],
        "reallocate": ["Transfer stock that will expire to a region that will use it in time"],
        "buy": ["Order the forecast-sized quantity"],
    },
}


@dataclass
class Option:
    name: str
    tier: str                      # "free up", "reallocate" or "buy"
    effect: str                    # e.g. "ICU occupancy 87.0% -> 78.3%"
    beds: float = 0.0              # ICU beds gained (ICU options)
    cost_usd: float = 0.0          # negative = saving
    waste_kg: float = 0.0          # negative = avoided
    co2e_kg: float = 0.0           # negative = avoided
    nurses_wte: float = 0.0        # nurses moved (reallocate) or to hire (buy)
    time_to_effect: str = ""
    evidence: str = "calculated"   # "calculated" or "assumed"
    assumptions: list[str] = field(default_factory=list)


def rank_options(options: list[Option]) -> list[Option]:
    """Sort by tier, then cost, then CO2e."""
    return sorted(options, key=lambda o: (TIER_ORDER[o.tier], o.cost_usd, o.co2e_kg))


# ---------- ICU pressure ----------

def _free_up_impact(beds: float, weeks: int, f=FACTORS) -> dict:
    """Bed-days moved from ICU to a ward when stays are shortened: saving in cost, CO2e and waste."""
    bed_days = beds * 7 * weeks
    return {"cost_usd": -bed_days * f["avoidable_day_cost_share"] * f["icu_bed_day_cost_usd"],
            "co2e_kg": -bed_days * (f["icu_bed_day_co2e_kg"] - f["ward_bed_day_co2e_kg"]),
            "waste_kg": -bed_days * (f["icu_bed_day_waste_kg"] - f["ward_bed_day_waste_kg"])}


def _reallocate_cost(beds: float, weeks: int, f=FACTORS) -> float:
    """Extra staff cost of running reopened beds with redeployed nurses (overtime and travel premium)."""
    return beds * 7 * weeks * f["icu_bed_day_cost_usd"] * f["icu_staff_cost_share"] * f["redeployment_premium"]


def icu_options(staffed: float, equipped: float, beds_in_use: float, donor_spare_beds: float,
                target_pct: float = 85.0, stay_cut_pct: float = RULES["stay_cut_pct"], weeks: int = 4,
                f=FACTORS) -> list[Option]:
    """Each option on its own: how many beds it gains and what it costs over the forecast window.

    beds_in_use: forecast peak beds in use; donor_spare_beds: staffed beds that same-country regions
    could release while staying at or below the target.
    """
    occ = 100 * beds_in_use / staffed
    gap = max(0.0, beds_in_use / (target_pct / 100) - staffed)
    opts = []

    freed = beds_in_use * stay_cut_pct / 100
    imp = _free_up_impact(freed, weeks, f)
    opts.append(Option(
        "Shorter ICU stays through discharge planning", "free up",
        f"Average stay {stay_cut_pct:.0f}% shorter frees {freed:.0f} beds: occupancy {occ:.1f}% → {100 * (beds_in_use - freed) / staffed:.1f}%",
        beds=freed, time_to_effect="1-2 weeks", evidence="assumed", **imp,
        assumptions=[f"Stays {stay_cut_pct:.0f}% shorter with the same admissions (Little's law); avoidable discharge delay is "
                     f"{100 * f['avoidable_icu_days_share']:.1f}% of ICU bed-days in a published cohort",
                     "Freed bed-days move to a ward; savings use the ICU-ward difference in cost, CO2e and waste"]))

    reopen = max(0.0, min(equipped - staffed, donor_spare_beds))
    opts.append(Option(
        "Staff idle ICU beds with nurses from regions with spare capacity", "reallocate",
        f"{equipped - staffed:.0f} equipped beds are unstaffed; nurses for {reopen:.0f} can come from same-country regions below target: "
        f"occupancy {occ:.1f}% → {100 * beds_in_use / (staffed + reopen):.1f}%",
        beds=reopen, cost_usd=_reallocate_cost(reopen, weeks, f), nurses_wte=reopen * f["nurse_wte_per_icu_bed"],
        time_to_effect="1-2 weeks", evidence="calculated",
        assumptions=[f"{f['nurse_wte_per_icu_bed']} nurses (WTE) per staffed ICU bed; donor regions stay at or below the target",
                     f"Staff cost premium of {100 * f['redeployment_premium']:.0f}% for overtime and travel (team assumption)",
                     "No added CO2e or waste: the same patients get the same care; staff travel is not counted"]))

    k = math.ceil(gap - 1e-9)
    opts.append(Option(
        "Add ICU beds", "buy",
        f"{k} new beds close the gap: occupancy {occ:.1f}% → {100 * beds_in_use / (staffed + k):.1f}% once built and staffed",
        beds=k, cost_usd=k * f["new_icu_bed_capital_usd"], co2e_kg=k * f["new_icu_bed_embodied_co2e_kg"],
        nurses_wte=k * f["nurse_wte_per_icu_bed"], time_to_effect="months to years", evidence="calculated",
        assumptions=["Capital cost and construction CO2e are one-off (bed space only, so CO2e is a lower bound)",
                     f"Each bed needs {f['nurse_wte_per_icu_bed']} more nurses (WTE) to staff it, and costs about "
                     f"USD {f['new_icu_bed_running_usd_year'] / 1e3:,.0f}k a year to run"]))
    return rank_options(opts)


def icu_plan(staffed: float, equipped: float, beds_in_use: float, donor_spare_beds: float,
             target_pct: float = 85.0, max_stay_cut_pct: float = RULES["stay_cut_pct"], weeks: int = 4, f=FACTORS) -> dict:
    """Close the bed gap tier by tier: free up first, then reallocate, and buy only what is left.
    Also returns the buy-only alternative for comparison."""
    t = target_pct / 100
    gap = max(0.0, beds_in_use / t - staffed)                                 # staffed beds needed to reach the target
    free = min(max(0.0, beds_in_use - t * staffed), beds_in_use * max_stay_cut_pct / 100)   # beds in use released by shorter stays
    gap_left = max(0.0, (beds_in_use - free) / t - staffed)
    realloc = min(gap_left, max(0.0, equipped - staffed), donor_spare_beds)
    buy = math.ceil(max(0.0, gap_left - realloc) - 1e-9)
    imp = _free_up_impact(free, weeks, f)
    plan = {
        "gap_beds": gap,
        "stay_cut_pct": 100 * free / beds_in_use,
        "beds_free_up": free, "beds_reallocate": realloc, "beds_buy": buy,
        "nurses_moved": realloc * f["nurse_wte_per_icu_bed"], "nurses_to_hire": buy * f["nurse_wte_per_icu_bed"],
        "cost_usd": imp["cost_usd"] + _reallocate_cost(realloc, weeks, f) + buy * f["new_icu_bed_capital_usd"],
        "co2e_kg": imp["co2e_kg"] + buy * f["new_icu_bed_embodied_co2e_kg"],
        "waste_kg": imp["waste_kg"],
        "occupancy_after_pct": 100 * (beds_in_use - free) / (staffed + realloc + buy),
    }
    k = math.ceil(gap - 1e-9)
    plan.update({"buy_only_beds": k, "buy_only_cost_usd": k * f["new_icu_bed_capital_usd"],
                 "buy_only_co2e_kg": k * f["new_icu_bed_embodied_co2e_kg"], "buy_only_nurses_to_hire": k * f["nurse_wte_per_icu_bed"]})
    return plan


def donor_spare_beds(snapshot: pd.DataFrame, system_id: int, target_pct: float = 85.0) -> float:
    """Beds' worth of nurses that the other regions in the same country could release while staying at or
    below the target. snapshot: one row per region with system_id, country_id, staffed_icu_beds and
    icu_peak (forecast peak occupancy, %)."""
    country = snapshot.loc[snapshot["system_id"] == system_id, "country_id"].iloc[0]
    d = snapshot[(snapshot["country_id"] == country) & (snapshot["system_id"] != system_id) & (snapshot["icu_peak"] <= target_pct)]
    spare = np.floor(d["staffed_icu_beds"] - d["icu_peak"] / 100 * d["staffed_icu_beds"] / (target_pct / 100))
    return float(spare.clip(lower=0).sum())


def icu_mix(staffed: float, beds_in_use: float, stay_cut_pct: float = 0.0, reopen_beds: float = 0.0, new_beds: float = 0.0,
            weeks: int = 4, f=FACTORS) -> dict:
    """What-if: any mix of shorter stays, reopened beds and new beds. Running effects are over `weeks`;
    capital cost and construction CO2e of new beds are one-off."""
    freed = beds_in_use * stay_cut_pct / 100
    imp = _free_up_impact(freed, weeks, f)
    realloc_cost = _reallocate_cost(reopen_beds, weeks, f)
    capital, construction = new_beds * f["new_icu_bed_capital_usd"], new_beds * f["new_icu_bed_embodied_co2e_kg"]
    return {
        "occupancy_now_pct": 100 * beds_in_use / staffed,
        "occupancy_after_pct": 100 * (beds_in_use - freed) / (staffed + reopen_beds + new_beds),
        "beds_freed": freed, "beds_reopened": reopen_beds, "beds_new": new_beds,
        "cost_usd": imp["cost_usd"] + realloc_cost + capital, "running_cost_usd": imp["cost_usd"] + realloc_cost, "capital_usd": capital,
        "co2e_kg": imp["co2e_kg"] + construction, "waste_kg": imp["waste_kg"],
        "nurses_moved": reopen_beds * f["nurse_wte_per_icu_bed"], "nurses_to_hire": new_beds * f["nurse_wte_per_icu_bed"],
    }


# ---------- Supplies ----------

def supply_impact(units: float, item: str) -> dict:
    """Cost (USD), waste (kg) and CO2e (kg) of a number of units of an item."""
    return {k: units * v for k, v in FOOTPRINT_FACTORS[item].items()}


def suggest_transfers(positions: pd.DataFrame) -> pd.DataFrame:
    """Match stock that will expire with same-country regions that will use it in time.

    positions: one row per region and item with columns system_id, system_code, country_id, item,
    expiring_units (projected to expire in the look-ahead window) and use_4w (forecast use, next 4 weeks).
    Givers are matched largest first to receivers with no expiring stock of that item, largest use first;
    a receiver takes at most half its 4-week use, so the moved stock is used well before it expires.
    """
    rows = []
    for (country, item), g in positions.groupby(["country_id", "item"]):
        takers = g[g["expiring_units"] == 0].sort_values("use_4w", ascending=False)
        room = dict(zip(takers["system_id"], 0.5 * takers["use_4w"]))
        codes = dict(zip(g["system_id"], g["system_code"]))
        for giver in g[g["expiring_units"] > 0].sort_values("expiring_units", ascending=False).itertuples():
            left = giver.expiring_units
            for rid in list(room):
                if left <= 0:
                    break
                qty = int(min(left, room[rid]))
                if qty <= 0:
                    continue
                rows.append({"item": item, "from_system_id": giver.system_id, "from": giver.system_code,
                             "to_system_id": rid, "to": codes[rid], "units": qty, **supply_impact(qty, item)})
                room[rid] -= qty
                left -= qty
    return pd.DataFrame(rows, columns=["item", "from_system_id", "from", "to_system_id", "to", "units", "cost_usd", "waste_kg", "co2e_kg"])
