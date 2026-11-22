"""Denetimsiz öğrenme araçları: özellik hunisi, kümeleme ön işlemesi, PCA boyut seçimi, küme kararlılığı.

Hiçbir fonksiyon hedef sütunu (fraud_bool) görmez; etiket yalnızca 04–06'da dış doğrulama için açılır.

  ozellik_hunisi()    -> 32 sütundan kümelemeye girecekleri kurallarla seçer
  KumeOnIsleyici      -> medyan doldurma, kırpma, Yeo–Johnson, z-skoru, one-hot (yalnızca eğitim aylarına uydurulur)
  paralel_analiz()    -> kaç PCA bileşeni? gerçek özdeğer > karıştırılmış verinin özdeğeri
  karistir()          -> sütunları bağımsız karıştırılmış "yapısız" veri (silhouette için referans)
  silhouette_ort()    -> örneklemden silhouette (1 milyon satırda n² mümkün değil), birkaç tekrarın ortalaması
  kararlilik()        -> bootstrap: yeniden örneklenen veriyle kurulan kümeler aynı mı (ARI)
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import PowerTransformer

from . import config as C
from .metrics import psi
from .preprocess import Kirpici

# --- Huni kuralları (hepsi etiketsiz) ----------------------------------------------------
BASKIN_ESIK = 0.95     # tek bir değer satırların %95'inden fazlasıysa sütun bilgi taşımıyor
PSI_ESIK = 0.25        # ay 0–4 → ay 5 arasında belirgin kayma: kümeler takvimi öğrenir
EKSIK_ESIK = 0.50      # yarıdan fazlası eksikse değer atılır, "eksik mi?" göstergesi kalır
TEKRAR_ESIK = 0.90     # |ρ| ≥ 0,90: aynı bilgiyi iki kez saymak
CARPIK_ESIK = 2.0      # dönüşümden sonra hâlâ |çarpıklık| > 2 ise 0/1'e ayrıklaştırılır
KORUNAN = "customer_age"
GECIKME = "basvuru_gecikmeli"
HUNI_DOSYA = C.CACHE / "kume_ozellikleri.json"

C.TR.setdefault(GECIKME, "Başvuru ≥ 1 gün bekledi")


def baskin_oran(s: pd.Series) -> float:
    return float(s.value_counts(normalize=True).iloc[0])


def ozellik_hunisi(d: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """d: temizlenmiş EĞİTİM ayları (0–5). Döner: (seçilen sütun grupları, elenenlerin gerekçe tablosu)."""
    satir = []
    el = lambda c, kural, deger: satir.append({"sutun": c, "kural": kural, "deger": deger})
    el(C.TARGET, "Etiket: gizli", "dış doğrulama için saklandı")
    el(C.TIME, "Zaman", "yalnızca kararlılık analizi")
    for c in C.CONSTANT:
        el(c, "Tek değer", "%100 aynı")
    aday = C.NUMERIC + C.BINARY + C.CATEGORICAL + C.MISSING_IND
    atilan: set[str] = set()
    for c in aday:
        o = baskin_oran(d[c])
        if o >= BASKIN_ESIK:
            atilan.add(c)
            if c not in C.MISSING_IND:
                el(c, "Neredeyse sabit", f"{o:.3f}")
    a, b = d[d[C.TIME] <= 4], d[d[C.TIME] == 5]
    for c in [c for c in C.NUMERIC if c not in atilan]:
        p = psi(a[c], b[c])
        if p > PSI_ESIK:
            atilan.add(c)
            el(c, "Zamana kayıyor (PSI)", f"{p:.2f}")
    for c in C.SENTINEL:
        if c not in atilan and d[c].isna().mean() > EKSIK_ESIK:
            atilan.add(c)
            el(c, "Yarıdan fazlası eksik", f"{d[c].isna().mean():.3f}; göstergesi kaldı")
    gos = [c for c in C.MISSING_IND if c not in atilan]
    for c in [c for c in C.CATEGORICAL if c not in atilan]:
        duz = pd.get_dummies(d[c].astype(str), prefix=c, dtype=float)
        r = max(abs(np.corrcoef(duz[k], d[g])[0, 1]) for k in duz for g in gos)
        if r >= TEKRAR_ESIK:
            atilan.add(c)
            el(c, "Aynı bilgiyi tekrar ediyor (ρ)", f"{r:.2f}")
    num = [c for c in C.NUMERIC if c not in atilan and c != KORUNAN]
    ro = d[num].corr("spearman").abs().to_numpy().copy()
    np.fill_diagonal(ro, 0)
    assert ro.max() < TEKRAR_ESIK, "sayısal sütunlarda da tekrar var"
    el(KORUNAN, "Korunan özellik", "yalnızca adillik analizi (RQ3)")
    atilan.add(KORUNAN)
    # dönüşümle düzelmeyen çarpıklık -> ayrıklaştır
    X = d[num].astype(float).fillna(d[num].median())
    yj = PowerTransformer().fit_transform(Kirpici().fit_transform(X))
    car = pd.DataFrame(yj, columns=num).skew().abs()
    ayrik = [c for c in num if car[c] > CARPIK_ESIK]
    assert ayrik == ["days_since_request"], ayrik
    secim = {
        "sayisal": [c for c in num if c not in ayrik],
        "ayrik": ayrik,
        "ikili": [c for c in C.BINARY if c not in atilan],
        "gosterge": gos,
        "kategorik": [c for c in C.CATEGORICAL if c not in atilan],
    }
    return secim, pd.DataFrame(satir).set_index("sutun")


def secim_yaz(secim: dict) -> None:
    HUNI_DOSYA.write_text(json.dumps(secim, ensure_ascii=False, indent=1))


def secim_oku() -> dict:
    return json.loads(HUNI_DOSYA.read_text())


# --- Kümeleme ön işlemesi -------------------------------------------------------------------
class KumeOnIsleyici:
    """Seçilen özellikleri sayısal matrise çevirir. Tüm istatistikler fit() verisinden öğrenilir.

    donusum : 'yj' (Yeo–Johnson + z) | 'log' (log1p + z) | 'z' (yalnızca z) | 'ham' (ölçeksiz)
    doldur  : 'medyan' | 'ortalama' | 'sabit' | hazır doldurulmuş veri verilirse etkisiz
    """

    def __init__(self, secim: dict, donusum: str = "yj", doldur: str = "medyan", min_duzey: float = 0.01):
        self.secim, self.donusum, self.doldur, self.min_duzey = secim, donusum, doldur, min_duzey

    def _sayisal(self, d):
        return d[self.secim["sayisal"]].astype(float).fillna(self.dolgu_)

    def _log(self, X):
        X = X.copy()
        for c in X.columns:
            if c in C.LOG_COLS:
                X[c] = np.log1p(X[c].clip(lower=0))
        return X

    def fit(self, d):
        s = d[self.secim["sayisal"]].astype(float)
        self.dolgu_ = {"medyan": s.median(), "ortalama": s.mean(),
                       "sabit": pd.Series(-1.0, index=s.columns)}[self.doldur]
        X = self._sayisal(d)
        self.kirp_ = Kirpici().fit(X)
        Xk = pd.DataFrame(self.kirp_.transform(X), columns=X.columns)
        if self.donusum == "yj":
            self.pt_ = PowerTransformer(standardize=True).fit(Xk)
        elif self.donusum in ("log", "z"):
            T = self._log(Xk) if self.donusum == "log" else Xk
            self.ort_, self.std_ = T.mean(), T.std(ddof=0)
        self.duzey_ = {}
        for c in self.secim["kategorik"]:
            v = d[c].astype(str).value_counts(normalize=True)
            self.duzey_[c] = sorted(v[v >= self.min_duzey].index)
        return self

    def transform(self, d) -> pd.DataFrame:
        X = self._sayisal(d)
        Xk = pd.DataFrame(self.kirp_.transform(X), columns=X.columns, index=d.index)
        if self.donusum == "yj":
            S = pd.DataFrame(self.pt_.transform(Xk), columns=X.columns, index=d.index)
        elif self.donusum in ("log", "z"):
            T = self._log(Xk) if self.donusum == "log" else Xk
            S = (T - self.ort_) / self.std_
        else:
            S = X
        P = [S]
        for c in self.secim["ayrik"]:
            P.append((d[c] >= 1).astype(float).rename(GECIKME))
        P.append(d[self.secim["ikili"] + self.secim["gosterge"]].astype(float))
        for c in self.secim["kategorik"]:
            v = d[c].astype(str)
            P.append(pd.DataFrame({f"{c}={k}": (v == k).astype(float) for k in self.duzey_[c]}, index=d.index))
        return pd.concat(P, axis=1).astype("float32")

    def fit_transform(self, d):
        return self.fit(d).transform(d)


# --- PCA boyutu, boş referans, silhouette, kararlılık --------------------------------------
def karistir(V: np.ndarray, rng) -> np.ndarray:
    """Her sütunu bağımsız karıştırır: tek tek dağılımlar aynı kalır, sütunlar arası ilişki yok olur."""
    return np.column_stack([rng.permutation(V[:, j]) for j in range(V.shape[1])])


def paralel_analiz(V: np.ndarray, tekrar: int = 20, seed: int = C.SEED):
    """Horn'un paralel analizi. Döner: (özdeğerler, karıştırılmış verinin %95 sınırı, tutulan bileşen sayısı)."""
    rng = np.random.default_rng(seed)
    ev = PCA(random_state=seed).fit(V).explained_variance_
    bos = np.array([PCA(random_state=seed).fit(karistir(V, rng)).explained_variance_ for _ in range(tekrar)])
    sinir = np.quantile(bos, 0.95, axis=0)
    return ev, sinir, int(np.argmin(ev > sinir))


def silhouette_ort(Z, etiket, n: int = 8000, tekrar: int = 3, seed: int = C.SEED):
    v = []
    for t in range(tekrar):
        i = np.random.default_rng(seed + t).choice(len(Z), min(n, len(Z)), replace=False)
        v.append(silhouette_score(Z[i], np.asarray(etiket)[i]))
    return float(np.mean(v)), float(np.std(v))


def kararlilik(Z, k: int, B: int = 20, seed: int = C.SEED, n_init: int = 5, taban=None):
    """B bootstrap örnekleminin her birinde K-Means yeniden kurulur; tüm veriye atanıp taban çözümle ARI'si alınır."""
    rng = np.random.default_rng(seed)
    if taban is None:
        taban = KMeans(k, n_init=10, random_state=seed).fit_predict(Z)
    a = []
    for b in range(B):
        i = rng.integers(0, len(Z), len(Z))
        a.append(adjusted_rand_score(taban, KMeans(k, n_init=n_init, random_state=seed + b).fit(Z[i]).predict(Z)))
    return np.array(a)


def cramers_v(a, b) -> float:
    from scipy.stats import chi2_contingency
    t = pd.crosstab(np.asarray(a), np.asarray(b))
    chi = chi2_contingency(t)[0]
    return float(np.sqrt(chi / t.to_numpy().sum() / (min(t.shape) - 1)))


def eta2(X: pd.DataFrame, etiket) -> pd.Series:
    """Her sütunun varyansının kümelerle açıklanan payı (0–1)."""
    e = np.asarray(etiket)
    ort = X.mean()
    pay = sum((e == k).mean() * (X[e == k].mean() - ort) ** 2 for k in np.unique(e))
    return pay / X.var(ddof=0)
