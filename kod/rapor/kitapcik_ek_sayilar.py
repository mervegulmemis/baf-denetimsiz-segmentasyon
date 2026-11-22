"""El kitapçığının grafik anlatımı için ek sayılar (kurulu modelden ölçülür; kümeler değişmez).

    python3 rapor/kitapcik_ek_sayilar.py   →  outputs/results.json içinde "ek_kitapcik"
"""
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import pairwise_distances, silhouette_samples

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from baf import config as C  # noqa: E402
from baf.data import load_raw, split_masks  # noqa: E402
from baf.kumeleme import KumeOnIsleyici, cramers_v, karistir, silhouette_ort  # noqa: E402
from baf.preprocess import temizle  # noqa: E402
from baf.utils import sonuc_yaz  # noqa: E402

raw = load_raw()
M = split_masks(raw)
mod = joblib.load(C.CACHE / "kume_modeli.joblib")
z = np.load(C.CACHE / "kume_etiketleri.npz")
et, P, AD = z["etiket"], z["P"], mod["ad"]
tr = np.flatnonzero(M["egitim_tam"])
R = {}

# 1) silhouette'in bileşenleri: ortalama a ve b
i = np.random.default_rng(3).choice(tr, 6000, replace=False)
D, e = pairwise_distances(P[i]), et[i]
a = np.array([D[j][e == e[j]].sum() / ((e == e[j]).sum() - 1) for j in range(len(i))])
b = np.array([min(D[j][e == k].mean() for k in range(3) if k != e[j]) for j in range(len(i))])
R["silhouette_a"], R["silhouette_b"] = float(a.mean()), float(b.mean())
# 2) algoritmalarda negatif silhouette payı
ao = np.load(C.CACHE / "algoritma_orneklem.npz")
R["negatif_pay"] = {}
for j, ad in enumerate(["K-Means", "Ward (hiyerarşik)", "Gauss karışımı", "DBSCAN"]):
    l = ao[f"l{j}"]
    m = l >= 0
    R["negatif_pay"][ad] = float((silhouette_samples(ao["A"][m], l[m]) < 0).mean())
# 3) küme merkezleri (PC1–PC5) ve ilk iki bileşenin varyans payı
R["merkez"] = [[float(v) for v in P[tr][et[tr] == k].mean(0)] for k in range(3)]
R["pc12_varyans"] = float(mod["pca"].explained_variance_ratio_[:2].sum())
R["toplam_varyans"] = float(mod["pca"].explained_variance_.sum())
# 4) yalnızca ilk iki bileşende silhouette: veri ve karıştırılmış veri (aynı k = 3)
d = temizle(raw).drop(columns=[C.TARGET])
rng = np.random.default_rng(C.SEED)
o = rng.choice(tr, 60_000, replace=False)
V = mod["on"].transform(d.iloc[o]).to_numpy()
R["q_silhouette"] = {}
for q in (2, 5):
    Z = PCA(q, random_state=C.SEED).fit_transform(V)
    Zb = PCA(q, random_state=C.SEED).fit_transform(karistir(V, rng))
    R["q_silhouette"][str(q)] = [silhouette_ort(X, KMeans(3, n_init=10, random_state=C.SEED).fit_predict(X))[0] for X in (Z, Zb)]
# 4b) boş referansın oynaması: 30 karıştırma, k = 3
bos = []
for s_ in range(30):
    Zb = PCA(5, random_state=s_).fit_transform(karistir(V, np.random.default_rng(1000 + s_)))
    bos.append(silhouette_ort(Zb, KMeans(3, n_init=5, random_state=s_).fit_predict(Zb), tekrar=1, seed=s_)[0])
R["bos30"] = {"ort": float(np.mean(bos)), "min": float(min(bos)), "max": float(max(bos)), "veriyi_gecen": int(sum(b_ >= R["q_silhouette"]["5"][0] for b_ in bos))}
# 5) Yeo–Johnson parametreleri, PSI örneği (ay 3), Excel görselindeki satırlar
R["lambda"] = {c: float(v) for c, v in zip(mod["on"].secim["sayisal"], mod["on"].pt_.lambdas_)}
ref = np.array([(et[tr] == k).mean() for k in range(3)])
m3 = np.array([(et[(raw.month == 3).to_numpy()] == k).mean() for k in range(3)])
R["psi_ay3"] = {"ref": ref.tolist(), "ay3": m3.tolist(), "katki": ((m3 - ref) * np.log(m3 / ref)).tolist()}
o2 = d.iloc[tr].sample(100_000, random_state=C.SEED).sample(20_000, random_state=C.SEED)
num = mod["on"].secim["sayisal"]
R["eksi_bir"] = {}
for ad_, dolgu in (("medyan", o2[num].astype(float).median()), ("-1", -1.0)):
    e_ = o2.copy()
    e_[num] = e_[num].astype(float).fillna(dolgu)
    l_ = KMeans(3, n_init=10, random_state=C.SEED).fit_predict(
        PCA(5, random_state=C.SEED).fit_transform(KumeOnIsleyici(mod["on"].secim).fit_transform(e_).to_numpy()))
    tab = pd.crosstab(o2.bank_months_count_eksik.to_numpy(), l_, normalize="index")
    R["eksi_bir"][ad_] = {"V": cramers_v(l_, o2.bank_months_count_eksik), "eksiklerin_en_buyuk_kumesi": float(tab.loc[1].max())}
R["excel"] = [{"satir": r + 2, "sahte": int(raw.fraud_bool[r]), "limit": float(raw.proposed_credit_limit[r]), "skor": int(raw.credit_risk_score[r]),
               "adres": int(raw.current_address_months_count[r]), "konut": str(raw.housing_status[r]), "kume": AD[et[r]]} for r in (0, 1, 2, 43, 140)]
R["sayim_gelecek"] = [[int((M["test"] & (et == k)).sum()), int(raw.fraud_bool[M["test"] & (et == k)].sum())] for k in range(3)]
sonuc_yaz("ek_kitapcik", R)
print({k: (v if not isinstance(v, float) else round(v, 3)) for k, v in R.items()})
