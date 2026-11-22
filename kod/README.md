# Online hesap başvurularının denetimsiz segmentasyonu — Bank Account Fraud (NeurIPS 2022)

Veri Önizleme ve Kümeleme dersi dönem projesi. Dijital bir bankanın online hesap açılış başvuruları **etiket
kullanılmadan** (PCA, K-Means, silhouette) profillere ayrılır; sahtecilik etiketi yalnızca en sonda, dış doğrulama için
açılır. Kümelerin **zamana dayanıklılığı** ve **yaş adilliği** sınanır.

> Teslim dosyaları (sunum, rapor, el kitapçığı) bir üstteki `teslim/` klasöründedir.

**Araştırma soruları**

* **RQ1** Başvurular etiketsiz hangi profillere ayrılıyor, sahtecilik hangisinde yoğunlaşıyor?
* **RQ2** Eski aylarda bulunan kümeler yeni aylarda da geçerli mi?
* **RQ3** Kümeler farklı yaş gruplarına (< 50 / ≥ 50) adil mi?

## Ana sonuçlar

| Soru | Bulgu |
|---|---|
| Özellik seçimi | 32 sütundan 22 özellik; kurallar etiketsiz (sabit sütun, PSI, eksik oranı, tekrar, korunan özellik). Hız sütunları girince kümeler takvimi öğreniyor (küme × ay V 0,37 → 0,11). |
| PCA | Paralel analiz 5 bileşen diyor (varyansın %48'i): kredi, adres, şube, tekrar izi, oturum. |
| Küme sayısı | k = 3: silhouette 0,17 (karıştırılmış veri 0,13), bootstrap ARI 0,96; k = 4'te 0,71. k = 2'nin silhouette'i daha yüksek (0,22) ama esasen kredi limitini ikiye böler (η² 0,75). |
| Algoritma | K-Means, Ward, Gauss karışımı, DBSCAN, HDBSCAN; kararlılık 0,92 / 0,40 / 0,83. Yoğunluk tabanlı yöntemler tek bulut görüyor: sınırlar yumuşak. |
| RQ1 | Üç profil: Yüksek limitli (%31), Yeni adresli (%32), Yerleşik (%36). Üç soruluk karar ağacı %83 isabet. Etiket açılınca (ay 6–7): sahtecilik %2,51 / %0,55 / %1,01; en riskli küme başvuruların %36'sı, sahtelerin %64'ü. Bankanın risk skoru çıkarılsa da fark 3,9 kat; limit de çıkarsa 2,6. |
| Anomali skorları | En iyisi Isolation Forest: ilk %5'te sahtelerin %10'u (rastgele %5). Tek tek tespit için etiket gerekir (etiketli sürüm: %53). |
| RQ2 | Risk sırası 8 ayın 8'inde aynı; küme payı PSI ≤ 0,05; ay 6–7 sıfırdan kümelense ARI 0,80. |
| RQ3 | Yaş girmediği hâlde dürüst 50+ başvuranın riskli kümeye düşme oranı %50, 50 altında %33 (FPR oranı 0,66). Gruba özel sınır 0,96, bedeli 2,6 puan. |

## Klasör yapısı

```
Veri önzileme proje/
├── teslim/                             SON HÂLLER: Sunum (.pptx/.pdf) · Rapor (.docx/.pdf) · El Kitapçığı (.docx/.pdf)
└── kod/
    ├── veri_indir.py                   Base.csv'yi Kaggle'dan indirir (hesap gerekmez)
    ├── 01_tanimlayici_analiz.py        sözlük, dağılımlar, eksik değer, korelasyon, veri kalitesi (etiketsiz)
    ├── 02_on_isleme.py                 eksik veri (sakla–tahmin et), aykırı değer, ölçek, çarpıklık, özellik hunisi, iki tuzak
    ├── 03_kumeleme.py                  PCA + paralel analiz, k seçimi, 5 algoritma, silhouette haritaları, sağlamlık
    ├── 04_rq1_profiller.py             profiller, karar ağacı, ETİKET AÇILIYOR, anomali skorları, risk skoru sınaması
    ├── 05_rq2_zaman_kararliligi.py     küme payları, PSI, aylık yeniden kurma, sahtecilik sırası
    ├── 06_rq3_adillik.py               yaşın izi, FPR oranı, seçenekler
    ├── baf/                            config, data, preprocess, kumeleme, metrics, plots, utils
    ├── notebook_olustur.py · notebooks/
    ├── rapor/                          rapor_olustur.py · el_kitapcigi.py + kitapcik_grafikler.py (çıktıları rapor/uretilen_*.docx)
    ├── sunum/                          sunum_grafikleri.py · sunumu_guncelle.py · kaynak_sunum.pptx (çıktısı uretilen_sunum.pptx)
    └── outputs/                        figures, tables, results.json (k01–k06), cache
```

Komutlar `kod/` klasöründen çalıştırılır. Üretici betikler `teslim/` içindeki dosyaların üzerine yazmaz.

Veri `~/Desktop/bank-account-fraud/Base.csv` yolundan okunur (`BAF_DATA` ile değişir).

## Çalıştırma

```bash
python3 -m pip install -r requirements.txt
```

Tüm adımlar (bu bilgisayarda ~8 dk); tek adım için `--run 04` gibi:

```bash
python3 notebook_olustur.py --run
```

Sunum (kaynak: PowerPoint'te elle düzenlenmiş `sunum/kaynak_sunum.pptx`):

```bash
python3 sunum/sunum_grafikleri.py
```

```bash
python3 sunum/sunumu_guncelle.py
```

Rapor ve el kitapçığı (sayılar `outputs/results.json`'dan):

```bash
python3 rapor/rapor_olustur.py
```

```bash
python3 rapor/el_kitapcigi.py
```

## Protokol

| Aylar | Başvuru | Kullanım |
|---|---|---|
| 0–5 | 794.989 | özellik seçimi, ön işleme, PCA ve kümelerin kurulması (etiketsiz) |
| 6–7 | 205.011 | kurulumda hiç görülmez; dış doğrulama |

## Kaynak

Jesus, S., vd. (2022). *Turning the Tables: Biased, Imbalanced, Dynamic Tabular Datasets for ML Evaluation.* NeurIPS 2022
Datasets and Benchmarks. Veri: Kaggle `sgpjesus/bank-account-fraud-dataset-neurips-2022` (CC BY-NC-SA 4.0).
