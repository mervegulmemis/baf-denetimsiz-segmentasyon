# %% [markdown]
# # 05 · RQ2: Eski aylarda bulunan kümeler yeni aylarda da geçerli mi?
#
# Kümeler ay 0–5 ile kuruldu. Dört sınama:
#
# 1. **Pay:** kümelerin büyüklüğü aydan aya değişiyor mu (PSI)?
# 2. **Uyum:** yeni aylardaki başvurular kümelerine aynı derecede iyi oturuyor mu (silhouette)?
# 3. **Yeniden kurma:** her ay sıfırdan kümelense aynı kümeler çıkar mı (aylar arası ARI matrisi)?
# 4. **Anlam:** etiket açıldığında kümelerin sahtecilik sıralaması her ay aynı mı?

# %%
import warnings

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score

from baf import config as C
from baf.data import load_raw, split_masks
from baf.kumeleme import KumeOnIsleyici, secim_oku, silhouette_ort
from baf.plots import GRI, MAVI, SIRALI, SU, TURUNCU, YUZDE_EKSEN, YUZDE_EKSEN1, kaydet, sayi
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
secim = secim_oku()
ay = ham[C.TIME].to_numpy()
RENK = [TURUNCU, MAVI, SU]
rng = np.random.default_rng(C.SEED)

# %% [markdown]
# ## 1. Küme payları ve PSI

# %%
pay = pd.crosstab(ay, et, normalize="index")
pay.columns = AD
ref = np.array([(et[M["egitim_tam"]] == i).mean() for i in range(3)])
psi_ay = {int(m): float(((pay.loc[m] - ref) * np.log(pay.loc[m] / ref)).sum()) for m in pay.index}
tablo_kaydet(pay.round(4), "05_kume_paylari")
print(pay.round(3)); print("PSI (ay 0–5 ortalamasına göre):", {k: round(v, 3) for k, v in psi_ay.items()})

# %% [markdown]
# ## 2. Uyum: silhouette ve merkeze uzaklık

# %%
uz = mod["km"].transform(P).min(axis=1)
uyum = []
for m in range(8):
    i = np.flatnonzero(ay == m)
    s, sd = silhouette_ort(P[i], et[i], n=8000, tekrar=3)
    uyum.append({"ay": m, "silhouette": s, "merkeze_uzaklik": float(uz[i].mean())})
uyum = pd.DataFrame(uyum).set_index("ay")
tablo_kaydet(uyum.round(4), "05_uyum")
uyum.round(3)

# %% [markdown]
# ## 3. Her ay sıfırdan kurulsa?
#
# Her ayın verisiyle hattın **tamamı** (ön işleme, PCA, K-Means) yeniden kurulur. Sekiz çözümün hepsi aynı 40 bin
# başvuruya uygulanır; ARI matrisi hangi ayların aynı kümeleri bulduğunu gösterir.

# %%
olc_i = np.concatenate([rng.choice(np.flatnonzero(ay == m), 5_000, replace=False) for m in range(8)])
D_olc = d.iloc[olc_i]
L = {}
with sure("aylık yeniden kurma"):
    for m in range(8):
        i = np.flatnonzero(ay == m)
        i = rng.choice(i, min(60_000, len(i)), replace=False)
        on = KumeOnIsleyici(secim).fit(d.iloc[i])
        pc = PCA(Q, random_state=C.SEED).fit(on.transform(d.iloc[i]).to_numpy())
        k = KMeans(3, n_init=10, random_state=C.SEED).fit(pc.transform(on.transform(d.iloc[i]).to_numpy()))
        L[m] = k.predict(pc.transform(on.transform(D_olc).to_numpy()).astype(k.cluster_centers_.dtype))
    son = np.flatnonzero(M["test"])
    i = rng.choice(son, 100_000, replace=False)
    on = KumeOnIsleyici(secim).fit(d.iloc[i])
    pc = PCA(Q, random_state=C.SEED).fit(on.transform(d.iloc[i]).to_numpy())
    Zi = pc.transform(on.transform(d.iloc[i]).to_numpy())
    k = KMeans(3, n_init=10, random_state=C.SEED).fit(Zi)
    ari_gelecek = adjusted_rand_score(et[i], k.labels_)
mat = pd.DataFrame([[adjusted_rand_score(L[a], L[b]) for b in range(8)] for a in range(8)])
donuk = pd.Series({m: adjusted_rand_score(et[olc_i], L[m]) for m in range(8)}, name="donuk_model_ile_ARI")
tablo_kaydet(mat.round(3), "05_ari_matrisi")
tablo_kaydet(donuk.to_frame().round(3), "05_donuk_ari")
ust = mat.to_numpy()[np.triu_indices(8, 1)]
print(mat.round(2)); print("donuk modelle:", donuk.round(2).to_dict()); print("ay 6–7 sıfırdan vs donuk model ARI:", round(ari_gelecek, 3))
print("aylar arası ARI ort/min:", ust.mean().round(3), ust.min().round(3))

fig, axs = plt.subplots(1, 2, figsize=(12, 4))
for j, a in enumerate(AD):
    axs[0].plot(pay.index, pay[a], marker="o", color=RENK[j], label=a)
axs[0].axvspan(5.5, 7.4, color="#f0efec", zorder=0)
axs[0].set_ylim(0, 0.6)
axs[0].yaxis.set_major_formatter(YUZDE_EKSEN)
axs[0].set_title("Kümenin aydaki payı (gri: kurulumda görülmeyen aylar)")
axs[0].legend(ncol=3, fontsize=8)
im = axs[1].imshow(mat, cmap=SIRALI, vmin=0, vmax=1)
for i in range(8):
    for j in range(8):
        axs[1].text(j, i, sayi(mat.iloc[i, j], 2), ha="center", va="center", fontsize=7.5,
                    color="white" if mat.iloc[i, j] > 0.6 else "black")
axs[1].set_title("Aylar arası küme benzerliği (ARI)")
axs[1].grid(False)
fig.tight_layout()
kaydet(fig, "05_zaman")

# %% [markdown]
# ## 4. Etiket açılınca: sahtecilik sıralaması her ay aynı mı?

# %%
y = ham[C.TARGET].to_numpy()
oran = pd.DataFrame({a: [y[(ay == m) & (et == j)].mean() for m in range(8)] for j, a in enumerate(AD)})
oran["genel"] = [y[ay == m].mean() for m in range(8)]
oran["kat"] = oran[AD].max(axis=1) / oran[AD].min(axis=1)
sira_ayni = int((oran[AD].idxmax(axis=1) == AD[0]).sum())
sahte_pay = [float(y[(ay == m) & (et == 0)].sum() / y[ay == m].sum()) for m in range(8)]
tablo_kaydet(oran.round(5), "05_aylik_sahte_orani")
print(oran.round(4)); print("En riskli küme her ay aynı mı:", sira_ayni, "/ 8", "| sahtelerin payı:", np.round(sahte_pay, 2))
tam_sira = int(sum(list(np.argsort(-oran.loc[m, AD].to_numpy())) == list(np.argsort(-oran.loc[0, AD].to_numpy())) for m in range(8)))

fig, ax = plt.subplots(figsize=(7.5, 3.6))
for j, a in enumerate(AD):
    ax.plot(oran.index, oran[a], marker="o", color=RENK[j], label=a)
ax.yaxis.set_major_formatter(YUZDE_EKSEN1)
ax.set_ylim(0, None)
ax.axvspan(5.5, 7.4, color="#f0efec", zorder=0)
ax.set_title("Kümelerde aylık sahte başvuru oranı")
ax.legend(ncol=3, fontsize=8)
fig.tight_layout()
kaydet(fig, "05_aylik_sahte")

# %%
sonuc_yaz("k05_zaman", {
    "pay": pay.reset_index(names="ay").to_dict(orient="records"), "psi": psi_ay, "uyum": uyum.reset_index().to_dict(orient="records"),
    "ari_matris": mat.to_numpy().tolist(), "ari_ort": float(ust.mean()), "ari_min": float(ust.min()),
    "donuk_ari": donuk.to_dict(), "ari_gelecek_sifirdan": float(ari_gelecek),
    "oran": oran.reset_index(names="ay").to_dict(orient="records"), "en_riskli_ayni": sira_ayni, "tam_sira_ayni": tam_sira,
    "sahte_pay": sahte_pay,
})
print("05 tamam")
