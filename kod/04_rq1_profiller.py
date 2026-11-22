# %% [markdown]
# # 04 · RQ1: Başvurular hangi profillere ayrılıyor, sahtecilik hangisinde yoğunlaşıyor?
#
# İki aşama:
#
# 1. **Etiketsiz:** kümelerin profili (ısı haritası, η²), tersine mühendislik (karar ağacı: bir başvuruyu o
#    kümeye sokan ne?).
# 2. **Etiket açılıyor (dış doğrulama):** sahte başvuru oranı kümelere eşit mi dağılıyor? Kümeler ay 0–5 ile
#    kuruldu; asıl sonuç hiç görülmemiş **ay 6–7**'den raporlanır. Ayrıca etiketsiz anomali skorları sahteleri
#    tek tek ne kadar öne çıkarıyor, sonuç bankanın kendi risk skoruna mı dayanıyor?

# %%
import warnings

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import (accuracy_score, adjusted_rand_score, average_precision_score, normalized_mutual_info_score,
                             roc_auc_score)
from sklearn.mixture import GaussianMixture
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import LocalOutlierFactor
from sklearn.tree import DecisionTreeClassifier, export_text

from baf import config as C
from baf.data import load_raw, split_masks
from baf.kumeleme import KumeOnIsleyici, cramers_v, eta2, secim_oku
from baf.metrics import recall_at_alert_rate
from baf.plots import GRI, MAVI, METIN2, SU, TURUNCU, IKI_YONLU, YUZDE_EKSEN, YUZDE_EKSEN1, kaydet, sayi, yuzde
from baf.preprocess import temizle
from baf.utils import sonuc_yaz, sure, tablo_kaydet

warnings.filterwarnings("ignore")
pd.set_option("display.width", 170)
ham = load_raw()
M = split_masks(ham)
d = temizle(ham).drop(columns=[C.TARGET])
mod = joblib.load(C.CACHE / "kume_modeli.joblib")
npz = np.load(C.CACHE / "kume_etiketleri.npz")
et, P, AD, Q = npz["etiket"], npz["P"], mod["ad"], mod["Q"]
RENK = [TURUNCU, MAVI, SU]
secim = secim_oku()
tr, te = M["egitim_tam"], M["test"]
X = mod["on"].transform(d)
print({a: round(float((et[tr] == i).mean()), 3) for i, a in enumerate(AD)})

# %% [markdown]
# ## 1. Küme profilleri (etiketsiz)

# %%
ham_num = secim["sayisal"] + ["days_since_request"]
medyan = d.loc[tr, ham_num].groupby(et[tr]).median().T
medyan["tümü"] = d.loc[tr, ham_num].median()
medyan.columns = AD + ["tümü"]
ikili = secim["ikili"] + secim["gosterge"]
pay = d.loc[tr, ikili].groupby(et[tr]).mean().T
pay["tümü"] = d.loc[tr, ikili].mean()
pay.columns = AD + ["tümü"]
kat = pd.concat([pd.crosstab(d.loc[tr, c].astype(str), et[tr], normalize="columns").rename(index=lambda k: f"{c}={k}")
                 .assign(tumu=d.loc[tr, c].astype(str).value_counts(normalize=True).rename(index=lambda k: f"{c}={k}"))
                 for c in secim["kategorik"]])
kat.columns = AD + ["tümü"]
kat = kat[kat["tümü"] >= 0.01]
profil = pd.concat([medyan, pay, kat])
tablo_kaydet(profil.round(3), "04_profil")
profil.round(3)

# %%
e2 = eta2(X.loc[tr], et[tr]).sort_values(ascending=False)
tablo_kaydet(e2.rename("eta2").to_frame().round(4), "04_eta2")
zort = ((X.loc[tr] - X.loc[tr].mean()) / X.loc[tr].std(ddof=0)).groupby(et[tr]).mean().T
zort.columns = AD
ust = e2.index[:12]
fig, ax = plt.subplots(figsize=(7, 5))
im = ax.imshow(zort.loc[ust].values, cmap=IKI_YONLU, vmin=-1.3, vmax=1.3, aspect="auto")
ax.set_xticks(range(3), AD)
KAT_AD = {"housing_status": "Konut durumu", "employment_status": "İstihdam", "device_os": "Cihaz"}
ax.set_yticks(range(len(ust)), [" ".join([KAT_AD[c.split("=")[0]], c.split("=")[1]]) if "=" in c else C.tr(c) for c in ust], fontsize=9)
ax.grid(False)
for i in range(len(ust)):
    for j in range(3):
        v = zort.loc[ust].values[i, j]
        ax.text(j, i, sayi(v, 2), ha="center", va="center", fontsize=8.5, color="white" if abs(v) > 0.8 else "black")
ax.set_title("Küme ortalamaları (z-skoru, 0 = tüm başvurular)")
fig.tight_layout()
kaydet(fig, "04_isi_haritasi")
e2.head(12).round(3)

# %% [markdown]
# ## 2. Tersine mühendislik: bir başvuruyu o kümeye sokan ne?
#
# Kümeyi *hedef* alan, okunabilir bir karar ağacı (derinlik 3). Bu bir açıklama aracıdır; sahtecilik etiketi yok.

# %%
H = d[secim["sayisal"] + secim["ayrik"] + ikili].copy()
H = H.fillna(H.loc[tr].median())
for c in secim["kategorik"]:
    for k in mod["on"].duzey_[c]:
        H[f"{c}={k}"] = (d[c].astype(str) == k).astype(int)
rng = np.random.default_rng(C.SEED)
i_tr = rng.choice(np.flatnonzero(tr), 100_000, replace=False)
i_te = rng.choice(np.flatnonzero(te), 50_000, replace=False)
agac = DecisionTreeClassifier(max_depth=3, min_samples_leaf=500, random_state=C.SEED)
cv = cross_val_score(agac, H.iloc[i_tr], et[i_tr], cv=5)
agac.fit(H.iloc[i_tr], et[i_tr])
rf = RandomForestClassifier(200, min_samples_leaf=5, n_jobs=C.N_JOBS, random_state=C.SEED).fit(H.iloc[i_tr], et[i_tr])
agac_ozet = {"cv": float(cv.mean()), "gelecek": accuracy_score(et[i_te], agac.predict(H.iloc[i_te])),
             "taban": float(np.bincount(et[i_tr]).max() / len(i_tr)),
             "rf_gelecek": accuracy_score(et[i_te], rf.predict(H.iloc[i_te])),
             "onem": pd.Series(agac.feature_importances_, H.columns).sort_values(ascending=False).head(5).round(3).to_dict()}
kural = export_text(agac, feature_names=list(H.columns), decimals=1)
(C.TAB / "04_karar_agaci.txt").write_text(kural)
print(agac_ozet)
print(kural)
t_ = agac.tree_
agac_dugum = [{"id": i, "ozellik": H.columns[t_.feature[i]] if t_.feature[i] >= 0 else None, "esik": float(t_.threshold[i]),
               "sol": int(t_.children_left[i]), "sag": int(t_.children_right[i]), "n": int(t_.n_node_samples[i]),
               "dagilim": (t_.value[i][0] / t_.value[i][0].sum()).round(3).tolist()} for i in range(t_.node_count)]

# %% [markdown]
# ## 3. Etiket açılıyor: sahtecilik kümelere nasıl dağılıyor?
#
# Buraya kadar hiçbir karar `fraud_bool` görmedi. Şimdi yalnızca **ölçmek** için açılıyor.

# %%
y = ham[C.TARGET].to_numpy()


def wilson(k, n, z=1.96):
    p = k / n
    m = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return m - h, m + h


def kume_tablo(mask):
    r = []
    for i, a in enumerate(AD):
        m = mask & (et == i)
        lo, hi = wilson(y[m].sum(), m.sum())
        r.append({"kume": a, "n": int(m.sum()), "pay": m.sum() / mask.sum(), "sahte": int(y[m].sum()), "oran": y[m].mean(),
                  "alt": lo, "ust": hi, "kat": y[m].mean() / y[mask].mean(), "sahte_payi": y[m].sum() / y[mask].sum()})
    return pd.DataFrame(r).set_index("kume")


kt_tr, kt_te = kume_tablo(tr), kume_tablo(te)
tablo_kaydet(kt_tr.round(5), "04_sahte_kume_egitim")
tablo_kaydet(kt_te.round(5), "04_sahte_kume_gelecek")
chi, p, _, _ = stats.chi2_contingency(pd.crosstab(et[te], y[te]))


def oran_kat(e_, y_):
    r = np.array([y_[e_ == i].mean() for i in range(3)])
    return r.max() / r.min()


b = []
et_te, y_te = et[te], y[te]
for t in range(500):
    i = np.random.default_rng(t).integers(0, len(y_te), len(y_te))
    b.append(oran_kat(et_te[i], y_te[i]))
dis = {"V": cramers_v(et_te, y_te), "chi2": float(chi), "p": float(p), "NMI": normalized_mutual_info_score(y_te, et_te),
       "ARI": adjusted_rand_score(y_te, et_te), "kat_en_yuksek_en_dusuk": oran_kat(et_te, y_te),
       "kat_ga": [float(np.quantile(b, .025)), float(np.quantile(b, .975))],
       "kat_egitim": oran_kat(et[tr], y[tr]), "genel_oran_te": float(y_te.mean())}
print("ay 0–5\n", kt_tr.round(4)); print("ay 6–7\n", kt_te.round(4)); print(dis)

fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
x = np.arange(3)
axs[0].bar(x, kt_te["oran"], color=RENK, width=0.6, yerr=[kt_te.oran - kt_te.alt, kt_te.ust - kt_te.oran], error_kw={"lw": 1.2})
axs[0].axhline(dis["genel_oran_te"], color="black", lw=1, ls="--")
axs[0].set_xticks(x, AD)
axs[0].yaxis.set_major_formatter(YUZDE_EKSEN1)
axs[0].set_title("Sahte başvuru oranı (ay 6–7)")
axs[1].bar(x - 0.2, kt_te["pay"], width=0.38, color=GRI, label="başvuruların payı")
axs[1].bar(x + 0.2, kt_te["sahte_payi"], width=0.38, color=RENK, label="sahtelerin payı")
axs[1].set_xticks(x, AD)
axs[1].yaxis.set_major_formatter(YUZDE_EKSEN)
axs[1].set_title("Kümenin payı (gri: başvuru, renkli: sahte)")
fig.tight_layout()
kaydet(fig, "04_sahte_kume")

# %% [markdown]
# ## 4. Etiketsiz anomali skorları tek tek sahteyi bulabiliyor mu?
#
# Skorlar ay 0–5 ile kurulur (etiketsiz), ay 6–7'de sınanır. Soru: en yüksek skorlu %5 başvuru incelenirse
# sahtelerin yüzde kaçı yakalanır? Rastgele inceleme %5 yakalar.

# %%
i_f = rng.choice(np.flatnonzero(tr), 100_000, replace=False)
i_l = rng.choice(np.flatnonzero(tr), 20_000, replace=False)
V = X.to_numpy()
Pt, Vt = P[te], V[te]
skor = {}
with sure("anomali skorları"):
    skor["Küme merkezine uzaklık"] = mod["km"].transform(Pt).min(axis=1)
    c_ = mod["pca"].mean_
    T = (Vt - c_) @ mod["pca"].components_[:Q].T
    skor["PCA yeniden kurma hatası"] = ((Vt - c_ - T @ mod["pca"].components_[:Q]) ** 2).sum(axis=1)
    skor["Isolation Forest"] = -IsolationForest(n_estimators=200, random_state=C.SEED, n_jobs=C.N_JOBS).fit(P[i_f]).score_samples(Pt)
    skor["Gauss karışımı (−log olabilirlik)"] = -GaussianMixture(6, n_init=3, random_state=C.SEED).fit(P[i_f]).score_samples(Pt)
    skor["LOF"] = -LocalOutlierFactor(n_neighbors=50, novelty=True).fit(P[i_l]).score_samples(Pt)


def top5_ga(s, B=200):
    v = []
    for t in range(B):
        i = np.random.default_rng(t).integers(0, len(y_te), len(y_te))
        v.append(recall_at_alert_rate(y_te[i], s[i], 0.05))
    return float(np.quantile(v, .025)), float(np.quantile(v, .975))


an = []
for a, s in skor.items():
    lo, hi = top5_ga(s)
    an.append({"yontem": a, "roc_auc": roc_auc_score(y_te, s), "pr_auc": average_precision_score(y_te, s),
               "yakalama_ilk5": recall_at_alert_rate(y_te, s, 0.05), "alt": lo, "ust": hi})
an = pd.DataFrame(an).set_index("yontem").sort_values("yakalama_ilk5", ascending=False)
tablo_kaydet(an.round(4), "04_anomali")
a_ = an.iloc[::-1]
fig, ax = plt.subplots(figsize=(8, 3.2))
ax.barh(a_.index, a_.yakalama_ilk5, color=METIN2, height=0.55,
        xerr=[a_.yakalama_ilk5 - a_.alt, a_.ust - a_.yakalama_ilk5], error_kw={"ecolor": GRI, "lw": 1.5})
ax.axvline(0.05, color=TURUNCU, lw=1.5, ls="--")
ax.text(0.051, -0.42, "rastgele %5", fontsize=8.5, color=METIN2)
for i, (v, u) in enumerate(zip(a_.yakalama_ilk5, a_.ust)):
    ax.text(u + 0.002, i, yuzde(v, 1), va="center", fontsize=9)
ax.set_xlim(0, 0.135)
ax.set_ylim(-0.65, len(a_) - 0.5)
ax.xaxis.set_major_formatter(YUZDE_EKSEN)
ax.set_title("En yüksek skorlu %5 incelenince yakalanan sahte (ay 6–7)")
fig.tight_layout()
kaydet(fig, "04_anomali")
an.round(3)

# %% [markdown]
# Karşılaştırma noktaları: rastgele inceleme %5; aynı verinin **etiketli** sürümünde LightGBM aynı test
# aylarında ilk %5'te %53 yakalamıştı (projenin önceki, denetimli çalışmasında ölçüldü). Bu projede kullanılmaz; etiketin
# ne kazandırdığını gösterir.
#
# ## 5. Sonuç bankanın kendi risk skoruna mı dayanıyor?
#
# `credit_risk_score` bankanın **iç** risk skoru; geçmişte etiketle kurulmuş olabilir. Aynı hat (ay 0–5'ten 200 bin
# başvuru, PCA 5, K-Means 3) bu skor, limit ve ikisi birden çıkarılarak yeniden kurulur.

# %%
i_b = rng.choice(np.flatnonzero(tr), 200_000, replace=False)
i_g = np.flatnonzero(te)
bag = []
with sure("bağımlılık sınaması"):
    for ad_, cikan in (("Tüm 22 özellik", []), ("Risk skoru olmadan", ["credit_risk_score"]),
                       ("Limit olmadan", ["proposed_credit_limit"]),
                       ("İkisi de olmadan", ["credit_risk_score", "proposed_credit_limit"])):
        s_ = {**secim, "sayisal": [c for c in secim["sayisal"] if c not in cikan]}
        on_ = KumeOnIsleyici(s_).fit(d.iloc[i_b])
        V_ = on_.transform(d.iloc[i_b]).to_numpy()
        pc_ = PCA(Q, random_state=C.SEED).fit(V_)
        km_ = KMeans(3, n_init=10, random_state=C.SEED).fit(pc_.transform(V_))
        l_ = km_.predict(pc_.transform(on_.transform(d.iloc[i_g]).to_numpy()).astype(km_.cluster_centers_.dtype))
        o_ = np.array([y_te[l_ == k].mean() for k in range(3)])
        k_ = int(o_.argmax())
        bag.append({"deneme": ad_, "kat": float(o_.max() / o_.min()), "en_riskli_pay": float((l_ == k_).mean()),
                    "sahte_payi": float(y_te[l_ == k_].sum() / y_te.sum()), "en_riskli_oran": float(o_.max()),
                    "ARI": adjusted_rand_score(et_te, l_)})
bag = pd.DataFrame(bag).set_index("deneme")
tablo_kaydet(bag.round(4), "04_risk_skoru_bagimliligi")
bag.round(3)

# %%
sonuc_yaz("k04_profiller", {
    "paylar": {a: float((et[tr] == i).mean()) for i, a in enumerate(AD)},
    "profil": profil.reset_index(names="degisken").to_dict(orient="records"),
    "eta2": e2.head(15).to_dict(), "zort": zort.loc[ust].reset_index(names="degisken").to_dict(orient="records"),
    "agac": agac_ozet, "agac_kural": kural, "agac_dugum": agac_dugum,
    "sahte_egitim": kt_tr.reset_index().to_dict(orient="records"), "sahte_gelecek": kt_te.reset_index().to_dict(orient="records"),
    "dis_dogrulama": dis, "anomali": an.reset_index().to_dict(orient="records"), "bagimlilik": bag.reset_index().to_dict(orient="records"),
})
print("04 tamam")
