"""PowerPoint çizim yardımcıları — "Kargo Şubesi Segmentasyonu" sunumunun tasarım dili:
açık zemin, turuncu harf aralıklı üst etiket, lacivert tek cümlelik başlık, beyaz kartlar, gri hap etiketler,
büyük lacivert/turuncu sayılar. sunum/sunumu_guncelle.py tarafından kullanılır. Yazı tipi Avenir Next (macOS).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import Image, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
GR = ROOT / "sunum" / "grafikler_sablon"

YAZI = "Avenir Next"
TTC = "/System/Library/Fonts/Avenir Next.ttc"
_F = {(False): 7, (True): 0}  # Regular / Bold yüz indeksleri
RENK = dict(zemin="FAFAF8", lac="1F2A40", lac2="14213D", tur="B85A1E", mavi="285F99", yesil="1F7A70",
            mor="6B4FA0", gri="535C6E", soluk="8A909C", hap="EFEDE8", kart="FFFFFF", cizgi="E2E0DB",
            baslik_satir="ECEBE8", vurgu="FBEFE6", acik_gri="B9B7B0")
W, H = 13.333, 7.5
L = 0.9
CW = W - 2 * L
SORUNLAR: list[str] = []


def rgb(h):
    return RGBColor.from_string(h)


# ---------------------------------------------------------------- ölçüm (taşma denetimi)
_fcache = {}


def _font(bold):
    if bold not in _fcache:
        _fcache[bold] = ImageFont.truetype(TTC, 100, index=_F[bold])
    return _fcache[bold]


def gen_pt(metin, boyut, bold=False):
    return _font(bold).getlength(metin) / 100 * boyut


def sar(metin, genislik_in, boyut, bold=False):
    """Kelime kelime sarılmış satır sayısı (PowerPoint'e yakın)."""
    sinir = genislik_in * 72
    toplam = 0
    for paragraf in metin.split("\n"):
        satir, n = "", 1
        for kelime in paragraf.split(" "):
            deneme = (satir + " " + kelime).strip()
            if gen_pt(deneme, boyut, bold) <= sinir or not satir:
                satir = deneme
            else:
                n += 1
                satir = kelime
        toplam += n
    return toplam


# ---------------------------------------------------------------- yardımcılar
def _parcalar(metin):
    """**kalın**, ^^turuncu kalın^^, ~~mavi kalın~~ işaretleri."""
    out = []
    for p in re.split(r"(\*\*.+?\*\*|\^\^.+?\^\^|~~.+?~~)", metin):
        if not p:
            continue
        if p.startswith("**"):
            out.append((p[2:-2], True, None))
        elif p.startswith("^^"):
            out.append((p[2:-2], True, RENK["tur"]))
        elif p.startswith("~~"):
            out.append((p[2:-2], True, RENK["mavi"]))
        else:
            out.append((p, False, None))
    return out


def metin(s, x, y, w, h, icerik, boyut=13, renk="lac", kalin=False, hiza="l", dikey="t", aralik=1.15,
          harf=0, once=0, denetle=True):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[dikey]
    paragraflar = icerik.split("\n")
    for i, para in enumerate(paragraflar):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[hiza]
        p.line_spacing = aralik
        if once and i > 0:
            p.space_before = Pt(once)
        for parca, b, r in _parcalar(para):
            run = p.add_run()
            run.text = parca
            f = run.font
            f.name = YAZI
            f.size = Pt(boyut)
            f.bold = kalin or b
            f.color.rgb = rgb(r or RENK.get(renk, renk))
            if harf:
                run._r.get_or_add_rPr().set("spc", str(int(harf * 100)))
    if denetle:
        duz = re.sub(r"\*\*|\^\^|~~", "", icerik)
        satir = sar(duz, w, boyut, kalin)
        gerek = (satir * boyut * aralik * 1.2 + (len(paragraflar) - 1) * once) / 72
        if gerek > h + 0.02:
            SORUNLAR.append(f"slayt {s._no}: '{duz[:40]}…' {satir} satır, {gerek:.2f} in > kutu {h:.2f} in")
    return tb


def kutu(s, x, y, w, h, dolgu="kart", cizgi="cizgi", yaricap=0.06, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, kalinlik=0.75):
    sh = s.shapes.add_shape(sekil, Inches(x), Inches(y), Inches(w), Inches(h))
    if sekil == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = min(0.5, yaricap / min(w, h))
    sh.shadow.inherit = False
    if dolgu:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(RENK.get(dolgu, dolgu))
    else:
        sh.fill.background()
    if cizgi:
        sh.line.color.rgb = rgb(RENK.get(cizgi, cizgi))
        sh.line.width = Pt(kalinlik)
    else:
        sh.line.fill.background()
    sh.text_frame.text = ""
    return sh


def kart(s, x, y, w, h, ust=None):
    k = kutu(s, x, y, w, h)
    if ust:  # şablondaki renkli üst kenar
        kutu(s, x + 0.06, y, w - 0.12, 0.045, dolgu=ust, cizgi=None, sekil=MSO_SHAPE.RECTANGLE)
    return k


def hap(s, x, y, yazi, boyut=11, dolgu="hap", renk="lac"):
    w = gen_pt(yazi, boyut, True) / 72 + 0.28
    h = boyut / 72 * 1.75
    kutu(s, x, y, w, h, dolgu=dolgu, cizgi=None, yaricap=h / 2)
    metin(s, x, y, w, h, yazi, boyut, renk, kalin=True, hiza="c", dikey="m", denetle=False)
    return w


def ust_baslik(s, etiket, baslik, boyut=28):
    metin(s, L, 0.78, CW, 0.3, etiket.replace("i", "İ").replace("ı", "I").upper(), 11, "tur", kalin=True, harf=1.6, denetle=False)
    n = sar(baslik, CW, boyut, True)
    h = n * boyut * 1.12 / 72 + 0.05
    metin(s, L, 1.1, CW, h, baslik, boyut, "lac", kalin=True, aralik=1.05)
    return 1.1 + h + 0.32  # içeriğin başladığı y


def resim(s, yol, x, y, w, h, kartli=True, pay=0.15):
    if kartli:
        kart(s, x, y, w, h)
        x, y, w, h = x + pay, y + pay, w - 2 * pay, h - 2 * pay
    iw, ih = Image.open(yol).size
    oran = min(w / (iw / 100), h / (ih / 100))
    rw, rh = iw / 100 * oran, ih / 100 * oran
    s.shapes.add_picture(str(yol), Inches(x + (w - rw) / 2), Inches(y + (h - rh) / 2), Inches(rw), Inches(rh))


def cizgi(s, x1, y1, x2, y2, renk="lac", kalinlik=1.5):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(RENK.get(renk, renk))
    c.line.width = Pt(kalinlik)
    return c


def istatistik(s, x, y, w, sayi, etiket, renk="lac", boyut=30, cizgi_renk="lac"):
    """Şablondaki üstü çizgili sayı + etiket bloğu."""
    cizgi(s, x, y, x + w, y, cizgi_renk, 1.5)
    metin(s, x, y + 0.1, w, boyut / 72 * 1.25, sayi, boyut, renk, kalin=True, aralik=1.0)
    metin(s, x, y + 0.1 + boyut / 72 * 1.25, w, 0.5, etiket, 11.5, "gri", aralik=1.1)


def _kenar(hucre, renk="D9D7D2", kalinlik=6350, yanlar=("a:lnB",)):
    tcPr = hucre._tc.get_or_add_tcPr()
    for ad in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = tcPr.find(qn(ad))
        if ln is not None:
            tcPr.remove(ln)
        ln = tcPr.makeelement(qn(ad), {"w": str(kalinlik if ad in yanlar else 0), "cap": "flat", "cmpd": "sng"})
        if ad in yanlar:
            sf = ln.makeelement(qn("a:solidFill"), {})
            c = sf.makeelement(qn("a:srgbClr"), {"val": renk})
            sf.append(c)
            ln.append(sf)
        else:
            ln.append(ln.makeelement(qn("a:noFill"), {}))
        # şema sırası: lnL, lnR, lnT, lnB, …, dolgu — kenarlar dolgudan önce gelmeli
        sira = ("a:lnL", "a:lnR", "a:lnT", "a:lnB").index(ad)
        tcPr.insert(sira, ln)


def tablo(s, x, y, w, oranlar, satirlar, boyut=12, satir_h=0.36, vurgu=None, hiza=None):
    n, m = len(satirlar), len(oranlar)
    gf = s.shapes.add_table(n, m, Inches(x), Inches(y), Inches(w), Inches(satir_h * n))
    t = gf.table
    tblPr = t._tbl.tblPr
    for a in ("firstRow", "bandRow"):
        tblPr.set(a, "0")
    hiza = hiza or ["l"] * m
    for j, o in enumerate(oranlar):
        t.columns[j].width = Inches(w * o)
    for i, satir in enumerate(satirlar):
        t.rows[i].height = Inches(satir_h)
        for j, deger in enumerate(satir):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.12)
            c.margin_top = c.margin_bottom = Inches(0.04)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(RENK["baslik_satir"] if i == 0 else (RENK["vurgu"] if i == vurgu else "FFFFFF"))
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = {"l": PP_ALIGN.LEFT, "r": PP_ALIGN.RIGHT, "c": PP_ALIGN.CENTER}[hiza[j]]
            for parca, b, r in _parcalar(str(deger)):
                run = p.add_run()
                run.text = parca
                run.font.name = YAZI
                run.font.size = Pt(boyut)
                run.font.bold = b or i == 0 or i == vurgu
                run.font.color.rgb = rgb(r or (RENK["tur"] if i == vurgu else RENK["lac"]))
            _kenar(c, yanlar=("a:lnB",) if i else ("a:lnB", "a:lnT"))
            duz = re.sub(r"\*\*|\^\^|~~", "", str(deger))
            if sar(duz, w * oranlar[j] - 0.24, boyut, i == 0) > 1:
                SORUNLAR.append(f"slayt {s._no}: tablo hücresi iki satıra taşıyor: '{duz}'")
    return y + satir_h * n


def akis(s, x, y, w, h, kutular, ok_gen=0.32, boyut=12):
    """Şablondaki süreç şeridi: [(metin, dolgu, yazı_rengi), ...] arada oklar."""
    n = len(kutular)
    kw = (w - (n - 1) * ok_gen) / n
    for i, (yazi, dolgu, yr) in enumerate(kutular):
        xi = x + i * (kw + ok_gen)
        kutu(s, xi, y, kw, h, dolgu=dolgu, cizgi=None if dolgu != "kart" else "cizgi", yaricap=0.08)
        metin(s, xi + 0.08, y, kw - 0.16, h, yazi, boyut, yr, kalin=True, hiza="c", dikey="m", aralik=1.05)
        if i < n - 1:
            metin(s, xi + kw, y, ok_gen, h, "→", 16, "soluk", hiza="c", dikey="m", denetle=False)
