"""Forecast evaluation and baseline helpers. The forecast features and models live in src/forecast.py.

Split by time, never at random: train 2018-2022, validate 2023, test 2024.
"""

import numpy as np
import pandas as pd


def mae(actual, predicted) -> float:
    """Mean absolute error."""
    a, p = np.asarray(actual, dtype=float), np.asarray(predicted, dtype=float)
    return float(np.mean(np.abs(a - p)))


def wape(actual, predicted) -> float:
    """Weighted absolute percentage error: total absolute error as % of total actual (fair across regions of different size)."""
    a, p = np.asarray(actual, dtype=float), np.asarray(predicted, dtype=float)
    return float(100 * np.abs(a - p).sum() / a.sum())


def baseline_last_value(history: pd.Series, horizon: int) -> np.ndarray:
    """Repeat the last observed value."""
    return np.repeat(history.iloc[-1], horizon)


def baseline_moving_average(history: pd.Series, horizon: int, window: int = 4) -> np.ndarray:
    """Repeat the mean of the last `window` observations."""
    return np.repeat(history.iloc[-window:].mean(), horizon)


def baseline_seasonal(history: pd.Series, horizon: int, season: int = 52) -> np.ndarray:
    """Same period last season (weekly data: season=52). Only meaningful if the data has seasonality;
    the challenge data has none by design, our synthetic weekly data will."""
    return history.iloc[-season:-season + horizon].to_numpy() if season > horizon else history.iloc[-season:].to_numpy()


def time_split(df: pd.DataFrame, date_col: str, train_end: str = "2022-12-31", valid_end: str = "2023-12-31"):
    """Chronological train / validation / test split."""
    d = pd.to_datetime(df[date_col])
    return df[d <= train_end], df[(d > train_end) & (d <= valid_end)], df[d > valid_end]
