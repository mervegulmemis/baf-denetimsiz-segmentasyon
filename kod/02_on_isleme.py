# %% [markdown]
# # 02 · Veri ön işleme — kümeleme için, etikete bakmadan (Cours 3)
#
# **Soru:** Ham veriyi kümelemenin işleyebileceği bir temsile dönüştürürken hangi seçenekleri denedik ve
# etiket olmadan nasıl karar verdik?
#
# Denetimli bir projede seçenekler "hangisi sahteyi daha iyi yakalıyor" diye karşılaştırılır. Burada etiket
# yok; kararlar yalnızca **verinin kendisine** bakarak verilir:
#
# | Ders konusu | Etiketsiz karar ölçütü |
# |---|---|
# | Eksik veri doldurma | bilinen hücreleri sakla, doldur, hatayı ölç (sakla–tahmin et); kümeler değişiyor mu (ARI) |
# | Aykırı değer | silinirse kaç başvuru gider; kırpma |
# | Dönüştürme / normalizasyon | çarpıklık; uzaklığın kaçı tek sütundan geliyor |
# | Ayrıklaştırma, kodlama | dönüşümle düzelmeyen sütun → 0/1; kategoriler → one-hot |
# | Özellik seçimi | sabit sütun, zamana kayma (PSI), eksik oranı, tekrar (ρ), korunan özellik |
#
# Öğrenilen her parametre (medyan, kırpma, dönüşüm, özellik hunisi) **ay 0–5** verisinden gelir. Yalnızca betimsel sayılar
# (eksik oranı ve mekanizması, satır silme ve IQR payı) bütün aylardan verilir; hiçbirine model uydurulmaz.

# %%
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, KNNImputer
from sklearn.linear_model import BayesianRidge, LogisticRegression
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, roc_auc_score
from sklearn.preprocessing import PowerTransformer, StandardScaler

from baf import config as C
from baf.data import load_raw, split_masks
from baf.kumeleme import (GECIKME, KumeOnIsleyici, cramers_v, eta2, ozellik_hunisi, paralel_analiz, secim_yaz)
from baf.plots import GRI, MAVI, TURUNCU, METIN2, YUZDE_EKSEN, kaydet, sayi, yuzde
from baf.preprocess import Kirpici, temizle
from baf.utils import sonuc_yaz, sure, tablo_kaydet

warnings.filterwarnings("ignore", category=FutureWarning)
pd.set_option("display.width", 160)
ham = load_raw()
d = temizle(ham).drop(columns=[C.TARGET])          # etiket bu not defterinde yok
M = split_masks(ham)
tr = d[M["egitim_tam"]]
orn = tr.sample(min(100_000, len(tr)), random_state=C.SEED)
print("kümeleri kurma verisi (ay 0–5):", len(tr), "| deney örneklemi:", len(orn))

# %% [markdown]
# ## 1. Temizleme
#
# * Altı sütunda eksiklik **-1 veya negatif** → `NaN` + eksiklik göstergesi (`..._eksik`).
# * **Gürültü:** `velocity_6h` negatif olamaz → 44 kayıt 0'a çekilir.
# * **Bilgi taşımayan sütun:** `device_fraud_count` hep 0 → çıkarılır.

# %%
temiz = pd.DataFrame({"ham_negatif": [(ham[c] < 0).sum() for c in C.SENTINEL],
                      "temiz_NaN": [d[c].isna().sum() for c in C.SENTINEL]}, index=C.SENTINEL)
print("velocity_6h < 0 (ham):", int((ham.velocity_6h < 0).sum()), "→", int((d.velocity_6h < 0).sum()))
temiz

# %% [markdown]
# ## 2. Eksik verinin mekanizması
#
# * **MCAR sınaması:** Eksiklik rastgeleyse diğer sütunlarla ilişkisiz olmalı. Eksiklik göstergesi × konut
#   durumu tablosunda ki-kare testi ve Cramér's V.
# * **MAR göstergesi:** Eksikliği *diğer gözlenen sütunlardan* tahmin edebiliyor muyuz? Tahmin edilen şey
#   sahtecilik değil, "bu hücre boş mu" bilgisidir.
# * **MNAR** doğrudan sınanamaz.

# %%
mek, o2 = [], d.sample(150_000, random_state=C.SEED)
diger = [c for c in C.NUMERIC + C.BINARY if c not in C.SENTINEL]
Xo = StandardScaler().fit_transform(pd.get_dummies(o2[diger + C.CATEGORICAL], columns=C.CATEGORICAL, dtype=float))
for c in C.SENTINEL:
    m = o2[f"{c}_eksik"].to_numpy()
    if m.mean() < 0.001:
        continue
    chi, p, _, _ = stats.chi2_contingency(pd.crosstab(m, o2["housing_status"].astype(str)))
    lr = LogisticRegression(max_iter=1000).fit(Xo[:100_000], m[:100_000])
    mek.append({"degisken": c, "eksik_orani": d[f"{c}_eksik"].mean(), "ki_kare_konut": chi, "p": p,
                "cramers_v_konut": cramers_v(m, o2["housing_status"].astype(str)),
                "eksikligi_tahmin_AUC": roc_auc_score(m[100_000:], lr.predict_proba(Xo[100_000:])[:, 1])})
mek = pd.DataFrame(mek).set_index("degisken")
tablo_kaydet(mek, "02_eksik_mekanizma")
mek.round(4)

# %% [markdown]
# ## 3. Özellik seçimi: gerekçeli huni (32 sütun → 22 özellik)
#
# Kurallar `baf/kumeleme.py` içinde; hiçbiri etikete bakmaz.

# %%
with sure("özellik hunisi"):
    secim, elenen = ozellik_hunisi(tr)
secim_yaz(secim)
tablo_kaydet(elenen, "02_elenen_ozellikler")
n_ozellik = sum(len(v) for v in secim.values())
on = KumeOnIsleyici(secim).fit(tr)
X_ornek = on.transform(orn)
print(n_ozellik, "özellik →", X_ornek.shape[1], "sütun (one-hot sonrası)")
print({k: len(v) for k, v in secim.items()})
elenen

# %% [markdown]
# ## 4. Eksik veriyi nasıl doldurduk? (Cours 3'ün beş yöntemi, etiketsiz sınama)
#
# **Sakla–tahmin et:** kümelemeye giren üç eksikli sütunda bilinen hücrelerin %10'u gizlenir, her yöntem
# doldurur, gerçek değerle farkın mutlak ortalaması (sütunun standart sapmasına bölünmüş) ölçülür.
# **Duyarlılık:** her yöntemle kümeler yeniden kurulur; seçilen yöntemin kümeleriyle ARI karşılaştırılır.

# %%
tam = d[C.SENTINEL].notna().all(axis=1)
satir_sil = {"kalan_satir_orani": float(tam.mean())}
giren = [c for c in secim["sayisal"] if c in C.SENTINEL]
k20 = orn.sample(20_000, random_state=C.SEED)
num = secim["sayisal"]
rng = np.random.default_rng(C.SEED)
maske = pd.DataFrame(rng.random((len(k20), len(giren))) < 0.10, columns=giren, index=k20.index) & k20[giren].notna()
gizli = k20[num].astype(float).copy()
for c in giren:
    gizli.loc[maske[c], c] = np.nan
olcek = StandardScaler().fit(gizli)


def doldur(yontem, X):
    if yontem == "Genel sabit (-1)":
        return X.fillna(-1.0)
    if yontem == "Ortalama":
        return X.fillna(X.mean())
    if yontem == "Medyan":
        return X.fillna(X.median())
    Z = olcek.transform(X)
    imp = KNNImputer(n_neighbors=10) if yontem.startswith("k-en") else \
        IterativeImputer(estimator=BayesianRidge(), max_iter=5, random_state=C.SEED)
    return pd.DataFrame(olcek.inverse_transform(imp.fit_transform(Z)), columns=X.columns, index=X.index)


def kumele(X_sayisal, taban_df):
    """Doldurulmuş sayısal sütunlarla hattın tamamı: ön işleme → PCA (5) → K-Means (3)."""
    e = taban_df.copy()
    e[num] = X_sayisal
    V = KumeOnIsleyici(secim).fit_transform(e).to_numpy()
    return KMeans(3, n_init=10, random_state=C.SEED).fit_predict(PCA(5, random_state=C.SEED).fit_transform(V))


yontemler = ["Genel sabit (-1)", "Ortalama", "Medyan", "k-en yakın komşu (k=10)", "Algoritmik (IterativeImputer)"]
taban_etiket = kumele(doldur("Medyan", k20[num].astype(float)), k20)
dol = []
with sure("doldurma karşılaştırması"):
    for y_ in yontemler:
        D = doldur(y_, gizli)
        hata = {c: float((D.loc[maske[c], c] - k20.loc[maske[c], c]).abs().mean() / k20[c].std()) for c in giren}
        et = kumele(doldur(y_, k20[num].astype(float)), k20)
        dol.append({"yontem": y_, **{f"hata_{c}": v for c, v in hata.items()}, "hata_ort": np.mean(list(hata.values())),
                    "hata_hesap_yasi_ay": float((D.loc[maske["bank_months_count"], "bank_months_count"]
                                                 - k20.loc[maske["bank_months_count"], "bank_months_count"]).abs().mean()),
                    "ARI_medyana_gore": adjusted_rand_score(taban_etiket, et)})
dol = pd.DataFrame(dol).set_index("yontem")
tablo_kaydet(dol, "02_doldurma")
print("Satır silme: kalan satır", yuzde(satir_sil["kalan_satir_orani"]))
dol.round(3)

# %% [markdown]
# ## 5. Aykırı değerler
#
# **IQR kuralı** (1,5·IQR) ve **z-skoru** (|z| > 3). Soru: aykırı satırları silersek verinin ne kadarı gider?

# %%
ayk, herhangi = [], np.zeros(len(tr), bool)
for c in num:
    v = tr[c]
    q1, q3 = v.quantile([0.25, 0.75])
    m = ((v < q1 - 1.5 * (q3 - q1)) | (v > q3 + 1.5 * (q3 - q1))).to_numpy()
    herhangi |= m
    ayk.append({"degisken": c, "IQR_aykiri_orani": m.mean(), "z3_aykiri_orani": (((v - v.mean()) / v.std()).abs() > 3).mean()})
ayk = pd.DataFrame(ayk).set_index("degisken").sort_values("IQR_aykiri_orani", ascending=False)
herhangi_tum = np.zeros(len(d), bool)   # modele girmeyenler dahil 18 sayısal sütunun tamamı
for c in C.NUMERIC:
    q1, q3 = d[c].quantile([0.25, 0.75])
    if q3 > q1:
        herhangi_tum |= ((d[c] < q1 - 1.5 * (q3 - q1)) | (d[c] > q3 + 1.5 * (q3 - q1))).to_numpy()
aykiri = {"en_az_bir_IQR_satir_kumeleme": float(herhangi.mean()), "en_az_bir_IQR_satir_18": float(herhangi_tum.mean())}
tablo_kaydet(ayk, "02_aykiri")
print(aykiri)
ayk.round(4)

# %% [markdown]
# ## 6. Ölçekleme: uzaklık kimin?
#
# K-Means Öklid uzaklığıyla çalışır. Ölçeklenmemiş veride iki başvuru arasındaki ortalama kare uzaklık,
# sütun varyanslarının toplamının iki katıdır; yani her sütunun payı = varyansının toplam içindeki payı.

# %%
ham_mat = KumeOnIsleyici(secim, donusum="ham").fit_transform(orn)
pay_ham = (ham_mat.var() / ham_mat.var().sum()).sort_values(ascending=False)
pay_z = (X_ornek.var() / X_ornek.var().sum()).sort_values(ascending=False)
tablo_kaydet(pd.DataFrame({"ham": pay_ham, "donusmus": pay_z}), "02_uzaklik_payi")
print("Ham:", pay_ham.head(3).round(4).to_dict())
print("Dönüşüm sonrası:", pay_z.head(3).round(4).to_dict())

# %% [markdown]
# ## 7. Çarpıklık: log(1+x) mi, Yeo–Johnson mu?

# %%
Xk = pd.DataFrame(Kirpici().fit_transform(orn[num + secim["ayrik"]].fillna(orn[num + secim["ayrik"]].median())),
                  columns=num + secim["ayrik"])
lg = Xk.copy()
for c in lg:
    if c in C.LOG_COLS:
        lg[c] = np.log1p(lg[c].clip(lower=0))
yj = pd.DataFrame(PowerTransformer().fit_transform(Xk), columns=Xk.columns)
car = pd.DataFrame({"ham": orn[Xk.columns].skew(), "kirpilmis": Xk.skew(), "log": lg.skew(), "yeo_johnson": yj.skew()})
tablo_kaydet(car, "02_carpiklik")
car_ort = car.drop(index=secim["ayrik"]).abs().mean()
print("Ortalama |çarpıklık| (10 sayısal):", car_ort.round(2).to_dict())
fig, axs = plt.subplots(1, 3, figsize=(13, 3.8), gridspec_kw={"width_ratios": [1.15, 1, 1]})
u = pay_ham.head(4)
axs[0].barh([C.tr(c) for c in u.index][::-1], u.values[::-1], color=MAVI, height=0.6)
for i, v in enumerate(u.values[::-1]):
    axs[0].text(v, i, " " + yuzde(v, 1), va="center", fontsize=9)
axs[0].set_xlim(0, 0.85)
axs[0].xaxis.set_major_formatter(YUZDE_EKSEN)
axs[0].set_title("Ölçeksiz uzaklığın kaynağı")
for ax, X_, b in ((axs[1], Xk["session_length_in_minutes"], "Oturum süresi: ham (kırpılmış)"),
                  (axs[2], yj["session_length_in_minutes"], "Oturum süresi: Yeo–Johnson + z")):
    ax.hist(X_, bins=50, color=MAVI)
    ax.set_yticks([])
    ax.grid(False)
    ax.set_title(f"{b}\nçarpıklık {sayi(X_.skew(), 2)}")
fig.tight_layout()
kaydet(fig, "02_olcek_carpiklik")
print("days_since_request:", car.loc["days_since_request"].round(2).to_dict(), "→ 0/1'e ayrıklaştırıldı")
car.round(2)

# %% [markdown]
# ## 8. İki tuzak: ilk modeller neyi öğrendi?
#
# Aynı hat (PCA 5 bileşen, K-Means 3 küme, 100 bin başvuru) iki "naif" özellik setiyle kurulur:
#
# * **Zaman tuzağı:** başvuru hızı sütunları (`velocity_*`) eklenince kümeler başvuranı mı, takvimi mi öğreniyor?
# * **Tekrar tuzağı:** `payment_type` eksiklik göstergelerinin kopyası; ikisi birlikte girerse ne oluyor?

# %%
def dene(secim_, X=None):
    X = KumeOnIsleyici(secim_).fit_transform(orn) if X is None else X
    Z = PCA(5, random_state=C.SEED).fit_transform(X.to_numpy())
    et = KMeans(3, n_init=10, random_state=C.SEED).fit_predict(Z)
    return X, et


S = lambda **k: {**secim, **k}
VEL = ["velocity_6h", "velocity_24h", "velocity_4w"]
X0, e0 = dene(secim)
Xv, ev = dene(S(sayisal=secim["sayisal"] + VEL))
Xp, ep = dene(S(kategorik=secim["kategorik"] + ["payment_type"]))


def ay_paylari(e):
    return pd.crosstab(orn[C.TIME].to_numpy(), e, normalize="index")


def en_buyuk_ay_kaymasi(e):
    p = ay_paylari(e)
    return float((p.max() - p.min()).max())


odeme = orn["payment_type"].astype(str)
tuzak = {
    "zaman": {"V_ay_once": cramers_v(ev, orn[C.TIME]), "V_ay_sonra": cramers_v(e0, orn[C.TIME]),
              "pay_kaymasi_once": en_buyuk_ay_kaymasi(ev), "pay_kaymasi_sonra": en_buyuk_ay_kaymasi(e0),
              "eta2_once": eta2(Xv, ev).sort_values(ascending=False).head(4).to_dict()},
    "tekrar": {"V_odeme_once": cramers_v(ep, odeme), "V_odeme_sonra": cramers_v(e0, odeme),
               "eta2_once": eta2(Xp, ep).sort_values(ascending=False).head(4).to_dict()},
    "secilen": {"eta2": eta2(X0, e0).sort_values(ascending=False).head(6).to_dict(), "paylar": np.sort(np.bincount(e0) / len(e0)).tolist()},
}
ay_paylari(ev).to_csv(C.TAB / "02_tuzak_ay_once.csv")
ay_paylari(e0).to_csv(C.TAB / "02_tuzak_ay_sonra.csv")
for k, v in tuzak.items():
    print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})

# %%
fig, axs = plt.subplots(1, 2, figsize=(11, 3.4), sharey=True)
for ax, e, b in ((axs[0], ev, "Hız sütunlarıyla"), (axs[1], e0, "Hız sütunları çıkınca")):
    p = ay_paylari(e)
    for j, r in zip(p.columns, (MAVI, TURUNCU, GRI)):
        ax.plot(p.index, p[j], marker="o", color=r)
    ax.set_title(b)
    ax.set_xlabel("Ay")
    ax.yaxis.set_major_formatter(YUZDE_EKSEN)
axs[0].set_ylabel("Kümenin o aydaki payı")
fig.tight_layout()
kaydet(fig, "02_zaman_tuzagi")

# %%
sonuc_yaz("k02_on_isleme", {
    "secim": secim, "n_ozellik": n_ozellik, "n_sutun": X_ornek.shape[1],
    "elenen": elenen.reset_index().to_dict(orient="records"),
    "mekanizma": mek.reset_index().to_dict(orient="records"), "satir_silme": satir_sil,
    "doldurma": dol.reset_index().to_dict(orient="records"),
    "aykiri": aykiri, "aykiri_tablo": ayk.reset_index().to_dict(orient="records"),
    "uzaklik_payi_ham": pay_ham.head(5).to_dict(), "uzaklik_payi_donusmus": pay_z.head(5).to_dict(),
    "carpiklik": car.reset_index(names="sutun").to_dict(orient="records"), "carpiklik_ort": car_ort.to_dict(),
    "tuzak": tuzak,
})
print("02 tamam")
