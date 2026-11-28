"""Recommendation options, ranked free up -> reallocate -> buy.

Within a tier, cheaper and lower-footprint options come first. Every option carries
its effect, cost, footprint and assumptions, and says whether it is calculated or assumed.
"""

from dataclasses import dataclass, field

TIER_ORDER = {"free up": 1, "reallocate": 2, "buy": 3}

# Which options to consider for each strain type (filled in during Step 6).
OPTION_LIBRARY = {
    "icu_pressure": {
        "free up": ["Shorter stays through discharge planning"],
        "reallocate": ["Staff equipped but idle beds", "Transfer patients to regions with spare capacity"],
        "buy": ["More ICU beds"],
    },
    "staff_shortage": {
        "free up": ["Cut avoidable demand, e.g. readmissions"],
        "reallocate": ["Move staff from regions with spare capacity", "Adjust shifts"],
        "buy": ["Hire or use agency staff"],
    },
    "supply_risk": {
        "free up": ["Use stock nearing expiry first"],
        "reallocate": ["Transfer stock between regions"],
        "buy": ["Order the forecast-sized quantity"],
    },
}


@dataclass
class Option:
    name: str
    tier: str                      # "free up", "reallocate" or "buy"
    effect: str                    # e.g. "ICU occupancy 94% -> 85%"
    cost_usd: float = 0.0
    waste_kg: float = 0.0
    co2e_kg: float = 0.0
    evidence: str = "calculated"   # "calculated" or "assumed"
    assumptions: list[str] = field(default_factory=list)


def rank_options(options: list[Option]) -> list[Option]:
    """Sort by tier, then cost, then CO2e."""
    return sorted(options, key=lambda o: (TIER_ORDER[o.tier], o.cost_usd, o.co2e_kg))
