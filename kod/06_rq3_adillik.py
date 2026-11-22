# %% [markdown]
# # 06 · RQ3: Kümeler yaş gruplarına adil mi?
#
# Yaş kümelemeye **girmedi** (korunan özellik). Üç soru:
#
# 1. Yaş yine de kümelerde iz bırakıyor mu (vekil özellikler)?
# 2. Banka "Yüksek limitli" kümeye ek doğrulama uygularsa, **dürüst** başvuranlar yaşa göre eşit mi etkilenir?
#    (FPR: meşru başvuranın o kümeye düşme oranı; FPR oranı = küçük/büyük; %80 kuralı ≥ 0,80)
# 3. Yaşı kümelemeye eklesek ne olurdu? Yaşın vekilini çıkarsak ne olur? Yaşa göre hedefli çözüm var mı?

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
from baf.data import age_group, load_raw, split_masks
from baf.kumeleme import KumeOnIsleyici, cramers_v, secim_oku
from baf.plots import GRI, METIN2, YUZDE_EKSEN, kaydet, sayi, yuzde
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
te, tr = M["test"], M["egitim_tam"]
yas = ham.customer_age.to_numpy()
grup = age_group(yas)
G = ["Genç (<50)", "Yaşlı (50+)"]
y = ham[C.TARGET].to_numpy()
rng = np.random.default_rng(C.SEED)

# %% [markdown]
# ## 1. Yaş kümelerde iz bırakıyor mu?

# %%
yas_kume = pd.crosstab(grup[te], et[te], normalize="index")
yas_kume.columns = AD
V_yas = cramers_v(et[te], grup[te])
V_onluk = cramers_v(et[te], yas[te])
ortalama_yas = {a: float(yas[te][et[te] == j].mean()) for j, a in enumerate(AD)}
tablo_kaydet(yas_kume.round(4), "06_yas_kume")
print(yas_kume.round(3)); print("Cramér's V (grup):", round(V_yas, 3), "| (onluk):", round(V_onluk, 3), "| ortalama yaş:", {k: round(v, 1) for k, v in ortalama_yas.items()})

# %% [markdown]
# ## 2. "Yüksek limitli kümeye ek doğrulama" politikası kimi etkiler?

# %%
def politika(isaret, mask=te):
    """isaret: ek doğrulamaya giden başvurular. Yaş gruplarına göre FPR, yakalama (TPR) ve FPR oranı."""
    r = []
    for g in G:
        m = mask & (grup == g)
        r.append({"grup": g, "FPR": isaret[m & (y == 0)].mean(), "TPR": isaret[m & (y == 1)].mean(),
                  "isaretlenen": isaret[m].mean(), "sahte_orani": y[m].mean()})
    r = pd.DataFrame(r).set_index("grup")
    return r, float(r.FPR.min() / r.FPR.max()), float(isaret[mask & (y == 1)].mean()), float(isaret[mask].mean())


yuksek = et == 0
gm, fpr_or, tpr_gen, isa_gen = politika(yuksek)
b = []
idx_te = np.flatnonzero(te)
for t in range(300):
    i = np.random.default_rng(t).choice(idx_te, len(idx_te))
    f = [yuksek[i][(grup[i] == g) & (y[i] == 0)].mean() for g in G]
    b.append(min(f) / max(f))
ga = [float(np.quantile(b, .025)), float(np.quantile(b, .975))]
onluk = pd.DataFrame({"FPR": [yuksek[te & (yas == a) & (y == 0)].mean() for a in range(10, 100, 10)],
                      "n": [int((te & (yas == a)).sum()) for a in range(10, 100, 10)]}, index=range(10, 100, 10))
tablo_kaydet(gm.round(4), "06_politika_yuksek_limitli")
tablo_kaydet(onluk.round(4), "06_onluk_fpr")
print(gm.round(3)); print("FPR oranı:", round(fpr_or, 3), ga, "| yakalama:", round(tpr_gen, 3), "| işaretlenen:", round(isa_gen, 3)); print(onluk.round(3).T)

# %% [markdown]
# ## 3. Seçenekler
#
# * **Yaş eklense:** yaş kümelemeye girerse kümeler ve FPR oranı nasıl değişir?
# * **Vekil çıksa:** yaşla en ilişkili girdi (`date_of_birth_distinct_emails_4w`, Spearman −0,44) çıkarılırsa?
# * **Gruba özel sınır:** her yaş grubunda aynı oranda başvuru, "Yüksek limitli" merkezine yakınlığa göre seçilir.

# %%
tr_i = rng.choice(np.flatnonzero(tr), 200_000, replace=False)


def yeniden(sec):
    """Hattı başka özellik setiyle kurar; kümeler yine limite göre adlandırılır. Döner: tüm veri etiketi (0 = Yüksek limitli)."""
    on = KumeOnIsleyici(sec).fit(d.iloc[tr_i])
    Xt = on.transform(d.iloc[tr_i])
    pc = PCA(Q, random_state=C.SEED).fit(Xt.to_numpy())
    Zt = pc.transform(Xt.to_numpy())
    k = KMeans(3, n_init=10, random_state=C.SEED).fit(Zt)
    lim = Xt["proposed_credit_limit"].to_numpy()
    yk = int(np.argmax([lim[k.labels_ == j].mean() for j in range(3)]))
    te_i = np.flatnonzero(te)
    l = k.predict(pc.transform(on.transform(d.iloc[te_i]).to_numpy()).astype(k.cluster_centers_.dtype))
    out = np.zeros(len(d), bool)
    out[te_i] = l == yk
    return out, l


sec_say = secim["sayisal"]
rs = [{"secenek": "Seçilen (yaş yok)", "FPR_orani": fpr_or, "FPR_genc": gm.FPR[G[0]], "FPR_yasli": gm.FPR[G[1]],
       "yakalama": tpr_gen, "isaretlenen": isa_gen, "V_yas": V_yas, "ARI": 1.0}]
with sure("seçenekler"):
    for ad, sec in (("Yaş kümelemeye eklense", {**secim, "sayisal": sec_say + ["customer_age"]}),
                    ("Yaşın vekili çıksa", {**secim, "sayisal": [c for c in sec_say if c != "date_of_birth_distinct_emails_4w"]})):
        isa, l = yeniden(sec)
        t, fo, tp, ig = politika(isa)
        rs.append({"secenek": ad, "FPR_orani": fo, "FPR_genc": t.FPR[G[0]], "FPR_yasli": t.FPR[G[1]], "yakalama": tp,
                   "isaretlenen": ig, "V_yas": cramers_v(l, grup[te]), "ARI": adjusted_rand_score(et[te], l)})
# gruba özel sınır: merkeze yakınlık skoru, her grupta aynı işaretlenme oranı
m_y = mod["km"].cluster_centers_[[k for k, v in mod["harita"].items() if v == 0][0]]
diger = [k for k, v in mod["harita"].items() if v != 0]
uz = mod["km"].transform(P)
skor = uz[:, diger].min(axis=1) - uz[:, [k for k, v in mod["harita"].items() if v == 0][0]]   # >0: Yüksek limitli kümede
hedef = float(yuksek[tr].mean())                        # işaretlenme oranı ay 0–5'ten
sinir = {g: float(np.quantile(skor[tr & (grup == g)], 1 - hedef)) for g in G}
ozel = skor > np.where(grup == G[0], sinir[G[0]], sinir[G[1]])
t, fo, tp, ig = politika(ozel)
rs.append({"secenek": "Gruba özel sınır", "FPR_orani": fo, "FPR_genc": t.FPR[G[0]], "FPR_yasli": t.FPR[G[1]], "yakalama": tp,
           "isaretlenen": ig, "V_yas": np.nan, "ARI": np.nan})
rs = pd.DataFrame(rs).set_index("secenek")
tablo_kaydet(rs.round(4), "06_secenekler")
rs.round(3)

# %%
fig, axs = plt.subplots(1, 2, figsize=(12, 3.8))
on_ = onluk[onluk.n >= 1000]                       # 80 ve 90 yaşta başvuru çok az (284 ve 16)
axs[0].bar(on_.index, on_.FPR, width=6.5, color=[METIN2 if a >= C.AGE_CUT else GRI for a in on_.index])
for a_, v_ in on_.FPR.items():
    axs[0].text(a_, v_, yuzde(v_, 0), ha="center", va="bottom", fontsize=9)
axs[0].yaxis.set_major_formatter(YUZDE_EKSEN)
axs[0].set_title("Dürüst başvuranın Yüksek limitli kümeye düşme oranı")
axs[0].set_xlabel("Yaş (onluk)")
axs[1].barh(rs.index[::-1], rs.FPR_orani[::-1], color=METIN2, height=0.55)
for i, v in enumerate(rs.FPR_orani[::-1]):
    axs[1].text(v, i, " " + sayi(v, 2), va="center", fontsize=9)
axs[1].set_xlim(0, 1.12)
axs[1].axvline(0.8, color="black", lw=1, ls="--")
axs[1].set_title("FPR oranı (kesikli: %80 kuralı)")
fig.tight_layout()
kaydet(fig, "06_adillik")

# %%
sonuc_yaz("k06_adillik", {
    "yas_kume": yas_kume.reset_index(names="grup").to_dict(orient="records"), "V_grup": V_yas, "V_onluk": V_onluk,
    "ortalama_yas": ortalama_yas, "politika": gm.reset_index().to_dict(orient="records"), "fpr_orani": fpr_or, "fpr_orani_ga": ga,
    "yakalama": tpr_gen, "isaretlenen": isa_gen, "onluk": onluk.reset_index(names="yas").to_dict(orient="records"),
    "secenekler": rs.reset_index().to_dict(orient="records"),
})
print("06 tamam")
