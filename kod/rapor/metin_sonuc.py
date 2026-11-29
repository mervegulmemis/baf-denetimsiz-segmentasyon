"""Rapor metni — Abstract (İngilizce), 4. Conclusion, References (denetimsiz sürüm)."""
from __future__ import annotations

import pandas as pd
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm

from metin_ortak import n, s, y

AD = ["Yüksek limitli", "Yeni adresli", "Yerleşik"]


def _en(x, nd=1):
    return f"{100 * float(x):.{nd}f}%"


def abstract(rp, R):
    k2, k3, k4, k5, k6 = (R[f"k0{i}_{a}"] for i, a in ((2, "on_isleme"), (3, "kumeleme"), (4, "profiller"), (5, "zaman"), (6, "adillik")))
    g = R["k01_tanimlayici"]["genel"]
    t = pd.DataFrame(k3["k_secimi"]).set_index("k")
    te = pd.DataFrame(k4["sahte_gelecek"]).set_index("kume")
    bg = pd.DataFrame(k4["bagimlilik"]).set_index("deneme")
    an = pd.DataFrame(k4["anomali"]).set_index("yontem")
    d = k4["dis_dogrulama"]
    pg = pd.DataFrame(k6["politika"]).set_index("grup")
    se = pd.DataFrame(k6["secenekler"]).set_index("secenek")
    al = pd.DataFrame(k3["algoritmalar"]).set_index("algoritma")
    tz = k2["tuzak"]["zaman"]
    rp.p("Abstract", bold=True, size=14, after=12, align=WD_ALIGN_PARAGRAPH.LEFT).paragraph_format.page_break_before = True
    paras = [
        "Fully digital bank account opening has made it easy for fraudsters to open accounts with stolen or synthetic identities. "
        "Whether an application was fraudulent usually becomes known only later, and a new fraud scheme starts with no labels at all. "
        "This project therefore asks what can be learned from online account applications without labels. Using the Bank Account Fraud "
        f"(BAF) dataset published at NeurIPS 2022 (Jesus et al., 2022), which contains {g['satir']:,} privacy-preserving synthetic "
        f"applications over eight months with a fraud rate of {_en(g['sahte_orani'], 2)}, applications are segmented by unsupervised "
        "learning and the hidden fraud label is opened only at the end, as external validation. Three research questions are addressed: "
        "which profiles the applications form and where fraud concentrates (RQ1), whether the clusters remain valid in later months (RQ2), "
        "and whether they treat applicants below 50 and aged 50 or older equally (RQ3).",
        "All decisions are label-free and every fitted parameter comes from months 0–5; months 6–7 are kept as unseen future data. Missing values are not missing "
        "completely at random; a hide-and-predict experiment selected median imputation with missingness indicators, while keeping the raw −1 "
        "codes changed the clusters completely. Without scaling, "
        f"{_en(list(k2['uzaklik_payi_ham'].values())[0], 0)} of the Euclidean distance came from a single column. A rule-based funnel "
        f"reduced {g['sutun']} columns to {k2['n_ozellik']} features; with velocity columns included, clusters followed the calendar instead of "
        f"the applicants (Cramér's V between cluster and month {tz['V_ay_once']:.2f}, {tz['V_ay_sonra']:.2f} after removal). Parallel analysis "
        f"kept {k3['Q']} principal components ({_en(k3['aciklanan_varyans'], 0)} of the variance) that read as credit, address history, branch, "
        f"repetition and session. With k = 3, the silhouette is {t.silhouette[3]:.2f} against {t.bos_silhouette[3]:.2f} for column-shuffled "
        f"data (none of 30 shuffles exceeded {R['ek_kitapcik']['bos30']['max']:.3f}), and bootstrap stability (ARI) is {t.ARI_ort[3]:.2f}, dropping to {t.ARI_ort[4]:.2f} at k = 4; "
        f"k = 2 has a higher silhouette ({t.silhouette[2]:.2f}) but mainly splits the credit limit. K-means was more stable "
        f"({al.kararlilik_ARI['K-Means']:.2f}) than a Gaussian mixture ({al.kararlilik_ARI['Gauss karışımı']:.2f}) and Ward's method "
        f"({al.kararlilik_ARI['Ward (hiyerarşik)']:.2f}); HDBSCAN found no clusters, so the segments are regions of one continuous cloud with "
        "soft borders rather than separated groups.",
        f"The three profiles are high-limit ({_en(k4['paylar'][AD[0]], 0)}), recently moved ({_en(k4['paylar'][AD[1]], 0)}) and settled "
        f"({_en(k4['paylar'][AD[2]], 0)}) applicants; a three-question rule reproduces them with {_en(k4['agac']['gelecek'], 0)} accuracy on "
        f"unseen months. When the label is opened, the high-limit cluster holds {_en(te.pay[AD[0]], 0)} of the applications but "
        f"{_en(te.sahte_payi[AD[0]], 0)} of the frauds, with a fraud rate {d['kat_en_yuksek_en_dusuk']:.1f} times that of the safest cluster "
        f"(95% CI {d['kat_ga'][0]:.1f}–{d['kat_ga'][1]:.1f}). The gap is {bg.kat['Risk skoru olmadan']:.1f} without the bank's internal risk score and "
        f"{bg.kat['İkisi de olmadan']:.1f} without both the score and the credit limit. Unsupervised anomaly scores find individual frauds only "
        f"weakly ({_en(an.yakalama_ilk5['Isolation Forest'], 0)} of frauds in the top 5%, twice the random rate). The risk ordering of the clusters is "
        f"identical in all eight months, the largest population stability index of cluster shares is {max(k5['psi'].values()):.2f}, and re-clustering "
        f"the unseen months from scratch agrees with the original clusters at ARI {k5['ari_gelecek_sifirdan']:.2f} (RQ2). Although age was "
        f"excluded, honest applicants aged 50+ fall into the high-limit cluster {pg.FPR['Yaşlı (50+)'] / pg.FPR['Genç (<50)']:.1f} times as often "
        f"(false positive rate ratio {k6['fpr_orani']:.2f}); a group-specific boundary raises the ratio to {se.FPR_orani['Gruba özel sınır']:.2f} at a cost "
        f"of {100 * (se.yakalama['Seçilen (yaş yok)'] - se.yakalama['Gruba özel sınır']):.1f} percentage points of captured fraud (RQ3). Clustering does "
        "not detect fraud; it tells the bank where to look before labels arrive.",
    ]
    for p_ in paras:
        rp.p(p_).paragraph_format.line_spacing = 1.15
    rp.p("**Keywords:** unsupervised learning, clustering, principal component analysis, silhouette, cluster stability, fraud, "
         "algorithmic fairness, data preprocessing", after=6).paragraph_format.line_spacing = 1.15


def sonuc(rp, R):
    k2, k3, k4, k5, k6 = (R[f"k0{i}_{a}"] for i, a in ((2, "on_isleme"), (3, "kumeleme"), (4, "profiller"), (5, "zaman"), (6, "adillik")))
    t = pd.DataFrame(k3["k_secimi"]).set_index("k")
    te = pd.DataFrame(k4["sahte_gelecek"]).set_index("kume")
    bg = pd.DataFrame(k4["bagimlilik"]).set_index("deneme")
    an = pd.DataFrame(k4["anomali"]).set_index("yontem")
    d = k4["dis_dogrulama"]
    pg = pd.DataFrame(k6["politika"]).set_index("grup")
    se = pd.DataFrame(k6["secenekler"]).set_index("secenek")
    rp.bolum_baslat(4, "Conclusion (Sonuç)")
    rp.baslik("4.1. Summary (Özet)", 2)
    rp.p("Bu projede bir dijital bankanın online hesap açılış başvuruları, sahtecilik etiketi hiç kullanılmadan profillere ayrıldı; "
         "kümelerin gerçek bir yapıya dayanıp dayanmadığı, zamana dayanıklılığı ve yaş adilliği ölçüldü. Ana bulgular:")
    rp.madde([
        f"**İş sorusu:** Evet, sınırlı ölçüde. Hiç etiket görmeden bulunan üç profilden biri, kurulumda görülmeyen aylarda başvuruların "
        f"{y(te.pay[AD[0]], 0)}'sıyla sahtelerin **{y(te.sahte_payi[AD[0]], 0)}'ünü** taşır; en riskli ve en güvenli küme arasında "
        f"{s(d['kat_en_yuksek_en_dusuk'], 1)} kat fark vardır.",
        "**Ön işleme:** Kümelemede en belirleyici kararlar ölçekleme, çarpıklık dönüşümü ve eksik kodların ele alınışıdır; -1 kodlarını bırakmak "
        "ya da veriyi ölçeklememek kümeleri tamamen değiştirir. Özellik seçimi etiketsiz kurallarla yapılabilir: zamana kayan ve tekrar eden sütunlar "
        "çıkarılmazsa kümeler takvimi ve ödeme planını öğrenir.",
        f"**PCA ve küme sayısı:** Paralel analiz {k3['Q']} bileşen der. Küme sayısında ölçütler anlaşmaz; silhouette k = 2'de en yüksektir, ama "
        f"k = 3 kararlılığını koruyan (ARI {s(t.ARI_ort[3])}) ve adres geçmişini de yakalayan en büyük çözümdür. Silhouette {s(k3['silhouette'])} düşüktür; "
        "kümeler keskin adacıklar değil, sürekli bir bulutun kararlı bölgeleridir.",
        f"**RQ1:** Profiller kredi limiti/risk skoru ve adres geçmişi eksenlerinde ayrılır; üç soruluk kural {y(k4['agac']['gelecek'], 0)} isabetle "
        f"yeniden üretir. Sahtecilik farkı bankanın risk skoru olmadan {s(bg.kat['Risk skoru olmadan'], 1)}, limit de olmadan "
        f"{s(bg.kat['İkisi de olmadan'], 1)} kattır. Anomali skorları sahteyi tek tek bulmakta zayıftır (ilk %5'te {y(an.yakalama_ilk5.max(), 0)}).",
        f"**RQ2:** Büyük ölçüde evet. Küme payları kararlı (PSI ≤ {s(max(k5['psi'].values()))}), risk sırası sekiz ayın sekizinde aynı; ancak aylık "
        f"yeniden kurulan kümeler tam örtüşmez (ortalama ARI {s(k5['ari_ort'])}).",
        f"**RQ3:** Hayır. Yaş girmediği hâlde dürüst 50 yaş ve üstü başvuranlar riskli kümeye {s(pg.FPR['Yaşlı (50+)'] / pg.FPR['Genç (<50)'], 1)} kat "
        f"daha sık düşer (FPR oranı {s(k6['fpr_orani'])}). Gruba özel sınır oranı {s(se.FPR_orani['Gruba özel sınır'])}'ya çıkarır, bedeli "
        f"{s(100 * (se.yakalama['Seçilen (yaş yok)'] - se.yakalama['Gruba özel sınır']), 1)} puan yakalamadır.",
    ])
    rp.p("Projenin tek cümlelik mesajı: *denetimsiz öğrenme sahteyi yakalamaz; etiket gelene kadar nereye bakılacağını söyler.*")
    rp.baslik("4.2. Bankaya öneriler", 2)
    rp.madde([
        "**Kademeli doğrulama:** Yüksek limitli profile hafif bir ek adım (ör. görüntülü kimlik doğrulama) koymak; ağır incelemeyi etiketli bir modele "
        "bırakmak.",
        "**Etiketleme önceliği:** Etiket toplamaya sınırlı kaynak varsa, incelenecek başvuruları kümelere göre seçmek; yeni ürün ya da ülkede ilk risk "
        "haritasını böyle çıkarmak.",
        "**İzleme:** Küme paylarının PSI'sini her ay, kümelerin yeniden kurulmuş hâliyle benzerliğini (ARI) birkaç ayda bir izlemek.",
        "**Adillik:** Riskli kümeye düşen dürüst başvuranların yaş dağılımını ölçmek ve sınırı yaş grubuna göre ayarlayıp ayarlamama kararını açıkça "
        "vermek.",
    ])
    rp.baslik("4.3. Limitations and Future Works (Sınırlılıklar ve Gelecek Çalışmalar)", 2)
    rp.p(f"**Sınırlılıklar.** Veri sentetiktir ve kategoriler anonimdir; küme adlarının iş anlamı sınırlıdır. Silhouette düşük olduğu için küme "
         f"sınırları yumuşaktır; k = 3 kararı ölçütler kadar yoruma da dayanır (k = 2'nin silhouette'i {s(t.silhouette[2])} ile daha yüksektir). "
         "Kümeler dönüşüm seçimine duyarlıdır (log ile ARI 0,80). Beş bileşen varyansın yarısından azını taşır; kategorik sütunlar 0/1 olarak "
         "girdiği için daha az ağırlık alır ve örneğin cihaz işletim sistemi kümeleri pek etkilemez. Risk skoru bankanın geçmiş bilgisini taşır; "
         "onsuz fark küçülür. Etiketler yalnızca kabul edilip izlenen başvurular için vardır, dolayısıyla dış doğrulama da bu seçime bağlıdır. "
         "Kümelemenin tasarım denemeleri yalnızca kurulum aylarında ve etiketsiz yapıldı; yine de aynı veri setinin daha önce denetimli olarak incelenmiş olması, "
         "araştırmacının veriye tamamen yabancı olmadığı anlamına gelir.")
    rp.p("**Gelecek çalışmalar:**")
    rp.madde([
        "Karma veri türleri için k-prototypes ya da Gower uzaklığıyla hiyerarşik kümeleme denemek; kategorik sütunların ağırlığını sistematik olarak "
        "değiştirmek.",
        "Küme numarasını ve merkeze uzaklığı etiketli bir modele girdi olarak verip yakalamaya katkısını ölçmek (yarı denetimli kurgu).",
        "Yalnızca sahte başvuruları kümeleyerek dolandırıcılık türlerini ayırmak ve türlerin zamanla değişimini izlemek.",
        "BAF'ın önyargı eklenmiş beş varyantında aynı hattı çalıştırıp kümelerin hangi önyargı türünü en çok taşıdığını ölçmek.",
        "Adil kümeleme yöntemlerini (her kümede yaş gruplarını dengeleyen kısıtlı K-Means) gruba özel sınırla karşılaştırmak.",
    ])


REFS = [
    "Arthur, D., & Vassilvitskii, S. (2007). k-means++: The advantages of careful seeding. *Proceedings of the 18th Annual ACM-SIAM Symposium on Discrete Algorithms*, 1027–1035.",
    "Barocas, S., Hardt, M., & Narayanan, A. (2023). *Fairness and machine learning: Limitations and opportunities.* MIT Press.",
    "Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32.",
    "Breiman, L., Friedman, J. H., Olshen, R. A., & Stone, C. J. (1984). *Classification and regression trees.* Wadsworth.",
    "Breunig, M. M., Kriegel, H.-P., Ng, R. T., & Sander, J. (2000). LOF: Identifying density-based local outliers. *ACM SIGMOD Record, 29*(2), 93–104.",
    "Caliński, T., & Harabasz, J. (1974). A dendrite method for cluster analysis. *Communications in Statistics, 3*(1), 1–27.",
    "Campello, R. J. G. B., Moulavi, D., & Sander, J. (2013). Density-based clustering based on hierarchical density estimates. *Advances in Knowledge Discovery and Data Mining (PAKDD)*, 160–172.",
    "Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 1*(2), 224–227.",
    "Dempster, A. P., Laird, N. M., & Rubin, D. B. (1977). Maximum likelihood from incomplete data via the EM algorithm. *Journal of the Royal Statistical Society: Series B, 39*(1), 1–38.",
    "Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap.* Chapman & Hall.",
    "Ester, M., Kriegel, H.-P., Sander, J., & Xu, X. (1996). A density-based algorithm for discovering clusters in large spatial databases with noise. *Proceedings of the Second International Conference on Knowledge Discovery and Data Mining (KDD)*, 226–231.",
    "Gama, J., Žliobaitė, I., Bifet, A., Pechenizkiy, M., & Bouchachia, A. (2014). A survey on concept drift adaptation. *ACM Computing Surveys, 46*(4), 1–37.",
    "Han, J., Kamber, M., & Pei, J. (2011). *Data mining: Concepts and techniques* (3rd ed.). Morgan Kaufmann.",
    "Hardt, M., Price, E., & Srebro, N. (2016). Equality of opportunity in supervised learning. *Advances in Neural Information Processing Systems, 29.*",
    "Hennig, C. (2007). Cluster-wise assessment of cluster stability. *Computational Statistics & Data Analysis, 52*(1), 258–271.",
    "Horn, J. L. (1965). A rationale and test for the number of factors in factor analysis. *Psychometrika, 30*(2), 179–185.",
    "Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of Classification, 2*(1), 193–218.",
    "Jesus, S., Pombal, J., Alves, D., Cruz, A., Saleiro, P., Ribeiro, R. P., Gama, J., & Bizarro, P. (2022). Turning the tables: Biased, imbalanced, dynamic tabular datasets for ML evaluation. *Advances in Neural Information Processing Systems, 35* (Datasets and Benchmarks Track).",
    "Jolliffe, I. T. (2002). *Principal component analysis* (2nd ed.). Springer.",
    "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems, 30.*",
    "Little, R. J. A., & Rubin, D. B. (2019). *Statistical analysis with missing data* (3rd ed.). Wiley.",
    "Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. *Eighth IEEE International Conference on Data Mining*, 413–422.",
    "Lloyd, S. P. (1982). Least squares quantization in PCM. *IEEE Transactions on Information Theory, 28*(2), 129–137.",
    "MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability, 1*, 281–297.",
    "Orman, G. K., Ünlü, M., & Uluer, P. (2020). *Descriptive data analysis and preprocessing – Part 2* [Ders notları, Veri Önizleme ve Kümeleme]. Galatasaray Üniversitesi.",
    "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., … Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.",
    "Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65.",
    "Saleiro, P., Kuester, B., Hinkson, L., London, J., Stevens, A., Anisfeld, A., Rodolfa, K. T., & Ghani, R. (2018). Aequitas: A bias and fairness audit toolkit. *arXiv:1811.05577.*",
    "Siddiqi, N. (2006). *Credit risk scorecards: Developing and implementing intelligent credit scoring.* Wiley.",
    "Tibshirani, R., Walther, G., & Hastie, T. (2001). Estimating the number of clusters in a data set via the gap statistic. *Journal of the Royal Statistical Society: Series B, 63*(2), 411–423.",
    "Troyanskaya, O., Cantor, M., Sherlock, G., Brown, P., Hastie, T., Tibshirani, R., Botstein, D., & Altman, R. B. (2001). Missing value estimation methods for DNA microarrays. *Bioinformatics, 17*(6), 520–525.",
    "Uluer, P., & Orman, G. K. (2019). *Descriptive data analysis and preprocessing* [Ders notları, Veri Önizleme ve Kümeleme]. Galatasaray Üniversitesi.",
    "van Buuren, S., & Groothuis-Oudshoorn, K. (2011). mice: Multivariate imputation by chained equations in R. *Journal of Statistical Software, 45*(3), 1–67.",
    "Ward, J. H. (1963). Hierarchical grouping to optimize an objective function. *Journal of the American Statistical Association, 58*(301), 236–244.",
    "Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association, 22*(158), 209–212.",
    "Xu, L., Skoularidou, M., Cuesta-Infante, A., & Veeramachaneni, K. (2019). Modeling tabular data using conditional GAN. *Advances in Neural Information Processing Systems, 32.*",
    "Yeo, I.-K., & Johnson, R. A. (2000). A new family of power transformations to improve normality or symmetry. *Biometrika, 87*(4), 954–959.",
]


def kaynakca(rp):
    rp.baslik("References (Kaynakça)", 1, yeni_sayfa=True)
    for r in REFS:
        par = rp.p(r, after=6)
        par.paragraph_format.left_indent = Cm(1.0)
        par.paragraph_format.first_line_indent = Cm(-1.0)
        par.paragraph_format.line_spacing = 1.15
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
