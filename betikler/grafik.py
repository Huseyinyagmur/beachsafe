"""Ortak grafik ayarlari (dataviz varsayilan paleti, sabit sira)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RENK = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
ISARET = ["o", "s", "^", "D", "v", "P", "X", "*"]
YAZI, YAZI2, IZGARA = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 130, "savefig.dpi": 130, "font.size": 9,
    "axes.edgecolor": IZGARA, "axes.labelcolor": YAZI2, "axes.titlecolor": YAZI,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.color": YAZI2, "ytick.color": YAZI2, "axes.grid": True, "grid.color": IZGARA,
    "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "lines.linewidth": 2, "lines.markersize": 5,
})


def cizgi(ax, x, y, i, etiket, lo=None, hi=None, son_etiket=True):
    ax.plot(x, y, color=RENK[i], marker=ISARET[i], label=etiket, markeredgecolor="white",
            markeredgewidth=1)
    if lo is not None:
        ax.fill_between(x, lo, hi, color=RENK[i], alpha=0.15, linewidth=0)
    if son_etiket:
        ax.annotate(etiket, (x[-1], y[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", color=YAZI, fontsize=8)
