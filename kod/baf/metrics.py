"""Ölçüler: dağılım kayması (PSI) ve sınırlı inceleme kapasitesinde yakalama.

  PSI: nüfus kararlılık endeksi; <0,10 kararlı, 0,10–0,25 orta, >0,25 belirgin kayma (etiket kullanmaz).
  recall_at_alert_rate: en yüksek skorlu %x başvuru incelenirse sahtelerin yüzde kaçı yakalanır
      (yalnızca 04'te, etiket dış doğrulama için açıldıktan sonra kullanılır).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def recall_at_alert_rate(y, p, oran: float = 0.05) -> float:
    y = np.asarray(y)
    k = int(np.ceil(oran * len(y)))
    top = np.argsort(-np.asarray(p))[:k]
    return float(y[top].sum() / y.sum())


def psi(ref, cur, bins: int = 10) -> float:
    """Nüfus kararlılık endeksi. Sayısal: referansın ondalık dilimleri; kategorik: düzeyler.
    Eksik değerler ayrı bir kutu olarak sayılır."""
    ref = pd.Series(ref)
    cur = pd.Series(cur)
    eps = 1e-4
    if ref.dtype.kind in "biuf" and ref.nunique() > bins:
        qs = np.unique(np.nanquantile(ref.dropna(), np.linspace(0, 1, bins + 1)))
        qs[0], qs[-1] = -np.inf, np.inf
        r = pd.cut(ref, qs, include_lowest=True).astype(str)
        c = pd.cut(cur, qs, include_lowest=True).astype(str)
    else:
        r, c = ref.astype(str), cur.astype(str)
    pr = r.value_counts(normalize=True)
    pc = c.value_counts(normalize=True)
    idx = pr.index.union(pc.index)
    pr = pr.reindex(idx, fill_value=0) + eps
    pc = pc.reindex(idx, fill_value=0) + eps
    return float(((pc - pr) * np.log(pc / pr)).sum())
