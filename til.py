"""Ilova interfeysi tili (o'zbek / rus / turk / arab).

Ishlatish:   from til import _
             _("Kutubxona")                       -> "Библиотека" (rus tilida)
             _("{n} ta video", n=3)               -> "3 видео"

Kalit — o'zbekcha matnning o'zi. Tarjimalar matnlar.py va matnlar_ar.py da. Tarjimasi topilmasa,
o'zbekcha matn ko'rsatiladi (ilova hech qachon buzilmaydi).

Linux oynasi (Tk) arabchani o'zi ulab, o'ngdan chapga yozolmaydi. Shuning uchun u yerda _() oynaga
tayyorlangan matnni qaytaradi; oddiy matn kerak bo'lsa (veb-sahifa, oyna sarlavhasi, jurnal) — asl(matn).
"""
import arab_matn
from matnlar import TARJIMALAR
from matnlar_ar import ARABCHA

TILLAR = ("uz", "ru", "tr", "ar")
QATOR = 62               # arabcha uzun matnlar oynada shuncha harfdan qatorlarga bo'linadi
_joriy = "uz"


class Korinish(str):
    """Oynada ko'rsatishga tayyorlangan arabcha matn; .asl — oddiy tartibdagi matn."""
    asl = ""


def ornat(til):
    global _joriy
    _joriy = til if til in TILLAR else "uz"


def joriy():
    return _joriy


def asl(matn):
    """Oddiy (tartibi o'zgartirilmagan) matn; xato obyekti bo'lsa — uning xabari."""
    if isinstance(matn, BaseException):
        matn = matn.args[0] if len(matn.args) == 1 and isinstance(matn.args[0], str) else str(matn)
    return getattr(matn, "asl", matn)


def _tayyorla(matn, kenglik):
    if not arab_matn.shakllantirish_kerakmi():
        return matn
    natija = Korinish(arab_matn.korinish(matn, kenglik))
    natija.asl = matn
    return natija


def bir_qator(matn):
    """Holat qatori uchun: matnni qatorlarga bo'lmasdan tayyorlaydi."""
    return _tayyorla(matn.asl, 10 ** 6) if isinstance(matn, Korinish) else matn


def _(matn, **qiymatlar):
    if _joriy == "ar":
        matn = ARABCHA.get(matn, matn)
    elif _joriy != "uz":
        tarjima = TARJIMALAR.get(matn)
        if tarjima:
            matn = tarjima[TILLAR.index(_joriy) - 1]
    if qiymatlar:
        if _joriy == "ar":
            qiymatlar = {k: v if isinstance(v, (int, float)) else str(asl(v if isinstance(v, (str, BaseException)) else str(v)))
                         for k, v in qiymatlar.items()}
        matn = matn.format(**qiymatlar)
    return _tayyorla(matn, QATOR) if _joriy == "ar" else matn
