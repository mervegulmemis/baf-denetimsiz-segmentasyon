"""Sayılara gelen Türkçe ekleri sayının okunuşuna göre düzeltir.

Metin sabit ek ile yazılır (ör. "%52,6'ini", "0,43'e"); bu modül ekin türünü tanır (iyelik, iyelik+belirtme,
yönelme, bulunma, ayrılma, -deki, ek-fiil) ve sayının son okunan kelimesine göre (ünlü uyumu, kaynaştırma,
ünsüz benzeşmesi) doğru biçimi yazar:  "%52,6'sını", "0,43'e", "%1,47'ye", "ay 6'da", "3'te".
"""
from __future__ import annotations

import re

BIRLER = {0: "sıfır", 1: "bir", 2: "iki", 3: "üç", 4: "dört", 5: "beş", 6: "altı", 7: "yedi", 8: "sekiz", 9: "dokuz"}
ONLAR = {1: "on", 2: "yirmi", 3: "otuz", 4: "kırk", 5: "elli", 6: "altmış", 7: "yetmiş", 8: "seksen", 9: "doksan"}
UNLU = "aeıioöuü"
SERT = "fstkçşhp"


def son_kelime(sayi: str) -> str:
    s = sayi.lstrip("%").replace(".", "")
    if "," in s:
        s = s.split(",")[1].lstrip("0") or "0"
    n = int(s) if s.isdigit() else 0
    if n == 0:
        return BIRLER[0]
    if n % 10:
        return BIRLER[n % 10]
    if n % 100:
        return ONLAR[(n % 100) // 10]
    if n % 1000:
        return "yüz"
    if n % 1_000_000:
        return "bin"
    return "milyon"


def _son_unlu(k):
    return next(c for c in reversed(k) if c in UNLU)


def _dar(k):  # ı i u ü
    return {"a": "ı", "ı": "ı", "e": "i", "i": "i", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[_son_unlu(k)]


def _genis(k):  # a e
    return "a" if _son_unlu(k) in "aıou" else "e"


def ek_yaz(sayi: str, tur: str) -> str:
    k = son_kelime(sayi)
    unluyle = k[-1] in UNLU
    D = "t" if k[-1] in SERT else "d"
    H, A = _dar(k), _genis(k)
    if tur == "iyelik":
        return ("s" if unluyle else "") + H
    if tur == "iyelik_belirtme":
        return ("s" if unluyle else "") + H + "n" + H
    if tur == "iyelik_yonelme":
        return ("s" if unluyle else "") + H + "n" + A
    if tur == "yonelme":
        return ("y" if unluyle else "") + A
    if tur == "bulunma":
        return D + A
    if tur == "ayrilma":
        return D + A + "n"
    if tur == "deki":
        return D + A + "ki"
    if tur == "ek_fiil":
        return D + H + "r"
    raise ValueError(tur)


TURLER = {}
for t, ekler in {
    "iyelik_belirtme": "sını sini sunu sünü ını ini unu ünü",
    "iyelik_yonelme": "sına sine suna süne ına ine una üne",
    "deki": "deki daki teki taki",
    "ayrilma": "den dan ten tan",
    "bulunma": "de da te ta",
    "ek_fiil": "dir dır dur dür tir tır tur tür",
    "iyelik": "sı si su sü ı i u ü",
    "yonelme": "ye ya e a",
}.items():
    for e in ekler.split():
        TURLER[e] = t
_EKLER = sorted(TURLER, key=len, reverse=True)
DESEN = re.compile(r"(%?\d[\d.]*(?:,\d+)?)'(" + "|".join(_EKLER) + r")(?![a-zçğıöşü])")


def duzelt(metin: str) -> str:
    return DESEN.sub(lambda m: f"{m.group(1)}'{ek_yaz(m.group(1), TURLER[m.group(2)])}", metin)


if __name__ == "__main__":
    for t in ["sahtelerin %52,6'ini", "%47'i", "%1,47'e yükselir", "0,37'den 0,43'e", "ay 6'da", "Cours 3'teki",
              "2.315'i", "%17'si", "Şekil 3.1'de", "%80'i", "%10'u", "%100'ü", "1.000'i", "0,50'den", "%6,5'e",
              "%9'u", "8'i", "%2,3'tür", "%60'ı", "%40'ını", "%30'una"]:
        print(f"{t:22s} → {duzelt(t)}")
