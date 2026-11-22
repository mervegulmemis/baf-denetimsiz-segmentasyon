"""Base.csv'nin 32 sütununu elektronik tablo görünümünde çizer (gerçek satırlar, gerçek satır numaraları).

    python3 sunum/excel_gorseli.py   →  sunum/grafikler_sablon/g_excel.png
"""
import os
import sys
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from baf.config import SENTINEL  # noqa: E402

VERI = Path(os.environ.get("BAF_DATA", Path.home() / "Desktop" / "bank-account-fraud" / "Base.csv"))
d = pd.read_csv(VERI, nrows=3000)
sahte = d.index[d.fraud_bool == 1][:2].tolist()
SATIR = [0, 1, 2] + sahte                      # veri indeksi; tablo satır no = indeks + 2 (1. satır başlık)
BLOK = [list(d.columns[0:11]), list(d.columns[11:22]), list(d.columns[22:32])]

F = "/System/Library/Fonts/Supplemental/Arial.ttf"
FB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
K = 3450                                       # 11,5 inç × 300 dpi
NO_W, HARF_H, BAS_H, HUC_H, ARA = 96, 44, 128, 52, 40
f_huc, f_bas, f_harf = ImageFont.truetype(F, 35), ImageFont.truetype(FB, 33), ImageFont.truetype(F, 31)
SERIT, CIZGI, LAC, GRI = "#EFEDE8", "#D3D1CB", "#1F2A40", "#7C838F"
TUR, MAVI = "#B85A1E", "#285F99"


def harf(i):
    return chr(65 + i) if i < 26 else "A" + chr(65 + i - 26)


def bicim(v):
    if isinstance(v, str):
        return v
    if float(v).is_integer():
        return str(int(v))
    return f"{v:.2f}" if abs(v) >= 100 else f"{v:.4f}"


def basligi_sar(c, w):
    out, satir = [], ""
    for p in [x + "_" for x in c.split("_")[:-1]] + [c.split("_")[-1]]:
        if satir and f_bas.getlength(satir + p) > w:
            out.append(satir)
            satir = p
        else:
            satir += p
    return out + [satir]


blok_h = HARF_H + BAS_H + HUC_H * len(SATIR)
H = blok_h * len(BLOK) + ARA * (len(BLOK) - 1) + 4
im = Image.new("RGB", (K, H), "white")
dr = ImageDraw.Draw(im)
kw = (K - NO_W - 4) / 11
y0, sira = 2, 0
for sutunlar in BLOK:
    x1 = NO_W + kw * len(sutunlar)
    dr.rectangle([0, y0, x1, y0 + HARF_H], fill=SERIT)
    dr.rectangle([0, y0, NO_W, y0 + blok_h], fill=SERIT)
    for j, c in enumerate(sutunlar):
        x = NO_W + j * kw
        dr.text((x + kw / 2, y0 + HARF_H / 2), harf(sira + j), font=f_harf, fill=GRI, anchor="mm")
        hedef, atildi, zaman = c == "fraud_bool", c == "device_fraud_count", c == "month"
        renk = TUR if hedef else GRI if atildi else MAVI if zaman else LAC
        dr.rectangle([x, y0 + HARF_H, x + kw, y0 + HARF_H + BAS_H],
                     fill="#FBEFE6" if hedef else "#EDEDED" if atildi else "#E7EEF6" if zaman else "#F7F6F3")
        sat = basligi_sar(c, kw - 20)
        for k, t in enumerate(sat):
            yy = y0 + HARF_H + BAS_H / 2 + (k - (len(sat) - 1) / 2) * 38
            dr.text((x + 10, yy), t, font=f_bas, fill=renk, anchor="lm")
        for r, idx in enumerate(SATIR):
            yy = y0 + HARF_H + BAS_H + r * HUC_H
            v = d.at[idx, c]
            eksik = c in SENTINEL and v < 0
            if eksik:
                dr.rectangle([x, yy, x + kw, yy + HUC_H], fill="#F6DDCB")
            elif hedef and v == 1:
                dr.rectangle([x, yy, x + kw, yy + HUC_H], fill="#FBEFE6")
            vurgu = hedef and v == 1
            t = bicim(v)
            if isinstance(v, str):
                dr.text((x + 10, yy + HUC_H / 2), t, font=f_huc, fill=LAC, anchor="lm")
            else:
                dr.text((x + kw - 10, yy + HUC_H / 2), t, font=f_bas if vurgu else f_huc,
                        fill=TUR if vurgu or eksik else GRI if atildi else LAC, anchor="rm")
    dr.text((NO_W / 2, y0 + HARF_H + BAS_H / 2), "1", font=f_harf, fill=GRI, anchor="mm")
    for r, idx in enumerate(SATIR):
        dr.text((NO_W / 2, y0 + HARF_H + BAS_H + (r + 0.5) * HUC_H), str(idx + 2), font=f_harf, fill=GRI, anchor="mm")
    for yy in [y0, y0 + HARF_H, y0 + HARF_H + BAS_H] + [y0 + HARF_H + BAS_H + (r + 1) * HUC_H for r in range(len(SATIR))]:
        dr.line([0, yy, x1, yy], fill=CIZGI, width=2)
    for xx in [0] + [NO_W + j * kw for j in range(len(sutunlar) + 1)]:
        dr.line([xx, y0, xx, y0 + blok_h], fill=CIZGI, width=2)
    yk = y0 + HARF_H + BAS_H + 3 * HUC_H       # atlanan satırlar: kalın ayırıcı
    dr.line([0, yk, x1, yk], fill="#9A988F", width=5)
    y0 += blok_h + ARA
    sira += len(sutunlar)
hedef_yol = ROOT / "sunum" / "grafikler_sablon" / "g_excel.png"
im.save(hedef_yol, dpi=(300, 300))
print("yazıldı:", hedef_yol, im.size, "satırlar:", [i + 2 for i in SATIR], "sütun:", sira)
