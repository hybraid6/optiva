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
                   higher_is_worse: bool = True, watch_margin: float = RULES["watch_margin"],
                   say: str | None = None, unit: str = "") -> Flag:
    """Normal / watch / act against a threshold. 'Watch' = within watch_margin of the threshold.
    say: the start of the plain-language reason, with {v} for the value, e.g. "ICU is forecast to reach {v:.1f}%"."""
    breach = value > threshold if higher_is_worse else value < threshold
    near = abs(value - threshold) <= abs(threshold) * watch_margin
    level = "act" if breach else "watch" if near else "normal"
    subject = say.format(v=value) if say else f"{metric} is {value:.1f}"
    target = f"{threshold:g}{unit}"
    over, under = ("above", "below") if higher_is_worse else ("below", "above")
    word = {"act": over, "watch": "close to", "normal": under}[level]
    return Flag(metric, value, threshold, period, level, f"{subject}, {word} the {target} target.")


def trend_flag(series: pd.Series, metric: str, periods: int = RULES["trend_weeks"], higher_is_worse: bool = True,
               say: str | None = None) -> Flag | None:
    """Flag when a metric has worsened for `periods` consecutive periods. Series index = period labels.
    say: the plain-language reason, with {n} for the periods and {v} for the latest value."""
    s = series.dropna()
    if len(s) <= periods:
        return None
    diffs = s.diff().iloc[-periods:]
    worsening = (diffs > 0).all() if higher_is_worse else (diffs < 0).all()
    if not worsening:
        return None
    v = float(s.iloc[-1])
    text = say.format(n=periods, v=v) if say else f"{metric} has worsened for {periods} periods in a row (now {v:.1f})"
    return Flag(metric, v, None, str(s.index[-1]), "watch", text + ".")


def baseline_flag(metric: str, value: float, baseline: float, period: str, higher_is_worse: bool = True,
                  watch_pct: float = RULES["baseline_watch_pct"], act_pct: float = RULES["baseline_act_pct"],
                  say: str | None = None, unit: str = "") -> Flag:
    """Compare with the region's own pre-pandemic (2019) level: watch when more than 10% worse (not recovered), act when more than 20% worse.
    say: the start of the plain-language reason, with {v} for the value, e.g. "Elective waits: {v:.1f} weeks"."""
    worse_pct = 100 * (value - baseline) / baseline * (1 if higher_is_worse else -1)
    level = "act" if worse_pct > act_pct else "watch" if worse_pct > watch_pct else "normal"
    then = f"{baseline:.1f}{unit}"
    ratio = value / baseline
    if worse_pct > 0 and higher_is_worse and ratio >= 1.5:
        how = f"{times_phrase(ratio)} the 2019 level of {then}"
    elif worse_pct > 0:
        how = f"{worse_pct:.0f}% worse than in 2019 ({then})"
    elif worse_pct > -0.5:
        how = f"about the same as in 2019 ({then})"
    else:
        how = f"{-worse_pct:.0f}% better than in 2019 ({then})"
    subject = say.format(v=value) if say else f"{metric} is {value:.1f}"
    return Flag(metric, value, baseline, period, level, f"{subject}, {how}.")


def _ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def rank_phrase(value: float, peers, higher_is_worse: bool = True) -> str:
    """Where a value sits among all regions, in words: 'the highest of 212 regions', 'the 3rd highest ...',
    or 'higher than 150 of 212 regions' outside the worst ten."""
    peers = np.asarray(peers, dtype=float)
    word = "highest" if higher_is_worse else "lowest"
    rank = int((peers > value).sum() if higher_is_worse else (peers < value).sum()) + 1   # 1 = the worst region
    if rank == 1:
        return f"the {word} of {len(peers)} regions"
    if rank <= 10:
        return f"the {_ordinal(rank)} {word} of {len(peers)} regions"
    n_better = int((peers < value).sum() if higher_is_worse else (peers > value).sum())
    return f"{'higher' if higher_is_worse else 'lower'} than {n_better} of {len(peers)} regions"


def times_phrase(ratio: float) -> str:
    """'twice' for about 2x, else '1.6 times'."""
    return "twice" if 1.9 <= ratio < 2.1 else f"{ratio:.1f} times"


def benchmark_flag(metric: str, value: float, peers, period: str, higher_is_worse: bool = True,
                   watch_pctile: float = RULES["benchmark_watch_pctile"], act_pctile: float = RULES["benchmark_act_pctile"],
                   say: str | None = None) -> Flag:
    """Compare with all regions in the same week: act when worse than 90% of them, watch when worse than 75%.
    say: the start of the plain-language reason, with {v} for the value, e.g. "Staff vacancy rate {v:.1f}%"."""
    peers = np.asarray(peers, dtype=float)
    n_better = int((peers < value).sum() if higher_is_worse else (peers > value).sum())
    worse_than = 100 * n_better / len(peers)
    level = "act" if worse_than >= act_pctile else "watch" if worse_than >= watch_pctile else "normal"
    where = rank_phrase(value, peers, higher_is_worse)
    subject = say.format(v=value) if say else f"{metric} is {value:.1f}"
    return Flag(metric, value, None, period, level, f"{subject}, {where}.")


def supply_flags(item: str, pos: dict, lead_time: int, period: str) -> list[Flag]:
    """Stockout, expiry and overstock flags for one item, from inventory.position()."""
    name, cover = ITEM_NAMES[item], pos["cover_weeks"]
    flags = []
    level = "act" if cover < lead_time + 1 else "watch" if cover < lead_time + 2 else "normal"
    text = {"act": f"less than the {lead_time}-week delivery time plus a week's margin: order now",
            "watch": f"less than the {lead_time}-week delivery time plus two weeks' margin",
            "normal": f"enough to cover the {lead_time}-week delivery time"}[level]
    flags.append(Flag(f"{name}: weeks of stock", cover, lead_time + 1, period, level, f"{name}: {cover:.1f} weeks of stock, {text}."))
    exp, on_hand = pos["expiring_units"], max(pos["on_hand"], 1)
    level = "act" if exp > 0.05 * on_hand else "watch" if exp > 0 else "normal"
    window = RULES["expiry_window_weeks"]
    flags.append(Flag(f"{name}: stock that will expire", exp, 0, period, level,
                      f"{name}: {exp:,} units ({100 * exp / on_hand:.1f}% of stock) will expire in the next {window} weeks before they can be used."
                      if exp else f"{name}: nothing due to expire in the next {window} weeks."))
    if cover > RULES["overstock_weeks"]:
        flags.append(Flag(f"{name}: overstock", cover, RULES["overstock_weeks"], period, "watch",
                          f"{name}: {cover:.1f} weeks of stock, more than the {RULES['overstock_weeks']} weeks needed, "
                          f"so money is tied up and stock may expire."))
    return flags
