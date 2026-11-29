"""Plotly chart helpers for the app: one quiet style, hover on every chart, no mode bar."""

import plotly.graph_objects as go
import streamlit as st

from src.ui import BORDER, INK, MUTED

FONT = "Inter, -apple-system, Segoe UI, Roboto, sans-serif"


def style(fig: go.Figure, height: int = 320, y_title: str | None = None, x_title: str | None = None,
          legend: bool = True, hovermode: str = "x unified") -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=36 if legend else 12, b=8),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family=FONT, size=12, color=INK),
        hovermode=hovermode, hoverlabel=dict(bgcolor="white", bordercolor=BORDER, font=dict(family=FONT, size=12, color=INK)),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(size=11, color=INK)),
    )
    fig.update_xaxes(showgrid=False, linecolor="#D1D5DB", tickfont=dict(color=MUTED), title=x_title, ticks="", automargin=True)
    fig.update_yaxes(gridcolor="#EEF0F0", zeroline=False, tickfont=dict(color=MUTED), title=dict(text=y_title, font=dict(size=11, color=MUTED)), ticks="", automargin=True)
    return fig


def show(fig: go.Figure, key: str | None = None) -> None:
    st.plotly_chart(fig, theme=None, key=key, config={"displayModeBar": False, "responsive": True})
