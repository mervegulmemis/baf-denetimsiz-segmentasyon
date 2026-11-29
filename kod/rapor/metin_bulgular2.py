"""Rapor metni — 3.2.3 PCA … 3.2.10 RQ3 (denetimsiz sürüm)."""
from __future__ import annotations

import pandas as pd

from metin_bulgular1 import ad
from metin_ortak import FIG, TAB, n, s, y

AD = ["Yüksek limitli", "Yeni adresli", "Yerleşik"]


def pca(rp, R):
    k = R["k03_kumeleme"]
    ev, sn = k["ozdeger"], k["bos_sinir"]
    yk = k["yukler"]
    rp.baslik("3.2.3. PCA: kaç bileşen, ne anlatıyorlar?", 3)
    rp.p(f"Paralel analiz **{k['Q']} bileşen** tutulmasını söyler (Şekil {rp.sonraki_sekil()}, solda): ilk beş özdeğer "
         f"({', '.join(s(v) for v in ev[:5])}) karıştırılmış verinin %95 sınırının ({s(sn[0])}–{s(sn[4])}) üstündedir, altıncı "
         f"({s(ev[5])}) altına iner. Beş bileşen toplam varyansın {y(k['aciklanan_varyans'], 0)}'ini taşır. Yaygın \"%80 varyans\" "
         f"kuralı {k['bilesen80']} bileşen isterdi; ancak 6.–10. bileşenlerde özdeğerler, aralarında hiç ilişki olmayan sütunlardan "
         "beklenenin altındadır, yani o bileşenler ortak bir yapıyı değil tek tek sütunları taşır. Kural ilk düşüşte durur; 11. bileşenden "
         "sonrakiler 0/1 sütunların küçük varyanslarıdır.")
    rp.sekil_ekle(FIG / "03_pca.png", "Scree grafiği ve paralel analiz (solda; kesikli çizgi tutulan son bileşen) ve bileşen yükleri (sağda).")
    rp.p("Bileşenler okunabilir birer eksendir:")
    rp.madde([
        f"**PC1 — kredi:** kredi risk skoru ({s(yk['PC1']['credit_risk_score'])}) ve önerilen kredi limiti "
        f"({s(yk['PC1']['proposed_credit_limit'])}).",
        f"**PC2 — adres geçmişi:** mevcut adreste süre ({s(yk['PC2']['current_address_months_count'])}), karşı yönde aynı doğum tarihli "
        f"e-posta sayısı ({s(yk['PC2']['date_of_birth_distinct_emails_4w'])}).",
        f"**PC3 — şube:** şubede başvuru ({s(yk['PC3']['bank_branch_count_8w'])}), gelir ({s(yk['PC3']['income'])}), karşı yönde "
        f"e-posta–isim benzerliği ({s(yk['PC3']['name_email_similarity'])}).",
        f"**PC4 — tekrar izi:** posta kodunda başvuru ({s(yk['PC4']['zip_count_4w'])}), aynı doğum tarihli e-posta "
        f"({s(yk['PC4']['date_of_birth_distinct_emails_4w'])}) ve e-posta–isim benzerliği ({s(yk['PC4']['name_email_similarity'])}).",
        f"**PC5 — oturum:** oturum süresi ({s(yk['PC5']['session_length_in_minutes'])}).",
    ])


def kume_sayisi(rp, R):
    k = R["k03_kumeleme"]
    t = pd.DataFrame(k["k_secimi"]).set_index("k")
    ek = R["ek_kitapcik"]
    rp.baslik("3.2.4. Kaç küme?", 3)
    rp.p(f"Tablo {rp.sonraki_tablo()} ve Şekil {rp.sonraki_sekil()} beş ölçütü verir. Dirsek yumuşaktır; tek başına karar verdirmez. "
         f"Silhouette k = 2'de en yüksektir ({s(t.silhouette[2])}), k = 3'te {s(t.silhouette[3])}, sonra düzleşir. Karıştırılmış veri "
         f"de k = 3'te {s(t.bos_silhouette[3])} silhouette verir: yani görünen değerin büyük kısmı \"bir bulutu üçe bölmenin\" doğal "
         f"sonucudur, gerçek yapının payı aradaki farktır ({s(t.fark[3], 3)}). Boş referansın kendisi de rastlantıya bağlı olduğundan "
         f"karıştırma 30 kez tekrarlandı: k = 3'te silhouette {s(ek['bos30']['min'], 3)}–{s(ek['bos30']['max'], 3)} arasında kaldı (ortalama {s(ek['bos30']['ort'], 3)}); "
         f"hiçbiri verinin {s(ek['q_silhouette']['5'][0], 3)} değerine ulaşmadı. Fark k büyüdükçe küçülür (k = 8'de {s(t.fark[8], 3)}). "
         f"Kararlılık k = 2 ve 3'te çok yüksektir (ARI {s(t.ARI_ort[2])} ve {s(t.ARI_ort[3])}), k = 4'te {s(t.ARI_ort[4])}'e düşer: "
         "dördüncü kümenin nerede açılacağı örnekleme göre değişir. Calinski–Harabasz k = 2'yi, Davies–Bouldin k = 8'i gösterir; "
         "ölçütlerin anlaşamaması, kümelerin keskin sınırlı adacıklar olmadığının bir işaretidir.")
    rp.tablo_ekle(["k", "Silhouette", "Karıştırılmış", "Fark", "ARI (ort.)", "ARI (en az)", "CH", "DB", "En küçük küme"],
                  [[str(i), s(q.silhouette, 3), s(q.bos_silhouette, 3), s(q.fark, 3), s(q.ARI_ort), s(q.ARI_min), n(q.CH), s(q.DB),
                    y(q.en_kucuk_pay, 0)] for i, q in t.iterrows()],
                  "Küme sayısı seçimi (60 bin başvuru, ay 0–5; ARI: 20 bootstrap).",
                  genislikler=[0.9, 1.9, 2.1, 1.5, 1.8, 1.9, 1.7, 1.5, 2.2], font=9, hiza=["c"] + ["r"] * 8)
    rp.sekil_ekle(FIG / "03_k_secimi.png", "Dirsek, silhouette (gri: karıştırılmış veri) ve bootstrap kararlılığı.")
    e2, e3 = k["eta_k2"], k["eta_k3"]
    rp.p(f"**Karar: k = 3.** k = 2'nin silhouette'i daha yüksektir; ama o çözüm esasen önerilen kredi limitini ikiye böler (limitin "
         f"varyansının {y(e2['proposed_credit_limit'], 0)}'ini, onunla ilişkili risk skorunun {y(e2['credit_risk_score'], 0)}'ini açıklar, "
         f"sonraki sütun {y(e2['housing_status=BA'], 0)}). k = 3, kredi ekseninin yanına ikinci bir eksen ekler: mevcut adreste süre "
         f"({y(e3['current_address_months_count'], 0)}) ve önceki adresin boş olup olmadığı ({y(e3['prev_address_months_count_eksik'], 0)}). "
         "İkinci en yüksek silhouette'i verir, bootstrap'ta kararlıdır ve k ≥ 4 gibi dağılmaz. Bu kısmen bir yorum kararıdır ve öyle "
         "sunulmaktadır: silhouette, Calinski–Harabasz ve Ward dendrogramı (3.2.5) k = 2'ye, Davies–Bouldin daha büyük k'ya işaret eder; "
         "ölçütler tek bir k'yı dayatmaz.")


def algoritma(rp, R):
    k = R["k03_kumeleme"]
    t = pd.DataFrame(k["algoritmalar"]).set_index("algoritma")
    db = pd.DataFrame(k["dbscan"])
    ks = pd.DataFrame(k["kume_silhouette"]).set_index("kume")
    sg = k["saglamlik"]
    wd = k["ward_son_birlesmeler"]
    ng = R["ek_kitapcik"]["negatif_pay"]
    rp.baslik("3.2.5. Hangi algoritma, ne kadar sağlam?", 3)
    rp.p(f"Beş algoritma aynı 10 bin başvuruda karşılaştırıldı (Tablo {rp.sonraki_tablo()}, Şekil {rp.sonraki_sekil()}).")
    satir = []
    for a, q in t.iterrows():
        satir.append([a, str(int(q.kume)), y(q.gurultu, 0) if q.gurultu > 0 else "–", s(q.silhouette), s(q.DB),
                      f"{y(q.en_kucuk_pay, 0) if q.en_kucuk_pay >= 0.01 else y(q.en_kucuk_pay, 1)} / {y(q.en_buyuk_pay, 0)}",
                      s(q.kararlilik_ARI) if pd.notna(q.kararlilik_ARI) else "–", s(q.KMeans_ile_ARI)])
    satir.append(["HDBSCAN (50, 100, 200)", "0", "%100", "–", "–", "–", "–", "–"])
    rp.tablo_ekle(["Algoritma", "Küme", "Gürültü", "Silhouette", "DB", "En küçük / büyük", "Kararlılık (ARI)", "K-Means ile ARI"], satir,
                  "Kümeleme algoritmaları.", genislikler=[3.6, 1.2, 1.6, 1.8, 1.2, 2.4, 1.9, 1.8], font=8.5)
    rp.sekil_ekle(FIG / "03_silhouette_haritalari.png", "Silhouette haritaları: her yatay şerit bir başvuru, sağa ne kadar uzunsa kendi "
                  "kümesine o kadar iyi oturur; kesikli çizgi ortalama.")
    rp.p(f"**K-Means** en yüksek silhouette'i ({s(t.silhouette['K-Means'])}) ve en yüksek kararlılığı ({s(t.kararlilik_ARI['K-Means'])}) "
         f"verir (burada her algoritma 10 bin başvuruluk örneklemlerle yeniden kurulduğu için değer 3.2.4'tekinden biraz düşüktür). **Gauss karışımı** yakındır ({s(t.silhouette['Gauss karışımı'])}; K-Means ile ARI {s(t.KMeans_ile_ARI['Gauss karışımı'])}). "
         f"**Ward** örnekleme çok duyarlıdır (kararlılık {s(t.kararlilik_ARI['Ward (hiyerarşik)'])}); dendrogramında (Şekil "
         f"{rp.sonraki_sekil()}, solda) en büyük sıçrama son birleşmededir (uzaklık {s(wd[0], 0)}, bir önceki {s(wd[1], 0)}); yani Ward da k = 2'yi "
         f"işaret eder, sonraki birleşmeler ({', '.join(s(v, 0) for v in wd[1:5])}) arasında belirgin bir sıçrama yoktur. **Yoğunluk tabanlı** yöntemler ise farklı bir "
         f"şey söyler: DBSCAN küçük yarıçapta başvuruların {y(db.gurultu[0], 0)}'ini gürültü sayar, yarıçap büyüyünce "
         f"({s(db.eps[2])} ve üstü) her şeyi tek kümede toplar; HDBSCAN hiç küme bulmaz. Yani veride **aralarında boşluk olan adacıklar yoktur**, tek "
         "ve sürekli bir bulut vardır. K-Means'in kümeleri bu bulutun bölgeleridir: yararlı bir bölümleme, ama doğal sınırlarla ayrılmış "
         "gruplar değil. Silhouette'i negatif olan, yani komşu kümeye kendi kümesinden daha yakın duran başvuruların payı da aynı sırayı verir: "
         f"K-Means {y(ng['K-Means'], 0)}, Gauss karışımı {y(ng['Gauss karışımı'], 0)}, Ward {y(ng['Ward (hiyerarşik)'], 0)}, DBSCAN {y(ng['DBSCAN'], 0)} "
         "(gürültü hariç).")
    rp.sekil_ekle(FIG / "03_dendrogram_kdist.png", "Ward dendrogramı (solda) ve DBSCAN için 20. komşuya uzaklık (sağda).", 14.5)
    rp.p(f"Son model 794.989 başvurunun tamamıyla kuruldu; ortalama silhouette {s(k['silhouette'])} (standart sapma "
         f"{s(k['silhouette_sd'], 3)}, beş örneklem). Küme başına silhouette {s(ks.silhouette.min())}–{s(ks.silhouette.max())} arasında ve "
         f"başvuruların {y(k['negatif_silhouette'], 1)}'inde negatiftir; sınır bölgesi geniş ama yanlış yerleşen başvuru azdır.")
    mz = R["ek_kitapcik"]["merkez"]
    q2 = R["ek_kitapcik"]["q_silhouette"]["2"]
    rp.p(f"**Kümeleri hangi eksenler ayırıyor?** Küme merkezleri yalnızca ilk iki bileşende belirgin biçimde ayrışır: PC1'de "
         f"{', '.join(s(m[0]) for m in mz)}, PC2'de {', '.join(s(m[1]) for m in mz)} (sırasıyla Yüksek limitli, Yeni adresli, Yerleşik). PC3–PC5'te üç merkez de "
         f"sıfıra yakındır (mutlak değer en çok {s(max(abs(v) for m in mz for v in m[2:]), 1)}). Yani kümeleri kredi ve adres geçmişi eksenleri ayırır; diğer üç "
         f"eksen başvuruları çeşitlendirir ama kümeleri ayırmaz. Yalnızca ilk iki bileşende kümelemek silhouette'i {s(q2[0])}'e çıkarır; ancak karıştırılmış "
         f"veride de {s(q2[1])} olur, çünkü boyut azaldıkça silhouette kendiliğinden yükselir. Bileşen sayısı kümelere bakılmadan, paralel analizle "
         "belirlendiği için sonradan değiştirilmedi.")
    rp.p(f"**Sağlamlık.** Tablo {rp.sonraki_tablo()} tasarım seçimleri değişince kümelerin ne kadar değiştiğini gösterir. Örneklem büyüklüğü, "
         f"başlangıç noktası ve PCA boyutu az etkiler (ARI {s(min(sg[a] for a in ('PCA 4 bileşen', 'PCA 6 bileşen', 'PCA 12 bileşen')))}"
         f"–{s(sg['Farklı başlangıç (seed), 795 bin'])}); PCA hiç kullanılmasa bile kümeler çok benzerdir "
         f"({s(sg[next(a for a in sg if a.startswith('PCA') and 'sız' in a)])}). Dönüşüm seçimi daha etkilidir: log(1 + x) ile "
         f"{s(sg['log(1+x) dönüşümü'])}, yalnızca z-skoruyla {s(sg['yalnızca z-skoru'])}, ölçeksiz veride {s(sg['Ölçeksiz'])}. Son ikisi, "
         "3.2.1'deki ölçek ve çarpıklık kararlarının kümeleme için belirleyici olduğunu gösterir.")
    rp.tablo_ekle(["Değiştirilen seçim", "Seçilen çözümle ARI"], [[a, s(v)] for a, v in sg.items()],
                  "Tasarım seçimlerine duyarlılık (1 = aynı kümeler).", genislikler=[8.5, 4.0], font=9)


def rq1(rp, R):
    k4 = R["k04_profiller"]
    prof = pd.DataFrame(k4["profil"]).set_index("degisken")
    e2 = pd.read_csv(TAB / "04_eta2.csv", index_col=0)["eta2"].to_dict()
    pay = k4["paylar"]
    rp.baslik("3.2.6. RQ1 — Başvurular hangi profillere ayrılıyor?", 3)
    rp.p(f"Üç küme benzer büyüklüktedir: **{AD[0]}** {y(pay[AD[0]], 0)}, **{AD[1]}** {y(pay[AD[1]], 0)}, **{AD[2]}** {y(pay[AD[2]], 0)}. "
         f"Adlar etikete değil profillere dayanır (Tablo {rp.sonraki_tablo()}, Şekil {rp.sonraki_sekil()}).")
    sec = ["proposed_credit_limit", "credit_risk_score", "income", "current_address_months_count", "bank_months_count",
           "date_of_birth_distinct_emails_4w", "zip_count_4w", "session_length_in_minutes", "prev_address_months_count_eksik",
           "bank_months_count_eksik", "phone_home_valid", "has_other_cards", "housing_status=BA", "housing_status=BC", "housing_status=BE",
           "employment_status=CA", "device_os=windows", "device_os=linux"]
    satir = []
    for c in sec:
        q = prof.loc[c]
        oran = "=" in c or c.endswith("_eksik") or c in ("phone_home_valid", "has_other_cards")
        bic = (lambda v: y(v, 0)) if oran else (lambda v: s(v, 1) if v < 10 else n(v))
        satir.append([ad(c) + (" (pay)" if oran else " (medyan)"), *[bic(q[a]) for a in AD], bic(q["tümü"]), s(e2[c])])
    rp.tablo_ekle(["Özellik", *AD, "Tümü", "η²"], satir, "Küme profilleri (ay 0–5; η²: sütunun varyansının kümelerle açıklanan payı).",
                  genislikler=[5.4, 2.3, 2.2, 2.0, 1.8, 1.5], font=8.5)
    P = lambda c, i: prof.loc[c, AD[i]]
    rp.madde([
        f"**Yüksek limitli:** bankanın önerdiği limit medyanı {n(P('proposed_credit_limit', 0))} (diğerlerinde {n(P('proposed_credit_limit', 1))}), "
        f"iç risk skoru {n(P('credit_risk_score', 0))}; BA konut payı {y(P('housing_status=BA', 0), 0)} (tüm başvurularda "
        f"{y(prof.loc['housing_status=BA', 'tümü'], 0)}), başka kartı olanlar {y(P('has_other_cards', 0), 0)}, Windows payı "
        f"{y(P('device_os=windows', 0), 0)}.",
        f"**Yeni adresli:** mevcut adreste yalnızca {n(P('current_address_months_count', 1))} ay (diğerlerinde "
        f"{n(P('current_address_months_count', 0))} ve {n(P('current_address_months_count', 2))}); önceki adresi boş olanlar "
        f"{y(P('prev_address_months_count_eksik', 1), 0)} (genelde {y(prof.loc['prev_address_months_count_eksik', 'tümü'], 0)}), BC konut "
        f"{y(P('housing_status=BC', 1), 0)}, aynı doğum tarihli e-posta sayısı daha yüksek ({n(P('date_of_birth_distinct_emails_4w', 1))}).",
        f"**Yerleşik:** adreste {n(P('current_address_months_count', 2))} ay, limit {n(P('proposed_credit_limit', 2))}, risk skoru "
        f"{n(P('credit_risk_score', 2))}; {y(P('prev_address_months_count_eksik', 2), 0)}'ünün önceki adresi kayıtlı değildir, BB ve BE konut payı "
        "yüksektir.",
    ])
    rp.sekil_ekle(FIG / "03_kume_dagilimi.png", "Kümeler ilk iki temel bileşende; büyük noktalar küme ortalaması, oklar değişkenlerin yönü.", 11)
    rp.sekil_ekle(FIG / "04_isi_haritasi.png", "Küme ortalamaları (z-skoru; 0 = tüm başvuruların ortalaması).", 11)
    ag = k4["agac"]
    rp.p(f"**Bir başvuruyu kümeye sokan ne?** Kümeleri ayıran değişkenler azdır: önerilen limit (η² {s(e2['proposed_credit_limit'])}), risk "
         f"skoru ({s(e2['credit_risk_score'])}), mevcut adreste süre ({s(e2['current_address_months_count'])}) ve önceki adresin boş olması "
         f"({s(e2['prev_address_months_count_eksik'])}). Derinliği 3 olan karar ağacı üç soruyla çalışır:")
    rp.madde([
        "Önerilen limit 350'nin üstünde mi? Evetse 2., hayırsa 3. soruya geç.",
        "Adreste en az 34 ay ya da risk skoru 142'nin üstünde mi? Evetse **Yüksek limitli**, hayırsa **Yeni adresli**.",
        "Adreste 37 aydan uzun süredir mi? Evetse **Yerleşik**, hayırsa **Yeni adresli**.",
    ], numarali=True)
    rp.p(f"Bu kural, hiç görülmemiş ay 6–7'de başvuruların {y(ag['gelecek'], 0)}'ünü K-Means ile aynı kümeye koyar (beş katlı çapraz "
         f"doğrulamada {y(ag['cv'], 0)}; her başvuruya en büyük kümeyi söylemek {y(ag['taban'], 0)}). 22 özelliğin tamamını kullanan rastgele orman "
         f"{y(ag['rf_gelecek'], 0)}'e çıkar. Banka segmentleri kara kutu olmadan, üç sütunla uygulayabilir.")

    # ------------------------------------------------------------------ dış doğrulama
    tr_ = pd.DataFrame(k4["sahte_egitim"]).set_index("kume")
    te = pd.DataFrame(k4["sahte_gelecek"]).set_index("kume")
    d = k4["dis_dogrulama"]
    rp.baslik("3.2.7. RQ1 — Etiket açılınca: sahtecilik kümelere nasıl dağılıyor?", 3)
    rp.p(f"Kümeler sabitlendikten sonra etiket ilk kez açıldı (Tablo {rp.sonraki_tablo()}, Şekil {rp.sonraki_sekil()}). Kurulumda görülmeyen ay "
         f"6–7'de sahtecilik oranı Yüksek limitli kümede {y(te.oran[AD[0]], 2)}, Yeni adreslide {y(te.oran[AD[1]], 2)}, Yerleşikte "
         f"{y(te.oran[AD[2]], 2)}'dir; en riskli küme en güvenlinin **{s(d['kat_en_yuksek_en_dusuk'], 1)} katı** (%95 GA "
         f"{s(d['kat_ga'][0], 1)}–{s(d['kat_ga'][1], 1)}). Başvuruların {y(te.pay[AD[0]], 0)}'sını tutan bu küme sahte başvuruların "
         f"**{y(te.sahte_payi[AD[0]], 0)}'ünü** barındırır. Farklar kurulum aylarında da aynı yöndedir "
         f"({s(d['kat_egitim'], 1)} kat), yani sonuç tek bir döneme özgü değildir.")
    satir = []
    for ad_, t in (("0–5", tr_), ("6–7", te)):
        for a, q in t.iterrows():
            satir.append([ad_, a, n(q.n), y(q.pay, 1), n(q.sahte), f"{y(q.oran, 2)} [{s(100 * q.alt)}–{s(100 * q.ust)}]", s(q.kat), y(q.sahte_payi, 1)])
    rp.tablo_ekle(["Aylar", "Küme", "Başvuru", "Payı", "Sahte", "Sahte oranı [%95 GA]", "Genele oran", "Sahtelerin payı"], satir,
                  "Kümelerde sahtecilik (etiket yalnızca ölçüm için açıldı).", genislikler=[1.2, 2.8, 1.8, 1.4, 1.4, 3.6, 1.6, 1.8], font=8.5,
                  hiza=["c", "l", "r", "r", "r", "r", "r", "r"])
    rp.sekil_ekle(FIG / "04_sahte_kume.png", "Ay 6–7: kümelerde sahtecilik oranı (solda; kesikli çizgi genel oran) ve kümenin başvurulardaki ve "
                  "sahtelerdeki payı (sağda).")
    rp.p(f"Bu sonucu doğru okumak önemlidir. Kümeler sahteciliğin kendisi **değildir**: kümelerle etiketin örtüşme ölçüsü ARI sıfıra yakındır "
         f"({s(d['ARI'], 3)}; NMI {s(d['NMI'], 3)}), Cramér's V {s(d['V'])}'dir ve Yüksek limitli kümedeki başvuruların da "
         f"{y(1 - te.oran[AD[0]], 1)}'i dürüsttür. Ki-kare testi çok anlamlıdır (p < 0,001) ama bu kadar büyük örneklemde anlamlılık tek başına bir "
         "şey söylemez; bilgi taşıyan ölçü, oranların katı ve payların farkıdır. Kümeleme *hangi başvuru sahte* sorusunu değil, *risk nerede "
         "yoğun* sorusunu yanıtlar. Dolandırıcıların yüksek limitli profilde toplanması, amaçlarının kredi limitini kullanmak olmasıyla "
         "uyumludur; ancak veri nedenselliği göstermez.")

    bg = pd.DataFrame(k4["bagimlilik"]).set_index("deneme")
    rp.p(f"**Sonuç bankanın kendi risk skoruna mı dayanıyor?** `credit_risk_score` bankanın iç skorudur ve geçmişte etiketle kurulmuş olabilir; "
         f"o hâlde \"etiketsiz\" iddiası kısmen zedelenir. Tablo {rp.sonraki_tablo()} bu sütun ve limit çıkarılarak kurulan kümeleri verir. Risk "
         f"skoru olmadan fark {s(bg.kat['Risk skoru olmadan'], 1)} katta kalır (en riskli küme başvuruların "
         f"{y(bg.en_riskli_pay['Risk skoru olmadan'], 0)}'ı, sahtelerin {y(bg.sahte_payi['Risk skoru olmadan'], 0)}'sı); limit de çıkarılınca "
         f"{s(bg.kat['İkisi de olmadan'], 1)} kata iner. Yani farkın kabaca yarısı bankanın başvuru anında zaten ürettiği iki değere, kalanı "
         "adres, konut ve iletişim bilgilerine dayanır. Kümelerin kendisi de değişir (ARI "
         f"{s(bg.ARI['Risk skoru olmadan'])} ve {s(bg.ARI['İkisi de olmadan'])}).")
    rp.tablo_ekle(["Özellik seti", "En riskli / en güvenli", "En riskli kümenin payı", "Sahtelerin payı", "Tam çözümle ARI"],
                  [[a, s(q.kat, 1) + " kat", y(q.en_riskli_pay, 0), y(q.sahte_payi, 0), s(q.ARI)] for a, q in bg.iterrows()],
                  "Risk skoru ve limit olmadan kurulan kümeler (ay 0–5'ten 200 bin başvuruyla kurulum, ay 6–7'de ölçüm).",
                  genislikler=[4.3, 3.2, 3.2, 2.6, 2.4], font=9)

    an = pd.DataFrame(k4["anomali"]).set_index("yontem")
    sup = R["03_modelleme"]["is_etkisi"]["recall_at_5pct_alert"]
    rp.p(f"**Anomali skorları sahteyi tek tek bulabiliyor mu?** Şekil {rp.sonraki_sekil()} ve Tablo {rp.sonraki_tablo()} beş etiketsiz skoru "
         f"verir. En iyisi Isolation Forest'tır: en yüksek skorlu %5 başvuru incelenince sahtelerin {y(an.yakalama_ilk5['Isolation Forest'])}'i "
         f"yakalanır, rastgele incelemenin iki katı; ROC-AUC {s(an.roc_auc['Isolation Forest'])}. PCA yeniden kurma hatası rastgeleden kötüdür "
         f"({y(an.yakalama_ilk5['PCA yeniden kurma hatası'])}). Sahte başvurular uçlarda değil, bulutun içindedir. Karşılaştırma için: aynı veri ve "
         f"aynı test aylarında **etiketle** eğitilen bir LightGBM modeli (Ke vd., 2017) ilk %5'te sahtelerin {y(sup, 0)}'ünü yakalar; bu değer "
         "projenin önceki, denetimli çalışmasından alınmıştır ve burada hiçbir kararda kullanılmaz. Aradaki fark etiketin değerini gösterir: "
         "denetimsiz yöntem bir tespit değil, keşif aracıdır.")
    rp.tablo_ekle(["Skor", "ROC-AUC", "PR-AUC", "İlk %5'te yakalanan [%95 GA]"],
                  [[a, s(q.roc_auc), s(q.pr_auc, 3), f"{y(q.yakalama_ilk5)} [{s(100 * q.alt, 1)}–{s(100 * q.ust, 1)}]"] for a, q in an.iterrows()],
                  "Etiketsiz anomali skorları (ay 0–5'te kuruldu, ay 6–7'de ölçüldü; rastgele inceleme %5, PR-AUC tabanı 0,014).",
                  genislikler=[6.0, 2.2, 2.2, 4.8], font=9)
    rp.sekil_ekle(FIG / "04_anomali.png", "En yüksek skorlu %5 incelendiğinde yakalanan sahte oranı (kesikli çizgi: rastgele inceleme).", 11.5)


def rq2(rp, R):
    z = R["k05_zaman"]
    o = pd.DataFrame(z["oran"]).set_index("ay")
    p = pd.DataFrame(z["pay"]).set_index("ay")
    u = pd.DataFrame(z["uyum"]).set_index("ay")
    psi = {int(a): b for a, b in z["psi"].items()}
    don = z["donuk_ari"]
    rp.baslik("3.2.8. RQ2 — Kümeler zamana dayanıklı mı?", 3)
    rp.p(f"**Büyüklük.** Kümelerin aylık payı oynar (Yüksek limitli {y(p[AD[0]].min(), 0)}–{y(p[AD[0]].max(), 0)}, Yeni adresli "
         f"{y(p[AD[1]].min(), 0)}–{y(p[AD[1]].max(), 0)}), ama kayma PSI'ya göre her ay 0,10'un altındadır (en fazla {s(max(psi.values()))}): "
         "dağılım kararlı sayılır.")
    rp.p(f"**Uyum.** Donmuş kümelere atanan yeni ayların silhouette'i ({s(u.silhouette[6])} ve {s(u.silhouette[7])}) kurulum aylarındaki aralıkta "
         f"({s(u.silhouette[:6].min())}–{s(u.silhouette[:6].max())}) kalır; merkeze ortalama uzaklık yalnızca ay 7'de biraz büyür "
         f"({s(u.merkeze_uzaklik[7])}; kurulumda en çok {s(u.merkeze_uzaklik[:6].max())}).")
    rp.p(f"**Yeniden kurma.** Bu daha zor bir sınavdır: hattın tamamı her ay sıfırdan kuruldu (Şekil {rp.sonraki_sekil()}, sağda). Aylar arası ARI "
         f"ortalama {s(z['ari_ort'])}, en düşük {s(z['ari_min'])}. Donmuş çözümle aylık çözümlerin benzerliği "
         f"{s(min(don.values()))}–{s(max(don.values()))} arasındadır; ay 6–7 birlikte sıfırdan kümelendiğinde eski kümelerle ARI "
         f"{s(z['ari_gelecek_sifirdan'])}'dir. Yani ana yapı korunur ama sınırlar aydan aya oynar; tek aylık veriyle kurulan kümeler daha oynaktır.")
    rp.sekil_ekle(FIG / "05_zaman.png", "Kümelerin aylık payı (solda; gri bölge kurulumda görülmeyen aylar) ve her ay sıfırdan kurulan kümelerin "
                  "birbirine benzerliği (sağda, ARI).")
    rp.p(f"**Anlam.** Etiket açıldığında kümelerin sahtecilik sırası (Yüksek limitli > Yerleşik > Yeni adresli) sekiz ayın "
         f"**{z['tam_sira_ayni']}'inde de aynıdır** (Tablo {rp.sonraki_tablo()}, Şekil {rp.sonraki_sekil()}); en riskli kümenin en güvenliye oranı "
         f"{s(o.kat.min(), 1)} ile {s(o.kat.max(), 1)} kat arasında değişir. Genel sahtecilik oranı ay 0'dan ay 7'ye artarken "
         f"({y(o.genel[0], 2)} → {y(o.genel[7], 2)}) artış mutlak olarak en çok Yüksek limitli kümede olur ({y(o[AD[0]][0], 2)} → {y(o[AD[0]][7], 2)}).")
    rp.tablo_ekle(["Ay", *[str(a) for a in range(8)]],
                  [[a, *[y(o[a][m], 2) for m in range(8)]] for a in AD] + [["Genel", *[y(o.genel[m], 2) for m in range(8)]],
                   ["En riskli / en güvenli", *[s(o.kat[m], 1) for m in range(8)]],
                   ["Yüksek limitlinin sahtelerdeki payı", *[y(v, 0) for v in z["sahte_pay"]]]],
                  "Aylara göre kümelerde sahtecilik oranı.", genislikler=[3.9] + [1.45] * 8, font=8.5)
    rp.sekil_ekle(FIG / "05_aylik_sahte.png", "Kümelerde aylık sahte başvuru oranı.", 11)
    rp.p("**Yanıt.** Büyük ölçüde evet: kümelerin büyüklüğü, iç uyumu ve risk sırası yeni aylara taşınır. Ancak kümeler tek seferlik bir ürün "
         "değildir; sınırların aydan aya oynaması, birkaç ayda bir yeniden kurup ARI ve PSI ile karşılaştırmayı gerektirir.")


def rq3(rp, R):
    a = R["k06_adillik"]
    yk = pd.DataFrame(a["yas_kume"]).set_index("grup")
    g = pd.DataFrame(a["politika"]).set_index("grup")
    on = pd.DataFrame(a["onluk"]).set_index("yas")
    se = pd.DataFrame(a["secenekler"]).set_index("secenek")
    G, Y = "Genç (<50)", "Yaşlı (50+)"
    rp.baslik("3.2.9. RQ3 — Kümeler yaş gruplarına adil mi?", 3)
    rp.p(f"**Yaş iz bırakıyor.** Yaş kümelemeye girmediği hâlde kümelerle ilişkilidir (Cramér's V {s(a['V_grup'])}): 50 yaş ve üstü "
         f"başvuranların {y(yk[AD[0]][Y], 0)}'si, 50 yaş altının {y(yk[AD[0]][G], 0)}'ü Yüksek limitli kümededir; Yeni adresli kümede sıra tersine "
         f"döner ({y(yk[AD[1]][Y], 0)} ve {y(yk[AD[1]][G], 0)}). Kümelerin ortalama yaşı sırasıyla {s(a['ortalama_yas'][AD[0]], 1)}, "
         f"{s(a['ortalama_yas'][AD[1]], 1)} ve {s(a['ortalama_yas'][AD[2]], 1)}'tür. Nedeni, yaşla hafifçe birlikte artan limit ve risk skoru "
         "(Spearman 0,15–0,17) ile mevcut adreste süre (0,16), yaşla ters giden aynı doğum tarihli e-posta sayısıdır (−0,44).")
    rp.p(f"**Dürüst başvuranlar eşit etkilenmiyor.** Banka Yüksek limitli kümeye ek doğrulama uygularsa, ay 6–7'de dürüst 50 yaş ve üstü "
         f"başvuranların {y(g.FPR[Y], 1)}'i, 50 yaş altının {y(g.FPR[G], 1)}'i bu ek adımdan geçer; yani yaşlı ve dürüst başvuran "
         f"{s(g.FPR[Y] / g.FPR[G], 1)} kat daha sık etkilenir. FPR oranı **{s(a['fpr_orani'])}** (%95 GA {s(a['fpr_orani_ga'][0])}–"
         f"{s(a['fpr_orani_ga'][1])}), 0,80 kuralının altındadır. Şekil {rp.sonraki_sekil()}'de (solda) oran 10'lu yaşlarda "
         f"{y(on.FPR[10], 0)}'den 50'lilerde {y(on.FPR[50], 0)}'e çıkar, sonra hafifçe iner. Bu politika zaten geniştir: başvuruların "
         f"{y(a['isaretlenen'], 0)}'sına dokunur; bu yüzden yalnızca hafif bir doğrulama adımı (ör. görüntülü kimlik) için anlamlıdır.")
    rp.sekil_ekle(FIG / "06_adillik.png", "Dürüst başvuranın Yüksek limitli kümeye düşme oranı (solda; koyu: 50 yaş ve üstü) ve seçeneklerin FPR "
                  "oranı (sağda; kesikli çizgi 0,80 kuralı).")
    rp.p(f"**Seçenekler** (Tablo {rp.sonraki_tablo()}). Yaşın en güçlü vekilini çıkarmak eşitsizliği değiştirmez "
         f"({s(se.FPR_orani['Yaşın vekili çıksa'])}): yaşı taşıyan başka sütunlar vardır. Yaşı kümelemeye eklemek oranı "
         f"{s(se.FPR_orani['Yaş kümelemeye eklense'])}'ye çıkarır, ilk bakışta çözüm gibi görünür; ama kümeler artık yaşa göre ayrışır (küme × yaş V "
         f"{s(se.V_yas['Seçilen (yaş yok)'])} → {s(se.V_yas['Yaş kümelemeye eklense'])}, eski kümelerle ARI {s(se.ARI['Yaş kümelemeye eklense'])}) ve "
         f"yakalama {y(se.yakalama['Seçilen (yaş yok)'])}'ten {y(se.yakalama['Yaş kümelemeye eklense'])}'e düşer. **Gruba özel sınır** en iyi "
         f"ödünleşimi verir: her yaş grubunda aynı oranda başvuru riskli küme merkezine yakınlığa göre seçilir; FPR oranı "
         f"{s(se.FPR_orani['Gruba özel sınır'])}, bedeli yakalamada "
         f"{s(100 * (se.yakalama['Seçilen (yaş yok)'] - se.yakalama['Gruba özel sınır']), 1)} puandır. Bu seçenek kararda yaşı açıkça kullanır; hukuki ve "
         "etik açıdan bankanın vereceği bir politika kararıdır.")
    rp.tablo_ekle(["Seçenek", "FPR (50 altı)", "FPR (50+)", "FPR oranı", "Yakalanan sahte", "Dokunulan başvuru"],
                  [[i, y(q.FPR_genc), y(q.FPR_yasli), s(q.FPR_orani), y(q.yakalama), y(q.isaretlenen)] for i, q in se.iterrows()],
                  "Yaş adilliği seçenekleri (ay 6–7).", genislikler=[4.5, 2.2, 2.0, 1.9, 2.5, 2.6], font=9)
    rp.p("**Yanıt.** Hayır; yaş hiç verilmese bile kümeler yaşı dolaylı taşır ve riskli kümeye uygulanan bir kural dürüst yaşlı başvuranlara daha "
         "çok yük bindirir. Korunan özelliği çıkarmak adilliği sağlamaz; ölçmek ve bilinçli bir sınır koymak gerekir.")
