"""Strain rules, footprint factors and the defaults behind every flag.

Every flag returns its reason, so the app never shows a colour without an explanation.
Factor values and their sources live in data/reference/footprint_factors.csv (methodology section 8).
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.data import load_factors

_F = load_factors()
FACTORS = dict(zip(_F["factor"], _F["value"].astype(float)))                  # central values
FACTOR_RANGES = {r.factor: (r.low if pd.notna(r.low) else r.value, r.high if pd.notna(r.high) else r.value)
                 for r in _F.itertuples()}                                       # (low, high) for sensitivity

ITEM_NAMES = {"infusion_set": "Infusion sets", "lab_reagent_kit": "Lab reagent kits", "rapid_test_kit": "Rapid test kits"}
# Per-unit factors by item, for footprint(): {item: {"cost_usd", "waste_kg", "co2e_kg"}}
FOOTPRINT_FACTORS = {item: {k: FACTORS[f"{item}_{k}"] for k in ["cost_usd", "waste_kg", "co2e_kg"]} for item in ITEM_NAMES}

DEFAULT_TARGETS = {
    "icu_occupancy_pct": 85.0,   # adjustable in the app
}

# Strain rules (all adjustable in the app). Levels: normal < watch < act.
RULES = {
    "watch_margin": 0.05,          # threshold rules: watch when within 5% of the threshold
    "trend_weeks": 3,              # trend rule: watch when worse for 3 weeks in a row
    "baseline_watch_pct": 10.0,    # own-baseline rules: watch when more than 10% worse than the region's 2019 level
                                   # (not recovered, the definition in notebook 03) ...
    "baseline_act_pct": 20.0,      # ... act when more than 20% worse
    "benchmark_watch_pctile": 75,  # benchmark rules: watch when worse than 75% of regions this week ...
    "benchmark_act_pctile": 90,    # ... act when worse than 90%
    "service_level": 0.99,         # supplies: safety stock covers 99% of 2023 forecast misses
    "expiry_window_weeks": 8,      # supplies: look 8 weeks ahead for stock that will expire
    "overstock_weeks": 8,          # supplies: more than 8 weeks of stock ties up money and risks expiry
    "stay_cut_pct": 10.0,          # ICU free-up option: cut average stay by 10% (avoidable time is 12.8% of bed-days)
}

LEVELS = ["normal", "watch", "act"]


@dataclass
class Flag:
    metric: str
    value: float
    threshold: float | None
    period: str
    level: str     # "normal", "watch" or "act"
    reason: str


def worst(levels) -> str:
    """The most severe level in a list ('normal' if empty)."""
    levels = list(levels)
    return max(levels, key=LEVELS.index) if levels else "normal"


def threshold_flag(metric: str, value: float, threshold: float, period: str,
                   higher_is_worse: bool = True, watch_margin: float = RULES["watch_margin"]) -> Flag:
    """Normal / watch / act against a threshold. 'Watch' = within watch_margin of the threshold."""
    breach = value > threshold if higher_is_worse else value < threshold
    near = abs(value - threshold) <= abs(threshold) * watch_margin
    if breach:
        level, word = "act", "above" if higher_is_worse else "below"
        reason = f"{metric} is {value:.1f}, {word} the threshold of {threshold:.1f} ({period})."
    elif near:
        level = "watch"
        reason = f"{metric} is {value:.1f}, close to the threshold of {threshold:.1f} ({period})."
    else:
        level = "normal"
        reason = f"{metric} is {value:.1f}, within the threshold of {threshold:.1f} ({period})."
    return Flag(metric, value, threshold, period, level, reason)


def trend_flag(series: pd.Series, metric: str, periods: int = RULES["trend_weeks"], higher_is_worse: bool = True) -> Flag | None:
    """Flag when a metric has worsened for `periods` consecutive periods. Series index = period labels."""
    s = series.dropna()
    if len(s) <= periods:
        return None
    diffs = s.diff().iloc[-periods:]
    worsening = (diffs > 0).all() if higher_is_worse else (diffs < 0).all()
    if not worsening:
        return None
    return Flag(metric, float(s.iloc[-1]), None, str(s.index[-1]), "watch",
                f"{metric} has worsened for {periods} periods in a row (now {s.iloc[-1]:.1f}).")


def baseline_flag(metric: str, value: float, baseline: float, period: str, higher_is_worse: bool = True,
                  watch_pct: float = RULES["baseline_watch_pct"], act_pct: float = RULES["baseline_act_pct"]) -> Flag:
    """Compare with the region's own pre-pandemic (2019) level: watch when more than 10% worse (not recovered), act when more than 20% worse."""
    worse_pct = 100 * (value - baseline) / baseline * (1 if higher_is_worse else -1)
    level = "act" if worse_pct > act_pct else "watch" if worse_pct > watch_pct else "normal"
    if worse_pct > 0:
        how = f"{worse_pct:.0f}% worse than"
    else:
        how = "no worse than" if worse_pct > -0.5 else f"{-worse_pct:.0f}% better than"
    return Flag(metric, value, baseline, period, level,
                f"{metric} is {value:.1f}, {how} this region's 2019 level of {baseline:.1f} ({period}).")


def benchmark_flag(metric: str, value: float, peers, period: str, higher_is_worse: bool = True,
                   watch_pctile: float = RULES["benchmark_watch_pctile"], act_pctile: float = RULES["benchmark_act_pctile"]) -> Flag:
    """Compare with all regions in the same week: act when worse than 90% of them, watch when worse than 75%."""
    peers = np.asarray(peers, dtype=float)
    n_better = int((peers < value).sum() if higher_is_worse else (peers > value).sum())
    worse_than = 100 * n_better / len(peers)
    level = "act" if worse_than >= act_pctile else "watch" if worse_than >= watch_pctile else "normal"
    word = "higher" if higher_is_worse else "lower"
    return Flag(metric, value, None, period, level,
                f"{metric} is {value:.1f}, {word} than {n_better} of {len(peers)} regions ({period}).")


def supply_flags(item: str, pos: dict, lead_time: int, period: str) -> list[Flag]:
    """Stockout, expiry and overstock flags for one item, from inventory.position()."""
    name, cover = ITEM_NAMES[item], pos["cover_weeks"]
    flags = []
    level = "act" if cover < lead_time + 1 else "watch" if cover < lead_time + 2 else "normal"
    flags.append(Flag(f"{name}: weeks of stock", cover, lead_time + 1, period, level,
                      f"{name}: {cover:.1f} weeks of stock on hand and on order, against a {lead_time}-week lead time ({period})."))
    exp, on_hand = pos["expiring_units"], max(pos["on_hand"], 1)
    level = "act" if exp > 0.05 * on_hand else "watch" if exp > 0 else "normal"
    flags.append(Flag(f"{name}: stock that will expire", exp, 0, period, level,
                      f"{name}: {exp:,} units ({100 * exp / on_hand:.1f}% of stock) will pass their expiry date in the next "
                      f"{RULES['expiry_window_weeks']} weeks at the forecast rate of use ({period})." if exp else
                      f"{name}: no stock expected to expire in the next {RULES['expiry_window_weeks']} weeks ({period})."))
    if cover > RULES["overstock_weeks"]:
        flags.append(Flag(f"{name}: overstock", cover, RULES["overstock_weeks"], period, "watch",
                          f"{name}: {cover:.1f} weeks of stock, more than the {RULES['overstock_weeks']}-week guide: money tied up and a risk of expiry ({period})."))
    return flags
