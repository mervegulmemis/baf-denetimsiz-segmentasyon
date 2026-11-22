# %% [markdown]
# # 03 · PCA ve kümeleme: kaç boyut, kaç küme, hangi algoritma?
#
# Girdi: 02'de seçilen 22 özellik (34 sütun). **Etiket bu not defterinde de yok.** Dört soru sırayla yanıtlanır:
#
# 1. **Kaç PCA bileşeni?** Scree grafiği + paralel analiz (gerçek özdeğer, karıştırılmış verininkinden büyük mü).
# 2. **Kaç küme?** Dirsek, silhouette, Calinski–Harabasz, Davies–Bouldin, bootstrap kararlılığı — ve hepsi için
#    bir **boş referans**: sütunları bağımsız karıştırılmış, yapısız veri.
# 3. **Hangi algoritma?** K-Means, Ward (hiyerarşik), Gauss karışımı, DBSCAN, HDBSCAN; silhouette haritalarıyla.
# 4. **Sonuç ne kadar sağlam?** Seçimler değişince kümeler değişiyor mu (ARI).

# %%
import warnings

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, HDBSCAN, AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (adjusted_rand_score, calinski_harabasz_score, davies_bouldin_score, silhouette_samples,
                             silhouette_score)
from sklearn.mixture import GaussianMixture
from sklearn.neighbors import KNeighborsClassifier, NearestNeighbors

from baf import config as C
from baf.data import load_raw, split_masks
from baf.kumeleme import KumeOnIsleyici, kararlilik, karistir, paralel_analiz, secim_oku, silhouette_ort
from baf.plots import GRI, MAVI, METIN2, SU, TURUNCU, kaydet, sayi, yuzde
from baf.preprocess import temizle
from baf.utils import sonuc_yaz, sure, tablo_kaydet

warnings.filterwarnings("ignore")
pd.set_option("display.width", 170)
ham = load_raw()
M = split_masks(ham)
d = temizle(ham).drop(columns=[C.TARGET])
secim = secim_oku()
on = KumeOnIsleyici(secim).fit(d[M["egitim_tam"]])
X = on.transform(d)                                   # 1 milyon × 34
sutun = list(X.columns)
tr_idx = np.flatnonzero(M["egitim_tam"])
rng = np.random.default_rng(C.SEED)
V = X.to_numpy()
orn_idx = rng.choice(tr_idx, min(60_000, len(tr_idx)), replace=False)
print("veri:", V.shape, "| deney örneklemi (ay 0–5):", len(orn_idx))

# %% [markdown]
# ## 1. PCA: kaç bileşen?
#
# Scree grafiğinde dirsek gözle seçilir; paralel analiz bunu ölçülebilir yapar: sütunları bağımsız
# karıştırılmış veride (ilişki yok) çıkan özdeğerlerin %95'inden büyük olan bileşenler gerçek ilişki taşır.

# %%
with sure("paralel analiz"):
    ev, sinir, Q = paralel_analiz(V[orn_idx], tekrar=20)
pca = PCA(random_state=C.SEED).fit(V[tr_idx])
oran = pca.explained_variance_ratio_
yuk = pd.DataFrame(pca.components_[:Q].T, index=sutun, columns=[f"PC{i + 1}" for i in range(Q)])
# işaret: her bileşende mutlak yükü en büyük sütun pozitif olsun (okunabilirlik)
isaret = np.sign([yuk.iloc[yuk[c].abs().argmax()][c] for c in yuk])
yuk = yuk * isaret
tablo_kaydet(yuk.round(3), "03_pca_yukler")
tablo_kaydet(pd.DataFrame({"ozdeger": ev, "bos_sinir95": sinir, "aciklanan_oran": ev / ev.sum()}), "03_scree")
print("Tutulan bileşen:", Q, "| açıklanan varyans:", round(float(oran[:Q].sum()), 3), "| %80 için:", int(np.searchsorted(np.cumsum(oran), .8) + 1))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4), gridspec_kw={"width_ratios": [1, 1.25]})
x = np.arange(1, 13)
a1.plot(x, ev[:12], marker="o", color=MAVI, label="Veri")
a1.plot(x, sinir[:12], marker="o", color=GRI, label="Karıştırılmış veri (%95)")
a1.axvline(Q + 0.5, color=TURUNCU, lw=1.2, ls="--")
a1.set_title(f"Scree ve paralel analiz: {Q} bileşen")
a1.set_xlabel("Bileşen")
a1.set_ylabel("Özdeğer")
a1.set_xticks(x)
a1.legend()
b = yuk[yuk.abs().max(axis=1) >= 0.30]
im = a2.imshow(b.values, cmap="RdBu_r", vmin=-0.8, vmax=0.8, aspect="auto")
a2.set_xticks(range(Q), b.columns)
a2.set_yticks(range(len(b)), [C.tr(c) for c in b.index], fontsize=8.5)
a2.grid(False)
for i in range(len(b)):
    for j in range(Q):
        if abs(b.values[i, j]) >= 0.3:
            a2.text(j, i, sayi(b.values[i, j], 2), ha="center", va="center", fontsize=8,
                    color="white" if abs(b.values[i, j]) > 0.5 else "black")
a2.set_title("Bileşen yükleri (|yük| ≥ 0,30 yazılı)")
fig.tight_layout()
kaydet(fig, "03_pca")
yuk[yuk.abs().max(axis=1) >= 0.30].round(2)

# %%
P = pca.transform(V)[:, :Q].astype("float32") * isaret.astype("float32")
Z = P[orn_idx]
Vb = karistir(V[orn_idx], rng)
Zb = PCA(Q, random_state=C.SEED).fit_transform(Vb).astype("float32")

# %% [markdown]
# ## 2. Kaç küme?
#
# Silhouette tek başına yanıltıcıdır: yapısız bir bulut da kümelere bölününce pozitif silhouette verir.
# Bu yüzden her k için **karıştırılmış verinin silhouette'i** de hesaplanır; fark gerçek yapının payıdır.
# Kararlılık: 20 bootstrap örnekleminde kümeler yeniden kurulur, tüm örnekleme atanır, ARI alınır (1 = aynı).

# %%
KLAR = range(2, 9)
kt, bos_tum = [], {}
with sure("k taraması"):
    for k in KLAR:
        km = KMeans(k, n_init=20, random_state=C.SEED).fit(Z)
        s, ss = silhouette_ort(Z, km.labels_)
        bos = []
        for t in range(3):
            Zt = Zb if t == 0 else PCA(Q, random_state=C.SEED).fit_transform(karistir(V[orn_idx], rng))
            kb = KMeans(k, n_init=5, random_state=C.SEED).fit(Zt)
            bos.append(silhouette_ort(Zt, kb.labels_, tekrar=1)[0])
        a = kararlilik(Z, k, B=20, taban=km.labels_, n_init=3)
        kt.append({"k": k, "inertia": km.inertia_ / len(Z), "silhouette": s, "silhouette_sd": ss, "bos_silhouette": np.mean(bos),
                   "fark": s - np.mean(bos), "CH": calinski_harabasz_score(Z, km.labels_),
                   "DB": davies_bouldin_score(Z, km.labels_), "ARI_ort": a.mean(), "ARI_p10": np.quantile(a, .10), "ARI_min": a.min(),
                   "en_kucuk_pay": np.bincount(km.labels_).min() / len(Z)})
kt = pd.DataFrame(kt).set_index("k")
kt["inertia_dususu"] = -kt.inertia.diff() / kt.inertia.shift()
tablo_kaydet(kt.round(4), "03_k_secimi")
kt.round(3)

# %%
K = 3
fig, axs = plt.subplots(1, 3, figsize=(13, 3.6))
axs[0].plot(kt.index, kt.inertia, marker="o", color=MAVI)
axs[0].set_title("Dirsek: küme içi kareler (başvuru başına)")
axs[1].plot(kt.index, kt.silhouette, marker="o", color=MAVI, label="Veri")
axs[1].plot(kt.index, kt.bos_silhouette, marker="o", color=GRI, label="Karıştırılmış veri")
axs[1].set_title("Silhouette ve boş referans")
axs[1].legend()
axs[2].plot(kt.index, kt.ARI_ort, marker="o", color=MAVI)
axs[2].fill_between(kt.index, kt.ARI_p10, kt.ARI_ort, color=MAVI, alpha=0.15)
axs[2].set_ylim(0, 1.05)
axs[2].set_title("Bootstrap kararlılığı (ARI)")
for ax in axs:
    ax.axvline(K, color=TURUNCU, lw=1.2, ls="--")
    ax.set_xlabel("k")
    ax.set_xticks(list(KLAR))
fig.tight_layout()
kaydet(fig, "03_k_secimi")

# %% [markdown]
# **Karar: k = 3.** Silhouette ve boş referansa fark k = 2'de en yüksek, ama k = 2 tek bir değişkeni
# (önerilen kredi limiti) ikiye böler. k = 3 ikinci en yüksek silhouette'i verir, bootstrap'ta da kararlıdır;
# k ≥ 4'te kararlılık düşer. k = 2'nin tek değişkene dayandığı aşağıda ölçülür.

# %%
from baf.kumeleme import eta2
km2 = KMeans(2, n_init=20, random_state=C.SEED).fit(Z)
eta_k2 = eta2(X.iloc[orn_idx], km2.labels_).sort_values(ascending=False)
km3 = KMeans(3, n_init=20, random_state=C.SEED).fit(Z)
eta_k3 = eta2(X.iloc[orn_idx], km3.labels_).sort_values(ascending=False)
print("k=2 η²:", eta_k2.head(4).round(2).to_dict())
print("k=3 η²:", eta_k3.head(6).round(2).to_dict())

# %% [markdown]
# ## 3. Son model (ay 0–5'in tamamı) ve kümelerin sırası
#
# Kümeler **etiketsiz** adlandırılır: ortalama kredi limiti en yüksek olan = "Yüksek limitli"; kalan ikisinden
# mevcut adreste süresi kısa olan = "Yeni adresli", uzun olan = "Yerleşik".

# %%
with sure("son K-Means (795 bin)"):
    km = KMeans(K, n_init=20, random_state=C.SEED).fit(P[tr_idx])
et_ham = km.predict(P)
lim = X["proposed_credit_limit"].to_numpy()
adr = X["current_address_months_count"].to_numpy()
mlim = [lim[tr_idx][et_ham[tr_idx] == k].mean() for k in range(K)]
madr = [adr[tr_idx][et_ham[tr_idx] == k].mean() for k in range(K)]
yuksek = int(np.argmax(mlim))
kalan = sorted([k for k in range(K) if k != yuksek], key=lambda k: madr[k])
harita = {yuksek: 0, kalan[0]: 1, kalan[1]: 2}
AD = ["Yüksek limitli", "Yeni adresli", "Yerleşik"]
et = np.vectorize(harita.get)(et_ham).astype("int8")
paylar = {a: float((et[tr_idx] == i).mean()) for i, a in enumerate(AD)}
print(paylar)
son_sil = silhouette_ort(P[tr_idx], et[tr_idx], n=10_000, tekrar=5)
print("silhouette:", son_sil)

from sklearn.metrics import silhouette_samples as _ss
rng2 = np.random.default_rng(7)      # çizim/ek ölçümler için ayrı: aşağıdaki örneklemler değişmesin
j = rng2.choice(tr_idx, 15_000, replace=False)
sv_ = _ss(P[j], et[j])
kume_sil = pd.DataFrame({"silhouette": [sv_[et[j] == i].mean() for i in range(K)],
                         "negatif_pay": [(sv_[et[j] == i] < 0).mean() for i in range(K)]}, index=AD)
tablo_kaydet(kume_sil.round(4), "03_kume_silhouette")
print(kume_sil.round(3), "| genel negatif pay:", round(float((sv_ < 0).mean()), 3))

fig, ax = plt.subplots(figsize=(6.6, 5))
g_ = rng2.choice(tr_idx, 6000, replace=False)
ax.scatter(P[g_, 0], P[g_, 1], c=[[TURUNCU, MAVI, SU][i] for i in et[g_]], s=7, alpha=0.45, lw=0)
for i in range(K):
    m_ = P[tr_idx][et[tr_idx] == i].mean(axis=0)
    ax.scatter(m_[0], m_[1], s=130, color=[TURUNCU, MAVI, SU][i], edgecolor="white", lw=2, zorder=5)
    ax.annotate(AD[i], (m_[0], m_[1]), textcoords="offset points", xytext=(0, 14), ha="center", fontsize=10,
                fontweight="bold", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=[TURUNCU, MAVI, SU][i]))
for c_, ad_ in (("proposed_credit_limit", "önerilen limit,\nrisk skoru"), ("current_address_months_count", "adreste süre"),
                ("date_of_birth_distinct_emails_4w", "aynı doğum tarihli e-posta")):
    v_ = yuk.loc[c_, ["PC1", "PC2"]].to_numpy() * 3.2
    ax.annotate("", xy=v_, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="black", lw=1.4))
    ax.text(v_[0] * 1.22, v_[1] * 1.22, ad_, fontsize=8.5, fontstyle="italic", ha="center",
            bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.75))
ax.set_xlabel("PC1 (kredi)")
ax.set_ylabel("PC2 (adres geçmişi)")
ax.set_title("Üç küme ilk iki temel bileşende (6.000 başvuru)")
fig.tight_layout()
kaydet(fig, "03_kume_dagilimi")

joblib.dump({"on": on, "pca": pca, "isaret": isaret, "Q": Q, "km": km, "harita": harita, "ad": AD}, C.CACHE / "kume_modeli.joblib")
np.savez_compressed(C.CACHE / "kume_etiketleri.npz", etiket=et, P=P)

# %% [markdown]
# ## 4. Hangi algoritma? Silhouette haritaları
#
# 10 bin başvuruluk ortak örneklem. DBSCAN için eps, 20. komşu uzaklığının dağılımından; HDBSCAN için en küçük
# küme boyu 100. Yoğunluk tabanlı yöntemler "aralarında boşluk olan" kümeler arar.

# %%
ai = rng.choice(len(Z), 10_000, replace=False)
A = Z[ai]
alg = {"K-Means": KMeans(K, n_init=20, random_state=C.SEED).fit(Z).predict(A),
       "Ward (hiyerarşik)": AgglomerativeClustering(K, linkage="ward").fit_predict(A),
       "Gauss karışımı": GaussianMixture(K, n_init=5, random_state=C.SEED).fit(Z).predict(A)}
kd = np.sort(NearestNeighbors(n_neighbors=20).fit(A).kneighbors(A)[0][:, -1])
db_tab = []
for eps in np.quantile(kd, [.10, .30, .50, .70, .90, .95]):
    l = DBSCAN(eps=float(eps), min_samples=20).fit_predict(A)
    db_tab.append({"eps": float(eps), "kume": int(l.max() + 1), "gurultu": float((l < 0).mean()),
                   "en_buyuk_kume": float(np.bincount(l[l >= 0]).max() / len(l)) if (l >= 0).any() else 0.0})
db_tab = pd.DataFrame(db_tab)
tablo_kaydet(db_tab.round(3), "03_dbscan")
alg["DBSCAN"] = DBSCAN(eps=float(np.quantile(kd, .30)), min_samples=20).fit_predict(A)
hdb = {m: HDBSCAN(min_cluster_size=m).fit_predict(A) for m in (50, 100, 200)}
hdb_tab = {m: {"kume": int(l.max() + 1), "gurultu": float((l < 0).mean())} for m, l in hdb.items()}
print("HDBSCAN:", hdb_tab)
print(db_tab.round(2).to_string(index=False))


def kararlilik_alg(ad, B=10):
    """Yarım örneklemlerde yeniden kur, ortak 10 bin noktaya ata (Ward: en yakın komşu), K = 3 çözümüyle ARI."""
    v = []
    for b_ in range(B):
        i = np.random.default_rng(b_).choice(len(Z), 10_000, replace=True)
        if ad == "K-Means":
            l = KMeans(K, n_init=5, random_state=b_).fit(Z[i]).predict(A)
        elif ad == "Gauss karışımı":
            l = GaussianMixture(K, n_init=3, random_state=b_).fit(Z[i]).predict(A)
        else:
            w = AgglomerativeClustering(K, linkage="ward").fit_predict(Z[i])
            l = KNeighborsClassifier(5).fit(Z[i], w).predict(A)
        v.append(adjusted_rand_score(alg[ad], l))
    return float(np.mean(v))


from scipy.cluster.hierarchy import dendrogram, linkage
fig, axs = plt.subplots(1, 2, figsize=(12, 3.6), gridspec_kw={"width_ratios": [1.4, 1]})
bag_ = linkage(A[:2000], "ward")
ward_son = bag_[:, 2][-6:][::-1].tolist()          # son altı birleşmenin uzaklığı (k = 1←2, 2←3, …)
dendrogram(bag_, truncate_mode="lastp", p=30, ax=axs[0], no_labels=True, color_threshold=0,
           above_threshold_color=METIN2)
axs[0].set_title("Ward dendrogramı (2.000 başvuru, son 30 birleşme)")
axs[0].set_ylabel("Birleşme uzaklığı")
axs[1].plot(np.arange(len(kd)) / len(kd), kd, color=MAVI)
axs[1].set_title("DBSCAN: 20. komşuya uzaklık (sıralı)")
axs[1].set_xlabel("Başvuruların payı")
fig.tight_layout()
kaydet(fig, "03_dendrogram_kdist")

at = []
with sure("algoritma karşılaştırması"):
    for ad, l in alg.items():
        m = l >= 0
        nk = len(np.unique(l[m]))
        at.append({"algoritma": ad, "kume": nk, "gurultu": float((~m).mean()),
                   "silhouette": silhouette_score(A[m], l[m]) if nk > 1 else np.nan,
                   "DB": davies_bouldin_score(A[m], l[m]) if nk > 1 else np.nan,
                   "en_kucuk_pay": float(np.bincount(l[m]).min() / len(l)), "en_buyuk_pay": float(np.bincount(l[m]).max() / len(l)),
                   "kararlilik_ARI": kararlilik_alg(ad) if ad != "DBSCAN" else np.nan,
                   "KMeans_ile_ARI": adjusted_rand_score(alg["K-Means"], l)})
at = pd.DataFrame(at).set_index("algoritma")
tablo_kaydet(at.round(3), "03_algoritmalar")
at.round(3)

# %%
RENK3 = [TURUNCU, MAVI, SU]
fig, axs = plt.subplots(1, 4, figsize=(14, 3.9), sharex=True)
sil_harita = {}
for ax, (ad, l) in zip(axs, alg.items()):
    m = l >= 0
    if len(np.unique(l[m])) < 2:
        ax.text(0.5, 0.5, f"tek küme\n+ {yuzde((~m).mean(), 0)} gürültü", transform=ax.transAxes, ha="center")
        ax.set_title(ad)
        continue
    sv = silhouette_samples(A[m], l[m])
    y0 = 0
    for j, k in enumerate(np.argsort(-np.bincount(l[m]))):
        v = np.sort(sv[l[m] == k])
        ax.fill_betweenx(np.arange(y0, y0 + len(v)), 0, v, color=RENK3[j % 3], lw=0)
        y0 += len(v) + 120
    ax.axvline(sv.mean(), color="black", lw=1, ls="--")
    ax.set_title(f"{ad}: {sayi(sv.mean(), 2)}")
    ax.set_yticks([])
    sil_harita[ad] = sv.mean()
axs[0].set_ylabel("Başvurular (kümeye göre sıralı)")
fig.supxlabel("Silhouette", fontsize=10)
fig.tight_layout()
kaydet(fig, "03_silhouette_haritalari")
np.savez_compressed(C.CACHE / "algoritma_orneklem.npz", A=A, **{f"l{i}": l for i, l in enumerate(alg.values())})

# %% [markdown]
# ## 5. Sağlamlık: seçimler değişince kümeler değişiyor mu?
#
# Seçilen çözümle (ay 0–5, 5 bileşen, Yeo–Johnson, medyan) ARI. 1 = birebir aynı kümeler.

# %%
def coz(Vx, q):
    Zx = PCA(q, random_state=C.SEED).fit_transform(Vx) if q else Vx
    return KMeans(K, n_init=10, random_state=C.SEED).fit_predict(Zx)


taban = et[orn_idx]
sag = {}
with sure("sağlamlık"):
    sag["60 bin başvuruyla kurulsa (795 bin yerine)"] = adjusted_rand_score(taban, km3.labels_)
    sag["Farklı başlangıç (seed), 795 bin"] = adjusted_rand_score(et[tr_idx], KMeans(K, n_init=10, random_state=7).fit_predict(P[tr_idx]))
    for q in (4, 6, 12):
        sag[f"PCA {q} bileşen"] = adjusted_rand_score(taban, coz(V[orn_idx], q))
    sag["PCA'sız (34 sütun)"] = adjusted_rand_score(taban, coz(V[orn_idx], None))
    Vl = KumeOnIsleyici(secim, donusum="log").fit(d[M["egitim_tam"]]).transform(d.iloc[orn_idx]).to_numpy()
    sag["log(1+x) dönüşümü"] = adjusted_rand_score(taban, coz(Vl, Q))
    Vz = KumeOnIsleyici(secim, donusum="z").fit(d[M["egitim_tam"]]).transform(d.iloc[orn_idx]).to_numpy()
    sag["yalnızca z-skoru"] = adjusted_rand_score(taban, coz(Vz, Q))
    Vh = KumeOnIsleyici(secim, donusum="ham").fit(d[M["egitim_tam"]]).transform(d.iloc[orn_idx]).to_numpy()
    sag["Ölçeksiz"] = adjusted_rand_score(taban, coz(Vh, Q))
sag = pd.Series(sag, name="ARI")
tablo_kaydet(sag.to_frame().round(3), "03_saglamlik")
print(sag.round(3).to_string())

# %%
sonuc_yaz("k03_kumeleme", {
    "Q": Q, "aciklanan_varyans": float(oran[:Q].sum()), "bilesen80": int(np.searchsorted(np.cumsum(oran), .8) + 1),
    "oran": oran[:12].tolist(), "ozdeger": ev[:14].tolist(), "bos_sinir": sinir[:14].tolist(),
    "yukler": {c: yuk[c][yuk[c].abs() >= 0.3].round(3).to_dict() for c in yuk},
    "k_secimi": kt.reset_index().to_dict(orient="records"), "K": K,
    "eta_k2": eta_k2.head(5).to_dict(), "eta_k3": eta_k3.head(8).to_dict(),
    "kume_silhouette": kume_sil.reset_index(names="kume").to_dict(orient="records"), "negatif_silhouette": float((sv_ < 0).mean()),
    "paylar": paylar, "silhouette": son_sil[0], "silhouette_sd": son_sil[1],
    "algoritmalar": at.reset_index().to_dict(orient="records"), "dbscan": db_tab.to_dict(orient="records"), "hdbscan": hdb_tab, "ward_son_birlesmeler": ward_son,
    "saglamlik": sag.to_dict(),
})
print("03 tamam")
