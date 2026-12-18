"""Shared Matplotlib style. Figures are generated only from analysis outputs."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Colour-blind-safe qualitative palette (Okabe-Ito).
OKABE = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9",
         "#F0E442", "#999999"]
TRACK_COLORS = {"A": "#0072B2", "B": "#E69F00", "C": "#009E73"}
# OBSERVED relations are drawn solid; INFERRED relations dashed.
RELATION_STYLE = {"OBSERVED": "-", "INFERRED": "--", "PREDICTED": ":"}


def apply_style():
    plt.rcParams.update({
        "figure.dpi": 150, "savefig.dpi": 150, "savefig.bbox": "tight",
        "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.5,
        "legend.frameon": False, "figure.facecolor": "white",
        "axes.prop_cycle": plt.cycler(color=OKABE),
    })


def annotate_n(ax, n, label="records"):
    ax.text(0.99, 1.02, f"n = {n:,} {label}", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=7.5, color="#444444")
