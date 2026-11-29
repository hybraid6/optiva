"""Shared Streamlit pieces: theme, cached data, the region picker and small display components.

Only the app imports this module (it needs streamlit); the notebooks use the rest of src/.
"""

import html
from dataclasses import dataclass

import numpy as np
import pandas as pd
import streamlit as st

from src.data import SYNTHETIC, load_all, load_factors, load_processed, load_synthetic
from src.metrics import FACTOR_RANGES, FACTORS, LEVELS, worst

# ---------- Design tokens ----------
TEAL = "#0F766E"         # Optiva, the recommended option, "free up"
TEAL_LIGHT = "#5EAAA8"   # "reallocate"
SLATE = "#475569"        # "buy"
GREY = "#9CA3AF"         # the usual rule / baseline
INK = "#1F2937"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
SURFACE = "#F6F8F8"
TIER_COLOURS = {"free up": TEAL, "reallocate": TEAL_LIGHT, "buy": SLATE}
# Status colours are reserved for normal / watch / act and always shown with their label.
STATUS = {
    "normal": {"label": "Normal", "ink": "#166534", "bg": "#DCFCE7", "fill": "#86EFAC", "icon": "●"},
    "watch": {"label": "Watch", "ink": "#92400E", "bg": "#FEF3C7", "fill": "#FBBF24", "icon": "▲"},
    "act": {"label": "Act", "ink": "#991B1B", "bg": "#FEE2E2", "fill": "#EF4444", "icon": "■"},
}
AREAS = ["icu", "ae", "waits", "staff", "supplies"]
AREA_NAMES = {"icu": "ICU", "ae": "A&E", "waits": "Elective waits", "staff": "Staff", "supplies": "Supplies"}
DEMO_REGION = "GBR-R05"
FOOTER = ("Synthetic data: all figures are simulated for the 10Alytics Global Hackathon 2026 and do not describe "
          "any real health system. Costs and footprints use published factors listed on the About page.")
PAGES = {}   # filled by app/Home.py so pages can link to each other

CSS = f"""
<style>
.block-container {{padding-top: 2.2rem; padding-bottom: 2rem; max-width: 1280px;}}
h1, h2, h3 {{color: {INK}; letter-spacing: -0.01em;}}
h3 {{font-size: 1.2rem !important; margin-top: 0.4rem !important;}}
[data-testid="stAppDeployButton"] {{display: none;}}
.opt-brand {{font-size: 1.35rem; font-weight: 700; color: {INK}; margin: 0 0 0.1rem 0;}}
.opt-brand span {{color: {TEAL};}}
.opt-tagline {{font-size: 0.82rem; color: {MUTED}; margin-bottom: 0.6rem;}}
.opt-header h1 {{font-size: 1.75rem; margin: 0; padding: 0;}}
.opt-header p {{color: {MUTED}; margin: 0.2rem 0 1rem 0; font-size: 0.95rem;}}
.opt-card {{border: 1px solid {BORDER}; border-radius: 12px; padding: 14px 16px; background: #FFFFFF; height: 100%;}}
.opt-card.kpi {{min-height: 128px;}}
.opt-card.tint {{background: {SURFACE};}}
.opt-card.accent {{border-left: 4px solid {TEAL};}}
.opt-kpi-label {{font-size: 0.8rem; color: {MUTED}; font-weight: 500; display: flex;
  justify-content: space-between; align-items: center; gap: 6px;}}
.opt-kpi-value {{font-size: 1.7rem; font-weight: 700; color: {INK}; line-height: 1.25; margin-top: 4px;}}
.opt-kpi-sub {{font-size: 0.82rem; color: {MUTED}; margin-top: 2px; line-height: 1.35;}}
.opt-pill {{display: inline-block; border-radius: 999px; padding: 1px 9px; font-size: 0.74rem; font-weight: 600;
  white-space: nowrap; text-transform: none; letter-spacing: 0;}}
.opt-tier {{display: inline-block; border-radius: 6px; padding: 1px 8px; font-size: 0.74rem; font-weight: 600; color: #FFFFFF;}}
.opt-row {{display: flex; gap: 10px; align-items: flex-start; padding: 8px 0; border-bottom: 1px solid {BORDER};}}
.opt-row:last-child {{border-bottom: none;}}
.opt-row > div:first-child {{min-width: 66px;}}
.opt-row .txt {{font-size: 0.9rem; color: {INK}; line-height: 1.4;}}
.opt-row .area {{font-size: 0.75rem; color: {MUTED}; min-width: 92px; padding-top: 2px;}}
.opt-step {{font-size: 1.1rem; font-weight: 700; color: {INK}; margin: 2px 0 6px 0;}}
.opt-big {{font-size: 1.15rem; font-weight: 600; color: {INK}; line-height: 1.4;}}
.opt-headline {{font-size: 1.45rem; font-weight: 700; color: {INK}; line-height: 1.3;}}
.opt-key {{color: {MUTED}; font-size: 0.8rem; margin-top: 10px;}}
.opt-key .opt-pill {{margin-right: 4px;}}
.opt-muted {{color: {MUTED}; font-size: 0.85rem;}}
.opt-grid {{display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px 14px; margin-top: 8px;}}
.opt-grid div {{font-size: 0.85rem; color: {MUTED};}}
.opt-grid b {{color: {INK}; font-weight: 600;}}
table.opt-table {{width: 100%; border-collapse: collapse; font-size: 0.86rem;}}
table.opt-table th {{text-align: left; color: {MUTED}; font-weight: 600; font-size: 0.75rem; text-transform: uppercase;
  letter-spacing: 0.03em; border-bottom: 1px solid {BORDER}; padding: 6px 8px;}}
table.opt-table td {{border-bottom: 1px solid {BORDER}; padding: 6px 8px; color: {INK};}}
table.opt-table tr.me td {{background: #F0FDFA;}}
.opt-foot {{color: {MUTED}; font-size: 0.78rem; margin-top: 1.5rem; border-top: 1px solid {BORDER}; padding-top: 0.6rem;}}
</style>
"""


def apply_style() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


# ---------- Formatting ----------

def usd(x: float, signed: bool = False) -> str:
    """USD with k / m, e.g. 'USD 4.2m'. signed=True writes savings as 'saves USD ...'."""
    if signed and x < 0:
        return f"saves {usd(-x)}"
    a = abs(x)
    s = f"{a / 1e9:,.2f}bn" if a >= 1e9 else f"{a / 1e6:,.1f}m" if a >= 1e6 else f"{a / 1e3:,.0f}k" if a >= 1e3 else f"{a:,.0f}"
    return f"{'-' if x < 0 else ''}USD {s}"


def kg(x: float, what: str = "CO₂e", signed: bool = False) -> str:
    """Kilograms shown as t above 1,000 kg. signed=True writes negatives as 'avoids ...'."""
    if signed and x < 0:
        return f"avoids {kg(-x, what)}"
    a = abs(x)
    s = f"{a / 1e3:,.0f} t" if a >= 1e4 else f"{a / 1e3:,.1f} t" if a >= 1e3 else f"{a:,.0f} kg"
    return f"{'-' if x < 0 else ''}{s} {what}".strip()


def esc(text) -> str:
    return html.escape(str(text))


# ---------- Components ----------

def pill(level: str, text: str | None = None) -> str:
    s = STATUS[level]
    return (f'<span class="opt-pill" style="color:{s["ink"]};background:{s["bg"]}">'
            f'{s["icon"]} {esc(text or s["label"])}</span>')


def tier_tag(tier: str, label: str | None = None) -> str:
    """A tier badge (free up / reallocate / buy); label overrides the text, e.g. 'Hold' for a supply order."""
    return f'<span class="opt-tier" style="background:{TIER_COLOURS[tier]}">{esc(label or tier.capitalize())}</span>'


def kpi_card(label: str, value: str, sub: str = "", level: str | None = None) -> str:
    badge = pill(level) if level else ""
    return (f'<div class="opt-card kpi"><div class="opt-kpi-label"><span>{esc(label)}</span>{badge}</div>'
            f'<div class="opt-kpi-value">{esc(value)}</div><div class="opt-kpi-sub">{sub}</div></div>')


def card(body_html: str, kind: str = "") -> None:
    st.markdown(f'<div class="opt-card {kind}">{body_html}</div>', unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "") -> None:
    st.markdown(f'<div class="opt-header"><h1>{esc(title)}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def footer() -> None:
    st.markdown(f'<div class="opt-foot">{esc(FOOTER)}</div>', unsafe_allow_html=True)


def link(page: str, label: str, icon: str | None = None) -> None:
    """Link to another page (pages are registered in app/Home.py)."""
    if page in PAGES:
        st.page_link(PAGES[page], label=label, icon=icon)


# ---------- Cached data ----------

@st.cache_data(show_spinner=False)
def tables():
    t = load_all()
    regions = t["health_system"].merge(t["country"][["country_id", "iso3", "country_name", "income_group"]], on="country_id")
    return t, regions


@st.cache_data(show_spinner=False)
def weekly(name: str) -> pd.DataFrame:
    return load_synthetic(name)


@st.cache_data(show_spinner=False)
def processed(name: str) -> pd.DataFrame:
    return load_processed(name)


@st.cache_data(show_spinner=False)
def factor_table() -> pd.DataFrame:
    return load_factors()


@st.cache_data(show_spinner=False)
def tracker_seed() -> pd.DataFrame:
    return pd.read_csv(SYNTHETIC / "tracker_seed.csv", parse_dates=["start_date", "review_date"])


def latest_week() -> pd.Timestamp:
    return processed("strain_flags_weekly")["week_start"].max()


def factors_case(case: str = "central") -> dict:
    """All factors at their central, low or high value (for the sensitivity toggle)."""
    if case == "central":
        return dict(FACTORS)
    i = 0 if case == "low" else 1
    return {k: float(FACTOR_RANGES[k][i]) for k in FACTORS}


@st.cache_data(show_spinner=False)
def icu_snapshot() -> pd.DataFrame:
    """Latest week, one row per region: capacity, demand and forecast peak occupancy over the next 4 weeks."""
    wk = latest_week()
    cap, dem = weekly("capacity"), weekly("demand")
    fc = processed("icu_forecasts")
    peak = fc[fc["kind"] == "latest"].groupby("system_id")["forecast"].max().rename("icu_peak")
    _, regions = tables()
    snap = (cap[cap["week_start"] == wk].merge(dem[dem["week_start"] == wk], on=["system_id", "week_start"])
            .merge(peak, on="system_id").merge(regions[["system_id", "system_code", "country_id", "country_name"]], on="system_id"))
    snap["beds_in_use_fc"] = snap["icu_peak"] / 100 * snap["staffed_icu_beds"]
    snap["idle_beds"] = snap["icu_beds"] - snap["staffed_icu_beds"]
    return snap


@st.cache_data(show_spinner=False)
def area_levels() -> pd.DataFrame:
    """Latest level per region and area (supplies = worst item), plus overall and the number of act areas."""
    lf = processed("strain_flags_latest")
    lv = lf.groupby(["system_id", "area"])["level"].agg(worst).unstack().reindex(columns=AREAS).fillna("normal")
    lv["overall"] = lv[AREAS].apply(worst, axis=1)
    lv["act_areas"] = (lv[AREAS] == "act").sum(axis=1)
    return lv.reset_index()


# ---------- Region picker ----------

@dataclass
class Region:
    id: int
    code: str
    name: str
    area_type: str
    country: str
    country_id: int
    iso3: str


def sidebar() -> Region:
    """Brand, country and region pickers (kept across pages) and the data week."""
    _, regions = tables()
    st.sidebar.markdown('<div class="opt-tagline">Serve more patients without consuming more</div>', unsafe_allow_html=True)
    demo = regions.loc[regions["system_code"] == DEMO_REGION].iloc[0]
    st.session_state.setdefault("country", demo["country_name"])
    st.session_state.setdefault("system_id", int(demo["system_id"]))
    countries = sorted(regions["country_name"].unique())
    st.sidebar.selectbox("Country", countries, key="country")
    opts = regions[regions["country_name"] == st.session_state["country"]].sort_values("system_code")
    ids = [int(i) for i in opts["system_id"]]
    if st.session_state["system_id"] not in ids:
        st.session_state["system_id"] = ids[0]
    labels = {int(r.system_id): f"{r.system_code} · {r.area_type}" for r in opts.itertuples()}
    st.sidebar.selectbox("Region", ids, key="system_id", format_func=lambda i: labels[i])
    r = regions.loc[regions["system_id"] == st.session_state["system_id"]].iloc[0]
    st.sidebar.caption(f"Data to the week of **{latest_week():%d %b %Y}**. Demo region: {DEMO_REGION}.")
    return Region(int(r.system_id), r.system_code, r.system_name, r.area_type, r.country_name, int(r.country_id), r.iso3)


def current_region() -> Region:
    _, regions = tables()
    sid = st.session_state.get("system_id")
    r = regions.loc[regions["system_id"] == sid].iloc[0] if sid is not None else regions.loc[regions["system_code"] == DEMO_REGION].iloc[0]
    return Region(int(r.system_id), r.system_code, r.system_name, r.area_type, r.country_name, int(r.country_id), r.iso3)


def region_flags(system_id: int) -> pd.DataFrame:
    """Latest flags for one region, act first."""
    lf = processed("strain_flags_latest")
    f = lf[lf["system_id"] == system_id].copy()
    f["rank"] = f["level"].map({lv: -i for i, lv in enumerate(LEVELS)})
    f["area_rank"] = f["area"].map({a: i for i, a in enumerate(AREAS)})
    return f.sort_values(["rank", "area_rank"]).drop(columns=["rank", "area_rank"])


def worst_or_normal(levels) -> str:
    levels = [lv for lv in levels if isinstance(lv, str)]
    return worst(levels) if levels else "normal"


def weeks_index() -> dict:
    wk = np.sort(weekly("demand")["week_start"].unique())
    return {pd.Timestamp(w): i for i, w in enumerate(wk)}
