"""Rapor metni için ortak yollar ve Türkçe sayı biçimleri."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("BAF_OUT", "outputs"))
OUT = OUT if OUT.is_absolute() else ROOT / OUT
FIG = OUT / "figures"
TAB = OUT / "tables"


def s(x, nd=2):
    """Türkçe ondalık: 0.123 -> '0,12' (binlik nokta)."""
    t = f"{float(x):,.{nd}f}"
    return t.replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


def y(x, nd=1):
    """Türkçe yüzde: 0.054 -> '%5,4'."""
    return "%" + s(100 * float(x), nd)


def n(x):
    """Tamsayı, binlik nokta: 1000000 -> '1.000.000'."""
    return f"{int(round(float(x))):,}".replace(",", ".")


def pp(x, nd=1):
    """Yüzde puan: 0.031 -> '3,1 puan'."""
    return s(100 * float(x), nd) + " puan"


import sys as _sys
_sys.path.insert(0, str(ROOT))
from baf.config import TR as _TR  # noqa: E402


def tr_ad(c: str) -> str:
    """Sütunun Türkçe etiketi, küçük harfle başlayan cümle içi biçim."""
    t = _TR.get(c, c)
    if t[:2] == "E-":
        return t
    ilk = {"İ": "i", "I": "ı"}.get(t[0], t[0].lower())
    return ilk + t[1:]
