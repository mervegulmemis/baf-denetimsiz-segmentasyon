"""Veri okuma ve zaman tabanlı ayrım."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C


def load_raw(sample: int | None = None) -> pd.DataFrame:
    """Base.csv'yi okur (ilk okumadan sonra önbellekten, ~2 sn).

    sample: verilirse ay ve hedef oranı korunarak tabakalı alt örneklem döner (hızlı deneme).
    """
    cache = C.CACHE / "base_raw.pkl"
    if cache.exists():
        df = pd.read_pickle(cache)
    else:
        if not C.DATA_PATH.exists():
            raise FileNotFoundError(
                f"{C.DATA_PATH} bulunamadı. Önce `python3 veri_indir.py` çalıştırın "
                "veya BAF_DATA ortam değişkeniyle yolu verin."
            )
        df = pd.read_csv(C.DATA_PATH)
        for c in C.CATEGORICAL:
            df[c] = df[c].astype("category")
        df.to_pickle(cache)
    if sample is None and C.FAST:
        sample = 200_000
    if sample is not None and sample < len(df):
        frac = sample / len(df)
        df = (
            df.groupby([C.TIME, C.TARGET], group_keys=False, observed=True)
            .sample(frac=frac, random_state=C.SEED)
            .sort_index()
        )
    return df.reset_index(drop=True)


def split_masks(df: pd.DataFrame) -> dict[str, np.ndarray]:
    """Zaman tabanlı ayrım: egitim (0-4), dogrulama (5), egitim_tam (0-5, kümelerin kurulduğu aylar), test (6-7)."""
    m = df[C.TIME].to_numpy()
    return {
        "egitim": np.isin(m, C.TRAIN_MONTHS),
        "dogrulama": m == C.VAL_MONTH,
        "egitim_tam": np.isin(m, C.TRAIN_MONTHS + (C.VAL_MONTH,)),
        "test": np.isin(m, C.TEST_MONTHS),
    }


def age_group(age: pd.Series | np.ndarray) -> np.ndarray:
    """Koruma grubu: yaş >= 50 'Yaşlı (50+)', aksi halde 'Genç (<50)'."""
    a = np.asarray(age)
    return np.where(a >= C.AGE_CUT, "Yaşlı (50+)", "Genç (<50)")
