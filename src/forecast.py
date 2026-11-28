"""Forecast features and models shared by notebook 05, Step 6 and the app.

Two direct multi-horizon forecasters, both scikit-learn HistGradientBoostingRegressor:
- ICU occupancy, 1-4 weeks ahead: predicts the change from this week's occupancy.
- Supply use, 1-7 weeks ahead: predicts use as a ratio of the last 4 weeks' average,
  so one model works for regions of very different size.

Every feature at an origin week uses only data up to that week (no look-ahead).
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

# Climate zone: decides when winter falls (calendar knowledge any real system would have)
SOUTHERN = ["AUS", "NZL", "ZAF", "BRA", "MWI"]
TROPICAL = ["KEN", "UGA", "RWA", "NGA", "ETH", "IND"]
ITEM_CODES = {"infusion_set": 0, "lab_reagent_kit": 1, "rapid_test_kit": 2}

ICU_HORIZONS = [1, 2, 3, 4]
SUPPLY_HORIZONS = [1, 2, 3, 4, 5, 6, 7]

ICU_FEATURES = ["climate", "h", "occ0", "occ_l1", "occ_l2", "occ_l3", "mean4", "mean13", "mean52",
                "resp0", "resp_d4", "resp_rel52", "ly_target", "ly_change", "woy_sin", "woy_cos"]
SUPPLY_FEATURES = ["climate", "item_code", "h", "r0", "r_l1", "r_l2", "r_l3", "r13", "r52",
                   "resp_rel52", "resp_d4", "icu_rel13", "ae_rel13", "ly_ratio", "woy_sin", "woy_cos"]


def climate_zone(iso3: pd.Series) -> np.ndarray:
    """0 = northern, 1 = southern hemisphere, 2 = tropical (weak season)."""
    return np.select([iso3.isin(SOUTHERN), iso3.isin(TROPICAL)], [1, 2], 0)


def _week_of_year(dates: pd.Series):
    woy = dates.dt.isocalendar().week.astype(int)
    return np.sin(2 * np.pi * woy / 52.18), np.cos(2 * np.pi * woy / 52.18)


def build_icu_frame(demand: pd.DataFrame, regions: pd.DataFrame) -> pd.DataFrame:
    """One row per region x origin week x horizon. `y` is NaN where the target week is beyond the data."""
    d = demand.merge(regions[["system_id", "iso3"]], on="system_id").sort_values(["system_id", "week_start"]).reset_index(drop=True)
    g = d.groupby("system_id")
    occ = "icu_occupancy_pct"
    roll = lambda col, n: g[col].transform(lambda s: s.rolling(n).mean())
    base = pd.DataFrame({"system_id": d["system_id"], "origin": d["week_start"], "climate": climate_zone(d["iso3"]), "occ0": d[occ]})
    for k in [1, 2, 3]:
        base[f"occ_l{k}"] = g[occ].shift(k)
    base["mean4"], base["mean13"], base["mean52"] = roll(occ, 4), roll(occ, 13), roll(occ, 52)
    base["resp0"] = d["respiratory_illness_pct"]
    base["resp_d4"] = d["respiratory_illness_pct"] - g["respiratory_illness_pct"].shift(4)
    base["resp_rel52"] = d["respiratory_illness_pct"] / roll("respiratory_illness_pct", 52)
    frames = []
    for h in ICU_HORIZONS:
        x = base.copy()
        x["h"] = h
        x["target_week"] = x["origin"] + pd.Timedelta(weeks=h)
        x["y"] = g[occ].shift(-h)
        x["ly_target"] = g[occ].shift(52 - h)                      # same week last year as the target
        x["ly_change"] = x["ly_target"] - g[occ].shift(52)         # last year's change over the same h weeks
        x["woy_sin"], x["woy_cos"] = _week_of_year(x["target_week"])
        frames.append(x)
    return pd.concat(frames, ignore_index=True)


def build_supply_frame(supplies: pd.DataFrame, demand: pd.DataFrame, regions: pd.DataFrame) -> pd.DataFrame:
    """One row per region x item x origin week x horizon. `y` is NaN beyond the data."""
    s = (supplies[["system_id", "week_start", "item", "demand_units"]]
         .merge(demand[["system_id", "week_start", "respiratory_illness_pct", "icu_beds_in_use", "ae_attendances"]], on=["system_id", "week_start"])
         .merge(regions[["system_id", "iso3"]], on="system_id")
         .sort_values(["system_id", "item", "week_start"]).reset_index(drop=True))
    g = s.groupby(["system_id", "item"])
    roll = lambda col, n: g[col].transform(lambda x: x.rolling(n).mean())
    l4 = roll("demand_units", 4)
    base = pd.DataFrame({"system_id": s["system_id"], "item": s["item"], "origin": s["week_start"],
                         "climate": climate_zone(s["iso3"]), "item_code": s["item"].map(ITEM_CODES), "L4": l4})
    base["r0"] = s["demand_units"] / l4
    for k in [1, 2, 3]:
        base[f"r_l{k}"] = g["demand_units"].shift(k) / l4
    base["r13"], base["r52"] = roll("demand_units", 13) / l4, roll("demand_units", 52) / l4
    base["resp_rel52"] = s["respiratory_illness_pct"] / roll("respiratory_illness_pct", 52)
    base["resp_d4"] = s["respiratory_illness_pct"] / g["respiratory_illness_pct"].shift(4)
    base["icu_rel13"] = s["icu_beds_in_use"] / roll("icu_beds_in_use", 13)
    base["ae_rel13"] = s["ae_attendances"] / roll("ae_attendances", 13)
    l4_last_year = g["demand_units"].shift(52).groupby([s["system_id"], s["item"]]).transform(lambda x: x.rolling(4).mean())
    frames = []
    for h in SUPPLY_HORIZONS:
        x = base.copy()
        x["h"] = h
        x["target_week"] = x["origin"] + pd.Timedelta(weeks=h)
        x["y"] = g["demand_units"].shift(-h).astype(float)
        x["ly_target"] = g["demand_units"].shift(52 - h)
        x["ly_ratio"] = x["ly_target"] / l4_last_year
        x["woy_sin"], x["woy_cos"] = _week_of_year(x["target_week"])
        frames.append(x)
    out = pd.concat(frames, ignore_index=True)
    num = out.select_dtypes("number").columns
    out[num] = out[num].replace([np.inf, -np.inf], np.nan)
    return out


def make_icu_model() -> HistGradientBoostingRegressor:
    return HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=50,
                                         l2_regularization=1.0, categorical_features=[0], random_state=0)


def make_supply_model() -> HistGradientBoostingRegressor:
    return HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=100,
                                         l2_regularization=1.0, categorical_features=[0, 1], random_state=0)


def predict_icu(model, frame: pd.DataFrame) -> np.ndarray:
    """Forecast occupancy (%) = this week's occupancy + predicted change."""
    return frame["occ0"].to_numpy() + model.predict(frame[ICU_FEATURES])


def predict_supply(model, frame: pd.DataFrame) -> np.ndarray:
    """Forecast units = last 4 weeks' average x predicted ratio."""
    return frame["L4"].to_numpy() * model.predict(frame[SUPPLY_FEATURES])
