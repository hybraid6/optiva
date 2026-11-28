"""Shared chart style for notebooks and the report.

One accent colour for the series that matters, quiet greys for the rest, the pandemic phases
shaded on quarterly charts, and the synthetic-data footer on every figure.
"""

import matplotlib.pyplot as plt

ACCENT = "#0F766E"     # teal, matches the app theme
ACCENT_2 = "#B45309"   # amber, a second highlighted series
GREY = "#9CA3AF"
DARK = "#1F2937"
MUTED = "#6B7280"
PHASE_COLOURS = {"Acute Pandemic": "#FEF3C7", "Recovery": "#E0F2F1"}
FOOTER = "Synthetic data: simulated for the 10Alytics Global Hackathon 2026; not real health-system performance."


def style():
    plt.rcParams.update({
        "figure.figsize": (9, 4.6), "figure.dpi": 110,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": "#E5E7EB", "grid.linewidth": 0.8, "axes.axisbelow": True,
        "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 20,
        "axes.labelcolor": DARK, "axes.edgecolor": "#D1D5DB", "xtick.color": DARK, "ytick.color": DARK,
        "font.size": 10, "legend.frameon": False,
    })


def footer(fig, source="challenge data"):
    """Add the synthetic-data footer under the figure."""
    fig.tight_layout(rect=(0, 0.045, 1, 1))
    fig.text(0.01, 0.008, f"{FOOTER} Source: {source}.", fontsize=7.5, color=MUTED, ha="left", va="bottom")


def quarter_axis(ax, dates):
    """x positions = date_id - 1; ticks at each Q1, labelled with the year."""
    q1 = dates[dates["quarter"] == 1]
    ax.set_xticks(q1["date_id"] - 1)
    ax.set_xticklabels(q1["year"].astype(str))
    ax.set_xlim(-0.5, len(dates) - 0.5)


def shade_phases(ax, dates, label=True):
    """Shade the Acute Pandemic and Recovery quarters (x positions = date_id - 1)."""
    for phase, colour in PHASE_COLOURS.items():
        ids = dates.loc[dates["pandemic_phase"] == phase, "date_id"]
        x0, x1 = ids.min() - 1.5, ids.max() - 0.5
        ax.axvspan(x0, x1, color=colour, zorder=0, lw=0)
        if label:
            ax.text((x0 + x1) / 2, 1.0, phase, transform=ax.get_xaxis_transform(),
                    ha="center", va="bottom", fontsize=8, color=MUTED)


def title(fig, text):
    """Chart title aligned to the figure's left edge (so long titles are not cut by a wide y-axis)."""
    fig.suptitle(text, x=0.01, ha="left", fontsize=12, fontweight="bold", color=DARK)
