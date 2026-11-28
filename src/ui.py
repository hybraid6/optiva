"""Shared Streamlit helpers: page setup, cached data, region picker and the synthetic-data footer."""

import streamlit as st

from src.data import load_all, performance_view

FOOTER = ("Synthetic data: all figures are simulated for the 10Alytics Global Hackathon 2026 "
          "and do not describe any real health system.")


def page_setup(title: str) -> None:
    st.set_page_config(page_title=f"Optiva · {title}", layout="wide")


@st.cache_data
def get_data():
    tables = load_all()
    return tables, performance_view(tables)


def region_picker() -> str:
    """Country and region selectors in the sidebar; the choice is kept across pages."""
    tables, _ = get_data()
    regions = tables["health_system"].merge(
        tables["country"][["country_id", "country_name"]], on="country_id")

    countries = sorted(regions["country_name"].unique())
    st.session_state.setdefault("sel_country", "United Kingdom")
    country = st.sidebar.selectbox("Country", countries,
                                   index=countries.index(st.session_state["sel_country"]))
    st.session_state["sel_country"] = country

    names = regions.loc[regions["country_name"] == country, "system_name"].tolist()
    current = st.session_state.get("sel_region")
    region = st.sidebar.selectbox("Region", names,
                                  index=names.index(current) if current in names else 0)
    st.session_state["sel_region"] = region
    return region


def footer() -> None:
    st.divider()
    st.caption(FOOTER)
