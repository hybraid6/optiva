"""Derived measures, strain rules and footprint factors.

Every flag returns its reason, so the app never shows a colour without an explanation.
"""

from dataclasses import dataclass

import pandas as pd

# Per-unit factors used to cost each option and estimate its footprint.
# PLACEHOLDERS: replace with values from published sources and record each source
# in docs/methodology.md before any number is shown in the app or the deck.
FOOTPRINT_FACTORS = {
    # item: {"cost_usd": ..., "waste_kg": ..., "co2e_kg": ...}
    "icu_bed_day": {"cost_usd": None, "waste_kg": None, "co2e_kg": None},
    "icu_bed_purchase": {"cost_usd": None, "waste_kg": None, "co2e_kg": None},
    "infusion_set": {"cost_usd": None, "waste_kg": None, "co2e_kg": None},
}

DEFAULT_TARGETS = {
    "icu_occupancy_pct": 85.0,   # adjustable in the app
}


@dataclass
class Flag:
    metric: str
    value: float
    threshold: float | None
    period: str
    level: str     # "normal", "watch" or "act"
    reason: str


def threshold_flag(metric: str, value: float, threshold: float, period: str,
                   higher_is_worse: bool = True, watch_margin: float = 0.05) -> Flag:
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


def trend_flag(series: pd.Series, metric: str, periods: int = 3, higher_is_worse: bool = True) -> Flag | None:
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
