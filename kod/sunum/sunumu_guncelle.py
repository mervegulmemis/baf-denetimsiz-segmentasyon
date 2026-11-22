"""Merve'nin PowerPoint'te düzenlediği sunumu denetimsiz sürüme çevirir (yerinde, metin metin).

    python3 sunum/sunum_grafikleri.py
    python3 sunum/sunumu_guncelle.py [çıktı.pptx]

Kaynak HER ZAMAN sunum/kaynak_sunum.pptx (22 Kasım'da elle düzenlenmiş son hâl); betik tekrar çalıştırılabilir.
15 slayt: korunan slaytlarda yalnızca değişen cümleler değişir; model slaytları kümeleme slaytlarıyla yeniden çizilir.
Sayılar outputs/results.json'dan gelir. Alt yazı (dipnot) yoktur; açıklamalar konuşmacı notlarındadır.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pptx_yardimci as Y  # noqa: E402
from pptx_yardimci import (CW, GR, L, MSO_SHAPE, RENK, SORUNLAR, akis, cizgi, gen_pt, hap, istatistik, kart, kutu,  # noqa: E402
                           metin, resim, rgb, tablo, ust_baslik)

ROOT = Path(__file__).resolve().parents[1]
KAYNAK = ROOT / "sunum" / "kaynak_sunum.pptx"
CIKTI = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sunum" / "uretilen_sunum.pptx"
R = json.loads((ROOT / "outputs" / "results.json").read_text())
K1, K2, K3, K4, K5, K6 = (R[k] for k in ("k01_tanimlayici", "k02_on_isleme", "k03_kumeleme", "k04_profiller", "k05_zaman", "k06_adillik"))
DENETIMLI5 = R["03_modelleme"]["is_etkisi"]["recall_at_5pct_alert"]   # önceki (etiketli) sürümün ölçümü
RENK["yesil"] = "2F9E8F"
KUME_RENK = ["tur", "mavi", "yesil"]


def s(x, nd=2):
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


def y(x, nd=0):
    return "%" + s(100 * x, nd)


# ------------------------------------------------------------------ sayılar
dol = {r["yontem"]: r for r in K2["doldurma"]}
tz, tt = K2["tuzak"]["zaman"], K2["tuzak"]["tekrar"]
ks = pd.DataFrame(K3["k_secimi"]).set_index("k")
alg = pd.DataFrame(K3["algoritmalar"]).set_index("algoritma")
sag = K3["saglamlik"]
prof = pd.DataFrame(K4["profil"]).set_index("degisken")
gel = pd.DataFrame(K4["sahte_gelecek"]).set_index("kume")
dis = K4["dis_dogrulama"]
an = pd.DataFrame(K4["anomali"]).set_index("yontem")
en = an.iloc[0]                               # ilk %5'te en çok yakalayan etiketsiz skor
sec = pd.DataFrame(K6["secenekler"]).set_index("secenek")
bag = pd.DataFrame(K4["bagimlilik"]).set_index("deneme")
AD = ["Yüksek limitli", "Yeni adresli", "Yerleşik"]
kar = {r["sutun"]: r for r in K2["carpiklik"]}


# ------------------------------------------------------------------ yardımcılar
def bosalt(sl):
    for sh in list(sl.shapes):
        sh._element.getparent().remove(sh._element)
    for rid, rel in list(sl.part.rels.items()):
        if rel.reltype.endswith("/image"):
            sl.part.drop_rel(rid)


def yaz(sl, eski, yeni):
    """Slayttaki metni biçimi bozmadan değiştirir: paragrafın tamamı `eski` ise (kalın parçalar dahil)."""
    for sh in sl.shapes:
        tfs = [sh.text_frame] if sh.has_text_frame else \
            [c.text_frame for r in sh.table.rows for c in r.cells] if sh.has_table else []
        for tf in tfs:
            for p in tf.paragraphs:
                if "".join(r.text for r in p.runs) == eski:
                    paragraf(p, yeni)
                    return sh
    raise ValueError(f"metin bulunamadı: {eski!r}")


def paragraf(p, yeni):
    """Paragrafı **kalın** işaretli yeni metinle yazar; ilk normal ve ilk kalın parçanın biçimi kopyalanır."""
    runs = list(p.runs)
    normal = next((r for r in runs if not r.font.bold), runs[0])._r
    kalin = next((r for r in runs if r.font.bold), None)
    n0, k0 = copy.deepcopy(normal), copy.deepcopy(kalin._r) if kalin is not None else None
    for r in runs:
        r._r.getparent().remove(r._r)
    son = p._p.find(Y.qn("a:endParaRPr"))
    tek_bicim = k0 is None or normal is (kalin._r if kalin is not None else None)
    for parca, b, _ in Y._parcalar(yeni):
        el = copy.deepcopy(k0 if (b and k0 is not None) else n0)
        el.find(Y.qn("a:t")).text = parca
        if b and k0 is None:
            el.get_or_add_rPr().set("b", "1")
        (son.addprevious(el) if son is not None else p._p.append(el))


def not_yaz(sl, metin_):
    ns = sl.notes_slide
    if ns.notes_text_frame is None:
        ornek = next(x for x in prs.slides if x.has_notes_slide and x.notes_slide.notes_text_frame is not None)
        for sh in ornek.notes_slide.placeholders:
            if sh.placeholder_format.type == 2 or "BODY" in str(sh.placeholder_format.type):
                ns.shapes._spTree.append(copy.deepcopy(sh._element))
                break
    ns.notes_text_frame.text = metin_


def yeniden(sl, no, etiket, baslik):
    bosalt(sl)
    sl._no = no
    return ust_baslik(sl, etiket, baslik)


def bul(sl, ad):
    return next(sh for sh in sl.shapes if sh.name == ad)


prs = Presentation(str(KAYNAK))
eski = list(prs.slides)
assert len(eski) == 19
E = {i + 1: sl for i, sl in enumerate(eski)}
for i, sl in E.items():
    sl._no = i

# ================================================================== 1 · Kapak
sl = E[1]
yaz(sl, "Sahte hesabı kapıda yakalamak", "Etiket olmadan sahte hesabı aramak")
yaz(sl, "Online hesap açılışında sahte başvuru tespiti:", "Online hesap başvurularının denetimsiz segmentasyonu:")
yaz(sl, "özellikler, zamansal kayma ve yaş adilliği", "PCA, kümeleme, zaman kararlılığı ve yaş adilliği")
not_yaz(sl, "(15 sn) Bir bankada hesap açmak artık beş dakikalık bir online form. Bu kolaylık dolandırıcılar için de geçerli. "
            "Bugün, sahte başvuruların etiketi hiç yokken yalnızca başvuruların kendisine bakarak ne öğrenebileceğimizi anlatacağım: "
            "denetimsiz öğrenme, yani PCA ve kümeleme.")

# ================================================================== 2 · Neden bu proje
sl = E[2]
yaz(sl, "Amaç", "Neden etiketsiz?")
kutu14 = bul(sl, "TextBox 15")
paragraf(kutu14.text_frame.paragraphs[0],
         "Sahte olduğu çoğu zaman **sonradan** anlaşılıyor; yeni bir yöntemin hiç etiketi yok. Etiketi beklemeden benzer başvuruları "
         "**grupla**, riskin nerede yoğunlaştığını gör.")
hap(sl, L, 4.62, "İş sorusu")
metin(sl, L, 5.02, 3.9, 1.25, "Hiç etiket yokken başvuruları gruplayıp **riskin nerede yoğunlaştığını** görebilir miyiz?", 15, "lac", aralik=1.2)
for i, (a, b) in enumerate([("RQ1", "Başvurular hangi profillere ayrılıyor, sahtecilik hangisinde yoğun?"),
                            ("RQ2", "Eski aylarda bulunan kümeler yeni aylarda da geçerli mi?"),
                            ("RQ3", "Kümeler 50 yaş altı ve üstü başvuranlara eşit davranıyor mu?")]):
    kart(sl, L + 4.25, 4.62 + i * 0.68, CW - 4.25, 0.56)
    metin(sl, L + 4.45, 4.62 + i * 0.68, CW - 4.6, 0.56, f"^^{a}^^   {b}", 14, "lac", dikey="m")
not_yaz(sl, "(1 dk) Dijital bankalarda hesap açılışı tamamen online. Dolandırıcılar çalıntı ya da uydurma kimliklerle hesap açıp "
            "bunları kredi limitini boşaltmak, para katırı olarak kullanmak ya da kara para aklamak için kullanıyor. Veride her 90 "
            "başvurudan biri sahte; hepsini insan gözüyle incelemek imkânsız. Bir başvurunun sahte olduğu çoğu zaman sonradan "
            "anlaşılıyor, yeni bir yöntemin ise başlangıçta hiç etiketi yok. Bu yüzden projeyi denetimsiz kurdum: etiketi saklıyorum, "
            "benzer başvuruları grupluyorum ve ancak en sonda sahteciliğin nerede yoğunlaştığına bakıyorum. Üç araştırma sorum var: "
            "başvurular hangi profillere ayrılıyor ve sahtecilik hangisinde yoğun, kümeler zamana dayanıklı mı, yaş gruplarına eşit mi "
            "davranıyor. Yol beş adım: tanı, temizle ve doldur, dönüştür ve seç, kümele, yorumla.")

# ================================================================== 4 · Excel görünümü
sl = E[4]
# Merve bu slaydın başlığını kaldırmıştı; çıkarılan "ham veri" slaydının başlığı (veri boyutu) buraya taşınır
sl.shapes._spTree.append(copy.deepcopy(next(sh for sh in E[3].shapes if sh.has_text_frame and sh.text_frame.text.startswith("8 ayda"))._element))
for eski_m, yeni_m in (("fraud_bool: hedef", "fraud_bool: gizli etiket"),
                       ("month: yalnızca eğitim/test ayrımı", "month: yalnızca zaman sınaması")):
    yaz(sl, eski_m, yeni_m)
haplar = [sh for sh in sl.shapes if sh.name.startswith("Rounded Rectangle")]
yazilar = {(sh.left, sh.top): sh for sh in sl.shapes if sh.name.startswith("TextBox") and sh.width < Inches(4) and sh.top < Inches(2.2) and sh.top > Inches(1.5)}
x0 = haplar[0].left
for h_ in haplar:
    t_ = yazilar[(h_.left, h_.top)]
    w_ = Inches(gen_pt(t_.text_frame.text, 10.5, True) / 72 + 0.28)
    h_.left = t_.left = x0
    h_.width = t_.width = w_
    x0 += w_ + Inches(0.12)
not_yaz(sl, "(45 sn) Veri NeurIPS 2022'de yayımlanan Bank Account Fraud seti; gerçek bir bankanın başvurularından gürültü eklenip üretici bir ağla "
            "(CTGAN) üretilmiş sentetik veri. Bir milyon başvuru, sekiz ay, 30 özellik artı ay ve etiket. Gördüğünüz Base.csv'nin ham hâli: ilk üç "
            "başvuru ve dosyadaki ilk iki sahte başvuru, 32 sütunun tamamı. Turuncu başlıktaki fraud_bool etiketimiz; onu kümelemeden sakladım. "
            "Boyalı hücrelere dikkat: boş hücre yok, eksik değerler -1 ya da negatif sayıyla yazılmış. Gri olan device_fraud_count hep sıfır. Mavi "
            "olan month yalnızca zamana dayanıklılığı sınamak için kullanıldı. Kaynak: Kaggle, sgpjesus/bank-account-fraud-dataset-neurips-2022.")

# ================================================================== 5 · Özellik hunisi
sl = E[5]
y0 = yeniden(sl, 4, "Veri · kümelemeye giren özellikler", "32 sütundan 22 özellik; her elemenin gerekçesi var")
akis(sl, L, y0 - 0.05, CW, 0.56, [
    ("Base.csv\n32 sütun", "kart", "lac"), ("Etiket ve ay\ngizlendi  −2", "hap", "lac"), ("Neredeyse sabit\n−4", "hap", "lac"),
    ("Zamana kayan hız\n−3", "hap", "lac"), ("Tekrar eden ve yaş\n−2", "hap", "lac"), ("21 + 1 gösterge\n= 22 özellik", "lac", "kart")],
     ok_gen=0.26, boyut=10.5)
AILE = [
    ("Kimlik ve iletişim", "mavi", ["E-posta–isim benzerliği", "Ücretsiz e-posta", "Ev telefonu geçerli", "Cep telefonu geçerli"], []),
    ("Konut ve adres", "yesil", ["Konut durumu", "Mevcut adreste süre", "önceki adres eksik mi?"], ["Önceki adreste süre"]),
    ("Finansal profil", "tur", ["Gelir", "Kredi risk skoru", "Önerilen limit", "Önceki hesap yaşı", "hesap yaşı eksik mi?",
                                "Başka kartı var", "tutar eksik mi?", "İstihdam durumu"], ["Başlangıç tutarı", "Ödeme planı"]),
    ("Cihaz ve oturum", "mor", ["Cihaz işletim sistemi", "Oturumu açık tut", "Oturum süresi"],
     ["Kanal", "Cihazdaki e-posta", "Yurt dışından", "Cihaz sahtecilik sayısı"]),
    ("Başvuru hızı ve yoğunluğu", "lac", ["Posta kodunda başvuru", "Şubede başvuru", "Aynı doğum tarihli e-posta", "Başvuru ≥ 1 gün bekledi"],
     ["Hız 6 sa", "Hız 24 sa", "Hız 4 hf"]),
    ("Yaş", "gri", [], ["Yaş (onluk)"]),
]
assert sum(len(a[2]) for a in AILE) == K2["n_ozellik"] == 22
hx = L
for yazi, dolgu, renk in (("koyu: kümelemeye girdi", "lac", "kart"), ("açık: elendi", "hap", "gri")):
    hx += hap(sl, hx, y0 + 0.66, yazi, 10, dolgu, renk) + 0.12
ky = y0 + 1.02
kh = (6.85 - ky - 0.16) / 2
gen = [[2.95, 3.35, 4.73], [4.4, 4.75, 1.88]]
for ri, satir in enumerate((AILE[:3], AILE[3:])):
    x = L
    for ai, (ad, renk, giren, cikan) in enumerate(satir):
        kw, yy = gen[ri][ai], ky + ri * (kh + 0.16)
        kart(sl, x, yy, kw, kh)
        metin(sl, x + 0.18, yy + 0.1, kw - 1.0, 0.3, ad, 12.5, renk, kalin=True)
        metin(sl, x + kw - 0.95, yy + 0.11, 0.77, 0.28, f"{len(giren)} / {len(giren) + len(cikan)}", 10.5, "gri", hiza="r")
        cx, cy = x + 0.18, yy + 0.47
        for yazi, koyu in [(a, True) for a in giren] + [(a, False) for a in cikan]:
            bw = gen_pt(yazi, 10, koyu) / 72 + 0.24
            if cx + bw > x + kw - 0.12:
                cx, cy = x + 0.18, cy + 0.315
            kutu(sl, cx, cy, bw, 0.255, dolgu="lac" if koyu else "hap", cizgi=None, yaricap=0.13)
            metin(sl, cx, cy, bw, 0.255, yazi, 10, "kart" if koyu else "gri", kalin=koyu, hiza="c", dikey="m", denetle=False)
            cx += bw + 0.07
        if cy + 0.255 > yy + kh - 0.04:
            SORUNLAR.append(f"slayt 4: '{ad}' kartına etiketler sığmıyor")
        x += kw + 0.25
el = {r["sutun"]: r for r in K2["elenen"]}
not_yaz(sl, "(55 sn) Hangi sütunların kümelemeye gireceğine etikete bakmadan, kurallarla karar verdim. Etiket ve ay gizlendi. Dört sütun neredeyse "
            "sabit: değerlerinin yüzde 95'inden fazlası aynı. Üç başvuru hızı sütunu aydan aya o kadar kayıyor ki (PSI 0,25'in üstünde, en yükseği "
            f"{s(float(el['velocity_4w']['deger']), 1)}) kümeler takvimi öğrenirdi; birazdan göstereceğim. Ödeme planı, eksiklik göstergelerinin kopyası "
            f"(korelasyon {s(float(el['payment_type']['deger']))}). Yaş korunan özellik; kümelemeye girmedi, yalnızca adillik analizinde kullandım. Önceki "
            "adres süresi ve başlangıç tutarının yüzde 70'ten fazlası eksik olduğu için değerleri değil, 'eksik mi?' göstergeleri kaldı. Sonuç: 21 sütun "
            "artı bir gösterge, 22 özellik; one-hot kodlamayla 34 sütun. Sağ üstteki sayılar: giren / toplam.")

kalan = K2["satir_silme"]["kalan_satir_orani"]
iqr = K2["aykiri"]["en_az_bir_IQR_satir_18"]

# ================================================================== 8 · Eksik veri (eski 9) — başlık Merve'nin
sl = E[9]
sl._no = 5
for sh in list(sl.shapes):
    if sh.has_table:
        sh._element.getparent().remove(sh._element)
for sh in sl.shapes:
    if sh.has_text_frame:
        t_ = sh.text_frame.text
        if t_.startswith("eksiklik × sahtecilik"):
            paragraf(sh.text_frame.paragraphs[0], "eksiklik × konut durumu ki-kare testi **p\u00a0<\u00a00,001**")
        elif t_.startswith("eksikliği diğer sütunlardan"):
            paragraf(sh.text_frame.paragraphs[0], "eksikliği diğer sütunlardan tahmin: **AUC\u00a00,74–0,97**")
        elif t_ == "Eksiklik bir sinyal":
            paragraf(sh.text_frame.paragraphs[0], "Eksiklik bir bilgi")
        elif t_.startswith("önceki adresi boş"):
            paragraf(sh.text_frame.paragraphs[0], "hesap ya da adres geçmişi olmayanı ayırır: **gösterge sütunu** eklendi")
D = lambda a, k="hata_ort": s(dol[a][k])
tablo(sl, L, 1.9 + 1.3, CW, [0.26, 0.38, 0.19, 0.17], [
    ["Dersteki yöntem (Cours 3)", "Bu veride", "Doldurma hatası", "Kümeler (ARI)"],
    ["1 · Satırı yok say", f"verinin yalnızca {y(kalan, 1)}'i kalır", "–", "uygulanamaz"],
    ["2 · Elle doldur", "1 milyon satırda mümkün değil", "–", "–"],
    ["3 · Genel sabit", "-1 kodunu olduğu gibi bırak", D("Genel sabit (-1)"), D("Genel sabit (-1)", "ARI_medyana_gore")],
    ["4 · Merkezi eğilim", "ortalama", D("Ortalama"), D("Ortalama", "ARI_medyana_gore")],
    ["5 · Algoritmik tahmin", "k-en yakın komşu / IterativeImputer",
     f"{D('k-en yakın komşu (k=10)')} / {D('Algoritmik (IterativeImputer)')}",
     f"{D('k-en yakın komşu (k=10)', 'ARI_medyana_gore')} / {D('Algoritmik (IterativeImputer)', 'ARI_medyana_gore')}"],
    ["Seçilen", "medyan + \"eksik mi?\" göstergesi", D("Medyan"), "referans"],
], boyut=12.5, satir_h=0.4, vurgu=6, hiza=["l", "l", "r", "r"])
not_yaz(sl, "(1 dk) Önce eksikliğin mekanizmasına baktım. Eksik olma durumu konut durumuyla ilişkili, p küçüktür 0,001; yani tamamen rastgele, MCAR değil. "
            "Eksikliği diğer sütunlardan 0,74 ile 0,97 arası AUC'yle tahmin edebiliyoruz; bu MAR ile uyumlu. Tahmin edilen sahtecilik değil, hücrenin boş "
            "olup olmadığı. Sonra dersin beş yöntemini etikete bakmadan sınadım: bilinen hücrelerin yüzde 10'unu gizledim, her yöntemle doldurdum, gerçek "
            "değerle farkını ölçtüm; hata standart sapma cinsinden. En küçük hata medyanda: "
            f"{D('Medyan')}. Son sütun, yöntem değişince kümeler aynı kalıyor mu: ortalama ve tahmin yöntemlerinde neredeyse aynı, ama -1 kodunu bırakırsak "
            f"kümeler bambaşka (ARI {D('Genel sabit (-1)', 'ARI_medyana_gore')}); çünkü -1 sahte bir uzaklık yaratıyor.")

# ================================================================== 9 · Dönüştürme (eski 10) — başlık Merve'nin isteğiyle boş
sl = E[10]
sl._no = 6
for sh in list(sl.shapes):
    if sh.has_table:
        sh._element.getparent().remove(sh._element)
ch, cy_ = K2["carpiklik_ort"]["ham"], K2["carpiklik_ort"]["yeo_johnson"]
pay1 = list(K2["uzaklik_payi_ham"].values())[0]
tablo(sl, L, 2.61, CW, [0.22, 0.47, 0.31], [
    ["Adım", "Ne yaptık", "Sonuç"],
    ["Veri kalitesi", "-1 eksik kodu, 44 imkânsız negatif hız, sabit sütun", "NaN ve tekrar yok"],
    ["Gürültü, aykırı değer", "IQR ve z-skoru; silmek yerine uçları kırpma", f"silinse verinin {y(iqr)}'sı gider"],
    ["Ölçekleme", "z-skoru: K-Means Öklid uzaklığı kullanır", f"ölçeksiz: uzaklığın {y(pay1)}'u tek sütun"],
    ["Çarpıklık", "Yeo–Johnson (log(1+x) ile karşılaştırıldı)", f"ortalama |çarpıklık| {s(ch)} → {s(cy_)}"],
    ["Ayrıklaştırma, kodlama", "bekleme süresi → 0/1; kategoriler one-hot", "22 özellik → 34 sütun"],
    ["Örnekleme", "60 bin örneklem ile 795 bin tam veri", f"kümeler çok benzer (ARI {s(sag['60 bin başvuruyla kurulsa (795 bin yerine)'])})"],
    ["Özellik seçimi", "sabit sütun, PSI, eksik oranı, tekrar, korunan özellik", "32 sütun → 22 özellik"],
    ["Boyut indirgeme", "PCA: scree grafiği ve paralel analiz", f"34 sütun → {K3['Q']} bileşen"],
], boyut=12, satir_h=0.38)
not_yaz(sl, "(1 dk) Diğer ön işleme adımları da kümelemeye göre seçildi. Temizlerken veriyi silmemeye dikkat ettim: aykırı satırları silsek "
            f"başvuruların yüzde {s(100 * iqr, 0)}'sı giderdi; bunun yerine en uç yüzde yarımları kırptım. Ölçekleme en kritik olan: ölçeklemeden, iki başvuru arasındaki uzaklığın yüzde "
            f"{s(100 * pay1, 0)}'u tek bir sütundan, posta kodundaki başvuru sayısından gelirdi. Çarpık sütunlarda log ile Yeo–Johnson'ı karşılaştırdım; "
            f"ortalama çarpıklık {s(ch)}'ten {s(cy_)}'ya indi. Bekleme süresi hiçbir dönüşümle düzelmediği için 0/1'e ayrıklaştırdım. Kategoriler one-hot. "
            "795 bin başvurunun tamamıyla 60 binlik örneklem neredeyse aynı kümeleri veriyor; bu yüzden silhouette gibi pahalı ölçümleri örneklemde yaptım. "
            "Veri tek tablo olduğu için bütünleştirme gerekmedi.")

# ================================================================== 10 · İki tuzak (eski 7 yeniden)
sl = E[7]
y0 = yeniden(sl, 7, "Verinin sakladıkları · iki tuzak", "İlk modeller başvuranı değil, takvimi ve tekrarı öğrendi")
resim(sl, GR / "g_tuzak.png", L, y0, 7.55, 3.75)
x2, w2 = L + 7.8, CW - 7.8
for i, (pil, sayi_, govde) in enumerate([
    ("Zaman tuzağı", f"{s(tz['V_ay_once'])} → {s(tz['V_ay_sonra'])}", "küme × ay ilişkisi (Cramér's V). Hız sütunları aydan aya kayıyor; çıkınca "
                                                                      "kümeler takvim olmaktan çıktı."),
    ("Tekrar tuzağı", f"{s(tt['V_odeme_once'])} → {s(tt['V_odeme_sonra'])}", "küme × ödeme planı. Ödeme planı eksiklik göstergelerinin kopyası (ρ = 0,91); "
                                                                            "aynı bilgi iki kez sayılıyordu."),
]):
    yy = y0 + i * 2.0
    kart(sl, x2, yy, w2, 1.85)
    hap(sl, x2 + 0.2, yy + 0.17, pil)
    metin(sl, x2 + 0.2, yy + 0.5, w2 - 0.4, 0.5, sayi_, 26, "tur", kalin=True, aralik=1.0)
    metin(sl, x2 + 0.2, yy + 1.0, w2 - 0.4, 0.8, govde, 12, "lac", aralik=1.15)
not_yaz(sl, "(55 sn) Kümelemede en büyük tehlike, algoritmanın sizin istemediğiniz bir şeyi öğrenmesi. İki tuzağa düştüm. Birincisi zaman: bankadaki genel "
            "başvuru hızını gösteren üç sütun aydan aya kayıyor. Onlar varken bir kümenin payı ay 0'da yüzde 69, ay 5'te yüzde 4; yani küme başvuranı "
            f"değil ayı temsil ediyor. Küme ile ay arasındaki ilişki {s(tz['V_ay_once'])}'den {s(tz['V_ay_sonra'])}'e indi. İkincisi tekrar: ödeme planı, "
            f"eksiklik göstergeleriyle neredeyse aynı bilgi; ikisi birlikte girince kümeler ödeme planına göre ayrılıyordu: {s(tt['V_odeme_once'])}'dan "
            f"{s(tt['V_odeme_sonra'])}'ye indi.")

# ================================================================== 11 · PCA
sl = E[11]
y0 = yeniden(sl, 8, "Boyut indirgeme · PCA", f"PCA: 34 sütundan {K3['Q']} bileşen; her biri bir hikâye anlatıyor")
resim(sl, GR / "g_pca.png", L, y0, CW, 4.45)
not_yaz(sl, f"(1 dk) 34 sütunu PCA ile {K3['Q']} bileşene indirdim; varyansın yüzde {s(100 * K3['aciklanan_varyans'], 0)}'ini taşıyorlar. Kaç bileşen sorusuna derste "
            "gördüğümüz scree grafiğiyle baktım ama dirseği gözle seçmek yerine paralel analiz kullandım: sütunları karıştırıp ilişkisiz veri ürettim; gerçek "
            "özdeğeri bu yapısız verininkinden büyük olan bileşenleri tuttum. Yüzde 80 varyans kuralı 12 bileşen isterdi ama altıncı bileşenin "
            "özdeğeri karıştırılmış verininkinin altına iniyor; kural orada durur. Sağda bileşenlerin anlamı: PC1 kredi ekseni, önerilen limit ve risk skoru; PC2 adres geçmişi; PC3 şube ve gelir; PC4 aynı doğum "
            "tarihli e-posta ve posta kodu yoğunluğu, yani tekrar izi; PC5 oturum süresi. Kümeleme bu beş bileşende yapıldı.")

# ================================================================== 12 · k seçimi
sl = E[12]
y0 = yeniden(sl, 9, "Kaç küme?", "k = 3: yapısız veriden ayrışıyor ve bootstrap'ta kararlı")
resim(sl, GR / "g_k.png", L, y0, CW, 3.5)
sw = (CW - 0.6) / 3
for i, (a, b, r_) in enumerate([
    (f"{s(ks.silhouette[3])} / {s(ks.bos_silhouette[3])}", "silhouette, veri / karıştırılmış veri: yapı zayıf ama gerçek", "lac"),
    (f"{s(ks.ARI_ort[3])} → {s(ks.ARI_ort[4])}", "kararlılık (ARI) k = 3'ten 4'e: dördüncü küme kararsız", "tur"),
    (f"η² {s(K3['eta_k2']['proposed_credit_limit'])}", "k = 2 neden değil? Esasen kredi limitini ikiye bölüyor", "lac")]):
    istatistik(sl, L + i * (sw + 0.3), y0 + 3.72, sw, a, b, r_, 26, "tur" if r_ == "tur" else "lac")
not_yaz(sl, "(1 dk 10 sn) Küme sayısını tek ölçüte bırakmadım. Solda dirsek: yumuşak, tek başına karar verdirmiyor. Ortada silhouette. Burada bir uyarı var: yapısız bir "
            "bulutu bile kümelere bölerseniz silhouette pozitif çıkar. Bu yüzden gri çizgiyi ekledim: sütunları karıştırılmış, yapısız veri. Lacivert ile gri "
            f"arasındaki fark gerçek yapının payı. k eşittir 3'te {s(ks.silhouette[3])}'ye karşı {s(ks.bos_silhouette[3])}. Sağda kararlılık: veriyi 20 kez "
            f"yeniden örnekleyip kümeleri baştan kurdum. k = 3'te ARI {s(ks.ARI_ort[3])}, k = 4'te {s(ks.ARI_ort[4])}'e düşüyor. k = 2'nin silhouette'i daha "
            f"yüksek, bunu saklamıyorum; ama o çözüm esasen önerilen kredi limitini ikiye bölüyor, limitteki varyansın yüzde "
            f"{s(100 * K3['eta_k2']['proposed_credit_limit'], 0)}'ini açıklıyor. Bu yüzden ikinci en yüksek silhouette'li ve kararlı olan k = 3'ü seçtim.")

# ================================================================== 13 · Algoritmalar
sl = E[13]
y0 = yeniden(sl, 10, "Hangi algoritma?", "Beş algoritma denedik: kararlı üç kümeyi K-Means veriyor")
resim(sl, GR / "g_silhouette.png", L, y0, CW, 3.6)
rob = [sag[k_] for k_ in ("PCA 4 bileşen", "PCA 6 bileşen", "PCA 12 bileşen", "PCA'sız (34 sütun)")]
for i, (a, b, r_) in enumerate([
    (f"{s(alg.kararlilik_ARI['K-Means'])}", f"K-Means kararlılığı; Gauss karışımı {s(alg.kararlilik_ARI['Gauss karışımı'])}, Ward {s(alg.kararlilik_ARI['Ward (hiyerarşik)'])}", "tur"),
    ("0 küme", "HDBSCAN: aralarında boşluk olan kümeler yok, veri tek bir yoğun bulut", "lac"),
    (f"{s(min(rob))}–{s(max(rob))}", "PCA boyutu değişse ya da hiç kullanılmasa da çok benzer kümeler (ARI)", "lac")]):
    istatistik(sl, L + i * (sw + 0.3), y0 + 3.82, sw, a, b, r_, 26, "tur" if r_ == "tur" else "lac")
not_yaz(sl, "(1 dk) Silhouette haritası: her yatay şerit bir başvuru, sağa ne kadar uzunsa kendi kümesine o kadar iyi oturuyor; kesikli çizgi ortalama. Başlıktaki sayı "
            f"ortalama silhouette. K-Means {s(alg.silhouette['K-Means'])}, Gauss karışımı {s(alg.silhouette['Gauss karışımı'])}, Ward {s(alg.silhouette['Ward (hiyerarşik)'])}. "
            f"Kararlılıkta fark daha açık: K-Means {s(alg.kararlilik_ARI['K-Means'])}, Ward {s(alg.kararlilik_ARI['Ward (hiyerarşik)'])}. DBSCAN tek büyük küme ve "
            f"yüzde {s(100 * alg.gurultu['DBSCAN'], 0)} gürültü buldu, HDBSCAN hiç küme bulamadı. Bu önemli bir bilgi: veride aralarında boşluk olan adacıklar yok, "
            "sürekli bir bulut var. Kümelerimiz bu bulutun bölgeleri; sınırları yumuşak. Seçimlere dayanıklılığı da ölçtüm: PCA boyutunu değiştirmek ya da hiç PCA "
            f"kullanmamak kümeleri neredeyse değiştirmiyor. Dürüst olmak gerekirse dönüşüm seçimi daha etkili: log ile ARI {s(sag['log(1+x) dönüşümü'])}, "
            f"ölçeksiz {s(sag['Ölçeksiz'])}.")

# ================================================================== 11 · RQ1 profiller ve kural
sl = E[14]
y0 = yeniden(sl, 11, "RQ1 · Başvurular hangi gruplara ayrılıyor", f"Etiketsiz üç profil; üç soruluk kural {y(K4['agac']['gelecek'])} isabetle ayırıyor")
ust_h = 3.3
resim(sl, GR / "g_kumeler.png", L, y0, 5.15, ust_h, pay=0.12)
resim(sl, GR / "g_isi.png", L + 5.35, y0, CW - 5.35, ust_h, pay=0.12)
P_ = lambda d_, i: prof.loc[d_, AD[i]]
kurallar = ["limit > 350 ve (adres ≥ 34 ay ya da risk skoru > 142)", "kalanlar: adreste yaklaşık 3 yıldan kısa", "limit ≤ 350 ve adres > 37 ay"]
kw = (CW - 0.4) / 3
for i, a in enumerate(AD):
    x = L + i * (kw + 0.2)
    yy = y0 + ust_h + 0.18
    kart(sl, x, yy, kw, 1.12)
    kutu(sl, x + 0.2, yy + 0.2, 0.16, 0.16, dolgu=KUME_RENK[i], cizgi=None, sekil=MSO_SHAPE.OVAL)
    metin(sl, x + 0.46, yy + 0.12, kw - 0.6, 0.32, f"**{a}** · {y(K4['paylar'][a])}", 14, "lac")
    metin(sl, x + 0.2, yy + 0.5, kw - 0.4, 0.58, kurallar[i], 12.5, "lac", aralik=1.15)
not_yaz(sl, "(1 dk 20 sn) Üç profil çıktı; adlarını etiket değil, profilleri verdi. Solda beş boyutun ilk ikisi: yatayda kredi, dikeyde adres geçmişi. Sağda ısı haritası: "
            "sıfır tüm başvuruların ortalaması, eta kare değişkenin kümelerle açıklanan payı. Yüksek limitli: bankanın önerdiği limit medyanı "
            f"{s(P_('proposed_credit_limit', 0), 0)}, diğerlerinde {s(P_('proposed_credit_limit', 1), 0)}; risk skoru {s(P_('credit_risk_score', 0), 0)}. Yeni adresli: şu anki adresinde yalnızca "
            f"{s(P_('current_address_months_count', 1), 0)} aydır oturuyor, önceki adresi çoğunlukla kayıtlı. Yerleşik: adreste {s(P_('current_address_months_count', 2), 0)} aydır, limiti düşük. "
            "Bir başvuruyu o kümeye sokan ne? Küme numarasını tahmin eden bir karar ağacı kurdum; sahtecilik etiketi yok. Üç soru yetiyor: limit 350'nin üstünde mi, risk skoru ne, adreste "
            f"kaç aydır. Hiç görülmemiş aylarda yüzde {s(100 * K4['agac']['gelecek'], 0)} doğru; en büyük kümeyi söylemek yüzde {s(100 * K4['agac']['taban'], 0)}. 22 özelliğin tamamıyla rastgele orman "
            f"yüzde {s(100 * K4['agac']['rf_gelecek'], 0)}. Yani banka bu segmentleri kara kutu olmadan uygulayabilir. Sınırların yumuşak olduğu da görülüyor.")

# ================================================================== 12 · Etiket açılıyor
yeni16 = E[15]
y0 = yeniden(yeni16, 12, "Ana sonuç · etiket açılıyor", f"En riskli kümede sahtecilik, en güvenlinin {s(dis['kat_en_yuksek_en_dusuk'], 1)} katı")
kart(yeni16, L, y0, 4.1, 4.4)
hap(yeni16, L + 0.25, y0 + 0.25, "ay 6–7 · 205.011 başvuru · hiç görülmedi")
metin(yeni16, L + 0.25, y0 + 0.68, 3.6, 1.35, y(gel.sahte_payi[AD[0]]), 80, "tur", kalin=True, aralik=1.0)
metin(yeni16, L + 0.25, y0 + 2.05, 3.6, 0.7, f"sahte başvuru, başvuruların {y(gel.pay[AD[0]])}'sını tutan **Yüksek limitli** kümede.", 14, "lac", aralik=1.2)
istatistik(yeni16, L + 0.25, y0 + 2.95, 1.68, f"{s(dis['kat_en_yuksek_en_dusuk'], 1)}×", f"en riskli / en güvenli\n(%95 GA {s(dis['kat_ga'][0], 1)}–{s(dis['kat_ga'][1], 1)})", "lac", 22)
istatistik(yeni16, L + 2.17, y0 + 2.95, 1.68, f"{s(bag.kat['Risk skoru olmadan'], 1)}×", "bankanın risk skoru\nçıkarılsa da", "lac", 22)
resim(yeni16, GR / "g_etiket.png", L + 4.35, y0, CW - 4.35, 4.4)
not_yaz(yeni16, "(1 dk 20 sn) Ve şimdi etiketi ilk kez açıyorum. Kümeler ay 0–5 ile kuruldu; bu sonuçlar hiç görülmemiş ay 6 ve 7'den. Sahtecilik kümelere eşit dağılmıyor: Yüksek limitli "
                f"kümede başvuruların yüzde {s(100 * gel.oran[AD[0]])}'i, Yeni adreslide yüzde {s(100 * gel.oran[AD[1]])}'i sahte; arada {s(dis['kat_en_yuksek_en_dusuk'], 1)} kat var, "
                f"güven aralığı {s(dis['kat_ga'][0], 1)} ile {s(dis['kat_ga'][1], 1)} arası. Başvuruların yüzde {s(100 * gel.pay[AD[0]], 0)}'sını tutan bu küme sahtelerin yüzde "
                f"{s(100 * gel.sahte_payi[AD[0]], 0)}'ünü barındırıyor; dolandırıcı büyük olasılıkla yüksek limitin peşinde. Haklı bir soru: bu küme zaten bankanın kendi risk skoru değil mi? "
                f"Skoru çıkarıp her şeyi yeniden kurdum: fark yine {s(bag.kat['Risk skoru olmadan'], 1)} kat. Limiti de çıkarırsam {s(bag.kat['İkisi de olmadan'], 1)} kata iniyor. İkinci "
                f"uyarı: kümeler sahteciliğin kendisi değil. Küme ile etiketin örtüşmesi (ARI) sıfıra yakın ({s(dis['ARI'], 3)}); Yüksek limitli kümedeki başvuruların da yüzde "
                f"{s(100 * (1 - gel.oran[AD[0]]), 0)}'si dürüst. Tek tek tespit için beş etiketsiz anomali skoru da denedim; en iyisi Isolation Forest "
                f"en şüpheli yüzde 5'te sahtelerin yüzde {s(100 * en.yakalama_ilk5, 0)}'unu buluyor, rastgelenin iki katı. Etiketli sürümde LightGBM aynı yerde yüzde {s(100 * DENETIMLI5, 0)} yakalıyordu.")

# ================================================================== 13 · RQ2
sl = E[17]
y0 = yeniden(sl, 13, "RQ2 · Zaman", "Kümeler geleceğe taşınıyor: risk sırası 8 ayda da aynı")
resim(sl, GR / "g_zaman.png", L, y0, CW, 3.75)
kat = [r["kat"] for r in K5["oran"]]
for i, (a, b, r_) in enumerate([
    (f"{K5['en_riskli_ayni']} / 8", f"ayda en riskli küme Yüksek limitli; en güvenliyle fark {s(min(kat), 1)}–{s(max(kat), 1)} kat", "tur"),
    (f"PSI {s(max(K5['psi'].values()))}", "küme paylarındaki en büyük kayma; 0,10'un altı kararlı sayılır", "lac"),
    (f"{s(K5['ari_gelecek_sifirdan'])}", "ay 6–7 sıfırdan kümelense eski kümelerle benzerlik (ARI)", "lac")]):
    istatistik(sl, L + i * (sw + 0.3), y0 + 3.95, sw, a, b, r_, 26, "tur" if r_ == "tur" else "lac")
not_yaz(sl, "(1 dk) Kümeler zamana dayanıklı mı? Solda her ayın sahtecilik oranı: sıralama hiç bozulmuyor, en riskli küme sekiz ayın sekizinde aynı; gri bölge kurulumda görülmeyen "
            f"aylar. Küme paylarının kayması PSI'ya göre en çok {s(max(K5['psi'].values()))}, yani kararlı. Sağda daha zor bir sınav: her ay her şeyi sıfırdan kurdum ve aynı kümeler "
            f"çıkıyor mu diye baktım. Aylar arası benzerlik ortalama {s(K5['ari_ort'])}, en düşük {s(K5['ari_min'])}: kusursuz değil, sınırlar aydan aya oynuyor ama ana yapı kalıyor. Ay "
            f"6–7 tek başına kümelenseydi eski kümelerle benzerliği {s(K5['ari_gelecek_sifirdan'])} olurdu. Öneri: kümeleri birkaç ayda bir yeniden kurup karşılaştırmak.")

# ================================================================== 14 · RQ3
sl = E[18]
gp = pd.DataFrame(K6["politika"]).set_index("grup")
y0 = yeniden(sl, 14, "RQ3 · Adillik", f"Yaş girmedi ama iz bıraktı: FPR oranı {s(K6['fpr_orani'])}")
resim(sl, GR / "g_yas.png", L, y0, 6.7, 4.1)
x2, w2 = L + 6.95, CW - 6.95
kart(sl, x2, y0, w2, 4.1)
hap(sl, x2 + 0.25, y0 + 0.22, "FPR oranı")
metin(sl, x2 + 0.25, y0 + 0.58, w2 - 0.5, 0.8, s(K6["fpr_orani"]), 48, "tur", kalin=True, aralik=1.0)
metin(sl, x2 + 0.25, y0 + 1.36, w2 - 0.5, 0.32, f"50 altı {y(gp.FPR['Genç (<50)'])} · 50 ve üstü {y(gp.FPR['Yaşlı (50+)'])} · %80 kuralı ≥ 0,80", 12, "gri")
tablo(sl, x2 + 0.2, y0 + 1.82, w2 - 0.4, [0.46, 0.27, 0.27], [
    ["Seçenek", "FPR oranı", "Yakalama"],
    ["Seçilen (yaş yok)", s(sec.FPR_orani["Seçilen (yaş yok)"]), y(sec.yakalama["Seçilen (yaş yok)"], 1)],
    ["Yaşın vekili çıksa", s(sec.FPR_orani["Yaşın vekili çıksa"]), y(sec.yakalama["Yaşın vekili çıksa"], 1)],
    ["Yaş eklense", s(sec.FPR_orani["Yaş kümelemeye eklense"]), y(sec.yakalama["Yaş kümelemeye eklense"], 1)],
    ["Gruba özel sınır", s(sec.FPR_orani["Gruba özel sınır"]), y(sec.yakalama["Gruba özel sınır"], 1)],
], boyut=12, satir_h=0.4, vurgu=4, hiza=["l", "r", "r"])
not_yaz(sl, "(1 dk 5 sn) Yaşı kümelemeye vermedim. Ama banka Yüksek limitli kümeye ek doğrulama uygularsa kim etkilenir? Dürüst başvuranlar arasında 50 yaş altının yüzde "
            f"{s(100 * gp.FPR['Genç (<50)'], 0)}'ü, 50 ve üstünün yüzde {s(100 * gp.FPR['Yaşlı (50+)'], 0)}'si bu kümeye düşüyor. FPR oranı {s(K6['fpr_orani'])}; yüzde 80 kuralının altında. Çünkü "
            "limit ve risk skoru yaşla birlikte hafifçe artıyor (Spearman 0,15–0,17). Çözümleri denedim: yaşın en güçlü vekilini çıkarmak işe yaramıyor, "
            f"{s(sec.FPR_orani['Yaşın vekili çıksa'])}. Yaşı eklemek oranı {s(sec.FPR_orani['Yaş kümelemeye eklense'])}'ye çıkarıyor ama kümeleri yaşa göre bölüyor (küme × yaş ilişkisi "
            f"{s(sec.V_yas['Seçilen (yaş yok)'])}'den {s(sec.V_yas['Yaş kümelemeye eklense'])}'e) ve yakalama düşüyor. En iyisi gruba özel sınır: her yaş grubunda aynı oranda başvuru, riskli "
            f"küme merkezine yakınlığa göre seçiliyor; oran {s(sec.FPR_orani['Gruba özel sınır'])}, bedeli {s(100 * (sec.yakalama['Seçilen (yaş yok)'] - sec.yakalama['Gruba özel sınır']), 1)} puan yakalama.")

# ================================================================== 15 · Öneriler
sl = E[19]
sl._no = 15
yaz(sl, "Riskli %5'i incele, eşiği her ay ayarla, adilliği ölç", "Riskli kümeye ek doğrulama koy, kümeleri ve adilliği izle")
for sh in sl.shapes:
    if not sh.has_text_frame:
        continue
    t_ = sh.text_frame.text
    if t_.startswith("Skoru en yüksek"):
        paragraf(sh.text_frame.paragraphs[0], "Yüksek limitli kümeye hafif bir ek doğrulama koy · kümeleri birkaç ayda bir yeniden kur, PSI ve ARI ile karşılaştır · "
                                              "sınırı yaş grubuna göre ayarla")
    elif t_.startswith("Kademeli doğrulama"):
        paragraf(sh.text_frame.paragraphs[0], "Kademeli doğrulama (riskli profile görüntülü kimlik kontrolü) · etiketleme önceliği: önce hangi başvurular incelensin · "
                                              "yeni ürün ya da ülkede ilk risk haritası")
    elif t_.startswith("Veri sentetik"):
        paragraf(sh.text_frame.paragraphs[0], f"Silhouette {s(K3['silhouette'])}: sınırlar yumuşak · tek tek tespitte anomali skoru ilk %5'te {y(en.yakalama_ilk5)}, etiketli model {y(DENETIMLI5)} · veri "
                                              "sentetik · sonraki adım: kümeyi etiketli modele girdi yapmak")
    elif t_.startswith("Başvuruların %5'ini inceleyerek"):
        paragraf(sh.text_frame.paragraphs[0], f"Hiç etiket görmeden bulunan üç profilden biri, başvuruların {y(gel.pay[AD[0]])}'sıyla sahtelerin **{y(gel.sahte_payi[AD[0]])}'ünü** taşıyor. "
                                              "Denetimsiz öğrenme sahteyi yakalamaz; **nereye bakılacağını söyler.**")
not_yaz(sl, "(55 sn) Bankaya üç önerim var. Bir: etiketler gelene kadar ek doğrulamayı Yüksek limitli kümeye koyun; hafif bir adım yeter, örneğin görüntülü kimlik. İki: kümeleri birkaç ayda "
            "bir yeniden kurup pay ve benzerlik ölçüleriyle karşılaştırın. Üç: bu kümeye düşen dürüst başvuranların yaş dağılımını izleyin, sınırı yaş grubuna göre ayarlayın. Sınırlar: "
            f"silhouette {s(K3['silhouette'])}, yani kümelerin sınırları yumuşak; kararlı ama keskin değil. Veri sentetik. Tek tek tespit için etiket şart. Sonraki adım, kümeyi etiketli bir modele girdi "
            "olarak vermek. Teşekkürler, sorularınızı alabilirim.")

# ------------------------------------------------------------------ ekler, sıra ve çıkarılan slaytlar
from baf.tr_ek import duzelt  # noqa: E402  (sayılara gelen ekleri okunuşa göre düzeltir)
for sl in list(prs.slides):
    tfs = [sh.text_frame for sh in sl.shapes if sh.has_text_frame]
    tfs += [c.text_frame for sh in sl.shapes if sh.has_table for r in sh.table.rows for c in r.cells]
    tfs.append(sl.notes_slide.notes_text_frame)
    for tf in tfs:
        for p_ in tf.paragraphs:
            for r_ in p_.runs:
                yeni_ = duzelt(r_.text)
                if yeni_ != r_.text:
                    r_.text = yeni_
liste = prs.slides._sldIdLst
el_ = list(liste)
SIRA = [1, 2, 4, 5, 9, 10, 7, 11, 12, 13, 14, 15, 17, 18, 19]       # eski slayt no'ları; kalan 3, 6, 8, 16 çıkarılır
for e_ in el_:
    liste.remove(e_)
for no in SIRA:
    liste.append(el_[no - 1])
for no in sorted(set(range(1, 20)) - set(SIRA)):
    prs.part.drop_rel(el_[no - 1].rId)
assert len(prs.slides) == 15
prs.save(str(CIKTI))
print("yazıldı:", CIKTI)
print("\n".join(SORUNLAR) if SORUNLAR else "taşma yok")
