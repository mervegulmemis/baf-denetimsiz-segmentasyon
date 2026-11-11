"""Ortak grafik stili. Renkler, renk körlüğüne göre doğrulanmış varsayılan paletin ilk üç
yuvasıdır (mavi, turuncu, su yeşili) — iki/üç serili tüm grafiklerde aynı sırayla kullanılır.
Meşru = mavi, Sahte = turuncu. Genç = mavi, Yaşlı = turuncu. Vurgulanmayan öğeler gri."""
from __future__ import annotations

import locale
import sys

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter

from . import config as C

MAVI, TURUNCU, SU = "#2a78d6", "#eb6834", "#1baf7a"
GRI = "#a9a8a2"
METIN, METIN2, IZGARA = "#0b0b0b", "#52514e", "#e4e3df"
SINIF_RENK = {0: MAVI, 1: TURUNCU}
SINIF_AD = {0: "Meşru", 1: "Sahte"}
GRUP_RENK = {"Genç (<50)": MAVI, "Yaşlı (50+)": TURUNCU}

SIRALI = LinearSegmentedColormap.from_list(
    "mavi_sirali", ["#f4f8fd", "#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"])
IKI_YONLU = LinearSegmentedColormap.from_list(
    "iki_yonlu", ["#1c5cab", "#86b6ef", "#f0efec", "#f09a98", "#b8302f"])


def stil() -> None:
    try:  # eksen sayılarında Türkçe ondalık virgül ve binlik nokta
        locale.setlocale(locale.LC_NUMERIC, "tr_TR.UTF-8")
        mpl.rcParams["axes.formatter.use_locale"] = True
    except locale.Error:
        pass
    mpl.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
        "font.family": "Arial", "font.size": 10,
        "axes.titlesize": 11.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.labelsize": 10, "axes.edgecolor": IZGARA, "axes.linewidth": 0.8,
        "axes.grid": True, "grid.color": IZGARA, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "axes.spines.top": False, "axes.spines.right": False,
        "xtick.color": METIN2, "ytick.color": METIN2, "axes.labelcolor": METIN2,
        "text.color": METIN, "axes.titlecolor": METIN,
        "legend.frameon": False, "legend.fontsize": 9,
        "lines.linewidth": 2, "lines.markersize": 6,
        "axes.prop_cycle": mpl.cycler(color=[MAVI, TURUNCU, SU]),
        "figure.facecolor": "white", "axes.facecolor": "white",
        "xtick.major.size": 0, "ytick.major.size": 0,
    })


def sayi(x: float, nd: int = 2) -> str:
    """Türkçe ondalık biçim: 0.123 -> '0,12'; binlik ayırıcı nokta."""
    s = f"{x:,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def yuzde(x: float, nd: int = 1) -> str:
    """Türkçe yüzde: 0.054 -> '%5,4'."""
    return "%" + sayi(100 * x, nd)


YUZDE_EKSEN = FuncFormatter(lambda v, _: "%" + sayi(100 * v, 0))
YUZDE_EKSEN1 = FuncFormatter(lambda v, _: "%" + sayi(100 * v, 1))
ONDALIK_EKSEN = FuncFormatter(lambda v, _: sayi(v, 2))
BINLIK_EKSEN = FuncFormatter(lambda v, _: sayi(v, 0))


def kaydet(fig, ad: str) -> None:
    """outputs/figures/<ad>.png olarak kaydeder; betik olarak çalışırken figürü kapatır."""
    fig.savefig(C.FIG / f"{ad}.png")
    if "ipykernel" not in sys.modules:
        plt.close(fig)


stil()
