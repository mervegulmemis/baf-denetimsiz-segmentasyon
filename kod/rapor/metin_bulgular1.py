"""Rapor metni — 3.1 Descriptive Analysis, 3.2.1 ön işleme, 3.2.2 özellik hunisi ve iki tuzak (denetimsiz sürüm)."""
from __future__ import annotations

import pandas as pd

from metin_ortak import FIG, TAB, n, s, y

TR = {
    "income": "Gelir (desil)", "name_email_similarity": "E-posta–isim benzerliği",
    "prev_address_months_count": "Önceki adreste süre", "current_address_months_count": "Mevcut adreste süre",
    "customer_age": "Yaş", "days_since_request": "Başvurudan beri gün", "intended_balcon_amount": "Başlangıç tutarı",
    "zip_count_4w": "Posta kodunda başvuru (4 hf)", "velocity_6h": "Başvuru hızı (6 sa)",
    "velocity_24h": "Başvuru hızı (24 sa)", "velocity_4w": "Başvuru hızı (4 hf)",
    "bank_branch_count_8w": "Şubede başvuru (8 hf)", "date_of_birth_distinct_emails_4w": "Aynı doğum tarihli e-posta",
    "credit_risk_score": "Kredi risk skoru", "bank_months_count": "Önceki hesap yaşı",
    "proposed_credit_limit": "Önerilen kredi limiti", "session_length_in_minutes": "Oturum süresi",
    "device_distinct_emails_8w": "Cihazda farklı e-posta", "payment_type": "Ödeme planı", "source": "Kanal",
    "foreign_request": "Yurt dışından başvuru", "device_fraud_count": "Cihazın sahtecilik sayısı", "month": "Ay",
    "fraud_bool": "Sahte başvuru etiketi", "prev_address_months_count_eksik": "Önceki adres boş",
    "bank_months_count_eksik": "Önceki hesap yok", "intended_balcon_amount_eksik": "Başlangıç tutarı boş",
    "email_is_free": "Ücretsiz e-posta", "phone_home_valid": "Ev telefonu geçerli", "phone_mobile_valid": "Cep telefonu geçerli",
    "has_other_cards": "Başka kartı var", "keep_alive_session": "Oturumu açık tutuyor", "basvuru_gecikmeli": "Başvuru ≥ 1 gün bekledi",
}
KAT = {"employment_status": "İstihdam", "housing_status": "Konut", "device_os": "Cihaz"}


def ad(c: str) -> str:
    if "=" in c:
        a, b = c.split("=")
        return f"{KAT.get(a, a)} {b}"
    return TR.get(c, c)


def tanimlayici(rp, R):
    r1 = R["k01_tanimlayici"]
    g = r1["genel"]
    ay = pd.Series({int(k): v for k, v in r1["aylik_hacim"].items()})
    ek = r1["eksik"]
    bet = pd.read_csv(TAB / "01_betimsel_istatistik.csv", index_col=0)
    kat = pd.read_csv(TAB / "01_kategorik_pay.csv", index_col=0).set_index(["degisken", "duzey"])["pay"]
    sa = r1["spearman_ay"]

    rp.bolum_baslat(3, "Results (Bulgular)")
    rp.baslik("3.1. Descriptive Analysis (Tanımlayıcı Analiz)", 2)
    rp.p("Bu bölümde etiket kullanılmaz; amaç, kümelemeyi etkileyecek veri özelliklerini (ölçek, çarpıklık, eksiklik, "
         "tekrar, zamana bağlılık) tanımaktır.")

    rp.baslik("3.1.1. Başvuru hacmi ve zaman", 3)
    rp.p(f"Şekil {rp.sonraki_sekil()} aylık başvuru sayısını gösterir. Hacim 3. ayda {n(ay[3])} ile tepe yapar, 7. ayda "
         f"{n(ay[7])}'e iner. Kümeler mavi aylarla (0–5; {n(ay[:6].sum())} başvuru) kurulur, turuncu aylar (6–7; "
         f"{n(ay[6:].sum())} başvuru) gelecek olarak saklanır.")
    rp.sekil_ekle(FIG / "01_aylik_hacim.png", "Aylık başvuru sayısı (mavi: kümelerin kurulduğu aylar, turuncu: gelecek).", 11.5)

    rp.baslik("3.1.2. Sayısal özelliklerde merkezi eğilim ve yayılım", 3)
    rp.p(f"Tablo {rp.sonraki_tablo()} sayısal özelliklerin özet istatistiklerini verir (eksik kodlar hesaplamadan "
         "çıkarılmıştır).")
    satir = []
    for c in bet.index:
        r = bet.loc[c]
        nd = 2 if abs(r.medyan) < 10 else 0
        satir.append([TR.get(c, c), s(r.ortalama, nd), s(r.medyan, nd), s(r["std"], nd), s(r.Q1, nd), s(r.Q3, nd), s(r.carpiklik, 2)])
    rp.tablo_ekle(["Özellik", "Ortalama", "Medyan", "Std. sapma", "Q1", "Q3", "Çarpıklık"], satir,
                  "Sayısal özelliklerin betimsel istatistikleri.", genislikler=[4.7, 1.9, 1.8, 1.9, 1.7, 1.8, 1.7], font=8.5)
    rp.p("Kümeleme açısından üç gözlem önemlidir. **Ölçekler çok farklıdır:** e-posta–isim benzerliği 0–1 arasında, posta "
         f"kodunda başvuru sayısının standart sapması {n(bet.loc['zip_count_4w', 'std'])}'dir; ölçeklenmezse uzaklığı büyük sayılar "
         "belirler. **Dağılımlar çarpıktır:** başvurudan beri geçen gün "
         f"({s(bet.loc['days_since_request', 'carpiklik'], 1)}), oturum süresi "
         f"({s(bet.loc['session_length_in_minutes', 'carpiklik'], 1)}) ve şubede başvuru "
         f"({s(bet.loc['bank_branch_count_8w', 'carpiklik'], 1)}) çok sağa çarpıktır; ortalama ile medyan arasındaki büyük fark (ör. "
         f"şubede başvuru: ortalama {n(bet.loc['bank_branch_count_8w', 'ortalama'])}, medyan {n(bet.loc['bank_branch_count_8w', 'medyan'])}) uç "
         "değerlerin ortalamayı çektiğini gösterir — Cours 2'deki \"aynı ortalama aynı dağılım demek değildir\" uyarısının somut "
         "örneği (Uluer ve Orman, 2019). **Bazı sütunlar neredeyse ayrıktır:** önerilen kredi limiti 12 farklı değer alır ve medyanı en "
         "küçük değerlerden biri olan 200'dür; cihazda farklı e-posta sayısı neredeyse hep 1'dir.")
    rp.sekil_ekle(FIG / "01_sayisal_dagilim.png", "Sayısal özelliklerin dağılımı (etiketsiz; uç yüzde yarımlar kırpılmış).")
    rp.p(f"Şekil {rp.bolum}.{rp.sekil} biçimleri gösterir: e-posta–isim benzerliği ve önceki hesap yaşı iki tepelidir, başvuru hızı (4 "
         "hf) çok tepelidir. Son sütunun tepeleri farklı ayları yansıtır (bkz. 3.1.5); bu, kümelemenin takvimi \"bulabileceğinin\" ilk "
         "işaretidir.")

    rp.baslik("3.1.3. Kategorik ve ikili özellikler", 3)
    rp.p(f"Şekil {rp.sonraki_sekil()} düzey paylarını verir. Kanal ({y(kat[('source', 'INTERNET')])} internet), yurt dışından başvuru "
         f"({y(kat[('foreign_request', 'Hayır')])} hayır) ve cihazda farklı e-posta neredeyse sabittir; bir kümeyi diğerinden ayırmaya "
         f"yetecek çeşitlilik taşımazlar. Konut durumunda BC ({y(kat[('housing_status', 'BC')])}) ve BB "
         f"({y(kat[('housing_status', 'BB')])}), istihdamda CA ({y(kat[('employment_status', 'CA')])}) en sık düzeylerdir. Kategoriler "
         "anonimdir; düzeylerin iş anlamı bilinmez.")
    rp.sekil_ekle(FIG / "01_kategorik_pay.png", "Kategorik ve ikili özelliklerin düzey payları.")

    rp.baslik("3.1.4. Eksik değerler", 3)
    rp.p(f"Altı sütunda eksiklik vardır (Şekil {rp.sonraki_sekil()}). **Başlangıç transfer tutarı** "
         f"({y(ek['intended_balcon_amount'])}) ve **önceki adreste süre** ({y(ek['prev_address_months_count'])}) çoğunlukla boştur; "
         f"**önceki hesap yaşı** başvuruların {y(ek['bank_months_count'])}'inde yoktur. Diğer üç sütunda eksiklik %1'in altındadır. "
         "İlk ikisinde doldurulan değer gözlenenden çok olacağı için değerleri değil, yalnızca eksik olup olmadıkları kümelemeye "
         "girer (3.2.2).")
    rp.sekil_ekle(FIG / "01_eksik.png", "Eksik değer oranı.", 11.5)

    rp.baslik("3.1.5. Korelasyon", 3)
    rp.p(f"Şekil {rp.sonraki_sekil()} Spearman sıra korelasyon matrisini gösterir. Sayısal özellikler arasında güçlü tekrar azdır; en "
         "yüksek ilişkiler kredi risk skoru ile önerilen limit (0,63), üç başvuru hızı özelliğinin kendi arası (0,40–0,55) ve yaş ile "
         "aynı doğum tarihli e-posta sayısı (−0,44) arasındadır. Son ilişki RQ3 için önemlidir: yaş kümelemeye girmese de bu sütun onu "
         "dolaylı olarak taşır. En dikkat çekici bulgu **ay** satırındadır: başvuru hızı (4 hf) ile ay arasındaki korelasyon "
         f"{s(sa['velocity_4w'])}, başvuru hızı (24 sa) ile {s(sa['velocity_24h'])}. Bu özellikler fiilen bir zaman damgası gibi "
         "davranır.")
    rp.sekil_ekle(FIG / "01_korelasyon.png", "Spearman korelasyon matrisi (|r| ≥ 0,3 olan değerler yazılıdır).", 14)

    rp.baslik("3.1.6. Veri kalitesi", 3)
    kal = pd.read_csv(TAB / "01_veri_kalitesi.csv", index_col=0)
    rp.p(f"Tablo {rp.sonraki_tablo()} Cours 3'teki altı veri kalitesi boyutuna göre bulguları özetler.")
    rp.tablo_ekle(["Boyut", "Bulgu"], [[i, r.bulgu] for i, r in kal.iterrows()],
                  "Veri kalitesinin altı boyutu.", genislikler=[3.6, 11.9], font=8.5, hiza=["l", "l"])


def onisleme(rp, R):
    r = R["k02_on_isleme"]
    rp.baslik("3.2. Analysis for Answering Research Questions (Araştırma Sorularının Analizi)", 2)
    rp.p("Bu bölüm önce kümelemenin üzerine kurulduğu kararları (ön işleme, özellik seçimi, PCA, küme sayısı, algoritma), sonra üç "
         "araştırma sorusunun yanıtlarını verir. Kararların hiçbiri etiketi görmez.")
    rp.baslik("3.2.1. Ön işleme kararları", 3)
    mek = pd.DataFrame(r["mekanizma"]).set_index("degisken")
    rp.p(f"**Eksik verinin mekanizması.** Tablo {rp.sonraki_tablo()} iki sınamayı verir. Eksiklik göstergesi ile konut durumu arasındaki "
         "ilişki beş sütunun hepsinde anlamlıdır (p < 0,001); yani eksiklik **MCAR değildir**. Örneklem büyük olduğu için p-değeri tek "
         "başına yetmez; etki büyüklüğü de farklıdır: Cramér's V önceki adreste "
         f"{s(mek.loc['prev_address_months_count', 'cramers_v_konut'])}, oturum süresinde yalnızca "
         f"{s(mek.loc['session_length_in_minutes', 'cramers_v_konut'])}. Eksikliğin diğer gözlenen sütunlardan tahmin edilebilirliği ise "
         f"{s(mek.eksikligi_tahmin_AUC.min())}–{s(mek.eksikligi_tahmin_AUC.max())} ROC-AUC ile yüksektir; bu, eksikliğin büyük ölçüde "
         "gözlenen değişkenlerle açıklandığını, yani **MAR** ile uyumlu olduğunu gösterir. Bazı eksiklikler **yapısal**dır: önceki hesabı "
         "olmayan birinin hesap yaşı tanımsızdır. MNAR doğrudan sınanamaz.")
    rp.tablo_ekle(["Sütun", "Eksik oranı", "Ki-kare p", "Cramér's V (konut)", "Eksikliği tahmin AUC"],
                  [[TR.get(c, c), y(q.eksik_orani, 1), "< 0,001" if q.p < 0.001 else s(q.p, 3), s(q.cramers_v_konut), s(q.eksikligi_tahmin_AUC)]
                   for c, q in mek.iterrows()],
                  "Eksik veri mekanizması sınamaları.", genislikler=[4.6, 2.4, 2.4, 3.0, 3.1], font=9)

    dol = pd.DataFrame(r["doldurma"]).set_index("yontem")
    kalan = r["satir_silme"]["kalan_satir_orani"]
    rp.p(f"**Doldurma.** Satırı silmek (Cours 3, yöntem 1) uygulanamaz: altı sütunun hepsi dolu olan başvurular verinin yalnızca "
         f"{y(kalan)}'idir. Elle doldurmak (yöntem 2) bir milyon satırda mümkün değildir. Kalan yöntemler sakla–tahmin et deneyiyle "
         f"karşılaştırıldı (Tablo {rp.sonraki_tablo()}).")
    satir = [[a, s(q.hata_current_address_months_count), s(q.hata_bank_months_count), s(q.hata_session_length_in_minutes), s(q.hata_ort),
              "referans" if a == "Medyan" else s(q.ARI_medyana_gore)] for a, q in dol.iterrows()]
    rp.tablo_ekle(["Yöntem", "Mevcut adres", "Hesap yaşı", "Oturum", "Ortalama hata", "Kümeler (ARI)"], satir,
                  "Doldurma yöntemleri: gizlenen hücrelerde mutlak hata (standart sapma cinsinden) ve seçilen yöntemin kümeleriyle "
                  "benzerlik.", genislikler=[4.8, 2.2, 2.0, 1.9, 2.3, 2.3], font=8.5)
    rp.p(f"En küçük ortalama hatayı **medyan** verir ({s(dol.loc['Medyan', 'hata_ort'])}); k-en yakın komşu ve IterativeImputer daha "
         "karmaşık oldukları hâlde onu geçemez, çünkü sütunlar birbirinden büyük ölçüde bağımsız bilgi taşır. Ortalama, k-en yakın komşu "
         f"ve IterativeImputer ile kurulan kümeler seçilenle neredeyse aynıdır (ARI {s(dol.ARI_medyana_gore.drop(['Medyan', 'Genel sabit (-1)']).min())}"
         f"–{s(dol.ARI_medyana_gore.drop(['Medyan', 'Genel sabit (-1)']).max())}). Ham -1 kodunu bırakmak ise kümeleri tamamen değiştirir (ARI "
         f"{s(dol.loc['Genel sabit (-1)', 'ARI_medyana_gore'])}): -1, dönüşümden sonra gerçek değerlerden uzakta yapay bir yığın oluşturur ve "
         "kümeler bu yığının etrafında kurulur. Bu ölçüldü: -1 bırakılınca önceki hesabı olmayan başvuruların "
         f"{y(R['ek_kitapcik']['eksi_bir']['-1']['eksiklerin_en_buyuk_kumesi'], 0)}'si tek bir kümede toplanır; küme ile \"önceki hesap yok\" göstergesi arasındaki "
         f"Cramér's V {s(R['ek_kitapcik']['eksi_bir']['medyan']['V'])}'ten {s(R['ek_kitapcik']['eksi_bir']['-1']['V'])}'e çıkar. Kümeleme \"kim\" yerine \"hangi hücre boş\" "
         "sorusunu yanıtlamaya başlar. Bu yüzden **medyan + eksiklik göstergesi** seçildi; gösterge, \"bu bilgi yoktu\" gerçeğini "
         "kaybetmeden tutar.")

    ayk = r["aykiri"]
    rp.p(f"**Aykırı değerler.** IQR kuralına göre başvuruların {y(ayk['en_az_bir_IQR_satir_18'])}'i 18 sayısal sütunun en az birinde "
         "aykırıdır; silmek verinin yarısından fazlasını atmak demektir. Bu satırlar hatalı değil, çarpık dağılımların doğal uçlarıdır. "
         "Silmek yerine her sütun %0,5–%99,5 yüzdeliklerinde kırpıldı; böylece tek bir uç değerin küme merkezini çekmesi önlendi.")

    ham = r["uzaklik_payi_ham"]
    ik = list(ham.items())
    car = r["carpiklik_ort"]
    rp.p(f"**Ölçekleme ve çarpıklık.** Ölçeklenmemiş veride iki başvuru arasındaki ortalama kare uzaklığın {y(ik[0][1], 0)}'u tek bir "
         f"sütundan ({ad(ik[0][0]).lower()}), {y(ik[0][1] + ik[1][1] + ik[2][1], 1)}'i üç sütundan gelir (Şekil {rp.sonraki_sekil()}, solda); diğer "
         "31 sütun kümelemeye fiilen katılmaz. z-skorundan sonra hiçbir sütunun payı "
         f"{y(max(r['uzaklik_payi_donusmus'].values()), 1)}'i aşmaz. Çarpıklıkta Yeo–Johnson, log(1 + x)'ten daha iyidir: on sayısal sütunda "
         f"ortalama |çarpıklık| ham veride {s(car['ham'])}, log ile {s(car['log'])}, Yeo–Johnson ile {s(car['yeo_johnson'])}. Başvurudan beri "
         "geçen gün hiçbir dönüşümle düzelmediği için (çarpıklık 9,1 → 2,5) \"en az bir gün bekledi mi\" 0/1 sütununa ayrıklaştırıldı.")
    rp.sekil_ekle(FIG / "02_olcek_carpiklik.png", "Ölçeksiz uzaklığın hangi sütunlardan geldiği (solda) ve oturum süresinin Yeo–Johnson "
                  "öncesi ve sonrası dağılımı (ortada, sağda).")

    # ------------------------------------------------------------------ huni ve tuzaklar
    rp.baslik("3.2.2. Özellik hunisi ve iki tuzak", 3)
    rp.p(f"Kurallar uygulandığında 32 sütundan **{r['n_ozellik']} özellik** kaldı (Tablo {rp.sonraki_tablo()}): 10 sayısal, 1 ayrıklaştırılmış, 5 "
         f"ikili, 3 eksiklik göstergesi ve 3 kategorik. One-hot kodlamayla girdi matrisi {r['n_sutun']} sütun oldu.")
    KURAL = {"Etiket: gizli": "gizlendi", "Zaman": "gizlendi", "Tek değer": "sabit", "Neredeyse sabit": "neredeyse sabit",
             "Zamana kayıyor (PSI)": "zamana kayıyor", "Yarıdan fazlası eksik": "yarıdan fazlası eksik",
             "Aynı bilgiyi tekrar ediyor (ρ)": "tekrar ediyor", "Korunan özellik": "korunan özellik"}

    def olcu(q):
        d, k = q["deger"], q["kural"]
        if k.startswith("Neredeyse"):
            return f"tek değerin payı {y(float(d))}"
        if "PSI" in k:
            return f"PSI {s(float(d))}"
        if "Yarıdan" in k:
            return f"{y(float(d.split(';')[0]))} eksik; göstergesi kaldı"
        if "ρ" in k:
            return f"ρ = {s(float(d))} (eksiklik göstergesiyle)"
        return d
    rp.tablo_ekle(["Elenen sütun", "Kural", "Ölçü"], [[TR.get(q["sutun"], q["sutun"]), KURAL[q["kural"]], olcu(q)] for q in r["elenen"]],
                  "Kümelemeye girmeyen sütunlar ve gerekçeleri.", genislikler=[5.2, 4.2, 6.1], font=9, hiza=["l", "l", "l"])
    tz, tt = r["tuzak"]["zaman"], r["tuzak"]["tekrar"]
    rp.p("Hunideki iki kural, ilk denemelerde düşülen iki tuzaktan doğdu. Aynı hat (PCA 5 bileşen, K-Means 3 küme, 100 bin başvuru) "
         "kurallar olmadan da çalıştırıldı:")
    rp.madde([
        f"**Zaman tuzağı.** Üç başvuru hızı sütunu eklendiğinde bir kümenin aydaki payı ay 0'dan ay 5'e %69'dan %4'e iner "
        f"(Şekil {rp.sonraki_sekil()}); kümeler başvuranı değil takvimi öğrenmiştir (küme × ay Cramér's V {s(tz['V_ay_once'])}). Sütunlar "
        f"çıkınca V {s(tz['V_ay_sonra'])}'e, en büyük pay oynaması {s(100 * tz['pay_kaymasi_once'], 0)} puandan "
        f"{s(100 * tz['pay_kaymasi_sonra'], 0)} puana iner.",
        f"**Tekrar tuzağı.** Ödeme planının AC ve AA düzeyleri, \"önceki hesap yok\" ve \"başlangıç tutarı boş\" göstergeleriyle neredeyse "
        f"aynı bilgiyi taşır (ρ = 0,91). İkisi birlikte girince kümeler ödeme planına göre ayrılır (küme × ödeme planı V "
        f"{s(tt['V_odeme_once'])}); ödeme planı çıkınca V {s(tt['V_odeme_sonra'])}'ye düşer.",
    ])
    rp.sekil_ekle(FIG / "02_zaman_tuzagi.png", "Kümelerin aylık payı: başvuru hızı sütunlarıyla (solda) ve onlar olmadan (sağda). Renkler iki "
                  "panelde farklı kümeleri gösterir.", 14)
