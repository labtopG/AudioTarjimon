"""Arabcha matn bilan ishlash: PDF dan olingan matnni tuzatish va ekranda to'g'ri ko'rsatish.

  * PDF dagi arabcha harflar ko'pincha "bog'langan shakl" kodlarida (ﻟﻔﺼﻞ) chiqadi — oddiy harflarga
    qaytaramiz (NFKC). Qator oxiridagi raqam va nuqta esa qator boshiga sakrab qoladi (".1843 ﻋﺎم") —
    joyiga qaytaramiz ("عام 1843.").
  * Linux'da oyna (Tk) arab harflarini ulamaydi va o'ngdan chapga yozmaydi. Faqat ko'rsatish uchun
    matnni oldindan "shakllantiramiz" (harflarni ulaymiz va tartibini ekranga moslaymiz).
    Tarjimaga esa har doim asl (to'g'ri) matn yuboriladi.
"""
import re
import sys
import unicodedata

ARAB_HARFI = r"\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF"
_ARAB = re.compile(f"[{ARAB_HARFI}]")
_HARF = re.compile(r"[^\W\d_]")
# Qator boshiga sakrab qolgan arabchasiz bo'lak: ".1843", "(12)", "2026-yil:" kabi
_BOSHDAGI = re.compile(rf"^([^{ARAB_HARFI}\s]+)\s+(?=[{ARAB_HARFI}])")


def arabchami(matn, chegara=0.3):
    """Matndagi harflarning kamida 30% i arabcha bo'lsa — True."""
    harflar = _HARF.findall(matn or "")
    return bool(harflar) and sum(1 for h in harflar if _ARAB.match(h)) / len(harflar) >= chegara


def _boshdagini_oxiriga(qator):
    m = _BOSHDAGI.match(qator)
    if not m:
        return qator
    bolak = m.group(1)
    # ".1843" -> "1843." : tinish belgilari ham teskari tushgan bo'ladi
    tinish = re.match(r"^([.,:;!?؟،]+)(.*)$", bolak)
    if tinish and tinish.group(2):
        bolak = tinish.group(2) + tinish.group(1)
    return qator[m.end():].rstrip() + " " + bolak


def pdf_matnini_tuzat(matn):
    """PDF'dan olingan matnni arabcha harflar va tartib bo'yicha tuzatadi (boshqa tillarga tegmaydi)."""
    if not matn or not _ARAB.search(matn):
        return matn
    matn = unicodedata.normalize("NFKC", matn)
    return "\n".join(_boshdagini_oxiriga(q) if _ARAB.search(q) else q for q in matn.split("\n"))


def shakllantirish_kerakmi(vidjet=None):
    """Faqat Linux (X11) oynasida kerak: Windows va macOS arabchani o'zi to'g'ri chizadi."""
    if vidjet is not None:
        try:
            return vidjet.tk.call("tk", "windowingsystem") == "x11"
        except Exception:                      # noqa: BLE001
            pass
    return sys.platform.startswith("linux")


def korinish(matn, kenglik=80, olcha=len):
    """Arabcha qatorlarni ekranda ko'rsatish uchun tayyorlaydi (qatorlarga o'zimiz bo'lamiz,
    chunki oyna "ko'rinish tartibidagi" matnni noto'g'ri bo'lib yuboradi). Boshqa qatorlar o'zgarmaydi.

    olcha(harf) — harfning ekrandagi kengligi. Oynadan so'rash sekin, shuning uchun har bir harf shakli
    faqat BIR MARTA o'lchanadi (uzun darsda butun qatorlarni o'lchash ilovani bir daqiqaga qotirardi)."""
    if not matn or not _ARAB.search(matn):
        return matn
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
    except ImportError:
        return matn
    kengliklar = {}

    def olcham(soz):
        jami = 0
        for harf in soz:
            k = kengliklar.get(harf)
            if k is None:
                k = kengliklar[harf] = olcha(harf)
            jami += k
        return jami

    boshliq = olcham(" ")
    chiqish = []
    for qator in matn.split("\n"):
        if not _ARAB.search(qator):
            chiqish.append(qator)
            continue
        joriy, uzunlik = [], 0
        for soz in arabic_reshaper.reshape(qator).split():
            k = olcham(soz)
            if joriy and uzunlik + boshliq + k > kenglik:
                chiqish.append(get_display(" ".join(joriy), base_dir="R"))
                joriy, uzunlik = [], 0
            uzunlik += k + (boshliq if joriy else 0)
            joriy.append(soz)
        chiqish.append(get_display(" ".join(joriy), base_dir="R"))
    return "\n".join(chiqish)
