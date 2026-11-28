"""What-if and order-size calculations. Plain formulas, no model involved.

Worked example (Region 05, illustrative):
    >>> round(beds_needed(47, 0.85), 1)          # 47 beds in use, 85% target
    55.3
    >>> round(beds_in_use_after_stay_change(47, 5.0, 4.5), 1)
    42.3
    >>> order_quantity(2800, 350, 2400)
    750
"""


def occupancy(beds_in_use: float, staffed_beds: float) -> float:
    """Share of staffed beds in use (0-1)."""
    return beds_in_use / staffed_beds


def beds_needed(beds_in_use: float, target_occupancy: float) -> float:
    """Staffed beds required to bring occupancy down to the target."""
    return beds_in_use / target_occupancy


def bed_gap(beds_in_use: float, staffed_beds: float, target_occupancy: float) -> float:
    """Extra staffed beds needed to hit the target (0 if already within it)."""
    return max(0.0, beds_needed(beds_in_use, target_occupancy) - staffed_beds)


def beds_in_use_after_stay_change(beds_in_use: float, old_stay_days: float, new_stay_days: float) -> float:
    """Beds in use if average length of stay changes and admissions stay the same."""
    return beds_in_use * new_stay_days / old_stay_days


def capacity_coverage(capacity: float, demand: float) -> float:
    """Share of forecast demand the current capacity can serve (0-1)."""
    return capacity / demand


def order_quantity(forecast_use: float, safety_stock: float, usable_stock: float) -> int:
    """Units to order: forecast use over lead time and review period + safety stock - usable stock."""
    return max(0, round(forecast_use + safety_stock - usable_stock))


def footprint(units: float, factor_per_unit: float) -> float:
    """Cost, kg waste or kg CO2e for a quantity, given a per-unit factor from metrics.FOOTPRINT_FACTORS."""
    return units * factor_per_unit
