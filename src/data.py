"""Load the challenge tables and build the joined views everyone uses.

Usage:
    from src.data import load_all, performance_view, workforce_view
    tables = load_all()
    perf = performance_view(tables)
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SYNTHETIC = ROOT / "data" / "synthetic"
PROCESSED = ROOT / "data" / "processed"
REFERENCE = ROOT / "data" / "reference"
MODELS = ROOT / "models"

TABLES = ["country", "date", "health_system", "health_performance", "workforce"]
SYNTHETIC_TABLES = ["capacity", "demand", "supplies"]   # weekly, generated in notebooks/04_synthetic_data.ipynb

PHASE_ORDER = ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]


def load_table(name: str) -> pd.DataFrame:
    """Read one challenge table from data/raw (files are UTF-8 with a BOM)."""
    df = pd.read_csv(RAW / f"{name}.csv", encoding="utf-8-sig")
    if name == "date":
        for col in ["quarter_start_date", "quarter_end_date"]:
            df[col] = pd.to_datetime(df[col])
        df["pandemic_phase"] = pd.Categorical(df["pandemic_phase"], PHASE_ORDER, ordered=True)
    return df


def load_all() -> dict[str, pd.DataFrame]:
    """Read all five challenge tables into a dict keyed by table name."""
    return {name: load_table(name) for name in TABLES}


def performance_view(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Quarterly performance with region, country and date attributes attached."""
    return (
        t["health_performance"]
        .merge(t["health_system"].drop(columns="country_id"), on="system_id", how="left")
        .merge(t["country"], on="country_id", how="left")
        .merge(t["date"], on="date_id", how="left")
    )


def workforce_view(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Annual workforce survey with region, country and date attributes attached."""
    return (
        t["workforce"]
        .merge(t["health_system"].drop(columns="country_id"), on="system_id", how="left")
        .merge(t["country"], on="country_id", how="left")
        .merge(t["date"][["date_id", "year_quarter", "pandemic_phase"]], on="date_id", how="left")
    )


def load_synthetic(name: str) -> pd.DataFrame:
    """Read a weekly synthetic table (capacity, demand or supplies) from data/synthetic."""
    if name not in SYNTHETIC_TABLES:
        raise ValueError(f"Unknown synthetic table {name!r}; choose from {SYNTHETIC_TABLES}")
    return pd.read_csv(SYNTHETIC / f"{name}.csv.gz", parse_dates=["week_start"])


def load_processed(name: str) -> pd.DataFrame:
    """Read an output from data/processed, e.g. strain_scores, icu_recommendations, or icu_forecasts (.csv.gz)."""
    path = PROCESSED / f"{name}.csv"
    if not path.exists():
        path = PROCESSED / f"{name}.csv.gz"
    df = pd.read_csv(path)
    for col in ["week_start", "origin", "target_week"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col])
    return df


def load_factors() -> pd.DataFrame:
    """Cost, waste and CO2e factors with their sources (data/reference/footprint_factors.csv)."""
    return pd.read_csv(REFERENCE / "footprint_factors.csv")
