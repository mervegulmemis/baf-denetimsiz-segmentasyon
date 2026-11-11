"""Sonuç kaydı: tüm adımlar outputs/results.json dosyasına anahtar-değer yazar (rapor buradan okur)."""
from __future__ import annotations

import json
import time
from contextlib import contextmanager

import numpy as np
import pandas as pd

from . import config as C

RESULTS = C.OUT / "results.json"


def _jsonable(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, pd.DataFrame):
        return o.reset_index().to_dict(orient="records")
    if isinstance(o, pd.Series):
        return o.to_dict()
    raise TypeError(type(o))


def sonuc_yaz(bolum: str, veri: dict) -> None:
    """results.json içindeki `bolum` anahtarını günceller."""
    r = json.loads(RESULTS.read_text()) if RESULTS.exists() else {}
    r[bolum] = json.loads(json.dumps(veri, default=_jsonable))
    RESULTS.write_text(json.dumps(r, ensure_ascii=False, indent=1))


def sonuc_oku(bolum: str | None = None):
    r = json.loads(RESULTS.read_text()) if RESULTS.exists() else {}
    return r if bolum is None else r.get(bolum, {})


def tablo_kaydet(df: pd.DataFrame, ad: str) -> None:
    df.to_csv(C.TAB / f"{ad}.csv", encoding="utf-8-sig")


@contextmanager
def sure(etiket: str):
    t = time.time()
    yield
    print(f"[{etiket}] {time.time() - t:.1f} sn")
