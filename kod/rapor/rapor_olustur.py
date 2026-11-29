"""Dönem projesi raporunu (Word) üretir. Sayıların tamamı outputs/results.json ve outputs/tables'tan okunur.

    python3 rapor/rapor_olustur.py      →  rapor/uretilen_rapor.docx

Şablon (dersin rapor formatı): Abstract · 1 Introduction (1.1–1.4) · 2 Method (2.1 Dataset: 2.1.1 Story,
2.1.2 Attributes; 2.2 Method for answering RQs) · 3 Results (3.1 Descriptive, 3.2 RQ analysis) ·
4 Conclusion (Summary and Future Works) · References.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.shared import Pt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from docx_yardimci import Rapor  # noqa: E402
from metin_ortak import OUT  # noqa: E402
import metin_giris_yontem as G  # noqa: E402
import metin_bulgular1 as B1  # noqa: E402
import metin_bulgular2 as B2  # noqa: E402
import metin_sonuc as S  # noqa: E402

CIKTI = HERE / "uretilen_rapor.docx"        # teslim/ içindeki rapor elle düzenlenebilir, üzerine yazılmaz


def kapak(rp):
    d = rp.doc
    for metin, boy, kalin, once in (
        ("GALATASARAY ÜNİVERSİTESİ", 14, True, 40),
        ("FEN BİLİMLERİ ENSTİTÜSÜ", 13, True, 0),
        ("VERİ BİLİMİ YÜKSEK LİSANS PROGRAMI", 13, True, 0),
        ("Veri Önizleme ve Kümeleme — Dönem Projesi Raporu", 12, False, 70),
    ):
        p = rp.p(metin, align=WD_ALIGN_PARAGRAPH.CENTER, bold=kalin, size=boy, before=once, after=4)
        p.paragraph_format.line_spacing = 1.15
    p = rp.p("ONLINE HESAP BAŞVURULARININ DENETİMSİZ SEGMENTASYONU", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True,
             size=17, before=60, after=6)
    p.paragraph_format.line_spacing = 1.15
    p = rp.p("Bank Account Fraud Veri Setinde Temel Bileşenler, Kümeleme, Zaman Kararlılığı ve Yaş Adilliği",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=6)
    p.paragraph_format.line_spacing = 1.15
    p = rp.p("Unsupervised Segmentation of Online Bank Account Applications: Principal Components, Clustering, "
             "Temporal Stability and Age Fairness on the Bank Account Fraud Dataset", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True,
             size=11, after=6)
    p.paragraph_format.line_spacing = 1.15
    p = rp.p("Merve Gül Memiş", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=13, before=90, after=4)
    p = rp.p("Dersi veren: ", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, after=4)
    r = p.add_run("[öğretim üyesinin unvanı ve adı]")
    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    rp.p("İstanbul, Kasım 2026", align=WD_ALIGN_PARAGRAPH.CENTER, size=12, before=110)


def icindekiler(rp):
    rp.p("İçindekiler", bold=True, size=14, after=12, align=WD_ALIGN_PARAGRAPH.LEFT).paragraph_format.page_break_before = True
    rp.alan('TOC \\o "1-3" \\h \\z \\u', "İçindekiler, Word'de açınca güncellenir (sağ tık → Alanı Güncelleştir).")


def main():
    R = json.loads((OUT / "results.json").read_text())
    eksik = [k for k in ("k01_tanimlayici", "k02_on_isleme", "k03_kumeleme", "k04_profiller", "k05_zaman", "k06_adillik", "ek_kitapcik") if k not in R]
    if eksik:
        sys.exit(f"Önce şu adımları çalıştırın: {eksik}")
    rp = Rapor()
    kapak(rp)
    S.abstract(rp, R)
    icindekiler(rp)
    G.giris(rp, R)
    G.yontem(rp, R)
    B1.tanimlayici(rp, R)
    B1.onisleme(rp, R)
    B2.pca(rp, R)
    B2.kume_sayisi(rp, R)
    B2.algoritma(rp, R)
    B2.rq1(rp, R)
    B2.rq2(rp, R)
    B2.rq3(rp, R)
    S.sonuc(rp, R)
    S.kaynakca(rp)
    rp.sayfa_numarasi()
    cikti = CIKTI
    if "--onizleme" in sys.argv:  # Word otomasyonu için: açılışta "alanları güncelle" sorusu çıkmasın
        cikti = HERE / "_onizleme.docx"
    else:
        rp.guncelle_alanlari_ac()
    rp.kaydet(cikti)
    print("yazıldı:", cikti)


if __name__ == "__main__":
    main()
