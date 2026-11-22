"""python-docx yardımcıları: stiller, kapak, içindekiler alanı, numaralı şekil/tablo, kaynak listesi.

Biçim: A4, kenar boşlukları 2,5 cm (sol 3 cm), Times New Roman 12, metin 1,5 satır aralığı, iki yana yaslı.
Şekil açıklaması altta, tablo açıklaması üstte; numaralar bölüm.sıra (ör. Şekil 3.4).
"""
from __future__ import annotations

import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from tr_ek import duzelt

FONT = "Times New Roman"
TEXT_W = 15.5  # 21 − 3 − 2,5 cm
SIYAH = RGBColor(0, 0, 0)
GRI_ZEMIN = "EDEDEA"


def _rfonts(el, name=FONT):
    rpr = el.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in list(rf.attrib):
        if "heme" in a:
            del rf.attrib[a]
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), name)


def _stil(style, size, bold=False, italic=False, before=0, after=0, line=1.0, align=None, keep_next=False):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = SIYAH
    _rfonts(style.element)
    pf = style.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep_next
    pf.widow_control = True
    if align is not None:
        pf.alignment = align


class Rapor:
    def __init__(self):
        self.doc = Document()
        d = self.doc
        s = d.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3), Cm(2.5), Cm(2.5), Cm(2.5)
        st = d.styles
        _stil(st["Normal"], 12, after=6, line=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        _stil(st["Title"], 18, bold=True, after=12, line=1.15, align=WD_ALIGN_PARAGRAPH.CENTER)
        SOL = WD_ALIGN_PARAGRAPH.LEFT
        _stil(st["Heading 1"], 14, bold=True, before=18, after=10, line=1.15, keep_next=True, align=SOL)
        _stil(st["Heading 2"], 13, bold=True, before=14, after=6, line=1.15, keep_next=True, align=SOL)
        _stil(st["Heading 3"], 12, bold=True, before=10, after=4, line=1.15, keep_next=True, align=SOL)
        _stil(st["Caption"], 10, after=10, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
        for ad in ("List Bullet", "List Number"):
            _stil(st[ad], 12, after=3, line=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        self.bolum = 0
        self.sekil = 0
        self.tablo = 0
        self.ilk_bolum_sayfasi = True

    # ------------------------------------------------------------------ metin
    def p(self, metin: str, stil=None, align=None, italic=False, bold=False, size=None, after=None, before=None,
          keep_next=False):
        """**kalın** ve *italik* işaretlerini destekleyen paragraf."""
        par = self.doc.add_paragraph(style=stil)
        self._satir_ici(par, metin, italic=italic, bold=bold, size=size)
        if align is not None:
            par.alignment = align
        if after is not None:
            par.paragraph_format.space_after = Pt(after)
        if before is not None:
            par.paragraph_format.space_before = Pt(before)
        if keep_next:
            par.paragraph_format.keep_with_next = True
        return par

    def _satir_ici(self, par, metin, italic=False, bold=False, size=None):
        metin = duzelt(metin)
        for parca in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", metin):
            if not parca:
                continue
            if parca.startswith("`") and parca.endswith("`"):      # sütun/dosya adı: eş aralıklı yazı
                r = par.add_run(parca[1:-1])
                r.font.name = "Courier New"
                _rfonts(r._r, "Courier New")
                r.font.size = Pt((size or 11.5) - 1)
                r.bold = bold
                continue
            b, i, t = bold, italic, parca
            if parca.startswith("**") and parca.endswith("**"):
                b, t = True, parca[2:-2]
            elif parca.startswith("*") and parca.endswith("*") and len(parca) > 2:
                i, t = True, parca[1:-1]
            r = par.add_run(t)
            r.bold, r.italic = b, i
            if size:
                r.font.size = Pt(size)

    def madde(self, metinler, numarali=False):
        for m in metinler:
            self.p(m, stil="List Number" if numarali else "List Bullet")

    def baslik(self, metin: str, seviye: int = 1, yeni_sayfa: bool = False):
        h = self.doc.add_heading(metin, level=seviye)
        if seviye == 1 and yeni_sayfa:          # ayrı sayfa sonu paragrafı boş sayfa bırakabiliyor
            h.paragraph_format.page_break_before = True
        return h

    def bolum_baslat(self, no: int, metin: str):
        self.bolum = no
        self.sekil = 0
        self.tablo = 0
        return self.baslik(f"{no}. {metin}", 1, yeni_sayfa=True)

    def sayfa_sonu(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ------------------------------------------------------------------ şekil ve tablo
    def sekil_ekle(self, yol, aciklama: str, genislik_cm: float = TEXT_W) -> str:
        self.sekil += 1
        no = f"{self.bolum}.{self.sekil}"
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.keep_with_next = True
        par.paragraph_format.space_after = Pt(2)
        par.paragraph_format.line_spacing = 1.0
        par.add_run().add_picture(str(yol), width=Cm(genislik_cm))
        cap = self.doc.add_paragraph(style="Caption")
        r = cap.add_run(f"Şekil {no}. ")
        r.bold = True
        self._satir_ici(cap, aciklama)
        return no

    def sonraki_sekil(self, k: int = 1) -> str:
        return f"{self.bolum}.{self.sekil + k}"

    def sonraki_tablo(self, k: int = 1) -> str:
        return f"{self.bolum}.{self.tablo + k}"

    def tablo_ekle(self, basliklar, satirlar, aciklama: str, genislikler=None, font=9.5, hiza=None) -> str:
        self.tablo += 1
        no = f"{self.bolum}.{self.tablo}"
        cap = self.doc.add_paragraph(style="Caption")
        cap.paragraph_format.keep_with_next = True
        cap.paragraph_format.space_before = Pt(6)
        cap.paragraph_format.space_after = Pt(4)
        r = cap.add_run(f"Tablo {no}. ")
        r.bold = True
        self._satir_ici(cap, aciklama)
        n = len(basliklar)
        genislikler = genislikler or [TEXT_W / n] * n
        t = self.doc.add_table(rows=1, cols=n)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.style = "Table Grid"
        hiza = hiza or (["l"] + ["r"] * (n - 1))
        for j, h in enumerate(basliklar):
            c = t.rows[0].cells[j]
            self._hucre(c, h, font, bold=True, align="c", zemin=GRI_ZEMIN)
        for satir in satirlar:
            cells = t.add_row().cells
            for j, v in enumerate(satir):
                self._hucre(cells[j], str(v), font, align=hiza[j])
        for row in t.rows:
            for j, c in enumerate(row.cells):
                c.width = Cm(genislikler[j])
            trpr = row._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit")
            trpr.append(cs)
        if len(t.rows) <= 24:                   # kısa tablolar sayfaya bölünmesin
            for row in t.rows[:-1]:
                for c in row.cells:
                    for par in c.paragraphs:
                        par.paragraph_format.keep_with_next = True
        hdr = t.rows[0]._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader")
        hdr.append(th)
        self._kenarlar(t)
        bos = self.doc.add_paragraph()
        bos.paragraph_format.space_after = Pt(4)
        bos.paragraph_format.line_spacing = 1.0
        return no

    def _hucre(self, c, metin, font, bold=False, align="l", zemin=None):
        c.text = ""
        par = c.paragraphs[0]
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.space_before = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        par.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "r": WD_ALIGN_PARAGRAPH.RIGHT,
                         "c": WD_ALIGN_PARAGRAPH.CENTER}[align]
        self._satir_ici(par, metin, bold=bold, size=font)
        if zemin:
            tcpr = c._tc.get_or_add_tcPr()
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"), zemin)
            tcpr.append(shd)
        tcpr = c._tc.get_or_add_tcPr()
        mar = OxmlElement("w:tcMar")
        for yan in ("left", "right"):
            e = OxmlElement(f"w:{yan}")
            e.set(qn("w:w"), "70")
            e.set(qn("w:type"), "dxa")
            mar.append(e)
        tcpr.append(mar)

    def _kenarlar(self, t):
        tblpr = t._tbl.tblPr
        b = OxmlElement("w:tblBorders")
        for yan in ("top", "bottom", "insideH"):
            e = OxmlElement(f"w:{yan}")
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "6" if yan != "insideH" else "2")
            e.set(qn("w:color"), "000000" if yan != "insideH" else "BFBFBF")
            b.append(e)
        for yan in ("left", "right", "insideV"):
            e = OxmlElement(f"w:{yan}")
            e.set(qn("w:val"), "nil")
            b.append(e)
        tblpr.append(b)

    # ------------------------------------------------------------------ alanlar
    def alan(self, talimat: str, yer_tutucu: str):
        par = self.doc.add_paragraph()
        r1 = OxmlElement("w:r")
        fc = OxmlElement("w:fldChar")
        fc.set(qn("w:fldCharType"), "begin")
        fc.set(qn("w:dirty"), "true")
        r1.append(fc)
        r2 = OxmlElement("w:r")
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = talimat
        r2.append(it)
        r3 = OxmlElement("w:r")
        fc2 = OxmlElement("w:fldChar")
        fc2.set(qn("w:fldCharType"), "separate")
        r3.append(fc2)
        r4 = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = yer_tutucu
        r4.append(t)
        r5 = OxmlElement("w:r")
        fc3 = OxmlElement("w:fldChar")
        fc3.set(qn("w:fldCharType"), "end")
        r5.append(fc3)
        for r in (r1, r2, r3, r4, r5):
            par._p.append(r)
        return par

    def sayfa_numarasi(self):
        """Alt orta sayfa numarası (kapak hariç)."""
        sec = self.doc.sections[0]
        sec.different_first_page_header_footer = True
        par = sec.footer.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for tip, metin in (("begin", None), (None, "PAGE"), ("end", None)):
            r = OxmlElement("w:r")
            if tip:
                fc = OxmlElement("w:fldChar")
                fc.set(qn("w:fldCharType"), tip)
                r.append(fc)
            else:
                it = OxmlElement("w:instrText")
                it.text = metin
                r.append(it)
            par._p.append(r)

    def guncelle_alanlari_ac(self):
        """Word açılışta içindekiler alanını güncellesin."""
        st = self.doc.settings.element
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        st.append(uf)

    def kaydet(self, yol):
        self.doc.save(str(yol))
