# %% [markdown]
# # 01 · Veriyi tanıma ve tanımlayıcı analiz
#
# **Soru:** Veri setinde ne var, kayıtlar neye benziyor?
#
# Proje **denetimsiz** kurulmuştur: `fraud_bool` etiketi bu not defterinde ve 02–03'te **hiçbir kararda
# kullanılmaz**; yalnızca veri setinin boyutunu tanıtmak için toplam sayısı verilir. Etiket 04'te, kümeler
# kurulduktan sonra, dış doğrulama için açılır.
#
# İçerik: öznitelik sözlüğü, aylık hacim, merkezi eğilim/yayılım, dağılımlar, kategori düzeyleri, eksik
# değerler, korelasyon ve veri kalitesi.

# %%
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from baf import config as C
from baf.data import load_raw
from baf.plots import MAVI, TURUNCU, IKI_YONLU, METIN2, YUZDE_EKSEN, BINLIK_EKSEN, kaydet, sayi, yuzde
from baf.utils import sonuc_yaz, tablo_kaydet

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 30)
df = load_raw()
y = df[C.TARGET]
print(df.shape)

# %% [markdown]
# ## 1. Genel bakış

# %%
genel = {
    "satir": len(df), "sutun": df.shape[1],
    "sayisal": len(C.NUMERIC), "ikili": len(C.BINARY), "kategorik": len(C.CATEGORICAL),
    "nan_hucre": int(df.isna().sum().sum()), "tekrar_satir": int(df.duplicated().sum()),
    "sahte_sayisi": int(y.sum()), "sahte_orani": float(y.mean()),
    "bellek_mb": float(df.memory_usage(deep=True).sum() / 1e6),
}
genel

# %% [markdown]
# ## 2. Öznitelik sözlüğü (rapor 2.1.2)
#
# Açıklamalar veri setinin resmi veri sayfasından (datasheet, Jesus vd., 2022) çevrilmiştir.
# Ölçek sütunu Cours 2'deki sınıflamayı izler: nominal, sıralı (ordinal), ikili, aralık (interval), oran (ratio).

# %%
ACIKLAMA = {
    "fraud_bool": ("Etiket", "İkili", "Başvuru sahte mi (1) yoksa meşru mu (0); kümelemede gizli"),
    "income": ("Sayısal", "Sıralı", "Başvuranın yıllık geliri, ondalık dilim (desil) olarak"),
    "name_email_similarity": ("Sayısal", "Oran", "E-posta adresi ile başvuranın adı arasındaki benzerlik (yüksek = benzer)"),
    "prev_address_months_count": ("Sayısal", "Oran", "Önceki kayıtlı adreste geçen ay sayısı (-1 = eksik)"),
    "current_address_months_count": ("Sayısal", "Oran", "Mevcut adreste geçen ay sayısı (-1 = eksik)"),
    "customer_age": ("Sayısal", "Sıralı", "Başvuranın yaşı, onluğa yuvarlanmış"),
    "days_since_request": ("Sayısal", "Oran", "Başvurudan bu yana geçen gün"),
    "intended_balcon_amount": ("Sayısal", "Oran", "Başvuruda aktarılmak istenen başlangıç tutarı (negatif = eksik)"),
    "payment_type": ("Kategorik", "Nominal", "Kredi ödeme planı türü (anonim düzeyler)"),
    "zip_count_4w": ("Sayısal", "Oran", "Son 4 haftada aynı posta kodundan gelen başvuru sayısı"),
    "velocity_6h": ("Sayısal", "Oran", "Son 6 saatte saat başına ortalama başvuru (başvuru hızı)"),
    "velocity_24h": ("Sayısal", "Oran", "Son 24 saatte saat başına ortalama başvuru"),
    "velocity_4w": ("Sayısal", "Oran", "Son 4 haftada saat başına ortalama başvuru"),
    "bank_branch_count_8w": ("Sayısal", "Oran", "Seçilen şubeye son 8 haftada gelen başvuru sayısı"),
    "date_of_birth_distinct_emails_4w": ("Sayısal", "Oran", "Son 4 haftada aynı doğum tarihli başvurulardaki farklı e-posta sayısı"),
    "employment_status": ("Kategorik", "Nominal", "İstihdam durumu (anonim düzeyler)"),
    "credit_risk_score": ("Sayısal", "Aralık", "Bankanın iç başvuru risk skoru (negatif olabilir; gerçek sıfır yok)"),
    "email_is_free": ("İkili", "İkili", "E-posta alan adı ücretsiz (1) / ücretli (0)"),
    "housing_status": ("Kategorik", "Nominal", "Konut durumu (anonim düzeyler)"),
    "phone_home_valid": ("İkili", "İkili", "Verilen ev telefonu geçerli mi"),
    "phone_mobile_valid": ("İkili", "İkili", "Verilen cep telefonu geçerli mi"),
    "bank_months_count": ("Sayısal", "Oran", "Önceki banka hesabının yaşı, ay (-1 = eksik)"),
    "has_other_cards": ("İkili", "İkili", "Aynı bankadan başka kartı var mı"),
    "proposed_credit_limit": ("Sayısal", "Oran", "Başvurana önerilen kredi limiti"),
    "foreign_request": ("İkili", "İkili", "Başvuru bankanın ülkesi dışından mı yapıldı"),
    "source": ("Kategorik", "Nominal", "Başvuru kanalı: tarayıcı (INTERNET) / uygulama (TELEAPP)"),
    "session_length_in_minutes": ("Sayısal", "Oran", "Banka sitesindeki oturum süresi, dakika (-1 = eksik)"),
    "device_os": ("Kategorik", "Nominal", "Başvurunun yapıldığı cihazın işletim sistemi"),
    "keep_alive_session": ("İkili", "İkili", "Kullanıcının oturumu açık tutma tercihi"),
    "device_distinct_emails_8w": ("Sayısal", "Oran", "Son 8 haftada aynı cihazdan kullanılan farklı e-posta (-1 = eksik)"),
    "device_fraud_count": ("Sayısal", "Oran", "Cihazla yapılmış sahte başvuru sayısı (bu sürümde hep 0)"),
    "month": ("Zaman", "Sıralı", "Başvurunun yapıldığı ay (0-7)"),
}

satirlar = []
for c in df.columns:
    s = df[c]
    tur, olcek, acik = ACIKLAMA[c]
    eksik = float((s < 0).mean()) if c in C.SENTINEL else 0.0
    if c in C.SENTINEL:
        gecerli = s[s >= 0]
    else:
        gecerli = s
    if tur == "Kategorik":
        aralik = ", ".join(sorted(map(str, s.cat.categories)))
    else:
        aralik = f"{sayi(gecerli.min(), 2 if gecerli.dtype.kind == 'f' else 0)} – {sayi(gecerli.max(), 2 if gecerli.dtype.kind == 'f' else 0)}"
    satirlar.append({
        "sutun": c, "turkce_ad": C.tr(c), "tur": tur, "olcek": olcek, "benzersiz": s.nunique(),
        "aralik_veya_duzeyler": aralik, "eksik_orani": eksik, "aciklama": acik,
    })
sozluk = pd.DataFrame(satirlar).set_index("sutun")
tablo_kaydet(sozluk, "01_oznitelik_sozlugu")
sozluk[["turkce_ad", "tur", "olcek", "benzersiz", "aralik_veya_duzeyler", "eksik_orani"]]

# %% [markdown]
# ## 3. Zaman: aylık başvuru hacmi
#
# Kümeler ay 0–5 ile kurulur, ay 6–7 "gelecek" olarak saklanır (RQ2: kümeler zamana dayanıklı mı?).

# %%
ay = df.groupby(C.TIME).size().rename("basvuru").to_frame()
tablo_kaydet(ay, "01_aylik_hacim")
fig, ax = plt.subplots(figsize=(7.5, 3.0))
ax.bar(ay.index, ay.basvuru, color=[MAVI if m < 6 else TURUNCU for m in ay.index], width=0.62)
ax.yaxis.set_major_formatter(BINLIK_EKSEN)
ax.set_ylim(0, ay.basvuru.max() * 1.14)
ax.text(2.5, ay.basvuru.max() * 1.03, "Kümeleri kurma (ay 0–5)", ha="center", color=MAVI, fontsize=9)
ax.text(6.5, ay.basvuru.max() * 1.03, "Gelecek (ay 6–7)", ha="center", color=TURUNCU, fontsize=9)
ax.set_title("Aylık başvuru sayısı")
ax.set_xlabel("Ay")
ax.set_xticks(ay.index)
fig.tight_layout()
kaydet(fig, "01_aylik_hacim")
ay

# %% [markdown]
# ## 4. Merkezi eğilim ve yayılım (Cours 2)
#
# Eksik kodlu (-1 / negatif) değerler hesaplamadan çıkarılmıştır. Çarpıklık > 1 olan değişkenler
# 02'de log dönüşümü adayıdır.

# %%
d = df.copy()
for c in C.SENTINEL:
    d[c] = d[c].where(d[c] >= 0)
betimsel = pd.DataFrame({
    "ortalama": d[C.NUMERIC].mean(), "medyan": d[C.NUMERIC].median(), "std": d[C.NUMERIC].std(),
    "min": d[C.NUMERIC].min(), "Q1": d[C.NUMERIC].quantile(0.25), "Q3": d[C.NUMERIC].quantile(0.75),
    "max": d[C.NUMERIC].max(), "carpiklik": d[C.NUMERIC].skew(), "basiklik": d[C.NUMERIC].kurt(),
})
betimsel["IQR"] = betimsel.Q3 - betimsel.Q1
tablo_kaydet(betimsel.round(4), "01_betimsel_istatistik")
betimsel.round(3)

# %% [markdown]
# ## 5. Sayısal dağılımlar
#
# Kümelemede dikkat edilecek biçimler: sağa çarpık (bekleme süresi, oturum süresi), iki tepeli (önerilen
# limit, önceki hesap yaşı) ve neredeyse tek değerli (cihazdaki e-posta) sütunlar.

# %%
fig, axs = plt.subplots(3, 6, figsize=(15, 7.2))
for ax, c in zip(axs.flat, C.NUMERIC):
    v = d[c].dropna()
    if v.nunique() <= 15:
        vc = v.value_counts(normalize=True).sort_index()
        ax.bar(range(len(vc)), vc.values, color=MAVI, width=0.75)
        ax.set_xticks(range(0, len(vc), 2), [sayi(x, 1 if c == "income" else 0) for x in vc.index[::2]], fontsize=8)
    else:
        ax.hist(v.clip(v.quantile(0.005), v.quantile(0.995)), bins=40, color=MAVI)
    ax.set_title(C.tr(c), fontsize=9)
    ax.set_yticks([])
    ax.grid(False)
fig.suptitle("Sayısal özniteliklerin dağılımı (etiketsiz)", x=0.01, ha="left", fontweight="bold")
fig.tight_layout()
kaydet(fig, "01_sayisal_dagilim")

# %% [markdown]
# ## 6. Kategorik ve ikili öznitelikler: düzey payları

# %%
kat = C.CATEGORICAL + C.BINARY
fig, axs = plt.subplots(3, 4, figsize=(13, 7.6))
duzey = []
for ax, c in zip(axs.flat, kat):
    g = df[c].value_counts(normalize=True)
    g.index = g.index.map({0: "Hayır", 1: "Evet"}) if c in C.BINARY else g.index.astype(str)
    g = g.sort_values()
    ax.barh(g.index, g.values, color=MAVI, height=0.62)
    for i, v in enumerate(g.values):
        ax.text(v, i, " " + yuzde(v, 1), va="center", fontsize=7.5, color=METIN2)
    ax.set_xlim(0, 1.18)
    ax.xaxis.set_major_formatter(YUZDE_EKSEN)
    ax.set_title(C.tr(c), fontsize=9.5)
    duzey += [{"degisken": c, "duzey": k, "pay": v} for k, v in g.items()]
for ax in axs.flat[len(kat):]:
    ax.axis("off")
fig.suptitle("Düzey payları", x=0.01, ha="left", fontweight="bold")
fig.tight_layout()
kaydet(fig, "01_kategorik_pay")
duzey = pd.DataFrame(duzey)
tablo_kaydet(duzey, "01_kategorik_pay")

# %% [markdown]
# ## 7. Eksik değerler
#
# Veride `NaN` yok; eksiklik **-1 (veya negatif)** ile kodlanmış.

# %%
eksik = pd.DataFrame({"eksik_orani": [(df[c] < 0).mean() for c in C.SENTINEL]}, index=C.SENTINEL)
tablo_kaydet(eksik, "01_eksik")
e = eksik.sort_values("eksik_orani")
fig, ax = plt.subplots(figsize=(7.5, 3.0))
ax.barh([C.tr(c) for c in e.index], e.eksik_orani, color=MAVI, height=0.6)
for i, v in enumerate(e.eksik_orani):
    ax.text(v, i, "  " + yuzde(v, 1 if v >= 0.001 else 2), va="center", fontsize=8.5)
ax.xaxis.set_major_formatter(YUZDE_EKSEN)
ax.set_xlim(0, 0.95)
ax.set_title("Eksik değer oranı")
fig.tight_layout()
kaydet(fig, "01_eksik")
eksik.round(4)

# %% [markdown]
# ## 8. Korelasyon (Spearman)
#
# Sıra korelasyonu: çarpık dağılımlara ve aykırı değerlere dayanıklı. Son satır (`month`) zamanla ilişkiyi
# gösterir: takvimle birlikte kayan sütunlar kümelemede "zaman tuzağı" adayıdır (02).

# %%
kor_cols = [c for c in C.NUMERIC] + C.BINARY + [C.TIME]
kor = d[kor_cols].corr(method="spearman")
tablo_kaydet(kor.round(3), "01_spearman")
fig, ax = plt.subplots(figsize=(11, 9.5))
im = ax.imshow(kor.values, cmap=IKI_YONLU, vmin=-1, vmax=1)
lab = [C.tr(c) for c in kor_cols]
ax.set_xticks(range(len(lab)), lab, rotation=90, fontsize=8)
ax.set_yticks(range(len(lab)), lab, fontsize=8)
ax.grid(False)
for i in range(len(lab)):
    for j in range(len(lab)):
        v = kor.values[i, j]
        if abs(v) >= 0.3 and i != j:
            ax.text(j, i, sayi(v, 1), ha="center", va="center", fontsize=6.5,
                    color="white" if abs(v) > 0.6 else "black")
cb = fig.colorbar(im, ax=ax, shrink=0.7)
cb.outline.set_visible(False)
ax.set_title("Spearman korelasyon matrisi (|r| ≥ 0,3 değerleri yazılı)")
fig.tight_layout()
kaydet(fig, "01_korelasyon")
kor[[C.TIME]].drop(C.TIME).sort_values(C.TIME).round(3)

# %% [markdown]
# ## 9. Veri kalitesi — altı boyut (Cours 3)

# %%
kalite = pd.DataFrame([
    ("Doğruluk (accuracy)", "Veri sentetik (gerçek verinin GAN tabanlı kopyası); bireysel kayıtlar gerçek kişi değil, "
     "dağılımlar gerçeği temsil eder. velocity_6h'de fiziksel olarak imkânsız negatif değer: "
     f"{int((df.velocity_6h < 0).sum())} kayıt."),
    ("Tamlık (completeness)", "NaN yok; ancak 6 sütunda eksiklik -1/negatif ile kodlu. En yüksek: önceki adres "
     f"{yuzde((df.prev_address_months_count < 0).mean())}, başlangıç tutarı {yuzde((df.intended_balcon_amount < 0).mean())}."),
    ("Tutarlılık (consistency)", f"Tekrarlanan satır: {int(df.duplicated().sum())}. Yaş 10 olan {sayi((df.customer_age == 10).sum(), 0)} "
     "başvuru (onluğa yuvarlama nedeniyle 10–14 yaş) iş kuralı açısından şüpheli ama veride tutulur."),
    ("Güncellik (timeliness)", "8 aylık dönem; ay değişkeni zaman sırası verir. Hız (velocity) değişkenleri aya güçlü "
     "bağlı (velocity_4w ile ay arasında Spearman ≈ -0,85) → kümeler takvimi öğrenebilir (02, zaman tuzağı)."),
    ("Bütünlük (integrity)", "Tek tablo, kimlik sütunu yok; tablolar arası ilişki sorunu yok."),
    ("Biçime uygunluk (conformity)", "Kategorik düzeyler anonim kodlu (AA–AE, BA–BG, CA–CG); tüm değerler veri sözlüğündeki "
     "aralıklarda. device_fraud_count bu sürümde sabit (hep 0) → bilgi taşımaz, çıkarılır."),
], columns=["boyut", "bulgu"]).set_index("boyut")
tablo_kaydet(kalite, "01_veri_kalitesi")
kalite

# %%
sonuc_yaz("k01_tanimlayici", {
    "genel": genel,
    "aylik_hacim": ay.basvuru.to_dict(),
    "eksik": eksik.eksik_orani.to_dict(),
    "velocity6h_negatif": int((df.velocity_6h < 0).sum()),
    "spearman_ay": kor[C.TIME].drop(C.TIME).round(4).to_dict(),
})
print("01 tamam")
