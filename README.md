# Online Hesap Başvurularının Denetimsiz Segmentasyonu

Bank Account Fraud (NeurIPS 2022) verisindeki 1 milyon online hesap başvurusunu **etiket kullanmadan**
(PCA, K-Means, silhouette) profillere ayıran dönem projesi. Galatasaray Üniversitesi Veri Bilimi YL,
Veri Önizleme ve Kümeleme dersi. Sahtecilik etiketi yalnızca en sonda, kümeleri dışarıdan doğrulamak için açılır.

## Teslim dosyaları

| | PDF | Kaynak dosya |
|---|---|---|
| Rapor | [Rapor_BAF_Sahte_Basvuru.pdf](teslim/Rapor_BAF_Sahte_Basvuru.pdf) | [.docx](teslim/Rapor_BAF_Sahte_Basvuru.docx) |
| Sunum (15 slayt) | [Sunum_BAF_Sahte_Basvuru.pdf](teslim/Sunum_BAF_Sahte_Basvuru.pdf) | [.pptx](teslim/Sunum_BAF_Sahte_Basvuru.pptx) |
| Sunum el kitapçığı | [El_Kitapcigi_Sunum.pdf](teslim/El_Kitapcigi_Sunum.pdf) | [.docx](teslim/El_Kitapcigi_Sunum.docx) |

## Kod

Analiz, grafikler ve rapor/sunum üreten betikler `kod/` klasöründedir. Araştırma soruları, ana sonuçlar ve
çalıştırma adımları için bkz. [kod/README.md](kod/README.md).

Veri (`Base.csv`, ~213 MB) depoda yoktur; Kaggle'dan indirmek için (lisans CC BY-NC-SA 4.0):

```bash
cd kod && python3 veri_indir.py
```

Büyük ara dosyalar (`kod/outputs/cache/`) da depoya konmaz; betikler çalışınca yeniden oluşur.
