"""El kitapçığı: slayt slayt grafik anlatımı, neden-sonuç zinciri ve elle hesaplanan kavram örnekleri.
Sayılar outputs/results.json ve tablolardan gelir; el_kitapcigi.py bu modülü çağırır."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from metin_ortak import OUT, TAB, n, s, y

GORSEL = Path(__file__).resolve().parent / "slayt_gorselleri"
R = json.loads((OUT / "results.json").read_text())
K2, K3, K4, K5, K6, EK = (R[a] for a in ("k02_on_isleme", "k03_kumeleme", "k04_profiller", "k05_zaman", "k06_adillik", "ek_kitapcik"))
AD = ["Yüksek limitli", "Yeni adresli", "Yerleşik"]
ks = pd.DataFrame(K3["k_secimi"]).set_index("k")
al = pd.DataFrame(K3["algoritmalar"]).set_index("algoritma")
sg = K3["saglamlik"]
te = pd.DataFrame(K4["sahte_gelecek"]).set_index("kume")
dis = K4["dis_dogrulama"]
bg = pd.DataFrame(K4["bagimlilik"]).set_index("deneme")
pr = pd.DataFrame(K4["profil"]).set_index("degisken")
zt = pd.DataFrame(K4["zort"]).set_index("degisken")
e2 = pd.read_csv(TAB / "04_eta2.csv", index_col=0)["eta2"].to_dict()
dol = pd.DataFrame(K2["doldurma"]).set_index("yontem")
mek = pd.DataFrame(K2["mekanizma"]).set_index("degisken")
tz, tt = K2["tuzak"]["zaman"], K2["tuzak"]["tekrar"]
once = pd.read_csv(TAB / "02_tuzak_ay_once.csv", index_col=0)
sonra = pd.read_csv(TAB / "02_tuzak_ay_sonra.csv", index_col=0)
zo = pd.DataFrame(K5["oran"]).set_index("ay")
arim = np.array(K5["ari_matris"])
on = pd.DataFrame(K6["onluk"]).set_index("yas")
gp = pd.DataFrame(K6["politika"]).set_index("grup")
se = pd.DataFrame(K6["secenekler"]).set_index("secenek")
an = pd.DataFrame(K4["anomali"]).set_index("yontem")
car = K2["carpiklik_ort"]
uz = list(K2["uzaklik_payi_ham"].values())
ag = K4["agac"]
G, Y_ = "Genç (<50)", "Yaşlı (50+)"
kat = s(dis["kat_en_yuksek_en_dusuk"], 1)
PCASIZ = sg[next(a for a in sg if a.startswith("PCA") and "sız" in a)]
SUP = R["03_modelleme"]["is_etkisi"]["recall_at_5pct_alert"]
P = lambda c, i: pr.loc[c, AD[i]]
v_once = (once.max() - once.min()).idxmax()
v_sonra = (sonra.max() - sonra.min()).idxmax()
bos = EK["bos30"]
BEDEL = s(100 * (se.yakalama["Seçilen (yaş yok)"] - se.yakalama["Gruba özel sınır"]), 1)


def gorsel(rp, no, genislik=11.2):
    par = rp.doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.keep_with_next = True
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.line_spacing = 1.0
    par.add_run().add_picture(str(GORSEL / f"slayt_{no:02d}.jpg"), width=Cm(genislik))


def etiket(rp, ad, metin):
    rp.p(f"**{ad}** {metin}", after=4)


def tirnak(c):
    """Başında ○ olan cümle isteğe bağlıdır."""
    return f"*(vaktin varsa)* \"{c[2:]}\"" if c.startswith("○ ") else f"\"{c}\""


def soyle(rp, cumleler, baslik="Söyleyeceğim cümleler"):
    rp.p(f"**{baslik}:**", after=2, keep_next=True)
    rp.madde([tirnak(c) for c in cumleler])


def sorular(rp, qa):
    rp.p("**Hoca bu grafiğe bakıp sorarsa:**", after=2, keep_next=True)
    for q, c in qa:
        rp.p(f"**{q}** {c}", after=3)


def slayt(rp, no, baslik, sure, gor, cumle, yorum, qa, dikkat=None, gecis=None, grafikler=None):
    """gor: metin (ne görüyoruz) ya da liste (açılış cümleleri; grafikler tek tek anlatılır)."""
    acilis, gor = (gor, None) if isinstance(gor, list) else (None, gor)
    h = rp.baslik(f"Slayt {no} · {baslik} ({sure})", 2)
    if no > 1:                                   # her slayt yeni sayfada: çalışırken sayfa sayfa ilerle
        h.paragraph_format.page_break_before = True
    gorsel(rp, no, {13: 9.6, 14: 9.6}.get(no, 11.2))
    if gor:
        etiket(rp, "Ne görüyoruz:", gor)
    if acilis:
        soyle(rp, acilis, "Açarken söyleyeceğim")
    if grafikler:
        for g_ad, g_gor, g_cumle in grafikler:
            rp.p(f"**{g_ad}.** {g_gor}", after=2, keep_next=True)
            rp.madde([tirnak(c) for c in g_cumle])
    if cumle:
        soyle(rp, cumle, "Söyleyeceğim cümleler" if not grafikler else "Bağlarken söyleyeceğim")
    etiket(rp, "Ne anlama geliyor:", yorum)
    if qa:
        sorular(rp, qa)
    if dikkat:
        etiket(rp, "Dikkat:", dikkat)
    if gecis:
        etiket(rp, "Geçiş cümlesi:", f"\"{gecis}\"")


def grafik_anlatimi(rp):
    rp.p("Her grafiği aynı dört adımda anlat; sıra aklında kalırsa cümleler kendiliğinden gelir:")
    rp.tablo_ekle(["Adım", "Kalıp cümle", "Örnek (9. slayt, silhouette)"], [
        ["1 · Eksen", "\"Yatayda …, dikeyde … var; renkler …\"", "\"Yatayda küme sayısı, dikeyde silhouette; gri çizgi karıştırılmış veri.\""],
        ["2 · Desen", "\"Burada gördüğümüz şey …\"", "\"İki çizgi de var ama lacivert hep üstte.\""],
        ["3 · Neden", "\"Bunun nedeni …\"", "\"Yapısız bir bulutu bölmek bile pozitif değer verir; aradaki fark gerçek yapı.\""],
        ["4 · Sonuç", "\"Bu yüzden …\"", "\"Bu yüzden silhouette'e tek başına güvenmedim, kararlılığa da baktım.\""],
    ], "Grafik anlatmanın dört adımı.", genislikler=[2.2, 5.3, 8.0], font=9, hiza=["l", "l", "l"])
    rp.p("Aşağıda sunumdaki her slaydın görüntüsü, o grafikte söyleyeceğin cümleler, grafiğin ne anlama geldiği ve o grafiğe bakan birinin "
         "sorabileceği sorular var. Cümleleri ezberlemek yerine her grafikten **bir sayı ve bir nedeni** aklında tut. *(vaktin varsa)* yazan cümleler "
         "isteğe bağlıdır; işaretsiz cümleler yaklaşık 13 dakika sürer, hepsini söylersen 15 dakikayı aşabilir.")

    # ------------------------------------------------------------ 1-2
    slayt(rp, 1, "Kapak", "15 sn", None, [
        "Merhaba, ben Merve Gül Memiş. Bugün bir bankanın online hesap başvurularında, hangi başvurunun sahte olduğunu hiç bilmeden ne öğrenebileceğimizi anlatacağım.",
        "Başlıktaki 'etiket olmadan' ifadesi projenin özü: verideki doğru cevabı sakladım, en sonda açtım."],
        "Dinleyiciye daha ilk cümlede projenin denetimsiz olduğunu söylemiş oluyorsun; \"etiket var, neden kullanmadın\" sorusunu baştan karşılarsın.", None)
    slayt(rp, 2, "Neden bu proje", "1 dk",
          "Üstte üç kart (sorun, ölçek, neden etiketsiz), altta iş sorusu ve üç araştırma sorusu.", [
        "Hesap açmak beş dakika sürüyor; sahte hesap açmak da. Bu hesaplarla kredi limiti boşaltılıyor, para aklanıyor.",
        "Ortadaki sayı ölçeği gösteriyor: yüzde 1,1. Yani her 90 başvurudan biri sahte; hepsini insan gözüyle incelemek mümkün değil.",
        "Sağdaki kart projenin gerekçesi: sahte olduğu çoğu zaman sonradan anlaşılıyor, yeni bir yöntemin ise hiç etiketi yok. Etiket gelene kadar bankanın elinde yalnızca başvurunun kendisi var.",
        "Bu yüzden sorum şu: hiç etiket yokken başvuruları gruplayıp riskin nerede yoğunlaştığını görebilir miyiz? Üç araştırma sorusu bunu açıyor: profiller, zaman ve yaş adilliği."],
        "%1,1 burada yalnızca problemi tanıtmak için var; kümeleme bu sayıyı hiç kullanmıyor.",
        [("Yüzde 1,1'i biliyorsan etikete bakmış olmuyor musun?", "Bu veri setinin yayımlanmış tanıtım bilgisi. Hangi başvurunun sahte olduğu hiçbir kararda kullanılmadı.")],
        gecis="Önce elimdeki verinin neye benzediğine bakalım.")

    # ------------------------------------------------------------ 3
    ex = {x["satir"]: x for x in EK["excel"]}
    slayt(rp, 3, "Ham veri", "45 sn",
          "Base.csv'nin 32 sütunu üç blokta (A–K, L–V, W–AF). Satırlar dosyadan birebir: 2, 3, 4 ilk üç başvuru; kalın çizginin altındaki 45 ve 142 dosyadaki ilk iki sahte başvuru.", [
        "Her satır bir başvuru, her sütun başvuru hakkında bir bilgi: 1 milyon satır, 32 sütun, 8 ay.",
        "Turuncu sütun etiket; onu kümelemeden sakladım. Mavi sütun ay; yalnızca zamana dayanıklılığı sınamak için kullandım. Gri sütun hep sıfır, atıldı.",
        "Boyalı hücrelere bakın: -1 ya da negatif sayı görüyorsunuz. Bunlar değer değil, 'bilgi yok' demek. Dosyada boş hücre olmadığı için veri ilk bakışta tamammış gibi duruyor; ön işlemenin ilk işi bunu fark etmek.",
        f"Alttaki iki satır gerçek sahte başvuru; ikisinin de önerilen limiti {n(ex[45]['limit'])}. Ama gözle bakınca üstteki dürüst başvurulardan ayırt edilemiyorlar.",
        "○ Ölçeklere de dikkat: yan yana 0,99'luk bir benzerlik ve 13.096'lık bir başvuru hızı var. Bu fark birazdan ölçeklemenin neden şart olduğunu gösterecek."],
        "Slayt iki ön işleme sorununu gözle gösteriyor: gizli eksik kodları ve uyumsuz ölçekler.",
        [("Bu iki sahte başvuru hangi kümeye düştü?", f"45. satır {ex[45]['kume']}, 142. satır {ex[142]['kume']}. 142 güzel bir örnek: üç soruluk kural ona Yüksek limitli der (limit {n(ex[142]['limit'])}, adreste "
          f"{ex[142]['adres']} ay), K-Means ise risk skoru düşük ({ex[142]['skor']}) olduğu için {ex[142]['kume']} kümesine koyar. Kuralın yanıldığı %17'lik kısımdan biri."),
         ("Bu Excel ekran görüntüsü mü?", "Hayır; dosyadaki gerçek satırlardan çizilmiş, Excel görünümlü bir görsel. Satır numaraları gerçek.")],
        gecis="32 sütunun hepsi kümelemeye uygun mu? Hayır; nasıl seçtiğimi göstereyim.")

    # ------------------------------------------------------------ 4
    slayt(rp, 4, "Kümelemeye giren özellikler", "55 sn",
          "Üstteki şerit eleme sırası: 32 − 2 − 4 − 3 − 2 = 21 sütun, +1 gösterge = 22 özellik. Alttaki kartlar altı bilgi ailesi; koyu etiket kümelemeye girdi, açık etiket elendi; sağ üstteki sayı giren / toplam.", [
        "Özellikleri etikete bakarak değil, kümelemeyi bozduğu bilinen durumlara bakarak seçtim.",
        "Önce etiketi ve ayı gizledim. Sonra dört sütunu attım: değerlerinin yüzde 95'inden fazlası aynı; kimseyi kimseden ayırmıyorlar.",
        f"Üç hız sütunu aydan aya çok kayıyor; kayma ölçüsü PSI en yükseğinde 3,7. Eşik 0,25. Kalsalardı kümeler takvimi öğrenirdi.",
        "Ödeme planı, eksiklik göstergeleriyle 0,91 ilişkili: aynı bilgiyi iki kez saymak olurdu. Yaş ise korunan özellik; bilerek dışarıda bıraktım, adilliği ölçerken kullanacağım.",
        "Sonuç: 22 özellik. Kartlara bakarsanız kimlik ailesinin tamamı, hız ailesinden yedide dördü kaldı; yaş hiç girmedi."],
        "Bu slayt \"neden bu sütunlar\" sorusunun cevabı. Her elemenin arkasında ölçülebilir bir eşik var, keyfi seçim yok.",
        [("21 + 1 nereden geliyor?", "Önceki hesap yaşının hem değeri hem \"eksik mi?\" göstergesi girdi. Önceki adres ve başlangıç tutarında ise değer çıktı, yerine gösterge girdi; sayı değişmedi."),
         ("Neden %95, 0,25 ve 0,90?", "%95'in üstünde sütun neredeyse sabittir; PSI'da 0,25 sektörde belirgin kayma sayılır. Tekrar eşiğini 0,90 tuttum ki yalnızca neredeyse kopya olanlar elensin; limit–risk skoru (0,63) gibi ilişkili ama aynı olmayan çiftler kaldı. Kümeleri zaten bu ilişkiler oluşturuyor."),
         ("Cihazın sahtecilik sayısı neden elendi, en önemli özellik o olmaz mıydı?", "Bu veri sürümünde bütün satırlarda sıfır; hiçbir bilgi taşımıyor.")],
        gecis="Kalan sütunlardaki eksik değerleri nasıl ele aldığımı göstereyim.")

    # ------------------------------------------------------------ 5
    D = lambda a, k="hata_ort": s(dol[k][a])
    slayt(rp, 5, "Eksik veri", "1 dk",
          "Üstte üç bulgu, altta dersin beş yöntemi. **Doldurma hatası**: gizlediğim hücrelerde tahminle gerçeğin farkı, standart sapma cinsinden (küçük iyi). **Kümeler (ARI)**: o yöntemle kurulan kümeler medyanla kurulanlara ne kadar benziyor (1 aynı).", [
        "Önce eksikliğin rastgele olup olmadığına baktım. Ki-kare p küçüktür 0,001: rastgele değil, yani MCAR değil.",
        f"Eksik olup olmadığını diğer sütunlardan tahmin edebiliyorum, AUC {s(mek.eksikligi_tahmin_AUC.min())} ile {s(mek.eksikligi_tahmin_AUC.max())} arası; bu MAR ile uyumlu. Tahmin ettiğim sahtecilik değil, hücrenin boş olup olmadığı.",
        "Sonra dersteki beş yöntemi sırayla sınadım. Satırı silsem verinin yüzde 6,5'i kalıyor. Elle doldurmak bir milyon satırda mümkün değil.",
        f"Kalanları karşılaştırmak için bilinen hücrelerin yüzde 10'unu gizledim, doldurdum, farkı ölçtüm. En küçük hata medyanda: {D('Medyan')}.",
        f"En çarpıcı satır üçüncüsü: -1'i olduğu gibi bırakırsam hata {D('Genel sabit (-1)')}'e çıkıyor ve kümeler bambaşka oluyor, ARI {D('Genel sabit (-1)', 'ARI_medyana_gore')}. Çünkü -1 gerçek bir değer değil: önceki hesabı olmayanların yüzde {s(100 * EK['eksi_bir']['-1']['eksiklerin_en_buyuk_kumesi'], 0)}'si tek bir kümeye yığılıyor; kümeleme 'kim' yerine 'hangi hücre boş' sorusunu yanıtlıyor.",
        "Bu yüzden medyanla doldurdum ama 'bu bilgi yoktu' gerçeğini ayrı bir sütunda tuttum."],
        "Doldurma yöntemi kümeleri az, eksik kodunu bırakmak çok etkiliyor. Karmaşık yöntemler medyanı geçemiyor, çünkü sütunlar birbirinden büyük ölçüde bağımsız; birinden diğerini tahmin etmek zor.",
        [("Medyan satırında neden 'referans' yazıyor?", "ARI'yi medyan çözümüne göre hesapladım; kendisiyle karşılaştırması 1 olurdu."),
         ("0,75 hata çok değil mi?", "Evet, eksik değeri geri kazanmak zor. Bu yüzden göstergeyi ekledim ve yarıdan fazlası eksik iki sütunun değerini hiç kullanmadım."),
         ("-1'in kümeleri bozduğunu nereden biliyorsun?", f"Ölçtüm: küme ile 'hesap yaşı eksik' arasındaki ilişki medyanla {s(EK['eksi_bir']['medyan']['V'])}, -1 bırakınca {s(EK['eksi_bir']['-1']['V'])} (Cramér's V)."),
         ("k-en yakın komşu neden kazanmadı?", f"Hatası {D('k-en yakın komşu (k=10)')}. Komşular benzer olsa da eksik sütun diğerleriyle zayıf ilişkili; komşudan gelen bilgi medyandan iyi değil.")],
        dikkat="\"Eksiklik sahtecilikle ilişkili\" deme; bu projede eksiklik testinde etiket kullanılmadı, konut durumu kullanıldı.",
        gecis="Eksikler tamam; şimdi veriyi kümelemenin anlayacağı dile çevirelim.")

    # ------------------------------------------------------------ 6
    slayt(rp, 6, "Dönüştürme ve azaltma", "1 dk",
          "Üstte dersin beş ön işleme adımı (gri olan bütünleştirme: tek tablo olduğu için gerekmedi), altta her adımda ne yapıldığı ve sonucu.", [
        "○ Bu tablo dersin ön işleme adımlarının projede karşılığı; soldan sağa ne yaptım, ne oldu.",
        f"En kritik satır ölçekleme: ölçeklemeseydim iki başvuru arasındaki uzaklığın yüzde {s(100 * uz[0], 0)}'u tek bir sütundan, posta kodundaki başvuru sayısından gelecekti. K-Means Öklid uzaklığı kullandığı için diğer sütunlar hiç konuşamayacaktı.",
        f"Çarpıklıkta log ile Yeo–Johnson'ı karşılaştırdım; ortalama {s(car['ham'])}'ten {s(car['yeo_johnson'])}'ya indi.",
        "○ Bekleme süresi hiçbir dönüşümle düzelmedi; onu 'en az bir gün bekledi mi' diye sıfır-bire çevirdim.",
        f"Aykırı değerleri silmedim, uçlardan yüzde yarım kırptım; silsem başvuruların yüzde {s(100 * K2['aykiri']['en_az_bir_IQR_satir_18'], 0)}'sı giderdi.",
        f"○ Örneklemede küçük bir deneyim var: 60 bin başvuruyla kurulan kümeler 795 binle kurulanlara {s(sg['60 bin başvuruyla kurulsa (795 bin yerine)'])} benziyor; pahalı ölçümleri güvenle örneklemde yaptım."],
        f"Kümeleme uzaklığa dayandığı için bu slayttaki kararlar sonucu doğrudan etkiler. Kanıtı: ölçeksiz veride kümelerin benzerliği {s(sg['Ölçeksiz'])}, yalnızca z-skoruyla {s(sg['yalnızca z-skoru'])}, log ile {s(sg['log(1+x) dönüşümü'])}.",
        [("Yeo–Johnson'ın log'dan farkı?", f"Log tek bir dönüşüm, Yeo–Johnson'da λ var ve veriden seçiliyor. Bizde posta kodunda λ = {s(EK['lambda']['zip_count_4w'])}, yani neredeyse log; risk skorunda {s(EK['lambda']['credit_risk_score'])}, yani neredeyse dokunmamış; limitte {s(EK['lambda']['proposed_credit_limit'])}."),
         ("Veri azaltma adımı hangisi?", "Üç satır: örnekleme, özellik seçimi ve PCA. Üçü de azaltma; biri satırı, ikisi sütunu azaltıyor."),
         ("Bütünleştirme neden gri?", "Tek tablo vardı; birleştirilecek ikinci kaynak yoktu. Atladığımı saklamak yerine gösterdim.")],
        gecis="Bu adımları oturtana kadar ilk kümelerim beni iki kez yanılttı.")

    # ------------------------------------------------------------ 7
    slayt(rp, 7, "İki tuzak", "55 sn",
          "İki çizgi grafik: yatay eksen ay (0–5), dikey eksen bir kümenin o aydaki payı. Her çizgi bir küme; lacivert olan payı en çok değişen küme. Sağda iki tuzağın önce → sonra değerleri (Cramér's V, 0 ilişki yok, 1 tam ilişki).", [
        f"Sol grafikte hız sütunları varken kurulan üç küme var. Lacivert kümeye bakın: ay 0'da başvuruların yüzde {s(100 * once[v_once][0], 0)}'u, ay 5'te yüzde {s(100 * once[v_once][5], 0)}'ü.",
        "Bir müşteri profili beş ayda yok olmaz. Demek ki küme başvuranı değil, ayı anlatıyor: kümeleme takvimi bulmuş.",
        f"Sağ grafik aynı verinin hız sütunları çıkmış hâli. En çok oynayan küme bile yüzde {s(100 * sonra[v_sonra].min(), 0)} ile {s(100 * sonra[v_sonra].max(), 0)} arasında. Küme ile ay ilişkisi {s(tz['V_ay_once'])}'den {s(tz['V_ay_sonra'])}'e indi.",
        f"İkinci tuzak tekrar: ödeme planı, eksiklik göstergelerinin neredeyse kopyası. İkisi birlikte girince kümeler ödeme planına göre ayrılıyordu; {s(tt['V_odeme_once'])}'dan {s(tt['V_odeme_sonra'])}'ye indi.",
        "Çıkardığım ders: kümeleme her zaman bir şey bulur; bulduğunun istediğin şey olduğunu ayrıca kontrol etmen gerekir."],
        "Hız sütunları (son 6 saat, 24 saat, 4 haftadaki başvuru sayısı) bankanın toplam trafiğini ölçer. Trafik aydan aya değiştiği için bu sütunlar fiilen tarih damgasıdır.",
        [(f"V hâlâ {s(tz['V_ay_sonra'])}; sıfır değil?", "Doğru. Posta kodu ve aynı doğum tarihli e-posta sütunları da hafif kayıyor (PSI 0,20 ve 0,22) ama eşiğin altında. Tamamen atsam bilgi kaybederdim."),
         ("Gri çizgiler ne?", "Diğer iki küme; payların toplamı her ay yüzde 100. Vurgulamak istediğim en çok değişen küme olduğu için onları gri bıraktım."),
         ("Sol ve sağdaki lacivert aynı küme mi?", "Hayır, iki ayrı çözüm. İkisinde de en çok oynayan kümeyi lacivert yaptım.")],
        dikkat="Sol ve sağ grafikteki kümeleri birbirinin devamı gibi anlatma.",
        gecis="Temiz özelliklerle artık boyut sayısını azaltabiliriz.")

    # ------------------------------------------------------------ 8
    ev, sn = K3["ozdeger"], K3["bos_sinir"]
    yk = K3["yukler"]
    slayt(rp, 8, "PCA", "1 dk", ["34 sütun kümeleme için hem gürültülü hem yorumlaması zor. PCA ile bunları birbirinden bağımsız, daha az sayıda eksene çevirdim. Solda kaç eksen tuttuğum, sağda eksenlerin ne anlattığı var."], [
        f"Kısacası 34 sütunu 5 eksene indirdim; toplam değişkenliğin yüzde {s(100 * K3['aciklanan_varyans'], 0)}'ini taşıyorlar ve her birinin adı var.",
        f"○ Az görünebilir; ama PCA'yı hiç kullanmadan kümelesem sonuç neredeyse aynı: ARI {s(PCASIZ)}."],
        f"Kümelerin ayrışması fiilen ilk iki eksende: küme merkezlerinin PC1 ve PC2 değerleri belirgin farklı, PC3–PC5'te üç merkez de sıfıra yakın (en çok {s(max(abs(v) for m in EK['merkez'] for v in m[2:]), 1)}). "
        "Yani kümeleri kredi ve adres geçmişi ayırıyor; diğer üç eksen başvuruları çeşitlendiriyor ama kümeleri ayırmıyor.",
        [("Özdeğer ne demek?", f"O eksenin taşıdığı varyans. Toplam varyans {s(EK['toplam_varyans'], 1)}; PC1'in özdeğeri {s(ev[0])}, yani yüzde {s(100 * K3['oran'][0], 0)}."),
         ("10. bileşenden sonrası neden yok?", "Slaytta ilk 10 bileşen var; 11'den sonrası 0/1 sütunların küçük varyansları. Orada lacivert çizgi yeniden grinin üstüne çıkar ama paralel analiz ilk düşüşte durur, o yüzden 5."),
         ("Kümeleri iki eksen ayırıyorsa neden beşini kullandın?", f"Bileşen sayısını kümelere bakmadan, paralel analizle belirledim; sonradan değiştirmek sonuca göre ayar yapmak olurdu. İki bileşende silhouette {s(EK['q_silhouette']['2'][0])}'e çıkıyor ama karıştırılmış veride de {s(EK['q_silhouette']['2'][1])}; boyut azaldıkça silhouette kendiliğinden yükselir."),
         ("Yükün işareti (−0,40) ne demek?", "Ters yön: adreste süresi uzun olanlarda aynı doğum tarihli e-posta sayısı düşük. İşaretin kendisi keyfidir; önemli olan birlikte ya da ters hareket etmeleri.")],
        gecis="Beş eksen hazır; şimdi kaç küme olduğuna karar vermeliyiz.",
        grafikler=[
            ("Sol grafik: scree ve paralel analiz", "Yatay eksen bileşen sırası, dikey eksen özdeğer (taşıdığı varyans). Lacivert veri, gri karıştırılmış veri; turuncu zemin tuttuğum beş bileşen.", [
                f"Lacivert çizgi bizim verimiz: birinci bileşen {s(ev[0])}, ikinci {s(ev[1])}, sonra yavaşça iniyor. Belirgin bir dirsek yok.",
                f"Bu yüzden gözle karar vermedim. Gri çizgi, sütunları karıştırılmış, aralarında hiç ilişki olmayan veri; hep {s(sn[0], 1)} civarında.",
                f"Lacivert gri çizginin üstündeyse o bileşen gerçek bir ilişki taşıyor. Beşinci bileşen {s(ev[4])} ile hâlâ üstte, altıncı {s(ev[5])} ile altta kalıyor. Kesişim noktası kararım."]),
            ("Sağ grafik: yükler", "Satırlar özellik, sütunlar bileşen; turuncu aynı yönde, mavi ters yönde, koyuluk gücü. 0,30'dan büyük yükler yazılı.", [
                f"Her sütun bir eksenin tarifi. PC1'de limit {s(yk['PC1']['proposed_credit_limit'])} ve risk skoru {s(yk['PC1']['credit_risk_score'])}: buna kredi ekseni dedim.",
                f"PC2'de mevcut adreste süre {s(yk['PC2']['current_address_months_count'])}: adres geçmişi. PC3 şube, PC4 aynı posta kodu ve doğum tarihiyle tekrar eden başvuru izi, PC5 oturum süresi.",
                "○ Renkli hücrelerin az olması iyi haber: her eksen birkaç sütunla açıklanıyor, yorumlanabiliyor."])])

    # ------------------------------------------------------------ 9
    dus = ks.inertia_dususu
    slayt(rp, 9, "Kaç küme?", "1 dk 10 sn", ["Küme sayısını tek bir ölçüte bırakmadım. Üç grafiği soldan sağa okuyalım; turuncu şerit seçtiğim k."], [
        f"Üç grafiği birlikte okuyunca k eşittir 3 diyorum: yapısız veriden ayrışıyor ({s(ks.silhouette[3])}'ye karşı {s(ks.bos_silhouette[3])}) ve 20 denemede neredeyse aynı kümeler çıkıyor ({s(ks.ARI_ort[3])}).",
        f"k = 2'nin silhouette'i daha yüksek, bunu saklamıyorum. Ama o çözüm esasen kredi limitini ikiye bölüyor: limitteki değişkenliğin yüzde {s(100 * K3['eta_k2']['proposed_credit_limit'], 0)}'ini açıklıyor. k = 3 adres geçmişini de yakalıyor."],
        "Hiçbir ölçüt tek başına 3 demiyor. Karar üç şeyin birleşimi: karıştırılmış veriden farklı olmak, kararlılık, tek değişkene indirgenmemek. Alttaki üç sayı bu üç gerekçenin özeti.",
        [("Sağdaki çizgi k = 7'de yeniden yükseliyor; neden 7 değil?", f"0,86 hâlâ 0,90'ın altında, en kötü denemede {s(ks.ARI_min[7])}'e düşüyor; silhouette farkı da {s(ks.fark[7], 3)}'e iniyor (k = 3'te {s(ks.fark[3], 3)}). Yedi kümenin en küçüğü yüzde {s(100 * ks.en_kucuk_pay[7], 0)}; yorumlaması da zor."),
         ("Gri çizgi tek bir karıştırma mı, ya şanslıysan?", f"Slayttaki değer üç karıştırmanın ortalaması. Ayrıca 30 karıştırma denedim: {s(bos['min'], 3)} ile {s(bos['max'], 3)} arası, hiçbiri bizim {s(ks.silhouette[3], 3)}'e ulaşmadı."),
         ("0,25'in altı 'yapı yok' sayılır, sende 0,17.", "O kural keskin, ayrık kümeler için. Benim iddiam yumuşak sınırlı ama kararlı bölgeler; kanıtım karıştırılmış veri, bootstrap, sekiz ay ve dış doğrulama."),
         ("Dirsek nerede?", f"Yumuşak. İkiden üçe geçişte küme içi kareler yüzde {s(100 * dus[3], 0)}, üçten dörde yüzde {s(100 * dus[4], 0)}, sonra yüzde {s(100 * dus[5], 0)}, {s(100 * dus[6], 0)}, {s(100 * dus[7], 0)}, {s(100 * dus[8], 0)} düşüyor. Üçten sonra kazanç giderek azalıyor ama keskin bir kırılma yok.")],
        dikkat="\"Silhouette k = 3'ü seçti\" deme; silhouette 2'yi seçiyor. \"Kararlılık ve yorumlanabilirlikle 3'e karar verdim\" de.",
        gecis="Küme sayısı tamam; peki K-Means doğru algoritma mı?",
        grafikler=[
            ("Sol: dirsek", "Yatay eksen k, dikey eksen başvuru başına küme içi kareler (küçük iyi).", [
                "Küme sayısı arttıkça bu değer hep düşer; en uçta her başvuru kendi kümesi olur ve sıfıra iner. O yüzden en küçüğüne değil, düşüşün yavaşladığı yere bakılır.",
                "○ Bizde keskin bir dirsek yok; bu zaten verinin ayrık adacıklardan oluşmadığını söylüyor."]),
            ("Orta: silhouette", "Dikey eksen ortalama silhouette (büyük iyi). Lacivert veri, gri karıştırılmış veri.", [
                "Silhouette şunu sorar: bu başvuru kendi kümesine, en yakın diğer kümeden ne kadar daha yakın?",
                f"Önemli olan gri çizgi: yapısız veriyi bile üçe bölünce {s(ks.bos_silhouette[3])} çıkıyor. Yani gördüğümüz {s(ks.silhouette[3])}'nin büyük kısmı bedava; gerçek yapının payı aradaki fark.",
                "○ Lacivert her k'da grinin üstünde: yapı zayıf ama gerçek."]),
            ("Sağ: bootstrap kararlılığı", "Dikey eksen ARI: veriyi 20 kez yeniden örnekleyip baştan kümeleyince ana çözümle benzerlik (1 aynı).", [
                f"k = 2 ve 3'te {s(ks.ARI_ort[2])} ve {s(ks.ARI_ort[3])}: hangi örneklemi alırsam alayım neredeyse aynı kümeler çıkıyor.",
                f"k = 4'te {s(ks.ARI_ort[4])}'e düşüyor. Dördüncü kümenin nerede açılacağı örnekleme göre değişiyor; güvenemeyeceğim bir küme."])])

    # ------------------------------------------------------------ 10
    ng = EK["negatif_pay"]
    slayt(rp, 10, "Hangi algoritma?", "1 dk",
          "Dört silhouette haritası. Her yatay şerit bir başvuru; şerit sağa ne kadar uzunsa o başvuru kendi kümesine o kadar iyi oturuyor, sola taşan şeritler komşu kümeye kendi kümesinden daha yakın. Kesikli çizgi ortalama; başlığın altındaki sayı o ortalama; en alttaki yazı kararlılık.", [
        "Dört harita aynı 10 bin başvuru, farklı algoritmalar. Her ince çizgi bir başvuru; sağa uzun olması iyi, sola taşması kötü.",
        f"K-Means'te üç benzer kalınlıkta blok var ve sola taşan neredeyse yok: başvuruların yüzde {s(100 * ng['K-Means'], 0)}'si. Ward'da yüzde {s(100 * ng['Ward (hiyerarşik)'], 0)}, Gauss karışımında yüzde {s(100 * ng['Gauss karışımı'], 0)}.",
        f"○ Ortalamalar {s(al.silhouette['K-Means'])}, {s(al.silhouette['Ward (hiyerarşik)'])}, {s(al.silhouette['Gauss karışımı'])}; asıl fark kararlılıkta: {s(al.kararlilik_ARI['K-Means'])}, {s(al.kararlilik_ARI['Ward (hiyerarşik)'])}, {s(al.kararlilik_ARI['Gauss karışımı'])}.",
        f"En sağda DBSCAN farklı bir şey söylüyor: tek dev küme, üstte iplik gibi ikinci bir küme ve yüzde {s(100 * al.gurultu['DBSCAN'], 0)} gürültü. HDBSCAN hiç küme bulamadı.",
        "Yoğunluk tabanlı yöntemlerin mesajı net: veride arası boş adacıklar yok, tek bir bulut var. Ben bu bulutu yararlı bölgelere ayırıyorum, adacık bulduğumu söylemiyorum."],
        "Bloğun kalınlığı kümenin büyüklüğü, sağ kenarının eğimi küme içindeki çeşitlilik. Bloğun ucunun sıfıra yaklaşması kümenin sınırındaki başvurular demek; bizde sınır geniş, bu yüzden ortalama düşük.",
        [("DBSCAN'de üstteki ince çizgi ne?", f"İkinci kümesi; başvuruların yalnızca yüzde {s(100 * al.en_kucuk_pay['DBSCAN'], 1)}'ü. Anlamlı bir grup değil."),
         ("DBSCAN haritasında sola taşan büyük üçgen?", f"Dev kümenin kenarındakiler; başvuruların yüzde {s(100 * ng['DBSCAN'], 0)}'ü negatif (gürültü hariç). Tek kümeye zorlanınca silhouette anlamını yitiriyor."),
         ("0,92 ile 9. slayttaki 0,96 neden farklı?", "0,96 60 bin başvuruyla ölçüldü; burada algoritmaları eşit koşulda kıyaslamak için 10 binlik örneklemler kullandım, daha az veri biraz daha oynak."),
         ("0,88–0,92 neyin aralığı?", f"PCA boyutunu 4, 6, 12 yapınca ya da PCA'yı hiç kullanmayınca kümelerin benzerliği. Dönüşümü değiştirince daha çok oynuyor: log ile {s(sg['log(1+x) dönüşümü'])}.")],
        gecis="Algoritma da tamam. Şimdi bulduğu üç grubu tanıyalım.")

    # ------------------------------------------------------------ 11
    slayt(rp, 11, "Profiller", "1 dk 20 sn", ["K-Means üç grup buldu. Solda nerede durduklarını, sağda onları neyin tanımladığını, altta ise bir başvuruyu o gruba sokan kuralı görüyorsunuz. İsimleri etiket değil, profiller verdi."], [
        f"Alttaki üç kart kuralı söylüyor: limit 350'nin üstündeyse ve adresi en az 34 aylıksa ya da risk skoru 142'yi geçiyorsa Yüksek limitli; limit düşük ve adres 37 aydan eskiyse Yerleşik; kalanlar Yeni adresli.",
        f"Bu üç soruluk kural hiç görülmemiş aylarda yüzde {s(100 * ag['gelecek'], 0)} isabetli; herkese en büyük kümeyi desem yüzde {s(100 * ag['taban'], 0)} olurdu. Banka bunu kara kutu olmadan uygulayabilir."],
        f"Üç profilin hikâyesi: Yüksek limitli (başvuruların {y(K4['paylar'][AD[0]], 0)}'i) bankanın en çok kredi önerdiği grup; Yeni adresli ({y(K4['paylar'][AD[1]], 0)}) yeni taşınmış, önceki adresi kayıtlı; Yerleşik ({y(K4['paylar'][AD[2]], 0)}) uzun süredir aynı yerde, limiti düşük. Hiçbiri \"sahte\" ya da \"güvenli\" diye adlandırılmadı.",
        [("Noktalar iç içe; bu nasıl küme?", f"Grafik beş boyutun ikisini gösteriyor, varyansın yüzde {s(100 * EK['pc12_varyans'], 0)}'ü. Yine de sınırların yumuşak olduğu doğru; silhouette'in düşük olması da bunu söylüyor."),
         ("Merkezler nerede?", "Büyük noktalar. Yüksek limitli sağda (PC1 +1,7), Yeni adresli sol altta (−0,8; −1,0), Yerleşik sol üstte (−0,7; +1,0). Yani sağ-sol krediyi, yukarı-aşağı adres geçmişini ayırıyor."),
         ("Isı haritasında +1,21 ne?", "O kümenin ortalaması, tüm başvuruların ortalamasından 1,21 standart sapma yukarıda. Sıfır ortalama demek."),
         ("η² sütunu ne?", f"O özellikteki toplam değişkenliğin yüzde kaçının kümeler arasından geldiği. Limitte {s(e2['proposed_credit_limit'])}: limiti bilmek kümeyi büyük ölçüde bilmek demek. Konut durumunda 0,12: az."),
         ("Karar ağacı denetimli değil mi?", "Evet ama hedefi sahtecilik değil, K-Means'in verdiği küme numarası. Tahmin için değil, açıklamak için.")],
        dikkat="Kuralın \"kalanlar\" kısmında iki yol var: limiti yüksek ama adresi 34 aydan yeni ve skoru düşük olanlar ile limiti düşük ve adresi 37 aydan yeni olanlar.",
        gecis="Üç profilimiz var; şimdi asıl soru: sahtecilik bunlara eşit mi dağılıyor?",
        grafikler=[
            ("Sol: saçılım grafiği", "Her nokta bir başvuru (6.000 başvuru, ay 0–5). Yatay PC1 kredi, dikey PC2 adres geçmişi; renk küme, büyük nokta küme ortalaması, oklar değişkenlerin arttığı yön.", [
                "Sağa gittikçe önerilen limit ve risk skoru artıyor, yukarı çıktıkça adreste geçen süre.",
                "Turuncu bulut sağda: yüksek limitliler. Sol taraf adres süresine göre ikiye ayrılıyor: üstte yerleşikler, altta yeni taşınanlar.",
                "○ Sınırlar keskin değil, renkler birbirine karışıyor; ama merkezler net biçimde ayrı."]),
            ("Sağ: ısı haritası", "Satırlar en ayırt edici yedi özellik, sütunlar kümeler; turuncu ortalamanın üstü, mavi altı; sağdaki sütun η².", [
                f"İlk iki satır Yüksek limitliyi tanımlıyor: limit {s(zt.loc['proposed_credit_limit', AD[0]], 2)}, risk skoru {s(zt.loc['credit_risk_score', AD[0]], 2)} standart sapma yukarıda.",
                f"Üçüncü ve dördüncü satır Yeni adresliyi: adres süresi {s(zt.loc['current_address_months_count', AD[1]], 2)}, önceki adresin boş olması {s(zt.loc['prev_address_months_count_eksik', AD[1]], 2)}. Yani yeni taşınmışlar ve eski adresleri kayıtlı.",
                "○ Alt satırlara indikçe renkler soluyor: konut ve e-posta az katkı veriyor. Kümeleri dört değişken belirliyor."])])

    # ------------------------------------------------------------ 12
    n0, n1, n2 = EK["sayim_gelecek"]
    slayt(rp, 12, "Etiket açılıyor (ana sonuç)", "1 dk 20 sn", [
        "Buraya kadar etikete hiç bakmadım. Şimdi ilk kez açıyorum.",
        f"Soldaki büyük sayı: hiç görülmemiş iki ayda, başvuruların yüzde {s(100 * te.pay[AD[0]], 0)}'sını tutan bir küme sahtelerin yüzde {s(100 * te.sahte_payi[AD[0]], 0)}'ünü taşıyor."], [
        f"En riskli kümede oran en güvenlinin {kat} katı; güven aralığı {s(dis['kat_ga'][0], 1)} ile {s(dis['kat_ga'][1], 1)}. Kurulum aylarında da {s(dis['kat_egitim'], 1)} kattı; tek bir şanslı döneme bağlı değil.",
        f"Bu, bankanın kendi risk skorundan mı geliyor? Skoru çıkarıp her şeyi yeniden kurdum: hâlâ {s(bg.kat['Risk skoru olmadan'], 1)} kat.",
        f"Ama şunu da söylemeliyim: yüksek limitli kümedeki başvuruların da yüzde {s(100 * (1 - te.oran[AD[0]]), 0)}'si dürüst. Kümeleme sahteyi yakalamıyor, nereye bakılacağını söylüyor."],
        f"Aynı sonucu üç biçimde söyleyebilirsin: {kat} kat (en riskli / en güvenli), {s(te.kat[AD[0]])} kat (genele göre), %{s(100 * te.pay[AD[0]], 0)} başvuru – %{s(100 * te.sahte_payi[AD[0]], 0)} sahte. "
        f"Oranlarla: Yüksek limitlide yaklaşık her {s(1 / te.oran[AD[0]], 0)} başvurudan, Yerleşikte her {s(1 / te.oran[AD[2]], 0)} başvurudan, Yeni adreslide her {s(1 / te.oran[AD[1]], 0)} başvurudan biri sahte.",
        [("Hata çubukları ne?", "Yüzde 95 güven aralığı (Wilson). Çubuklar birbirine değmiyor; farklar şans değil. Yüksek limitlide aralık daha geniş görünüyor çünkü oran daha büyük."),
         ("Kesikli çizgi?", f"Ay 6–7'nin genel sahtecilik oranı, yüzde {s(100 * dis['genel_oran_te'], 1)}. Yalnızca Yüksek limitli onun üstünde."),
         ("Neden sağdaki grafikte gri çubuklar var?", "Gri, kümenin başvurulardaki payı; renkli, sahtelerdeki payı. Renkli griden uzunsa o küme payından fazla sahte taşıyor demek."),
         ("Yeni adresli neden en güvenli? Yeni taşınmak riskli değil mi?", f"Veri nedenini söylemez. İki düşük limitli grup arasında bile fark var (yüzde {s(100 * te.oran[AD[1]])} ve {s(100 * te.oran[AD[2]])}). Yeni adreslilerin yüzde {s(100 * (1 - P('prev_address_months_count_eksik', 1)), 0)}'ünün önceki adresi kayıtlı; doğrulanabilir bir geçmişleri olması bir açıklama olabilir, ama bu benim yorumum."),
         (f"Skor olmadan {s(bg.kat['Risk skoru olmadan'], 1)}, peki ikisi de olmadan?", f"Limiti de çıkarınca {s(bg.kat['İkisi de olmadan'], 1)} kat. Farkın kabaca yarısı bankanın ürettiği iki değerden geliyor."),
         ("Sahteleri tek tek bulabiliyor musun?", f"Hayır. En iyi anomali skoru ilk yüzde 5'te sahtelerin yüzde {s(100 * an.yakalama_ilk5.max(), 0)}'unu buluyor; etiketli model yüzde {s(100 * SUP, 0)} buluyordu.")],
        dikkat=f"\"Sahtecilik {kat} kat fazla\" derken neye göre olduğunu söyle: en güvenli kümeye göre. Genele göre {s(te.kat[AD[0]])} kat.",
        gecis="Peki bu sonuç gelecek aylarda da geçerli mi, yoksa bir kereye mahsus mu?",
        grafikler=[
            ("Sol çubuklar: sahte başvuru oranı", "Dikey eksen kümede sahte oranı, hata çubukları güven aralığı, kesikli çizgi genel oran.", [
                f"Üç çubuk: yüzde {s(100 * te.oran[AD[0]])}, {s(100 * te.oran[AD[1]])} ve {s(100 * te.oran[AD[2]])}. Sayılarla: {n(n0[0])} başvuruda {n(n0[1])} sahte; {n(n1[0])} başvuruda {n(n1[1])}; {n(n2[0])} başvuruda {n(n2[1])}.",
                "○ Etiketi hiç görmeyen bir yöntem, sahteciliğin en az ve en çok olduğu yerleri ayırmış."]),
            ("Sağ çubuklar: paylar", "Gri başvurulardaki pay, renkli sahtelerdeki pay.", [
                f"Yüksek limitlide gri yüzde {s(100 * te.pay[AD[0]], 0)}, turuncu yüzde {s(100 * te.sahte_payi[AD[0]], 0)}: payından neredeyse iki kat fazla sahte.",
                f"Yeni adreslide tersine: başvuruların yüzde {s(100 * te.pay[AD[1]], 0)}'si ama sahtelerin yalnızca yüzde {s(100 * te.sahte_payi[AD[1]], 0)}'ü. Görece en güvenli grup."])])

    # ------------------------------------------------------------ 13
    ust_ = arim[np.triu_indices(8, 1)]
    i_, j_ = np.unravel_index(np.argmax(np.triu(arim, 1)), arim.shape)
    mn = np.where(np.triu(np.ones((8, 8)), 1) > 0, arim, 9)
    p_, q_ = np.unravel_index(np.argmin(mn), mn.shape)
    slayt(rp, 13, "Zaman (RQ2)", "1 dk", ["Kümeler zamana dayanıyor mu sorusunu iki biçimde sınadım: solda anlamı (risk sırası), sağda yapısı (kümelerin kendisi)."], [
        f"Özetle: kümelerin risk sırası sekiz ayın sekizinde aynı; kümelerin payındaki en büyük kayma PSI {s(max(K5['psi'].values()))}, 0,10'un altı kararlı sayılıyor.",
        f"Ay 6 ve 7'yi hiç görmeden kurduğum kümelerle, o iki ayı sıfırdan kümeleyince çıkanlar {s(K5['ari_gelecek_sifirdan'])} benziyor. Kusursuz değil ama taşınıyor; önerim birkaç ayda bir yeniden kurup karşılaştırmak."],
        "Sol grafik \"anlam\" kararlılığı (sahtecilik sırası), sağ grafik \"yapı\" kararlılığı (kümelerin kendisi). Anlam çok kararlı, yapı orta derecede kararlı; ikisini karıştırma.",
        [("Ay 7'de Yüksek limitli fırlıyor; model bozuldu mu?", f"Genel sahtecilik de artıyor: yüzde {s(100 * zo.genel[0])}'ten {s(100 * zo.genel[7])}'ye. Artış en çok yüksek limitli kümede; küme riskin nerede büyüdüğünü gösteriyor."),
         ("Köşegen neden koyu?", "Bir ay kendisiyle karşılaştırılıyor, ARI 1; anlam taşımaz."),
         (f"Ortalama {s(K5['ari_ort'])} düşük değil mi?", "Tek ayla kurmak oynak. Altı ayla kurulan çözüm daha sağlam; bu yüzden birkaç aylık veriyle kurmayı öneriyorum."),
         ("ARI'yi farklı aylarda nasıl karşılaştırdın, başvurular farklı?", "Sekiz ayda kurulan çözümlerin hepsini aynı 40 bin başvuruya uyguladım; aynı başvuruları aynı gruba koyuyorlar mı diye baktım."),
         ("Üç çizgi hiç kesişiyor mu?", f"Hayır. En yakın oldukları ayda bile en riskli, en güvenlinin {s(zo.kat.min(), 1)} katı; en uzakta {s(zo.kat.max(), 1)} katı.")],
        gecis="Kümeler zamana dayanıyor. Son soru: herkese eşit davranıyorlar mı?",
        grafikler=[
            ("Sol: aylık sahte oranı", "Yatay eksen ay, dikey eksen kümedeki sahte oranı; gri bölge kurulumda görülmeyen aylar.", [
                "Üç çizgi hiç kesişmiyor: turuncu hep en üstte, mavi hep en altta. Gri bölgedeki iki ayı kümeler kurulurken hiç görmedim, sıra orada da aynı.",
                f"○ Yüksek limitli yüzde {s(100 * zo[AD[0]].min())} ile {s(100 * zo[AD[0]].max())} arasında dalgalanıyor; seviye oynuyor ama sıra oynamıyor."]),
            ("Sağ: aylar arası benzerlik (ARI)", "Her satır ve sütun bir ay; hücre, o iki ayın verisiyle ayrı ayrı kurulan kümelerin benzerliği. Koyu = benzer.", [
                "Bu daha zor bir sınav: her ay her şeyi sıfırdan kurdum ve aynı kümeler çıkıyor mu diye baktım.",
                f"○ En benzer aylar {i_} ile {j_} ({s(arim[i_, j_])}), en az benzer {p_} ile {q_} ({s(arim[p_, q_])}); ortalama {s(ust_.mean())}. Ana yapı kalıyor, sınırlar aydan aya oynuyor."])])

    # ------------------------------------------------------------ 14
    slayt(rp, 14, "Adillik (RQ3)", "1 dk 5 sn", [
        f"Yaşı kümelemeye hiç vermedim; yine de 50 yaş ve üstü dürüst başvuranların yüzde {s(100 * gp.FPR[Y_], 0)}'si riskli kümeye düşüyor, 50 altının yüzde {s(100 * gp.FPR[G], 0)}'ü. Oran {s(K6['fpr_orani'])}; yaygın kurala göre adil sayılması için en az 0,80 olmalı."], [
        f"Çözümler tabloda. Yaşı taşıyan sütunu çıkarmak işe yaramıyor, {s(se.FPR_orani['Yaşın vekili çıksa'])}. Yaşı eklemek oranı {s(se.FPR_orani['Yaş kümelemeye eklense'])}'ye çıkarıyor ama kümeleri yaşa göre bölüyor. En iyisi gruba özel sınır: {s(se.FPR_orani['Gruba özel sınır'])}, bedeli yalnızca {BEDEL} puan yakalama."],
        "Adaletsizliğin kaynağı yaş sütunu değil, yaşla birlikte değişen sütunlar: limit, risk skoru ve adres süresi yaşla artıyor. Korunan özelliği silmek onun izini silmez; ölçmek gerekir.",
        [("FPR burada ne demek, bu bir sınıflandırıcı değil ki?", "Riskli kümeye ek doğrulama uygulandığını varsayıyorum. FPR, dürüst bir başvuranın bu ek adıma takılma oranı."),
         ("60 ve 70 yaşta oran düşüyor, neden?", f"Başvuru sayısı o yaşlarda azalıyor ({n(on.n[60])} ve {n(on.n[70])}); düşüşün nedenini ölçmedim. Genel eğilim 10'dan 50'ye artış, sonra hafif azalış. 80 ve 90 yaşta çok az başvuru olduğu için grafiğe koymadım."),
         ("Yakalama sütunu ne?", "O seçenekle, riskli sayılan grubun sahtelerin yüzde kaçını içerdiği."),
         ("Neden 0,96 tam 1 değil?", "İki nedenle: sınırı kurulum aylarında belirleyip ay 6–7'de ölçtüm ve grupların işaretlenme oranını eşitledim, FPR'yi doğrudan değil. Gerçekçi senaryo bu.")],
        dikkat=f"Bu politika başvuruların {y(K6['isaretlenen'], 0)}'sına dokunuyor; ağır bir işlem gibi değil, hafif bir ek adım gibi anlat.",
        gecis="Bütün bunlar bankaya ne söylüyor, onunla bitireyim.",
        grafikler=[
            ("Sol: yaş merdiveni", "Yatay eksen yaş (onluk), dikey eksen dürüst başvuranın riskli kümeye düşme oranı; gri 50 altı, lacivert 50 ve üstü.", [
                f"10'lu yaşlarda yüzde {s(100 * on.FPR[10], 0)}, 30'larda {s(100 * on.FPR[30], 0)}, 50'lerde {s(100 * on.FPR[50], 0)}. Merdiven gibi çıkıyor.",
                "Yani dürüst başvuranlar arasında, yaş ilerledikçe ek doğrulamaya takılma oranı artıyor; 50'lerden sonra hafifçe iniyor ama 50 altının üstünde kalıyor."]),
            ("Sağ: seçenekler tablosu", "Her satır bir çözüm: FPR oranı (1'e yakın iyi) ve yakalama (büyük iyi).", [
                f"○ İki sütunu birlikte okuyun: adaleti artırırken yakalamayı ne kadar kaybediyoruz? Gruba özel sınırda yakalama yüzde {s(100 * se.yakalama['Seçilen (yaş yok)'], 1)}'ten {s(100 * se.yakalama['Gruba özel sınır'], 1)}'e iniyor.",
                "Bu bir teknik karar değil, bankanın bilerek alması gereken bir değer kararı; benim işim bedelini görünür kılmak."])])

    # ------------------------------------------------------------ 15
    slayt(rp, 15, "Öneriler", "55 sn",
          "Üç kart: öneriler, kullanım alanları, sınırlar; altta kapanış cümlesi.", [
        "Bankaya üç önerim var. Bir: etiket gelene kadar yüksek limitli profile hafif bir ek doğrulama koyun. İki: kümeleri birkaç ayda bir yeniden kurup karşılaştırın. Üç: bu kümeye düşen dürüst başvuranların yaş dağılımını izleyin.",
        "Sınırlarım açık: silhouette 0,17, yani sınırlar yumuşak; tek tek tespit için etiket şart; veri sentetik.",
        f"Bitirirken: hiç etiket görmeden bulunan üç profilden biri, başvuruların yüzde {s(100 * te.pay[AD[0]], 0)}'sıyla sahtelerin yüzde {s(100 * te.sahte_payi[AD[0]], 0)}'ünü taşıyor. Denetimsiz öğrenme sahteyi yakalamaz; nereye bakılacağını söyler."],
        "Son cümleyi slayttan okumadan, dinleyiciye bakarak söyle. Sınırları kendin söylemen güven verir; hocanın bulmasını bekleme.",
        [("Gerçek bankada ilk hangi adımı atarsın?", "Üç soruluk kuralı mevcut başvurulara uygulayıp iki hafta izlerim; hangi profilde ne kadar ek doğrulama gerektiğini ölçerim. Model kurmaya gerek yok, üç sütun yeterli."),
         ("Etiket gelince ne yaparsın?", f"Kümeyi etiketli modele bir girdi olarak veririm ve katkısını ölçerim; aynı veride etiketli model ilk yüzde 5'te sahtelerin yüzde {s(100 * SUP, 0)}'ünü yakalıyordu.")])


def zincir(rp):
    rp.p("Projeye hâkim olduğunu en iyi gösteren şey, her adımı \"bunu yapmasaydım ne olurdu\" diye anlatabilmektir. Aşağıdaki tablodaki her sayı ölçüldü; "
         "istediğin adımdan soru gelse bu sütunla cevap verebilirsin.")
    rp.tablo_ekle(["Adım", "Ne yaptım", "Yapmasaydım ne olurdu?"], [
        ["Etiketi gizledim", "fraud_bool hiçbir karara girmedi", "sonuç etikete ayarlanmış olurdu; dış doğrulama anlamını yitirirdi"],
        ["-1 kodlarını NaN yaptım", "medyan + gösterge", f"kümeler tamamen değişirdi (ARI {s(dol.ARI_medyana_gore['Genel sabit (-1)'])})"],
        ["Ölçekledim", "Yeo–Johnson + z-skoru", f"uzaklığın {y(uz[0], 0)}'u tek sütundan gelirdi; kümeler bambaşka (ARI {s(sg['Ölçeksiz'])})"],
        ["Hız sütunlarını attım", "PSI > 0,25 kuralı", f"kümeler ayı öğrenirdi (V {s(tz['V_ay_once'])}; bir küme %{s(100 * once[v_once][0], 0)} → %{s(100 * once[v_once][5], 0)})"],
        ["Ödeme planını attım", "|ρ| ≥ 0,90 kuralı", f"kümeler ödeme planına göre ayrılırdı (V {s(tt['V_odeme_once'])})"],
        ["Yaşı dışarıda bıraktım", "korunan özellik", f"kümeler yaşa göre bölünürdü (V {s(se.V_yas['Seçilen (yaş yok)'])} → {s(se.V_yas['Yaş kümelemeye eklense'])})"],
        ["PCA ile 5 eksene indirdim", "paralel analiz", f"kümeler çok benzer olurdu (ARI {s(PCASIZ)}) ama yorum zorlaşır, hesap pahalılaşırdı"],
        ["k = 3 seçtim", "kararlılık + karıştırılmış veri", f"k = 2: esasen limiti böler; k = 4: kararlılık {s(ks.ARI_ort[3])}'dan {s(ks.ARI_ort[4])}'e"],
        ["K-Means seçtim", "silhouette + kararlılık", f"Ward ile kararlılık {s(al.kararlilik_ARI['Ward (hiyerarşik)'])}; HDBSCAN hiç küme vermezdi"],
        ["Gelecek ayları ayırdım", "ay 0–5 kur, 6–7 sına", "kümeler geçerli mi bilemezdim; şişirilmiş olabilirdi"],
        ["Risk skorunu sınadım", "onsuz yeniden kurdum", f"\"bankanın kendi skoru değil mi\" sorusuna cevabım olmazdı ({kat} → {s(bg.kat['Risk skoru olmadan'], 1)})"],
        ["Adilliği ölçtüm", "FPR oranı", f"yaş yok diye adil sanırdım; oran {s(K6['fpr_orani'])}"],
    ], "Her adımın gerekçesi ve atlanırsa ölçülen sonucu.", genislikler=[3.4, 4.0, 8.1], font=9, hiza=["l", "l", "l"])


def kavramlar(rp):
    rp.p("Bir kavramı elle hesaplayabiliyorsan sorudan korkmazsın. Aşağıdaki on örneği bir kez kâğıtta yap; hepsi birkaç satır.")
    k = [
        ("K-Means (tek boyutta)", "Değerler 2, 3, 4, 10, 11, 12; k = 2; başlangıç merkezleri 2 ve 3. **1. adım:** 2 → ilk kümeye, 3, 4, 10, 11, 12 → ikinciye. Yeni merkezler 2 ve 8. **2. adım:** 3 ve 4 artık 2'ye daha yakın "
         "(4 için |4−2| = 2, |4−8| = 4) → kümeler 2, 3, 4 ve 10, 11, 12; merkezler 3 ve 11. **3. adım:** değişmez, biter. Inertia = (1 + 0 + 1) + (1 + 0 + 1) = 4."),
        ("Silhouette (aynı örnek)", "4 için: kendi kümesine ortalama uzaklık a = (|4−2| + |4−3|) / 2 = 1,5; diğer kümeye b = (6 + 7 + 8) / 3 = 7; s = (7 − 1,5) / 7 = 0,79. Altı değerin ortalaması 0,83: keskin kümeler. "
         f"**Bizde** ortalama a = {s(EK['silhouette_a'])}, b = {s(EK['silhouette_b'])}: kendi kümesine uzaklığı diğerine uzaklığından yalnızca biraz küçük, bu yüzden ortalama s ≈ 0,17. (Ortalama a ve b'den hesaplanan değerle tek tek hesaplanıp ortalanan değer birebir aynı olmak zorunda değil.)"),
        ("PCA'da açıklanan varyans", f"İlk beş özdeğer 1,85 + 1,34 + 1,15 + 1,09 + 1,05 ≈ 6,48; toplam varyans {s(EK['toplam_varyans'], 2)}; 6,48 / {s(EK['toplam_varyans'], 2)} ≈ 0,48 → yüzde {s(100 * K3['aciklanan_varyans'], 0)}. Toplam varyans = 10 z-skorlu sütun (her biri 1) "
         "artı 24 tane 0/1 sütunun küçük varyansları."),
        ("Paralel analiz", f"Altıncı özdeğer {s(K3['ozdeger'][5])}, karıştırılmış verinin sınırı {s(K3['bos_sinir'][5])}. Gerçek daha küçük → bileşen tutulmaz. Beşincide {s(K3['ozdeger'][4])} > {s(K3['bos_sinir'][4])} → tutulur. Kesişim: 5."),
        ("ARI", "Altı nokta. A kümelemesi: {1, 2, 3} ve {4, 5, 6}; B: {1, 2} ve {3, 4, 5, 6}. Aynı çiftleri birlikte koyma sayısı 1 + 0 + 0 + 3 = 4. Şansla beklenen 6 × 7 / 15 = 2,8; olabilecek en çok (6 + 7) / 2 = 6,5. "
         "ARI = (4 − 2,8) / (6,5 − 2,8) = 0,32. Aynı olsalardı 1, rastgele olsalar 0 civarı."),
        ("PSI (ay 3)", f"Kurulumdaki paylar {s(EK['psi_ay3']['ref'][0], 3)}, {s(EK['psi_ay3']['ref'][1], 3)}, {s(EK['psi_ay3']['ref'][2], 3)}; ay 3'te {s(EK['psi_ay3']['ay3'][0], 3)}, {s(EK['psi_ay3']['ay3'][1], 3)}, {s(EK['psi_ay3']['ay3'][2], 3)}. Her küme için (yeni − eski) × ln(yeni / eski): "
         f"{s(EK['psi_ay3']['katki'][0], 4)} + {s(EK['psi_ay3']['katki'][1], 4)} + {s(EK['psi_ay3']['katki'][2], 4)} = {s(sum(EK['psi_ay3']['katki']), 3)}. 0,10'un altında → kararlı. Bu, sekiz ayın en büyüğü."),
        ("Cramér's V", f"Küme × sahtecilik için ki-kare {s(dis['chi2'], 0)}, başvuru sayısı 205.011, küçük boyut − 1 = 1. V = √({s(dis['chi2'], 0)} / 205.011) = {s(dis['V'])}. Küçük, çünkü sahteler çok az; yine de oranlar {kat} kat farklı."),
        ("Kaç kat", f"{s(100 * te.oran[AD[0]], 3)} / {s(100 * te.oran[AD[1]], 3)} ≈ {kat} (en riskli / en güvenli). {s(100 * te.sahte_payi[AD[0]], 1)} / {s(100 * te.pay[AD[0]], 1)} ≈ {s(te.kat[AD[0]], 2)} (sahtelerdeki pay / başvurulardaki pay = genele göre kat)."),
        ("FPR oranı", f"{s(100 * gp.FPR[G], 1)} / {s(100 * gp.FPR[Y_], 1)} = {s(K6['fpr_orani'])}. Her zaman küçük / büyük; 1 eşitlik."),
        ("Yeo–Johnson", f"x ≥ 0 için ((x + 1)^λ − 1) / λ; λ = 0 ise ln(x + 1), λ = 1 ise x (değişmez). Posta kodu sütununda λ = {s(EK['lambda']['zip_count_4w'])} ≈ 0, yani log. Örnek (λ = 0): 7 → ln 8 = 2,08; 63 → ln 64 = 4,16. Uçlar içeri çekilir."),
    ]
    for i, (baslik, metin) in enumerate(k, 1):
        rp.p(f"**{i} · {baslik}.** {metin}", after=5)
