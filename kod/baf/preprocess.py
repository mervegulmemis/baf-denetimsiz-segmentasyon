"""Ön işleme: temizleme ve kırpma (kümelemeye özel dönüşümler baf/kumeleme.py içindedir).

Ders (Veri Önizleme, Cours 3) karşılıkları:
  temizle()  -> veri temizleme: eksik değer işaretleri (-1) NaN'a, gürültü düzeltme, sabit sütun
  Kirpici    -> aykırı değer: yüzdelik kırpma (winsorize), sınırlar yalnızca eğitim aylarından öğrenilir
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

from . import config as C


def temizle(df: pd.DataFrame) -> pd.DataFrame:
    """Deterministik temizlik (veriden bir şey öğrenmez, sızıntı riski yok)."""
    d = df.copy()
    for c in C.SENTINEL:
        m = d[c] < 0
        d[f"{c}_eksik"] = m.astype("int8")
        d[c] = d[c].astype(float).mask(m)
    # Gürültü: hız (başvuru/saat) negatif olamaz -> 0'a çekilir (44 kayıt)
    d["velocity_6h"] = d["velocity_6h"].clip(lower=0)
    return d.drop(columns=[c for c in C.CONSTANT if c in d.columns])


class Kirpici(BaseEstimator, TransformerMixin):
    """Her sütunu eğitim verisindeki [alt, ust] yüzdeliklerine kırpar (winsorize)."""

    def __init__(self, alt: float = 0.005, ust: float = 0.995):
        self.alt = alt
        self.ust = ust

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        self.lo_ = np.nanquantile(X, self.alt, axis=0)
        self.hi_ = np.nanquantile(X, self.ust, axis=0)
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        return np.clip(np.asarray(X, dtype=float), self.lo_, self.hi_)

    def get_feature_names_out(self, input_features=None):
        return np.asarray(input_features, dtype=object)
