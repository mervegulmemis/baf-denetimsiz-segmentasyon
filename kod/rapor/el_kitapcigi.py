"""Sunum el kitapçığı (denetimsiz sürüm, 15 slayt): 60 saniyelik özet, ezber sayılar, slayt akışı, projeye hâkimiyet
notları, hocanın sorabileceği sorular ve cevaplar. Sayılar outputs/results.json'dan gelir.

    python3 rapor/el_kitapcigi.py   →  rapor/uretilen_el_kitapcigi.docx
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from docx_yardimci import Rapor  # noqa: E402
from metin_ortak import OUT, n, s, y  # noqa: E402
import kitapcik_grafikler as KG  # noqa: E402

CIKTI = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "uretilen_el_kitapcigi.docx"
R = json.loads((OUT / "results.json").read_text())
K2, K3, K4, K5, K6 = (R[a] for a in ("k02_on_isleme", "k03_kumeleme", "k04_profiller", "k05_zaman", "k06_adillik"))
SUP = R["03_modelleme"]["is_etkisi"]["recall_at_5pct_alert"]
AD = ["Yüksek limitli", "Yeni adresli", "Yerleşik"]
ks = pd.DataFrame(K3["k_secimi"]).set_index("k")
al = pd.DataFrame(K3["algoritmalar"]).set_index("algoritma")
sg = K3["saglamlik"]
te = pd.DataFrame(K4["sahte_gelecek"]).set_index("kume")
dis = K4["dis_dogrulama"]
bg = pd.DataFrame(K4["bagimlilik"]).set_index("deneme")
an = pd.DataFrame(K4["anomali"]).set_index("yontem")
pr = pd.DataFrame(K4["profil"]).set_index("degisken")
ag = K4["agac"]
gp = pd.DataFrame(K6["politika"]).set_index("grup")
se = pd.DataFrame(K6["secenekler"]).set_index("secenek")
dol = pd.DataFrame(K2["doldurma"]).set_index("yontem")
mek = pd.DataFrame(K2["mekanizma"]).set_index("degisken")
tz, tt = K2["tuzak"]["zaman"], K2["tuzak"]["tekrar"]
zo = pd.DataFrame(K5["oran"]).set_index("ay")
kalan = K2["satir_silme"]["kalan_satir_orani"]
iqr = K2["aykiri"]["en_az_bir_IQR_satir_18"]
pay1 = list(K2["uzaklik_payi_ham"].values())[0]
car = K2["carpiklik_ort"]
G, Y_ = "Genç (<50)", "Yaşlı (50+)"
kat = s(dis["kat_en_yuksek_en_dusuk"], 1)
ga = f"{s(dis['kat_ga'][0], 1)}–{s(dis['kat_ga'][1], 1)}"
BEDEL = s(100 * (se.yakalama["Seçilen (yaş yok)"] - se.yakalama["Gruba özel sınır"]), 1)
PCASIZ = sg[next(a for a in sg if a.startswith("PCA") and "sız" in a)]
P = lambda c, i: pr.loc[c, AD[i]]


def kitapcik():
    rp = Rapor()
    sec_ = rp.doc.sections[0]
    sec_.top_margin = sec_.bottom_margin = Cm(1.7)
    sec_.footer_distance = Cm(0.9)
    st = rp.doc.styles
    for a in ("Normal", "List Bullet", "List Number"):
        st[a].font.size = Pt(11)
        st[a].paragraph_format.line_spacing = 1.2
    st["Normal"].paragraph_format.space_after = Pt(5)

    # ---------------------------------------------------------------- kapak
    rp.p("SUNUM EL KİTAPÇIĞI", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, before=90, after=6)
    rp.p("Etiket Olmadan Sahte Hesabı Aramak", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=20, after=6)
    rp.p("Online hesap başvurularının denetimsiz segmentasyonu · Bank Account Fraud (NeurIPS 2022) · Veri Önizleme ve Kümeleme "
         "dönem projesi", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, after=40)
    rp.p("Bu kitapçık 15 slaytlık sunuma hazırlanmak içindir: ezberlenecek sayılar, slayt akışı, her slaytta söyleyeceğin cümleler, "
         "yöntemlerin kısa açıklaması, elle hesaplanan örnekler, hocanın sorabileceği sorular ve önerilen cevaplar. Cevaplar senin ağzından, kısa tutulacak "
         "biçimde yazıldı; kendi cümlelerinle söylemen en iyisi.", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=11)
    rp.p("Merve Gül Memiş · Kasım 2026", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, before=120)

    # ---------------------------------------------------------------- 1
    rp.bolum_baslat(1, "60 saniyelik özet ve ezber sayılar")
    rp.baslik("1.1. Asansör konuşması (60 sn)", 2)
    rp.p("\"Dijital bankalarda hesap açılışı tamamen online ve dolandırıcılar çalıntı ya da uydurma kimlikle hesap açıyor. Bir başvurunun "
         "sahte olduğu çoğu zaman sonradan anlaşılıyor; yeni bir yöntemin ise hiç etiketi yok. Bu yüzden 1 milyon başvuruluk Bank Account "
         "Fraud verisinde etiketi sakladım ve yalnızca başvuruların kendisine baktım. Etiketsiz kurallarla 32 sütundan 22 özelliğe indim, "
         f"PCA ile {K3['Q']} bileşene, K-Means ile üç profile: yüksek limitli, yeni adresli, yerleşik. Kümelerin gerçek olup olmadığını "
         "karıştırılmış veriyle ve bootstrap'la sınadım. En sonda etiketi açtım: hiç görülmemiş iki ayda, başvuruların "
         f"{y(te.pay[AD[0]], 0)}'sını tutan yüksek limitli küme sahtelerin {y(te.sahte_payi[AD[0]], 0)}'ünü taşıyor; en güvenli kümeye göre "
         f"{kat} kat. Bu sıra sekiz ayın sekizinde aynı. Ama yaş hiç verilmediği hâlde 50 yaş üstü dürüst başvuranlar bu kümeye "
         f"{s(gp.FPR[Y_] / gp.FPR[G], 1)} kat daha sık düşüyor. Sonuç: denetimsiz öğrenme sahteyi yakalamaz, nereye bakılacağını söyler.\"")
    rp.baslik("1.2. Ezberlenecek sayılar", 2)
    rp.tablo_ekle(["Ne", "Sayı", "Bağlam"], [
        ["Veri", "1.000.000 başvuru · 32 sütun · 8 ay", "Base.csv; 30 özellik + ay + etiket"],
        ["Sahte oranı", "%1,10 (11.029)", "her 90 başvurudan biri; ay 6–7'de " + y(dis["genel_oran_te"], 2)],
        ["Kurulum / gelecek", "ay 0–5: 794.989 · ay 6–7: 205.011", "ay 6–7 kurulumda hiç görülmez"],
        ["Özellik", "32 sütun → 22 özellik → 34 sütun", "kurallar etiketsiz; one-hot sonrası 34"],
        ["Doldurma", f"medyan + gösterge · hata {s(dol.hata_ort['Medyan'])}", f"-1 bırakılsa kümeler değişir (ARI {s(dol.ARI_medyana_gore['Genel sabit (-1)'])})"],
        ["Ölçekleme", f"ölçeksiz uzaklığın {y(pay1, 0)}'u tek sütun", "posta kodunda başvuru sayısı"],
        ["Çarpıklık", f"{s(car['ham'])} → {s(car['yeo_johnson'])}", f"Yeo–Johnson; log ile {s(car['log'])}"],
        ["Zaman tuzağı", f"küme × ay V {s(tz['V_ay_once'])} → {s(tz['V_ay_sonra'])}", "üç hız sütunu çıkınca"],
        ["Tekrar tuzağı", f"küme × ödeme planı V {s(tt['V_odeme_once'])} → {s(tt['V_odeme_sonra'])}", "ödeme planı = eksiklik göstergesinin kopyası (ρ 0,91)"],
        ["PCA", f"{K3['Q']} bileşen · varyansın {y(K3['aciklanan_varyans'], 0)}'i", "paralel analiz; %80 kuralı 12 derdi"],
        ["k = 3", f"silhouette {s(ks.silhouette[3])} (karışık veri {s(ks.bos_silhouette[3])})", f"k = 2: {s(ks.silhouette[2])}; k = 4: {s(ks.silhouette[4])}"],
        ["Kararlılık", f"ARI {s(ks.ARI_ort[3])} → {s(ks.ARI_ort[4])}", "k = 3'ten 4'e; 20 bootstrap"],
        ["Algoritmalar", f"K-Means {s(al.kararlilik_ARI['K-Means'])} · Gauss {s(al.kararlilik_ARI['Gauss karışımı'])} · Ward {s(al.kararlilik_ARI['Ward (hiyerarşik)'])}",
         "kararlılık; HDBSCAN 0 küme"],
        ["Profiller", f"{y(K4['paylar'][AD[0]], 0)} · {y(K4['paylar'][AD[1]], 0)} · {y(K4['paylar'][AD[2]], 0)}", "yüksek limitli · yeni adresli · yerleşik"],
        ["Üç soruluk kural", y(ag["gelecek"], 0), f"ay 6–7'de; taban {y(ag['taban'], 0)}, rastgele orman {y(ag['rf_gelecek'], 0)}"],
        ["Ana sonuç", f"{y(te.pay[AD[0]], 0)} başvuru → {y(te.sahte_payi[AD[0]], 0)} sahte", f"{kat} kat (%95 GA {ga})"],
        ["Sahte oranları", " · ".join(y(te.oran[a], 2) for a in AD), "yüksek limitli · yeni adresli · yerleşik (ay 6–7)"],
        ["Risk skoru olmadan", f"{s(bg.kat['Risk skoru olmadan'], 1)} kat", f"limit de olmadan {s(bg.kat['İkisi de olmadan'], 1)} kat"],
        ["Anomali skoru", f"ilk %5'te {y(an.yakalama_ilk5.max(), 0)}", f"rastgele %5; etiketli LightGBM {y(SUP, 0)}"],
        ["RQ2", f"8/8 ay aynı sıra · PSI ≤ {s(max(K5['psi'].values()))}", f"ay 6–7 sıfırdan kümelense ARI {s(K5['ari_gelecek_sifirdan'])}"],
        ["RQ3", f"FPR {y(gp.FPR[G], 0)} / {y(gp.FPR[Y_], 0)} · oran {s(K6['fpr_orani'])}", "50 altı / 50+; %80 kuralı ≥ 0,80"],
        ["RQ3 çözüm", f"oran {s(se.FPR_orani['Gruba özel sınır'])} · bedel {BEDEL} puan", "gruba özel sınır"],
    ], "Sunumda ve soru-cevapta en çok kullanılacak sayılar.", genislikler=[3.1, 6.0, 6.4], font=9, hiza=["l", "l", "l"])

    # ---------------------------------------------------------------- 2
    rp.bolum_baslat(2, "Slayt akışı ve süreler (15 slayt, 14 dk 40 sn)")
    rp.tablo_ekle(["#", "Slayt", "Tek cümlelik mesaj", "Süre"], [
        ["1", "Kapak", "Etiket olmadan sahte hesabı aramak", "15 sn"],
        ["2", "Neden bu proje", "Etiket geç gelir; gruplayıp riskin nerede yoğunlaştığını görelim (iş sorusu + 3 RQ)", "1 dk"],
        ["3", "Ham veri · sütunlar", "1 milyon başvuru, 32 sütun; -1 eksik demek, fraud_bool gizli", "45 sn"],
        ["4", "Kümelemeye giren özellikler", "32 → 22; her elemenin etiketsiz bir gerekçesi var", "55 sn"],
        ["5", "Eksik veri", "Dersin 5 yöntemi; sakla–tahmin et; medyan + gösterge", "1 dk"],
        ["6", "Dönüştürme ve azaltma", "Ölçek, Yeo–Johnson, ayrıklaştırma, one-hot, örnekleme, seçim, PCA", "1 dk"],
        ["7", "İki tuzak", "İlk modeller takvimi ve tekrarı öğrendi", "55 sn"],
        ["8", "PCA", "34 sütundan 5 bileşen; paralel analiz", "1 dk"],
        ["9", "Kaç küme?", "k = 3: karışık veriden ayrışıyor ve kararlı; k = 2'yi saklama", "1 dk 10 sn"],
        ["10", "Hangi algoritma?", "Beş algoritma; K-Means en kararlı, HDBSCAN küme bulmuyor", "1 dk"],
        ["11", "RQ1 · Profiller", "Üç profil, üç soruluk kural %83 isabet", "1 dk 20 sn"],
        ["12", "Ana sonuç · etiket açılıyor", f"Başvuruların {y(te.pay[AD[0]], 0)}'sı sahtelerin {y(te.sahte_payi[AD[0]], 0)}'ü; {kat} kat", "1 dk 20 sn"],
        ["13", "RQ2 · Zaman", "Risk sırası 8 ayda da aynı", "1 dk"],
        ["14", "RQ3 · Adillik", "Yaş girmedi ama iz bıraktı: FPR oranı 0,66", "1 dk 5 sn"],
        ["15", "Öneriler", "Riskli kümeye ek doğrulama, kümeleri ve adilliği izle", "55 sn"],
    ], "Slayt akışı. Konuşmacı notları PowerPoint dosyasında her slaytın altında.", genislikler=[0.8, 3.8, 9.0, 1.9], font=9,
        hiza=["c", "l", "l", "r"])
    rp.p("**Sunarken üç ana mesajı koru:** (1) etiket hiç kullanılmadan bulunan bir profil sahtelerin üçte ikisine yakınını taşıyor; (2) kümeleme "
         "kolayca yanılır, bu yüzden her adımı karıştırılmış veri, bootstrap ve zamanla sınadım; (3) yaş verilmese bile kümeler yaşı taşır, "
         "ölçmeden adil sanma. Zaman sıkışırsa 6. ve 10. slaytları kısa geç; 9, 11 ve 12 projenin \"satıldığı\" slaytlar.")

    # ---------------------------------------------------------------- 3
    rp.bolum_baslat(3, "Grafik grafik anlatım: her slaytta ne söyleyeceğim")
    KG.grafik_anlatimi(rp)

    rp.bolum_baslat(4, "Projeye hâkimiyet notları")
    rp.baslik("4.1. Denetimli ve denetimsiz: hangisi neydi?", 2)
    rp.tablo_ekle(["", "Denetimli", "Denetimsiz (bu proje)"], [
        ["Girdi", "özellikler + doğru cevap (etiket)", "yalnızca özellikler"],
        ["Amaç", "etiketi tahmin et", "yapıyı bul: grup, eksen, aykırı"],
        ["Nasıl değerlendirilir", "duyarlılık, PR-AUC, ROC-AUC", "silhouette, kararlılık, boş referans; varsa dış doğrulama"],
        ["Projedeki örnek", "— (karar ağacı yalnızca kümeyi açıklar)", "PCA, K-Means, Ward, Gauss karışımı, DBSCAN, Isolation Forest"],
    ], "Cours 1: kümelemede sınıf etiketi yoktur; benzer olanlar bir araya gelir.", genislikler=[3.3, 5.6, 6.6], font=9, hiza=["l", "l", "l"])
    rp.baslik("4.2. Veri", 2)
    rp.madde([
        "**Kaynak:** Kaggle \"sgpjesus/bank-account-fraud-dataset-neurips-2022\", Base.csv. Feedzai araştırmacıları (Jesus vd., 2022).",
        "**Nasıl üretildi:** gerçek, anonim banka verisine Laplace gürültüsü eklenmiş, yaş ve gelir kategorilere indirgenmiş, kategoriler "
        "kodlanmış; CTGAN ile 2,5 milyon sentetik başvuru üretilip 1 milyonluk örneklem seçilmiş. Satırlar gerçek kişi değil, istatistiksel yapı "
        "gerçek.",
        "**Sütunlar:** 18 sayısal, 6 ikili, 5 kategorik özellik; `month` (0–7), gizli etiket `fraud_bool` ve hep 0 olan `device_fraud_count`.",
        "**Eksik değerler:** NaN yok; altı sütunda -1 ya da negatif. Başlangıç tutarı %74,3, önceki adres %71,3, hesap yaşı %25,4.",
    ])
    rp.baslik("4.3. Etiket nerede kapalı, nerede açık?", 2)
    rp.madde([
        "01, 02 ve 03 numaralı not defterlerinde etiket sütunu kararlara girmez; 02 ve 03 veri okunur okunmaz `fraud_bool` sütununu atar.",
        "04'te önce profiller ve kural çıkarılır; etiket ancak 3. bölümde \"Etiket açılıyor\" başlığıyla açılır. 05 ve 06'da yalnızca ölçümde.",
        "Etiket açıldıktan sonra özellik, dönüşüm, bileşen sayısı, k ya da algoritma değiştirilmedi.",
    ])
    rp.baslik("4.4. Ön işleme — dersteki karşılıkları (Cours 3)", 2)
    rp.tablo_ekle(["Ders konusu", "Tanım (kısa)", "Projede", "Sonuç"], [
        ["Veri kalitesi", "doğruluk, tamlık, tutarlılık, güncellik, bütünlük, biçim", "-1 kodları, 44 negatif hız, sabit sütun", "NaN ve tekrar yok"],
        ["MCAR", "eksiklik hiçbir şeye bağlı değil", "eksiklik × konut durumu ki-kare", "p < 0,001 → MCAR değil"],
        ["MAR", "eksiklik gözlenenlerle açıklanır", "eksikliği diğer sütunlardan tahmin", f"AUC {s(mek.eksikligi_tahmin_AUC.min())}–{s(mek.eksikligi_tahmin_AUC.max())}"],
        ["MNAR", "eksiklik eksik değerin kendisine bağlı", "doğrudan sınanamaz", "yapısal eksiklikler tartışıldı"],
        ["5 doldurma yöntemi", "sil · elle · sabit · ortalama/medyan · algoritmik", "sakla–tahmin et deneyi", f"medyan {s(dol.hata_ort['Medyan'])} en küçük hata"],
        ["Gürültü / aykırı", "IQR, z-skoru", "silmek yerine %0,5–%99,5 kırpma", f"silinse {y(iqr, 0)} gider"],
        ["Normalizasyon", "min-max, z-skoru, log", "Yeo–Johnson + z-skoru", f"|çarpıklık| {s(car['ham'])} → {s(car['yeo_johnson'])}"],
        ["Ayrıklaştırma", "sayısal → kategori", "bekleme süresi → 0/1", "hiçbir dönüşümle düzelmedi"],
        ["Kodlama", "kategori → sayı", "one-hot", "22 özellik → 34 sütun"],
        ["Örnekleme", "rastgele, yerine koymadan", "pahalı ölçümler 10–60 bin örneklemde", f"tam veriyle ARI {s(sg['60 bin başvuruyla kurulsa (795 bin yerine)'])}"],
        ["Özellik seçimi", "filtre · sarmalayıcı · gömülü", "etiketsiz kurallar (filtre türü)", "32 → 22"],
        ["PCA", "denetimsiz izdüşüm", "scree + paralel analiz", f"{K3['Q']} bileşen"],
        ["LDA", "denetimli izdüşüm", "kullanılmadı: etiket ister", "—"],
    ], "Dersteki yöntemler ve projedeki karşılıkları.", genislikler=[2.9, 4.3, 4.6, 3.7], font=8.5, hiza=["l", "l", "l", "l"])
    rp.baslik("4.5. Özellik hunisi ve iki tuzak", 2)
    rp.madde([
        "**Huni:** 32 − 2 (etiket, ay) − 4 (neredeyse sabit: cihazın sahtecilik sayısı, cihazdaki e-posta, yurt dışı, kanal) − 3 (hız 6 sa, 24 sa, 4 hf; "
        "PSI > 0,25) − 1 (ödeme planı, ρ = 0,91) − 1 (yaş) = 21 sütun; önceki hesap yaşının göstergesi de girince **22**. Önceki adres ve başlangıç "
        "tutarının değeri değil, yalnızca \"eksik mi?\" göstergesi kaldı.",
        "**Zaman tuzağı:** hız sütunları bankanın toplam trafiğini ölçer, aydan aya kayar. Onlarla bir kümenin payı ay 0'da %69, ay 5'te %4.",
        "**Tekrar tuzağı:** ödeme planı AC ⇔ önceki hesap yok, AA ⇔ başlangıç tutarı dolu. Aynı bilgi iki kez sayılınca kümeler ödeme planını öğrenir.",
    ])
    rp.baslik("4.6. PCA", 2)
    rp.madde([
        "**Ne yapar:** özellikleri, en çok varyansı taşıyan ve birbirine dik yeni eksenlere döndürür. Kovaryans matrisinin özvektörleri eksen, özdeğerleri "
        "taşıdıkları varyans. Etiket kullanmaz.",
        "**Paralel analiz (Horn, 1965):** her sütunu kendi içinde karıştır; ilişki yok olur. Gerçek özdeğer karışık verininkinden büyükse o bileşen "
        "gerçek bir ilişki taşır. Bizde 5 bileşen; 6.–10. bileşenlerin özdeğerleri karışık verinin altında, kural ilk düşüşte durur (11 ve sonrası 0/1 sütunların "
        "küçük varyansları).",
        "**Eksenler:** PC1 kredi (limit 0,60, risk skoru 0,62) · PC2 adres (mevcut adreste süre 0,68) · PC3 şube ve gelir · PC4 tekrar izi (aynı doğum "
        "tarihli e-posta, posta kodu) · PC5 oturum süresi (0,84).",
        f"**%48 az mı?** Kümeleri neredeyse değiştirmiyor: PCA hiç kullanılmadan kurulan kümelerle ARI {s(PCASIZ)}; 12 bileşenle "
        f"{s(sg['PCA 12 bileşen'])}.",
    ])
    rp.baslik("4.7. Kümeleme algoritmaları", 2)
    rp.tablo_ekle(["Algoritma", "Nasıl çalışır", "Bizde"], [
        ["K-Means", "k merkez; herkes en yakın merkeze, merkezler ortalamaya; küme içi kareler (inertia) en aza", f"seçildi: silhouette {s(al.silhouette['K-Means'])}, "
         f"kararlılık {s(al.kararlilik_ARI['K-Means'])}"],
        ["Ward", "hiyerarşik; küme içi kareleri en az artıran ikiliyi birleştirir", f"silhouette {s(al.silhouette['Ward (hiyerarşik)'])}, kararlılık "
         f"{s(al.kararlilik_ARI['Ward (hiyerarşik)'])} (örnekleme duyarlı)"],
        ["Gauss karışımı", "k normal dağılımın karışımı; EM ile", f"silhouette {s(al.silhouette['Gauss karışımı'])}; K-Means ile ARI {s(al.KMeans_ile_ARI['Gauss karışımı'])}"],
        ["DBSCAN", "yoğun bölgeleri birleştirir, seyrek noktalar gürültü (eps, min_samples)", f"{y(al.gurultu['DBSCAN'], 0)} gürültü ve tek büyük küme"],
        ["HDBSCAN", "DBSCAN'in hiyerarşik, eps'siz hâli", "hiç küme yok → veri tek bulut"],
    ], "Beş algoritma.", genislikler=[2.6, 7.2, 5.7], font=9, hiza=["l", "l", "l"])
    rp.baslik("4.8. Ölçüler: tek cümlede", 2)
    rp.madde([
        "**Inertia (dirsek):** küme içi kare uzaklıklar; k artınca hep düşer, dirsek kazancın azaldığı yer.",
        "**Silhouette:** s = (b − a) / max(a, b); a kendi kümeme, b en yakın diğer kümeye ortalama uzaklığım. 1 iyi, 0 sınırda, negatif yanlış kümede. "
        f"Bizde {s(K3['silhouette'])}; başvuruların {y(K3['negatif_silhouette'], 1)}'i negatif.",
        "**Boş referans:** aynı işlemi karıştırılmış (yapısız) veride yap; silhouette'in ne kadarı bedava geliyor gör. Fark gerçek yapı.",
        "**ARI:** iki kümeleme aynı çiftleri birlikte koyuyor mu; şans düzeltilmiş. 1 aynı, 0 rastgele.",
        "**Bootstrap kararlılığı:** veriyi 20 kez yeniden örnekle, kümeleri baştan kur, ARI al.",
        "**Calinski–Harabasz** (yüksek iyi) ve **Davies–Bouldin** (düşük iyi): kümeler arası / küme içi yayılım oranları.",
        "**PSI:** iki dönemin dağılım farkı; < 0,10 kararlı, > 0,25 belirgin kayma. **Cramér's V:** iki kategorik değişkenin ilişkisi, 0–1. **η²:** bir sütunun "
        "varyansının kümelerle açıklanan payı.",
        "**FPR oranı:** dürüst başvuranların riskli kümeye düşme oranının gruplar arası küçük/büyük oranı; 1 eşit.",
    ])
    rp.baslik("4.9. Profiller", 2)
    rp.tablo_ekle(["", *AD], [
        ["Pay (ay 0–5)", *[y(K4["paylar"][a], 0) for a in AD]],
        ["Önerilen limit (medyan)", *[n(P("proposed_credit_limit", i)) for i in range(3)]],
        ["Risk skoru (medyan)", *[n(P("credit_risk_score", i)) for i in range(3)]],
        ["Adreste ay (medyan)", *[n(P("current_address_months_count", i)) for i in range(3)]],
        ["Önceki adresi boş", *[y(P("prev_address_months_count_eksik", i), 0) for i in range(3)]],
        ["BA konut", *[y(P("housing_status=BA", i), 0) for i in range(3)]],
        ["Kural", "limit > 350 ve (adres ≥ 34 ay ya da skor > 142)", "kalanlar: adreste yaklaşık 3 yıldan kısa", "limit ≤ 350 ve adres > 37 ay"],
        ["Sahte oranı (ay 6–7)", *[y(te.oran[a], 2) for a in AD]],
        ["Sahtelerdeki payı (ay 6–7)", *[y(te.sahte_payi[a], 0) for a in AD]],
    ], "Üç profil yan yana.", genislikler=[4.0, 4.2, 3.7, 3.6], font=9)

    # ---------------------------------------------------------------- 4
    rp.bolum_baslat(5, "Konuya hâkimiyet: neden–sonuç zinciri ve elle hesap")
    rp.baslik("5.1. Her adım için: bunu yapmasaydım ne olurdu?", 2)
    KG.zincir(rp)
    rp.baslik("5.2. On kavram, on küçük hesap", 2)
    KG.kavramlar(rp)

    rp.bolum_baslat(6, "Hocanın sorabileceği sorular ve önerilen cevaplar")
    gruplar = [
        ("6.1. Neden denetimsiz?", [
            ("Veride etiket var; neden kullanmadın?", "Gerçek hayatta etiket geç gelir ve yeni bir dolandırıcılık yönteminin hiç etiketi yoktur. \"Etiket "
             "olmasaydı ne öğrenebilirdik\" sorusunu yanıtlamak istedim. Etiketin veride olması bana ayrıca bir şans verdi: kurduğum kümelerin işe yarayıp "
             "yaramadığını en sonda tarafsızca ölçebildim."),
            ("Bu bir sahtecilik tespit modeli mi?", f"Hayır, segmentasyon. Kümeler hangi başvurunun sahte olduğunu değil, riskin nerede yoğunlaştığını "
             f"söyler. Yüksek limitli kümedeki başvuruların da {y(1 - te.oran[AD[0]], 1)}'i dürüst. Tek tek tespit için etiket gerekir; aynı veride etiketli "
             f"model ilk %5'te {y(SUP, 0)} yakalıyordu, etiketsiz anomali skoru {y(an.yakalama_ilk5.max(), 0)}."),
            ("Etikete gerçekten hiç bakmadığını nasıl gösterirsin?", "02 ve 03 numaralı not defterlerinde veri okunur okunmaz fraud_bool sütunu atılıyor. 04'te "
             "önce profiller ve kural çıkıyor, etiket 3. bölümde açılıyor. Kodda görülebilir."),
            ("Karar ağacı ve rastgele orman denetimli değil mi?", "Evet, ama hedefleri sahtecilik değil, K-Means'in verdiği küme numarası. Amaç tahmin değil "
             "açıklama: kümeyi üç soruya indirmek. Buna vekil (surrogate) model deniyor."),
            ("Eksikliği tahmin ederken lojistik regresyon kullanmışsın; bu da denetimli.", "Orada tahmin ettiğim şey \"bu hücre boş mu\"; sahtecilik etiketi yok. "
             "MAR olup olmadığına bakmak için bir araç."),
        ]),
        ("6.2. Ön işleme", [
            ("Etiketsiz projede doldurma yöntemini nasıl seçtin?", f"Sakla–tahmin et: bilinen hücrelerin %10'unu gizledim, her yöntemle doldurdum, gerçek değerle "
             f"farkını ölçtüm. Medyan en küçük hatayı verdi ({s(dol.hata_ort['Medyan'])}; ortalama {s(dol.hata_ort['Ortalama'])}, IterativeImputer "
             f"{s(dol.hata_ort['Algoritmik (IterativeImputer)'])}). Bir de kümeler değişiyor mu baktım: -1'i bırakmak dışında hepsinde çok benzer."),
            ("-1 kodunu bırakınca neden kümeler bozuldu?", f"-1 gerçek bir süre değil; dönüşümden sonra gerçek değerlerden uzakta yapay bir yığın oluşturuyor. "
             f"K-Means bu yığını ayrı bir grup sanıyor (ARI {s(dol.ARI_medyana_gore['Genel sabit (-1)'])})."),
            ("Doldurma hatası 0,75 standart sapma; bu yüksek değil mi?", "Yüksek, çünkü sütunlar birbirinden büyük ölçüde bağımsız; eksik bir değeri diğerlerinden "
             "tahmin etmek zor. Bu yüzden değeri doldurmakla yetinmeyip \"eksik mi?\" göstergesini de ekledim. Önceki adres ve başlangıç tutarında ise değeri "
             "hiç kullanmadım."),
            ("Neden satırları silmedin?", f"Altı sütunun hepsi dolu olan satırlar verinin {y(kalan, 1)}'i. Aykırı satırları silsem {y(iqr, 0)} giderdi. Kırpmak başvuruyu "
             "silmeden uç değerin etkisini sınırlar."),
            ("Neden ölçekleme şart?", f"K-Means Öklid uzaklığı kullanır; ölçeksiz veride uzaklığın {y(pay1, 0)}'u tek bir sütundan geliyordu. Ölçeksiz kümelerle ARI "
             f"{s(sg['Ölçeksiz'])}: bambaşka kümeler."),
            ("Yeo–Johnson nedir, neden log değil?", f"Log ve kare kök gibi dönüşümleri tek parametreli bir ailede toplar; parametreyi veriden seçer, sıfır ve negatifte "
             f"de çalışır. Ortalama çarpıklığı {s(car['log'])} yerine {s(car['yeo_johnson'])}'ya indirdi. Log ile kümeler benzer ama aynı değil (ARI "
             f"{s(sg['log(1+x) dönüşümü'])}); bunu sınırlılık olarak söylüyorum."),
            ("Min-max denedin mi?", "Kümelemede ayrıca denemedim. Min-max uç değerlere duyarlı; Yeo–Johnson sonrası dağılımlar simetrik olduğu için z-skoru doğal seçim."),
            ("One-hot sütunlarla Öklid uzaklığı doğru mu?", "İdeal değil. 0/1 sütunların varyansı en çok 0,25 olduğu için z-skorlu sayısal sütunlardan daha az ağırlık "
             "taşıyorlar; bir kategorinin uzaklığı ele geçirmesini önlüyor ama kategorikler geri planda kalıyor. Alternatif k-prototypes ya da Gower uzaklığı; "
             "gelecek çalışma olarak yazdım."),
            ("Özellik seçimini etiket olmadan nasıl yaptın?", "Kümelemeyi bozduğu bilinen durumları hedefleyen kurallarla: neredeyse sabit (≥ %95), zamana kayan "
             "(PSI > 0,25), yarıdan fazlası eksik, tekrar eden (|ρ| ≥ 0,90), korunan özellik. Filtre yöntemi ama hedefi etiket değil, verinin kendisi."),
            ("PSI eşiğini sınırda kalan sütunlar için nasıl savunursun?", f"0,25 sektörde yaygın eşik. Posta kodu (0,20) ve aynı doğum tarihli e-posta (0,22) sınırın "
             f"altında kaldı. Onlar yüzünden kümeler ayla hâlâ biraz ilişkili: V {s(tz['V_ay_sonra'])}; bunu saklamıyorum."),
        ]),
        ("6.3. PCA", [
            ("Neden 5 bileşen?", "Scree grafiğinde dirseği gözle seçmek yerine paralel analiz kullandım: sütunları karıştırıp ilişkisiz veri ürettim; gerçek özdeğeri "
             "onlarınkinden büyük olan ilk beş bileşeni tuttum. Altıncıda özdeğer karışık verinin altına iniyor; kural ilk düşüşte durur."),
            (f"Varyansın {y(K3['aciklanan_varyans'], 0)}'i az değil mi?", f"Sütunlar büyük ölçüde bağımsız olduğu için az bileşene sıkışmıyorlar. Ama kümeler için yeterli: PCA'sız "
             f"kurulan kümelerle ARI {s(PCASIZ)}, 12 bileşenle {s(sg['PCA 12 bileşen'])}."),
            ("PCA'sız da aynı kümeler çıkıyorsa neden PCA?", "Üç nedenle: yüksek boyutta uzaklıklar birbirine yaklaşır ve gürültü artar; beş eksen yorumlanabilir; "
             "bir milyon satırda hem K-Means hem silhouette hızlanır."),
            ("PCA ile LDA farkı?", "PCA etiketsiz, en çok yayılımı koruyan yönü bulur. LDA etiket ister, sınıfları en iyi ayıran yönü bulur. Etiketi sakladığım için LDA "
             "kullanamazdım."),
            ("PCA 0/1 sütunlara uygulanır mı?", "Uygulanabilir ama varyansları küçük olduğu için az ağırlık alırlar. Karma veri için FAMD gibi yöntemler var; ön "
             "denememde silhouette karıştırılmış veriden belirgin ayrışmadı, bu yüzden standart PCA'da kaldım."),
        ]),
        ("6.4. Küme sayısı ve silhouette", [
            (f"Silhouette {s(K3['silhouette'])} çok düşük; literatürde 0,25 altı \"anlamlı yapı yok\" sayılır.", f"Doğru, kümeler keskin değil. Bu yüzden silhouette'e tek başına "
             f"güvenmedim: karıştırılmış veri {s(ks.bos_silhouette[3])} veriyor, bizimki {s(ks.silhouette[3])}; 30 karıştırmanın hiçbiri bizimkine ulaşmadı (en çok {s(KG.bos['max'], 3)}). Yani zayıf ama gerçek bir yapı var. 20 bootstrap'ta ARI "
             f"{s(ks.ARI_ort[3])}, sekiz ayda aynı risk sırası ve hiç kullanılmayan etiketle {kat} kat fark var. Bunlar yumuşak sınırlı ama kararlı bölgeler; "
             "\"doğal adacıklar\" demiyorum."),
            ("k = 2'nin silhouette'i daha yüksek; neden 3?", f"Evet, {s(ks.silhouette[2])} ve {s(ks.silhouette[3])}. Ama k = 2 esasen kredi limitini ikiye bölüyor (limitin "
             f"varyansının {y(K3['eta_k2']['proposed_credit_limit'], 0)}'i). Calinski–Harabasz ve Ward dendrogramı da 2 diyor, bunu saklamıyorum. k = 3 adres geçmişi eksenini ekliyor, ikinci en yüksek silhouette ve kararlı. Bu kısmen bir yorum "
             "kararı; ölçütler tek bir k'yı dayatmıyor."),
            ("Dirsek nerede?", "Belirgin bir dirsek yok, eğri yumuşak. Bu da verinin keskin kümelere ayrılmadığının işareti; o yüzden diğer ölçütlere baktım."),
            ("Boş referans nedir, gap istatistiği mi?", "Aynı düşünce: yapısız bir veride aynı algoritma ne verirdi? Ben yapısız veriyi sütunları bağımsız karıştırarak "
             "ürettim; tek tek dağılımlar aynı, ilişkiler yok. Gap istatistiği inertia'yı kullanır, ben silhouette'e uyguladım."),
            ("Bir milyon satırda silhouette nasıl hesapladın?", "Silhouette n² uzaklık ister; 8–10 bin başvuruluk örneklemlerde birkaç kez hesaplayıp ortaladım. Standart sapma "
             f"{s(K3['silhouette_sd'], 3)}, yani örneklem yeterli."),
            ("Calinski–Harabasz ve Davies–Bouldin ne dedi?", "CH k = 2, DB k = 8 dedi. Anlaşmamaları verinin sürekli bir bulut olduğunu gösteriyor; kararı kararlılık verdi."),
        ]),
        ("6.5. Algoritmalar", [
            ("Neden K-Means?", f"En yüksek silhouette ({s(al.silhouette['K-Means'])}) ve kararlılık ({s(al.kararlilik_ARI['K-Means'])}); milyon satırda hızlı; yeni başvuruyu en yakın "
             "merkeze atamak kolay."),
            ("HDBSCAN hiç küme bulamadıysa senin kümelerin uydurma mı?", "HDBSCAN, arası boş adacıklar arar; yok. Ben doğal adacık bulduğumu iddia etmiyorum, bulutu yararlı "
             "bölgelere ayırdım: pazar segmentasyonu gibi. Uydurma olmadıklarının kanıtı bootstrap kararlılığı, zaman kararlılığı ve dış doğrulama."),
            ("K-Means küresel ve eşit büyüklükte küme varsayar; bu sağlanıyor mu?", f"Tam değil; bu yüzden Gauss karışımıyla karşılaştırdım. Benzer çözüm (ARI "
             f"{s(al.KMeans_ile_ARI['Gauss karışımı'])}). Kümelerin {y(K4['paylar'][AD[0]], 0)}/{y(K4['paylar'][AD[1]], 0)}/{y(K4['paylar'][AD[2]], 0)} dengeli çıkması kısmen K-Means'in eğilimi."),
            ("Başlangıç noktasına duyarlı değil mi?", f"k-means++ ve 20 tekrar kullandım; farklı başlangıçla ARI {s(sg['Farklı başlangıç (seed), 795 bin'])}."),
            ("Ward neden kararsız?", f"Hiyerarşik yöntem her birleşmeyi geri alamaz; erken bir birleşme örnekleme göre değişince sonuç da değişiyor ({s(al.kararlilik_ARI['Ward (hiyerarşik)'])}). "
             "Ayrıca n² bellek istediği için yalnızca 10 binlik örneklemde çalıştı."),
            ("DBSCAN'in eps'ini nasıl seçtin?", f"20. komşuya uzaklıkların dağılımından altı değer denedim. Küçük eps'te çoğu gürültü ({y(pd.DataFrame(K3['dbscan']).gurultu[0], 0)}), büyüğünde "
             "tek küme; arada kararlı bir çok kümeli çözüm yok."),
            ("Kümelere isimleri nasıl verdin, etikete bakarak mı?", "Hayır, kuralla: ortalama limiti en yüksek olan Yüksek limitli; kalan ikisinden adres süresi kısa olan Yeni adresli, uzun olan "
             "Yerleşik. Sahtecilik oranları sonradan açıldı."),
        ]),
        ("6.6. RQ1: sahtecilik ve profiller", [
            (f"{kat} kat fark anlamlı mı?", f"Evet: %95 güven aralığı {ga} ve kurulumda görülmeyen aylardan. Kurulum aylarında da {s(dis['kat_egitim'], 1)} kat. Ki-kare p < 0,001 ama bu kadar büyük "
             "örneklemde p-değeri bir şey söylemez; o yüzden kat ve payı konuşuyorum."),
            ("ARI etiketle sıfır; kümeler işe yaramıyor demek değil mi?", "ARI kümelerin sahte/meşru ayrımıyla birebir örtüşmesini ölçer; amacım o değildi. Sahteler %1; üç kümeden biri onlarla "
             "örtüşemez. Ama oran üç kümede çok farklı: bilgi orada."),
            ("Yüksek limitli küme zaten bankanın risk skoru değil mi?", f"En iyi soru bu. Skoru çıkarıp her şeyi yeniden kurdum: fark {s(bg.kat['Risk skoru olmadan'], 1)} kat. Limiti de çıkarınca "
             f"{s(bg.kat['İkisi de olmadan'], 1)}. Yani farkın kabaca yarısı bankanın ürettiği bu iki değerden, kalanı adres, konut ve iletişim bilgilerinden geliyor."),
            ("Neden dolandırıcılar yüksek limitli kümede?", "Muhtemelen amaçları kredi limitini kullanmak; yüksek gelir ve uygun profil beyan ediyorlar. Ama veri nedenselliği göstermez, bu bir yorum."),
            ("Anomali skorları neden zayıf?", f"Sahteler uçlarda değil, bulutun içinde. Isolation Forest ilk %5'te {y(an.yakalama_ilk5.max(), 0)} (rastgelenin iki katı), ROC-AUC "
             f"{s(an.roc_auc['Isolation Forest'])}. PCA yeniden kurma hatası rastgeleden bile kötü."),
            ("Cihaz işletim sistemi önemli değil miydi?", "Sahtecilikle ilişkisi güçlü ama kümelemede etikete bakmadığım için bunu bilemem; kategorik sütunlar az ağırlık aldığından kümeleri pek "
             "etkilemiyor. Denetimsiz yöntemin sınırı: veride en çok değişen şeyi bulur, en riskli olanı değil."),
        ]),
        ("6.7. RQ2: zaman", [
            (f"Aylık kümelerin benzerliği ortalama {s(K5['ari_ort'])}; bu düşük değil mi?", f"Tek ayla kurmak daha oynak; sınırlar aydan aya kayıyor. Ama ay 0–5'le kurulan çözüm ay 6–7'nin kendi "
             f"kümeleriyle {s(K5['ari_gelecek_sifirdan'])} benziyor, küme paylarının PSI'si en çok {s(max(K5['psi'].values()))} ve risk sırası 8/8 ay aynı. Önerim: kümeleri birkaç ayda bir birkaç aylık "
             "veriyle yeniden kurmak."),
            ("Hız sütunlarını çıkarmak bilgi kaybı değil mi?", "Kümeleme için hayır: o bilgi başvuranın değil bankanın trafiğinin. Denetimli bir modelde işe yarayabilir, ama kümelemede kümeleri takvime "
             "çeviriyor."),
            ("Sahtecilik oranı son aylarda artıyor; kümeler bunu yakaladı mı?", f"Artış mutlak olarak en çok Yüksek limitli kümede: {y(zo[AD[0]][0], 2)}'den {y(zo[AD[0]][7], 2)}'e. Kümeler artışın nerede olduğunu "
             "gösterdi."),
        ]),
        ("6.8. RQ3: adillik", [
            ("Yaşı vermedin; adaletsizlik nereden geliyor?", "Vekil değişkenlerden: limit, risk skoru ve adres süresi yaşla hafifçe artıyor (Spearman 0,15–0,17), aynı doğum tarihli e-posta yaşla azalıyor "
             "(−0,44). Korunan özelliği silmek onun izini silmez."),
            (f"Dürüst başvuranların {y(gp.FPR[Y_], 0)}'si işaretleniyor; bu kabul edilebilir mi?", "Ret olarak kesinlikle hayır. Bu yüzden yalnızca hafif bir ek adım öneriyorum (görüntülü kimlik gibi). Küme, "
             "başvuruların üçte birini tutuyor; ağır bir işlem için fazla geniş."),
            ("Yaşı eklemek oranı 0,82'ye çıkarmış; neden onu seçmedin?", f"Kümeler yaşa göre bölünüyor (küme × yaş V {s(se.V_yas['Seçilen (yaş yok)'])} → "
             f"{s(se.V_yas['Yaş kümelemeye eklense'])}) ve yakalama {y(se.yakalama['Seçilen (yaş yok)'], 1)}'ten {y(se.yakalama['Yaş kümelemeye eklense'], 1)}'e düşüyor. Gruba özel sınır daha yüksek oran "
             f"({s(se.FPR_orani['Gruba özel sınır'])}) ve daha az kayıp ({BEDEL} puan) veriyor."),
            ("Gruba özel sınır yaş ayrımcılığı değil mi?", "Haklı bir soru: kararda yaşı açıkça kullanıyor ve bazı hukuk düzenlerinde sorun olabilir. Ben bunu bir politika seçeneği olarak bedeliyle birlikte "
             "gösterdim; seçim bankanın."),
            ("Neden FPR oranı?", "Ek doğrulama dürüst biri için yük. Adil olan, dürüst kişilerin bu yükü yaşa bakmadan eşit taşıması. Makale de öngörüsel eşitliği kullanıyor; 0,80 yaygın eşik."),
        ]),
        ("6.9. Sonuç", [
            ("Banka bunu nasıl kullanır?", "Üç yerde: riskli profile hafif ek doğrulama; etiket toplarken önceliği bu profile vermek; yeni ürün ya da ülkede etiket yokken ilk risk haritası. Kural üç sütunla çalışıyor, "
             "kara kutu yok."),
            ("En büyük sınırlılığın?", "Sınırlar yumuşak (silhouette düşük), kümeler dönüşüm seçimine duyarlı, kategorikler az ağırlıklı, veri sentetik. Ve risk skoru bankanın geçmiş bilgisini taşıyor."),
            ("Daha fazla zamanın olsa?", "K-prototypes/Gower ile karma veri kümeleme, kümeyi etiketli modele girdi yapmak, yalnızca sahteleri kümeleyip dolandırıcılık türlerini ayırmak, adil kümeleme."),
            ("Özgün katkın ne?", "Milyon satırlık gerçekçi veride her kümeleme kararını ölçülebilir bir sınamaya bağlamak: karıştırılmış veri, bootstrap, zaman, dış doğrulama. Ve iki tuzağı göstermek: kümeler kolayca takvimi ya "
             "da tekrar eden bir sütunu öğrenir."),
        ]),
    ]
    for baslik, sorular in gruplar:
        rp.baslik(baslik, 2)
        for soru, cevap in sorular:
            par = rp.p(f"S: {soru}", bold=True, after=2, keep_next=True)
            par.paragraph_format.space_before = Pt(6)
            rp.p(f"C: {cevap}")

    # ---------------------------------------------------------------- 5
    rp.bolum_baslat(7, "Zayıf noktalar ve sunum ipuçları")
    rp.baslik("7.1. Eleştiriye açık noktalar (önceden kabul et)", 2)
    rp.madde([
        f"Silhouette {s(K3['silhouette'])}: zayıf yapı. Savunma: karışık veri {s(ks.bos_silhouette[3])}, kararlılık {s(ks.ARI_ort[3])}, dış doğrulama.",
        "k = 3 kısmen yorum kararı; k = 2'nin silhouette'i daha yüksek. Kendin söyle, hoca bulmasın.",
        f"Dönüşüm seçimine duyarlılık: log ile ARI {s(sg['log(1+x) dönüşümü'])}, yalnızca z-skoruyla {s(sg['yalnızca z-skoru'])}.",
        "Kategorik sütunlar az ağırlıklı; K-Means karma veri için ideal değil.",
        f"Risk skoru ve limit olmadan fark {s(bg.kat['İkisi de olmadan'], 1)} kata iniyor.",
        "Aynı veriyi daha önce denetimli olarak incelemiştim; kümeleme kararlarında o sonuçları kullanmadım ama veriye tamamen yabancı değildim. Sorulursa açıkça söyle.",
        "Konu ilk önerildiğinde LightGBM'li sahtecilik tespitiydi; denetimsize geçtiğini hocaya sunumdan önce söyle. Gerekçen: dersin adı kümeleme ve gerçek hayatta "
        "etiket geç gelir.",
    ])
    rp.baslik("7.2. Sunum ipuçları", 2)
    rp.madde([
        "İlk dakikada iş sorusunu sor: \"Hiç etiket yokken riskin nerede yoğunlaştığını görebilir miyiz?\" Cevabı 12. slaytta, \"şimdi etiketi ilk kez açıyorum\" diyerek ver.",
        "Her slaytta önce başlıktaki mesajı söyle, sonra sayıyı göster; grafiği baştan anlatmaya başlama.",
        "5. slaytta dersin terimlerini kullan: MCAR/MAR/MNAR, ignore the tuple, global constant, central tendency. 6. slaytta: normalization, discretization, feature selection, PCA.",
        "9. slaytta gri çizgiyi mutlaka anlat: \"yapısız veri de 0,13 silhouette veriyor\". Bu, yöntemi bildiğini gösteren cümle.",
        "5. slayttaki \"Doldurma hatası\" standart sapma cinsinden; \"Kümeler (ARI)\" medyan çözümüyle benzerlik. 11. slaytta η², değişkenin kümelerle açıklanan payı.",
        "Soru gelince önce kısa cevap, sonra tek bir sayı. Bilmediğin bir şey sorulursa: \"Bunu ölçmedim; ölçmek için şunu yapardım: …\"",
        f"Kapanış: \"Hiç etiket görmeden bulunan üç profilden biri, başvuruların {y(te.pay[AD[0]], 0)}'sıyla sahtelerin {y(te.sahte_payi[AD[0]], 0)}'ünü taşıyor. Denetimsiz öğrenme sahteyi yakalamaz; nereye "
        "bakılacağını söyler.\"",
    ])
    rp.sayfa_numarasi()
    CIKTI.parent.mkdir(exist_ok=True)
    rp.kaydet(CIKTI)
    print("yazıldı:", CIKTI)


if __name__ == "__main__":
    kitapcik()
