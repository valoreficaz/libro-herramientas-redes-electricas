"""Estilo comun de las figuras de los estudios: rotulos en espanol, coma decimal y ejes finos.

Lo importan los cuatro programas ej_*.py de esta carpeta. Las figuras se guardan en figs/,
en SVG, para poder retocarlas, y en PDF. Si la fuente Inter no esta instalada se usa la de
Matplotlib.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter

SALIDA = Path(__file__).resolve().parents[1] / "figs"

AZUL, GRANATE, OCRE = "#2f5d8a", "#7a1f2e", "#b8862b"
GRIS, CLARO, TINTA = "#8a8a8a", "#d9d9d9", "#2b2b2b"
ANCHO = 334 / 72                    # ancho del texto del libro, en pulgadas

_inter = any(f.name == "Inter" for f in font_manager.fontManager.ttflist)
plt.rcParams.update({
    "font.family": "Inter" if _inter else "sans-serif",
    "font.size": 6.2, "font.weight": 500 if _inter else "normal",
    "text.color": TINTA, "axes.labelcolor": TINTA,
    "axes.edgecolor": GRIS, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.unicode_minus": False, "axes.axisbelow": True,
    "xtick.color": GRIS, "ytick.color": GRIS,
    "xtick.labelsize": 5.8, "ytick.labelsize": 5.8,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "xtick.major.pad": 3, "ytick.major.pad": 3,
    "legend.frameon": False, "legend.fontsize": 5.8, "legend.handlelength": 1.6,
    "mathtext.default": "regular",
    "svg.fonttype": "none", "svg.hashsalt": "libro", "pdf.fonttype": 42,
})


def coma(x, pos=None):
    return ("%g" % x).replace(".", ",").replace("-", "−")


def num(x, d=2):
    """Numero con coma decimal para los rotulos."""
    return ("%.*f" % (d, x)).replace(".", ",")


def ejes(ax, x, y=None, letra=None, rejilla=True):
    """Rotulo del eje x a la derecha, el del eje y encima y la letra del panel."""
    ax.xaxis.set_major_formatter(FuncFormatter(coma))
    ax.annotate(x, (1, 0), (0, -15), xycoords="axes fraction",
                textcoords="offset points", ha="right", va="top")
    if y is None:                   # densidades: la altura no se lee
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
    else:
        ax.yaxis.set_major_formatter(FuncFormatter(coma))
        ax.annotate(y, (0, 1), (-9, 5), xycoords="axes fraction",
                    textcoords="offset points", ha="left", va="bottom")
        if rejilla:
            ax.grid(axis="y", color=CLARO, lw=0.5)
    if letra:
        ax.annotate(letra + ")", (0, 1), (-24, 5), xycoords="axes fraction",
                    textcoords="offset points", ha="left", va="bottom",
                    fontsize=7.5, fontweight="bold")


def guardar(fig, nombre):
    SALIDA.mkdir(exist_ok=True)
    fig.savefig(SALIDA / f"{nombre}.svg", metadata={"Date": None})
    fig.savefig(SALIDA / f"{nombre}.pdf")
    print(f"Figura guardada en {SALIDA / nombre}.svg y .pdf")
