"""Weekly stock simulation: the usual ordering rule (notebook 04) and Optiva's forecast-based rule (notebook 06).

Timing each week w: deliveries arrive, batches past their shelf life are written off, stock is used oldest
first, then (every `review` weeks) an order is placed that arrives `lead_time` weeks later.
"""

from collections import deque

import numpy as np

# Must match notebook 04 (the synthetic supplies were generated with these values).
ITEMS = {
    "infusion_set": {"shelf_life_weeks": 104, "lead_time_weeks": 2},
    "lab_reagent_kit": {"shelf_life_weeks": 39, "lead_time_weeks": 3},
    "rapid_test_kit": {"shelf_life_weeks": 26, "lead_time_weeks": 2},
}
USUAL_POLICY = {"review_weeks": 4, "history_weeks": 52, "safety_weeks": 2, "padding": 1.2}
COLUMNS = ["stock_start", "deliveries", "expired", "used", "unmet", "stock_end", "ordered"]


def opening_state(use):
    """Notebook 04's opening stock: 6 weeks of early use as one batch, nothing on order."""
    return deque([[0, int(use[:6].mean() * 6)]]), {}


def usual_order(use, lead_time, review=4, history=52, safety=2, padding=1.2):
    """The usual rule: order up to the busiest 4-week average of the past year x (review + lead + safety) x padding."""
    roll4 = np.convolve(use, np.ones(4) / 4)[:len(use)]

    def rule(w, lots, pipeline, stock_end):
        peak = roll4[max(0, w - history):w].max() if w else use[0]
        target = peak * (review + lead_time + safety) * padding
        return int(max(0, target - stock_end - sum(pipeline.values())))
    return rule


def project(lots, pipeline, w, weekly_use, shelf_life):
    """Run stock forward from the end of week w with planned use (no new order).
    Returns (stock left at the end, units that would expire, units short)."""
    lots = deque([list(b) for b in lots])
    expired = short = 0
    for k, need in enumerate(weekly_use, start=1):
        t = w + k
        if pipeline.get(t):
            lots.append([t, pipeline[t]])
        while lots and t - lots[0][0] >= shelf_life:
            expired += lots.popleft()[1]
        need = float(need)
        while need > 0 and lots:
            take = min(need, lots[0][1])
            lots[0][1] -= take
            need -= take
            if lots[0][1] <= 0:
                lots.popleft()
        short += need
    return sum(q for _, q in lots), expired, short


def optiva_order(forecasts, safety_share, shelf_life, lead_time, review=4):
    """Optiva's rule: cover the forecast use until the next order arrives, plus a safety stock,
    minus the stock that will still be usable (stock projected to expire first is not counted).

    forecasts: {origin week index: array of forecast use for weeks w+1 ... w+review+lead_time-1}
    safety_share: safety stock as a share of forecast use over that window (sized from 2023 forecast errors)
    """
    def rule(w, lots, pipeline, stock_end):
        fc = forecasts.get(w)
        if fc is None:
            return 0
        left, _, short = project(lots, pipeline, w, fc, shelf_life)
        return int(max(0, round(safety_share * fc.sum() + short - left)))
    return rule


def simulate(use, shelf_life, lead_time, order_rule, review=4, start=0, end=None, state=None):
    """Simulate weeks start..end-1. Returns (dict of weekly arrays, (lots, pipeline) at the end)."""
    end = len(use) if end is None else end
    lots, pipeline = state if state is not None else opening_state(use)
    lots, pipeline = deque([list(b) for b in lots]), dict(pipeline)
    n = end - start
    out = {k: np.zeros(n, dtype=np.int64) for k in COLUMNS}
    for i, w in enumerate(range(start, end)):
        out["stock_start"][i] = sum(q for _, q in lots)
        arriving = pipeline.pop(w, 0)
        if arriving:
            lots.append([w, arriving])
        out["deliveries"][i] = arriving
        while lots and w - lots[0][0] >= shelf_life:
            out["expired"][i] += lots.popleft()[1]
        need = int(use[w])
        while need and lots:
            take = min(need, lots[0][1])
            lots[0][1] -= take
            need -= take
            if lots[0][1] == 0:
                lots.popleft()
        out["used"][i] = use[w] - need
        out["unmet"][i] = need
        out["stock_end"][i] = sum(q for _, q in lots)
        if w % review == 0:
            qty = order_rule(w, lots, pipeline, out["stock_end"][i])
            if qty:
                pipeline[w + lead_time] = pipeline.get(w + lead_time, 0) + qty
                out["ordered"][i] = qty
    return out, (lots, pipeline)


# ---------- Helpers for Optiva's rule ----------

def protection_weeks(lead_time: int, review: int = 4) -> int:
    """Weeks an order must cover: from now until the next order arrives (review + lead time - 1)."""
    return review + lead_time - 1


def forecast_windows(fc, week_index: dict, weeks: int) -> dict:
    """{origin week index: forecast use for weeks 1..`weeks` ahead} for one region and item.
    fc: rows of supply_forecasts with origin, h, forecast. Horizons beyond the data are filled
    with the mean of the available ones (only affects orders placed in the last weeks of the data)."""
    out = {}
    for origin, g in fc.groupby("origin"):
        vals = dict(zip(g["h"], g["forecast"]))
        avail = [vals[h] for h in range(1, weeks + 1) if h in vals]
        if avail:
            out[week_index[origin]] = np.array([vals.get(h, np.mean(avail)) for h in range(1, weeks + 1)])
    return out


def safety_shares(validation, level: float = 0.99) -> dict:
    """Safety stock as a share of forecast use, per item: the `level` quantile of (actual / forecast - 1)
    for total use over the protection window, from the 2023 validation forecasts (never the test year)."""
    out = {}
    for item, p in ITEMS.items():
        P = protection_weeks(p["lead_time_weeks"])
        v = validation[(validation["item"] == item) & (validation["h"] <= P)]
        g = v.groupby(["system_id", "origin"]).agg(n=("h", "size"), actual=("actual", "sum"), forecast=("forecast", "sum"))
        g = g[g["n"] == P]
        out[item] = max(0.0, float((g["actual"] / g["forecast"] - 1).quantile(level)))
    return out


def position(lots, pipeline, w, forecast, shelf_life):
    """Stock position at the end of week w: on hand, on order, weeks of cover and units that will expire
    within the forecast window (stock used oldest first)."""
    on_hand, on_order = sum(q for _, q in lots), sum(pipeline.values())
    _, expiring, short = project(lots, pipeline, w, forecast, shelf_life)
    weekly = float(np.mean(forecast))
    return {"on_hand": on_hand, "on_order": on_order, "cover_weeks": (on_hand + on_order) / weekly if weekly else np.inf,
            "expiring_units": int(expiring), "short_units": int(round(short)), "forecast_weekly": weekly}


def replay(use, item: str, windows: dict, safety_share: float, start: int, padding: float = USUAL_POLICY["padding"]):
    """Both rules from the usual rule's state at week `start` (as in notebook 06). Returns (usual, optiva) weekly outputs."""
    p = ITEMS[item]
    L, SL = p["lead_time_weeks"], p["shelf_life_weeks"]
    _, state = simulate(use, SL, L, usual_order(use, L), end=start)
    usual, _ = simulate(use, SL, L, usual_order(use, L, padding=padding), start=start, state=state)
    optiva, _ = simulate(use, SL, L, optiva_order(windows, safety_share, SL, L), start=start, state=state)
    return usual, optiva
