"""Rapor metni — 1. Introduction ve 2. Method (denetimsiz sürüm). Sayılar results.json / tablolardan gelir."""
from __future__ import annotations

import pandas as pd

from metin_ortak import TAB, n, s, y


def giris(rp, R):
    g = R["k01_tanimlayici"]["genel"]
    rp.bolum_baslat(1, "Introduction (Giriş)")

    rp.baslik("1.1. Overview (Genel Bakış)", 2)
    rp.p("Bankacılıkta müşteri edinimi büyük ölçüde dijitale taşındı. Bugün bir kişi şubeye hiç gitmeden, birkaç "
         "dakikalık bir online form ve uzaktan kimlik doğrulama adımıyla hesap açabiliyor. Bu kolaylık dolandırıcılar "
         "için de geçerli: çalıntı ya da uydurma kimlik bilgileriyle açılan hesaplar daha sonra kredi limitinin "
         "boşaltılması, başkalarından alınan paranın aktarılması (para katırı, *money mule*) ve kara paranın aklanması "
         "gibi amaçlarla kullanılıyor. Hesap bir kez açıldıktan sonra verilen zararı geri almak zor olduğu için "
         "savunmanın en ucuz olduğu yer başvuru anıdır.")
    rp.p("Bu proje, online hesap açılış başvurularını **etiket kullanmadan**, yani hangi başvurunun sahte olduğu bilgisi "
         "hiç verilmeden inceler. Başvurular benzerliklerine göre kümelere ayrılır, kümelerin ne anlattığı okunur ve "
         "ancak en sonda, kurulan kümelerin işe yarayıp yaramadığını ölçmek için sahtecilik etiketi açılır. Temel iş "
         "sorusu şudur: *elde hiç etiket yokken başvuruları gruplayıp riskin nerede yoğunlaştığını görebilir miyiz?*")
    rp.p("Çalışmada NeurIPS 2022'de yayımlanan **Bank Account Fraud (BAF)** veri seti kullanıldı (Jesus vd., 2022). Veri, "
         "gerçek ve anonimleştirilmiş bir banka hesabı açılış veri setinden mahremiyeti koruyan üretici modellerle "
         f"türetilmiş {n(g['satir'])} başvuru, {g['sutun']} sütun ve sekiz aylık bir dönem içeriyor. Sahte başvuruların "
         f"payı {y(g['sahte_orani'], 2)}; yani her 90 başvurudan yaklaşık biri sahte. Verinin büyüklüğü, sayısal ve "
         "kategorik sütunların bir arada bulunması, -1 ile kodlanmış eksik değerler, aydan aya kayan sütunlar ve yaş "
         "gibi korunması gereken bir özellik, onu ön işleme ve kümeleme yöntemleri için gerçekçi bir sınama ortamı "
         "yapıyor.")

    rp.baslik("1.2. Motivation (Motivasyon)", 2)
    rp.p("Problemin etiketsiz ele alınmasının üç gerekçesi var.")
    rp.madde([
        "**Etiket geç ve eksiktir.** Bir başvurunun sahte olduğu çoğu zaman hesap kötüye kullanıldıktan sonra anlaşılır; "
        "reddedilen başvuruların gerçek etiketi ise hiç öğrenilmez. Yeni bir dolandırıcılık yönteminin ya da yeni bir "
        "ürünün başlangıçta hiç etiketi yoktur. Denetimsiz yöntemler bu dönemde de çalışabilir.",
        "**Ekonomik ve yasal önem.** Sahte hesaplar doğrudan kredi kaybına yol açar ve bankanın kara parayla mücadele "
        "ve müşterini tanı yükümlülüklerini tehlikeye atar. Banka her başvuruyu insan gözüyle inceleyemeyeceği için "
        "nereye bakılacağını bilmek değerlidir.",
        "**Kümeleme kolayca yanılır.** Kümeleme algoritmaları her veride küme bulur; yapısız bir bulutu bile parçalara "
        "ayırırlar. Takvime göre kayan bir sütun, aynı bilgiyi iki kez taşıyan iki sütun ya da ölçeklenmemiş bir "
        "değişken, kümelerin başvuranı değil bambaşka bir şeyi anlatmasına yetebilir. Bu yüzden projede her adımda "
        "\"bulunan yapı gerçek mi?\" sorusu ölçülebilir biçimde sınanır.",
    ])
    rp.p("Bunlara ek olarak segmentlere göre alınan kararlar kişilerin finansal hizmete erişimini etkiler. Bir küme, yaş "
         "hiç verilmediği hâlde yaşı taşıyor olabilir; bu durumda o kümeye uygulanan ek doğrulama, dürüst yaşlı "
         "başvuranlara daha çok yük bindirir (Barocas vd., 2023). Veri setinin yazarları da BAF'ı adillik çalışmaları "
         "için bir sınama ortamı olarak tasarladıklarını vurgular (Jesus vd., 2022).")

    rp.baslik("1.3. Research Questions (Araştırma Soruları)", 2)
    rp.p("Proje üç araştırma sorusu etrafında kurgulandı:")
    rp.madde([
        "**RQ1 — Profiller:** Başvurular etiketsiz hangi profillere ayrılıyor, bir başvuruyu o profile sokan ne? Etiket "
        "açıldığında sahtecilik bu profillere eşit mi dağılıyor, yoksa belirli bir profilde mi yoğunlaşıyor?",
        "**RQ2 — Zaman kararlılığı:** Eski aylarda bulunan kümeler yeni aylarda da geçerli mi? Kümelerin büyüklüğü, iç "
        "tutarlılığı ve sahtecilik sıralaması aydan aya korunuyor mu?",
        "**RQ3 — Yaş adilliği:** Yaş kümelemeye girmediği hâlde kümeler yaşı taşıyor mu? Riskli kümeye ek doğrulama "
        "uygulanırsa 50 yaş altı ve 50 yaş ve üstü dürüst başvuranlar eşit mi etkilenir, fark hangi bedelle azaltılabilir?",
    ])
    rp.p("Bu sorulara geçmeden önce iki hazırlık sorusu da yanıtlandı: veride hangi kalite sorunları var ve hangi ön "
         "işleme, özellik seçimi ve boyut indirgeme kararları kümelemeyi gerçekten değiştiriyor? Bunlar dersin "
         "konularıyla eşleştirildi.")

    rp.baslik("1.4. Contributions (Katkılar)", 2)
    rp.madde([
        "Bir milyon başvuruluk veride **etiketin hiçbir kararda kullanılmadığı**, geçmiş aylarla kurulup gelecek aylarda "
        "sınanan uçtan uca bir kümeleme hattı.",
        "Ders kapsamındaki ön işleme yöntemlerinin **etiketsiz ölçütlerle** karşılaştırılması: sakla–tahmin et deneyiyle beş "
        "doldurma yöntemi, aykırı değer, ölçekleme, çarpıklık, ayrıklaştırma ve kodlama.",
        "32 sütundan 22 özelliğe inen, her elemesinin gerekçesi olan bir özellik hunisi ve ilk modellerin düştüğü iki "
        "tuzağın (zaman ve tekrar) ölçülmesi.",
        "PCA bileşen sayısının paralel analizle, küme sayısının beş ölçüt ve **karıştırılmış veriyle kıyaslanan** silhouette "
        "ile seçilmesi; beş kümeleme algoritmasının silhouette haritası ve kararlılıkla karşılaştırılması.",
        "Kümelerin üç soruluk bir kurala indirgenmesi ve etiket açıldığında sahteciliğin kümelere dağılımının güven "
        "aralıklarıyla ölçülmesi; sonucun bankanın kendi risk skoruna ne kadar dayandığının sınanması (RQ1).",
        "Kümelerin sekiz ay boyunca kararlılığının pay, yeniden kurma ve sahtecilik sırası üzerinden ölçülmesi (RQ2).",
        "Yaşın kümelerdeki dolaylı izinin ve bunu azaltan seçeneklerin bedelinin hesaplanması (RQ3).",
        "Tüm sonuçları yeniden üreten kod: Python modülleri, çalıştırılmış Jupyter not defterleri ve bu raporu sonuç "
        "dosyasından otomatik üreten betik.",
    ])


def yontem(rp, R):
    k1, k2 = R["k01_tanimlayici"], R["k02_on_isleme"]
    g = k1["genel"]
    ay = pd.Series({int(k): v for k, v in k1["aylik_hacim"].items()})
    rp.bolum_baslat(2, "Method (Yöntem)")
    rp.baslik("2.1. Dataset (Veri Seti)", 2)
    rp.baslik("2.1.1. Story/Overview (Verinin Hikâyesi)", 3)
    rp.p("BAF veri seti, dolandırıcılık önleme alanında çalışan Feedzai şirketinin araştırmacıları tarafından NeurIPS 2022 "
         "*Datasets and Benchmarks* kapsamında yayımlandı (Jesus vd., 2022). Kaynak, gerçek bir bankanın online hesap "
         "açılış platformundan toplanmış, anonimleştirilmiş başvurulardır. Başvuranlar verilerinin saklanıp işlenmesine "
         "açıkça onay vermiştir; kabul edilen her hesap krediye erişimle açılır.")
    rp.p("Gerçek kişilerin yeniden tanınmasını engellemek için yazarlar şu yolu izlemiştir: önce özgün verinin her "
         "sütununa Laplace gürültüsü eklenmiş (diferansiyel mahremiyet), yaş ve gelir gibi kişisel alanlar kategorilere "
         "indirgenmiş, kategorik değerler anonim kodlara çevrilmiştir. Ardından bu veriyle tablo verisi için tasarlanmış "
         "bir üretici çekişmeli ağ (CTGAN; Xu vd., 2019) eğitilmiş, modelden 2,5 milyon sentetik başvuru üretilmiş ve "
         "bunlardan aylara göre başvuru dağılımını ve sahtecilik oranını özgün veriye benzeten 1 milyonluk örneklemler "
         "seçilmiştir. Sonuçta veri **tek tek gerçek kişileri değil, gerçek başvuruların istatistiksel yapısını** taşır.")
    rp.p("Sütunlar üç kaynaktan gelir: (i) başvuranın formda verdiği bilgiler (gelir, yaş, istihdam ve konut durumu), (ii) bu "
         "bilgilerden türetilen doğrulama işaretleri (telefon numarası geçerli mi, e-posta adresi isimle ne kadar benzeşiyor, "
         "ücretsiz e-posta mı) ve (iii) bankanın sistemlerinde biriken toplulaştırılmış davranış bilgileri (son 6 saatte, 24 "
         "saatte ve 4 haftada gelen başvuru hızı, aynı posta kodundan ya da aynı doğum tarihiyle gelen başvuru sayısı, cihazın "
         "işletim sistemi, oturum süresi). Bunlara bankanın iç kredi risk skoru ve önerdiği kredi limiti eklenir.")
    rp.p(f"Her satır tek bir başvurudur. `fraud_bool` sütunu, başvurunun sonradan sahte olduğu doğrulanmışsa 1, meşruysa 0 "
         f"değerini alır. Toplam {n(g['satir'])} başvurunun {n(g['sahte_sayisi'])} tanesi ({y(g['sahte_orani'], 2)}) "
         "sahtedir. Bu projede bu sütun **gizli etikettir**: kümeleme boyunca veri setinden çıkarılır. `month` sütunu "
         "başvurunun yapıldığı ayı (0–7) gösterir; özgün veride bu aylar Şubat–Eylül dönemine karşılık gelir. Aylık başvuru "
         f"sayısı {n(ay.min())} ile {n(ay.max())} arasında değişir.")
    rp.p("Veri setinin bilinen sınırlılıkları şunlardır: etiketler yalnızca kabul edilip izlenen başvurular için vardır "
         "(önceden elenen başvuranların gerçek durumu bilinmez); kategoriler anonim olduğu için \"BA konut durumu\"nun ne "
         "anlama geldiği bilinmez; yaş onluğa yuvarlanmıştır. BAF paketinde Base dışında, belirli önyargı türlerinin bilerek "
         "eklendiği beş varyant daha vardır; bu çalışmada özgün dağılıma en yakın olan **Base** kullanıldı.")

    rp.baslik("2.1.2. Attributes (Öznitelikler)", 3)
    soz = pd.read_csv(TAB / "01_oznitelik_sozlugu.csv", index_col=0)
    rp.p(f"Veride {g['sayisal']} sayısal, {g['ikili']} ikili, {g['kategorik']} kategorik özellik, sabit bir sütun, bir zaman "
         "sütunu ve etiket vardır. `NaN` değer ve tekrarlanan satır yoktur; ancak altı sayısal sütunda eksiklik -1 ya da "
         f"negatif sayıyla kodlanmıştır. Tablo {rp.sonraki_tablo()} her sütunun anlamını, ölçek türünü (Cours 2'deki "
         "nominal–sıralı–ikili–aralık–oran ayrımı), farklı değer sayısını, değer aralığını ya da düzeylerini ve eksik "
         "oranını özetler.")
    satirlar = []
    for c, r in soz.iterrows():
        satirlar.append([f"{c}", r.aciklama, r.olcek, n(r.benzersiz), r.aralik_veya_duzeyler,
                         y(r.eksik_orani, 1) if r.eksik_orani > 0 else "–"])
    rp.tablo_ekle(["Sütun", "Açıklama", "Ölçek", "Farklı değer", "Aralık / düzeyler", "Eksik"], satirlar,
                  "Öznitelik sözlüğü (açıklamalar veri sayfasından çevrilmiştir).",
                  genislikler=[3.6, 5.2, 1.4, 1.5, 2.6, 1.2], font=7.5, hiza=["l", "l", "l", "r", "l", "r"])
    rp.p("Gelir ondalık dilimlere (0,1–0,9), yaş onluğa (10–90) yuvarlandığı için bu iki değişken sayısal görünse de sıralı "
         "ölçektedir. Kredi risk skoru negatif değer alabildiği ve gerçek bir sıfırı olmadığı için aralık ölçeğindedir. Hız "
         "(*velocity*) değişkenleri saat başına ortalama başvuru sayısıdır ve başvuranın değil **bankanın tüm başvuru "
         "akışının** özelliğidir; bu yüzden zamanla birlikte değişmeleri beklenir.")

    rp.baslik("2.2. Method for Answering Research Questions (Araştırma Sorularını Yanıtlama Yöntemi)", 2)
    rp.p("Analiz altı adımlık bir hat olarak kuruldu. Her adım ayrı bir Python not defteridir ve sonuçlarını ortak bir sonuç "
         "dosyasına yazar (Tablo " + rp.sonraki_tablo() + ").")
    rp.tablo_ekle(["Adım", "İçerik", "Etiket", "Yanıtladığı soru"], [
        ["01 Tanımlayıcı analiz", "öznitelik sözlüğü, merkezi eğilim ve yayılım, dağılımlar, eksik değer, korelasyon, kalite",
         "kapalı", "verinin hikâyesi, 3.1"],
        ["02 Ön işleme", "eksik veri, aykırı değer, ölçek, çarpıklık, kodlama, özellik hunisi, iki tuzak", "kapalı", "hazırlık, 3.2.1–3.2.2"],
        ["03 PCA ve kümeleme", "paralel analiz, küme sayısı, beş algoritma, silhouette haritaları, sağlamlık", "kapalı", "3.2.3–3.2.5"],
        ["04 Profiller", "küme profilleri, karar ağacı; ardından dış doğrulama ve anomali skorları", "profilden sonra açılır", "RQ1"],
        ["05 Zaman", "küme payları, PSI, aylık yeniden kurma, sahtecilik sırası", "yalnızca son sınamada", "RQ2"],
        ["06 Adillik", "yaşın izi, FPR oranı, seçenekler ve bedelleri", "yalnızca ölçümde", "RQ3"],
    ], "Analiz hattı ve etiketin açıldığı yerler.", genislikler=[3.0, 6.8, 2.9, 2.8], font=8.5, hiza=["l", "l", "l", "l"])

    rp.baslik("2.2.1. Etiketsiz ve zamana saygılı protokol", 3)
    rp.p("İki kural bütün adımlarda geçerlidir. **Birincisi**, etiket kapalıdır: özellik seçimi, ön işleme, bileşen sayısı, küme "
         "sayısı, algoritma ve küme adları `fraud_bool` görülmeden belirlenir. Etiket yalnızca kurulan kümeleri *ölçmek* için "
         "açılır ve ölçümden sonra hiçbir karar değiştirilmez. **İkincisi**, banka bir segmentasyonu geçmiş başvurularla kurup "
         "gelecektekilere uygular; bu yüzden her şey ay 0–5 ile kurulur, ay 6–7 kurulumda hiç kullanılmaz (Tablo "
         + rp.sonraki_tablo() + "). Medyan, kırpma sınırı, dönüşüm parametresi, PCA yönleri ve küme merkezleri yalnızca ay 0–5'ten "
         "öğrenilir. Bölüm 3.1'deki betimsel sayılar ile eksiklik mekanizması, satır silme ve IQR payları bütün aylardan hesaplanmıştır; "
         "bunlar kümelere giren bir parametre değildir.")
    rp.tablo_ekle(["Bölüm", "Aylar", "Başvuru", "Kullanım"], [
        ["Kurulum", "0–5", n(ay[:6].sum()), "özellik seçimi, ön işleme, PCA, kümeler (etiketsiz)"],
        ["Gelecek", "6–7", n(ay[6:].sum()), "kurulumda görülmez; kümeler uygulanır, dış doğrulama"],
    ], "Zaman tabanlı ayrım.", genislikler=[2.4, 1.6, 2.4, 9.1], font=9, hiza=["l", "c", "r", "l"])
    rp.p("Hesaplama açısından pahalı ölçümler (silhouette, bootstrap, hiyerarşik kümeleme) rastgele örneklemlerde "
         "yapıldı; son kümeler 794.989 başvurunun tamamıyla kuruldu. Rastgelelik içeren tüm adımlarda tohum sabittir.")

    rp.baslik("2.2.2. Ön işleme", 3)
    rp.p("Ön işleme adımları Cours 3'teki sırayı izler (Orman vd., 2020; Han vd., 2011). Denetimli bir projede seçenekler "
         "\"hangisi daha iyi sınıflandırıyor\" diye karşılaştırılır; burada etiket olmadığı için her karar verinin kendisine "
         "bakan bir ölçütle verildi.")
    rp.madde([
        "**Temizleme:** -1/negatif eksik kodları `NaN` yapıldı ve her biri için 0/1 eksiklik göstergesi eklendi; fiziksel olarak "
        "imkânsız negatif başvuru hızları 0'a çekildi; hep aynı değeri alan `device_fraud_count` çıkarıldı.",
        "**Eksik veri mekanizması** (Little ve Rubin, 2019)**:** eksiklik göstergesi ile konut durumu arasında ki-kare testi ve "
        "Cramér's V (MCAR sınaması); eksikliğin diğer gözlenen sütunlardan tahmin edilebilirliği (MAR göstergesi). Tahmin edilen "
        "sahtecilik değil, hücrenin boş olup olmadığıdır.",
        "**Doldurma — sakla–tahmin et:** kümelemeye giren eksikli sütunlarda bilinen hücrelerin %10'u gizlendi; genel sabit, "
        "ortalama, medyan, k-en yakın komşu (Troyanskaya vd., 2001) ve IterativeImputer (her eksik sütunun diğerlerinden Bayesçi "
        "ridge regresyonla tekrarlı tahmini; van Buuren ve Groothuis-Oudshoorn, 2011) ile dolduruldu; gerçek değerle mutlak "
        "farkın ortalaması sütunun standart sapmasına bölündü. Ayrıca her yöntemle kümeler yeniden kurulup seçilen yöntemin "
        "kümeleriyle benzerliği (ARI) ölçüldü.",
        "**Aykırı değer:** IQR kuralı (Q1 − 1,5·IQR altı, Q3 + 1,5·IQR üstü) ve |z| > 3; silmek yerine %0,5–%99,5 "
        "yüzdeliklerinde kırpma (winsorize).",
        "**Ölçekleme:** Öklid uzaklığında her sütunun payı varyansıyla orantılıdır; ölçeksiz ve ölçekli veride bu paylar "
        "karşılaştırıldı.",
        "**Çarpıklık:** log(1 + x) ile Yeo–Johnson dönüşümü (Yeo ve Johnson, 2000) karşılaştırıldı. Yeo–Johnson, log ve kare "
        "kök gibi dönüşümleri tek parametreli bir ailede birleştirir; parametresi en büyük olabilirlikle seçilir ve sıfır ya da "
        "negatif değerlerde de tanımlıdır. Ardından z-skoru uygulandı.",
        "**Ayrıklaştırma ve kodlama:** dönüşümden sonra hâlâ |çarpıklık| > 2 olan sütun 0/1'e ayrıklaştırıldı; nominal değişkenler "
        "one-hot kodlandı (%1'den seyrek düzeyler ayrı sütun almaz). 0/1 sütunlar ayrıca ölçeklenmedi; varyansları en çok 0,25 "
        "olduğu için z-skorlu sayısal sütunlardan (varyans 1) daha az ağırlık taşırlar. Bu bilinçli bir seçimdir: tek bir "
        "kategorinin birkaç one-hot sütunla uzaklığı ele geçirmesini önler.",
    ])

    rp.baslik("2.2.3. Özellik seçimi: gerekçeli huni", 3)
    rp.p("Denetimli özellik seçimi yöntemleri (filtre, sarmalayıcı, gömülü) etikete dayandığı için burada kullanılamaz. Yerine, "
         "her biri kümelemeyi bozduğu bilinen bir durumu hedefleyen etiketsiz kurallar uygulandı (Tablo " + rp.sonraki_tablo() + ").")
    rp.tablo_ekle(["Kural", "Ölçüt", "Neden"], [
        ["Gizle", "etiket ve ay", "etiket görülmemeli; ay başvuranın değil takvimin özelliği"],
        ["Neredeyse sabit", "tek değerin payı ≥ %95", "uzaklığa katkısı yok, seyrek 1'ler yapay uç noktalar yaratır"],
        ["Zamana kayan", "PSI (ay 0–4 → 5) > 0,25", "kümeler başvuranı değil takvimi öğrenir"],
        ["Yarıdan fazlası eksik", "eksik oranı > %50", "doldurulan değer bilgi değil; yalnızca gösterge kalır"],
        ["Tekrar eden", "|ρ| ≥ 0,90", "aynı bilgi uzaklıkta iki kez sayılır"],
        ["Korunan özellik", "yaş", "kararlara doğrudan girmesin; adillik analizinde kullanılır (RQ3)"],
        ["Dönüşümle düzelmeyen", "|çarpıklık| > 2", "0/1'e ayrıklaştırılır"],
    ], "Özellik hunisinin etiketsiz kuralları.", genislikler=[3.3, 4.2, 8.0], font=9, hiza=["l", "l", "l"])
    rp.p("PSI (nüfus kararlılık endeksi), referans dönemin ondalık dilimlerinde eski ve yeni payların farkının, payların oranının "
         "logaritmasıyla ağırlıklandırılmış toplamıdır; 0,10'un altı kararlı, 0,25'in üstü belirgin kayma sayılır (Siddiqi, 2006). "
         "Huninin etkisi, iki naif özellik setiyle kurulan kümelerin ay ve ödeme planı ile ilişkisi (Cramér's V) üzerinden "
         "ayrıca ölçüldü.")

    rp.baslik("2.2.4. PCA ve bileşen sayısı", 3)
    rp.p("Temel bileşenler analizi (PCA), özellikleri en çok varyansı taşıyan ve birbirine dik yeni eksenlere döndürür; etiket "
         "kullanmaz (Jolliffe, 2002; Cours 3). Bileşenler kovaryans matrisinin özvektörleri, taşıdıkları varyans özdeğerleridir. "
         "Kaç bileşen tutulacağı derste scree grafiğiyle gösterilmiştir; dirseğin gözle seçilmesini ölçülebilir kılmak için "
         "**paralel analiz** (Horn, 1965) kullanıldı: her sütun kendi içinde bağımsız karıştırılarak tek tek dağılımları aynı ama "
         "aralarında ilişki olmayan 20 yapay veri üretildi; gerçek özdeğer, karıştırılmış verilerin %95'indekinden büyük olduğu "
         "sürece bileşen tutuldu. Kümeleme bu bileşenlerin uzayında yapıldı.")

    rp.baslik("2.2.5. Kümeleme algoritmaları", 3)
    rp.madde([
        "**K-Means** (MacQueen, 1967; Lloyd, 1982): küme merkezlerine olan kare uzaklıkların toplamını (*inertia*) en aza indirir; "
        "her adımda noktalar en yakın merkeze atanır, merkezler yeniden hesaplanır. Yerel en iyiye takılmamak için k-means++ "
        "başlangıcı (Arthur ve Vassilvitskii, 2007) ve 20 tekrar kullanıldı. Milyon satırda hızlıdır, yeni başvuruyu en yakın "
        "merkeze atamak kolaydır.",
        "**Ward** (Ward, 1963): hiyerarşik, birleştirici yöntem; her adımda birleşince küme içi kareler toplamını en az artıran iki "
        "kümeyi birleştirir. Uzaklık matrisi n² büyüdüğü için 10 bin başvuruluk örneklemde çalıştırıldı.",
        "**Gauss karışımı:** veriyi k tane çok değişkenli normal dağılımın karışımı sayar; parametreler EM algoritmasıyla bulunur "
        "(Dempster vd., 1977). Eliptik ve farklı büyüklükte kümelere izin verir.",
        "**DBSCAN** (Ester vd., 1996) ve **HDBSCAN** (Campello vd., 2013): yoğunluk tabanlı; birbirinden seyrek bölgelerle ayrılan "
        "yoğun adacıkları arar, kümeye girmeyenleri gürültü sayar. Küme sayısını önceden istemez. DBSCAN'in yarıçapı 20. komşuya "
        "uzaklığın dağılımından alındı; HDBSCAN'de en küçük küme boyu için 50, 100 ve 200 denendi.",
    ])

    rp.baslik("2.2.6. Küme sayısı ve küme geçerliği", 3)
    rp.p("Tek ölçüt yanıltıcı olabileceği için küme sayısı (k = 2…8) beş açıdan incelendi (Tablo " + rp.sonraki_tablo() + ").")
    rp.tablo_ekle(["Ölçüt", "Tanım", "Okunuşu"], [
        ["Dirsek (inertia)", "küme içi kare uzaklıkların toplamı", "eklenen kümenin kazancı azaldığı yer"],
        ["Silhouette (Rousseeuw, 1987)", "s(i) = (b(i) − a(i)) / max{a(i), b(i)}; a: kendi kümesine, b: en yakın diğer kümeye ortalama "
         "uzaklık", "−1 ile 1 arası; 1 iyi oturmuş, 0 sınırda, negatif yanlış kümede"],
        ["Calinski–Harabasz (Caliński ve Harabasz, 1974)", "kümeler arası / küme içi varyans oranı (serbestlik düzeltmeli)", "yüksek iyi"],
        ["Davies–Bouldin (Davies ve Bouldin, 1979)", "her kümenin en benzer kümeyle (yayılım toplamı / merkez uzaklığı) ortalaması", "düşük iyi"],
        ["Bootstrap kararlılığı", "20 yeniden örneklemde kümeler baştan kurulur, ana çözümle ARI alınır (Hennig, 2007)",
         "1 = aynı kümeler, 0 = rastlantı"],
    ], "Küme sayısı ve geçerlik ölçütleri.", genislikler=[4.2, 7.0, 4.3], font=8.5, hiza=["l", "l", "l"])
    rp.p("**Boş referans.** Silhouette yapısız veride de pozitif çıkar: düz bir bulut üç parçaya bölününce parçalar kendi içinde "
         "birbirine daha yakındır. Bu yüzden her k için aynı işlem, sütunları karıştırılmış (aralarında ilişki kalmamış) veride de "
         "yapıldı; iki silhouette arasındaki fark gerçek yapının payıdır. Düşünce, gap istatistiğindeki (Tibshirani vd., 2001) "
         "referans dağılımla aynıdır.")
    rp.p("**ARI** (düzeltilmiş Rand indeksi; Hubert ve Arabie, 1985), iki kümelemenin aynı nokta çiftlerini birlikte koyup koymadığını "
         "ölçer ve rastlantısal uyumu çıkarır; 1 birebir aynı, 0 rastgele uyumdur. Seçilen çözümün sağlamlığı, tasarım seçimleri "
         "(bileşen sayısı, dönüşüm, örneklem büyüklüğü, başlangıç) değiştirilip ARI ile ölçüldü.")

    rp.baslik("2.2.7. RQ1 için: profiller, kural ve dış doğrulama", 3)
    rp.madde([
        "**Profil:** sayısal sütunlarda küme medyanı, ikili ve kategorik sütunlarda düzey payı; her sütunun varyansının kümelerle "
        "açıklanan payı (η²). Kümeler etiketsiz adlandırıldı: ortalama kredi limiti en yüksek olan \"Yüksek limitli\"; kalan "
        "ikisinden mevcut adreste süresi kısa olan \"Yeni adresli\", uzun olan \"Yerleşik\".",
        "**Tersine mühendislik:** küme numarasını tahmin eden, derinliği 3 olan bir karar ağacı (Breiman vd., 1984). Sahtecilik "
        "etiketi kullanılmaz; ağaç yalnızca kümeyi okunabilir kurallarla açıklar. Üst sınır olarak 22 özelliğin tamamıyla rastgele "
        "orman (Breiman, 2001) da eğitildi. İkisi de ay 6–7'de sınandı.",
        "**Dış doğrulama:** kümeler sabitlendikten sonra etiket açıldı; ay 6–7'de küme başına sahtecilik oranı (Wilson güven aralığı; "
        "Wilson, 1927), en riskli ve en güvenli kümenin oranı (500 bootstrap; Efron ve Tibshirani, 1993), ki-kare, Cramér's V, NMI ve "
        "ARI hesaplandı.",
        "**Anomali skorları:** küme merkezine uzaklık, PCA yeniden kurma hatası, Isolation Forest (Liu vd., 2008), Gauss karışımının "
        "eksi log olabilirliği ve LOF (Breunig vd., 2000). Hepsi ay 0–5'te etiketsiz kuruldu; ay 6–7'de en yüksek skorlu %5 başvuru "
        "incelendiğinde yakalanan sahte oranı ölçüldü (rastgele inceleme %5 yakalar).",
        "**Risk skoruna bağımlılık:** bankanın iç risk skoru geçmişte etiketle kurulmuş olabilir. Hat; risk skoru, limit ve ikisi birden "
        "çıkarılarak yeniden kuruldu ve en riskli/en güvenli küme farkının ne kadar kaldığı ölçüldü.",
    ])

    rp.baslik("2.2.8. RQ2 için: zaman kararlılığı", 3)
    rp.madde([
        "**Pay:** kümelerin aylık payı ve ay 0–5 ortalamasına göre PSI.",
        "**Uyum:** her ay için silhouette ve küme merkezine ortalama uzaklık.",
        "**Yeniden kurma:** hattın tamamı (ön işleme, PCA, K-Means) her ay sıfırdan kuruldu; sekiz çözümün hepsi aynı 40 bin "
        "başvuruya uygulanıp 8 × 8 ARI matrisi çıkarıldı. Ayrıca ay 6–7 tek başına kümelenip ay 0–5 çözümüyle karşılaştırıldı. Bu, "
        "kavram kayması literatüründeki (Gama vd., 2014) \"model hâlâ geçerli mi\" sorusunun kümeleme karşılığıdır.",
        "**Anlam:** etiket açıldığında kümelerin sahtecilik sırasının her ay aynı olup olmadığı.",
    ])

    rp.baslik("2.2.9. RQ3 için: yaş adilliği", 3)
    rp.p("Koruma grubu veri setinin makalesindeki gibi tanımlandı: yaşı 50 ve üstü olanlar **Yaşlı**, altı **Genç**. Yüksek limitli "
         "kümeye ek doğrulama uygulandığı varsayıldı; bu karar dürüst bir başvuran için bir yüktür. Ana ölçüt **öngörüsel eşitlik**: "
         "dürüst başvuranın riskli kümeye düşme oranının (FPR) gruplar arasında eşit olması. FPR oranı, küçük grup FPR'sinin büyük "
         "grup FPR'sine oranıdır (1 = eşit); yaygın kullanılan eşik 0,80'dir (Saleiro vd., 2018). Güven aralığı 300 bootstrap "
         "tekrarıyla hesaplandı. Üç seçenek sınandı: yaşı kümelemeye eklemek, yaşın en güçlü vekilini (aynı doğum tarihli e-posta "
         "sayısı) çıkarmak ve **gruba özel sınır** — her yaş grubunda aynı oranda başvuruyu, riskli küme merkezine yakınlığa göre "
         "seçmek (Hardt vd., 2016'daki son işleme düşüncesi).")

    rp.baslik("2.2.10. Yazılım", 3)
    rp.p("Analiz Python 3.14 ile yapıldı: pandas ve NumPy (veri işleme), scikit-learn (PCA, kümeleme, geçerlik ölçüleri, doldurma, "
         "Isolation Forest, LOF; Pedregosa vd., 2011), SciPy (ki-kare, dendrogram) ve matplotlib. Kod, çalıştırılmış not defterleri "
         "ve bu raporu üreten betik proje klasöründedir.")
