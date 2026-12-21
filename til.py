"""Ilova interfeysi tili (o'zbek / rus / turk).

Ishlatish:   from til import _
             _("Kutubxona")                       -> "Библиотека" (rus tilida)
             _("{n} ta video", n=3)               -> "3 видео"

Kalit — o'zbekcha matnning o'zi. Tarjimalar matnlar.py da. Tarjimasi topilmasa,
o'zbekcha matn ko'rsatiladi (ilova hech qachon buzilmaydi).
"""
from matnlar import TARJIMALAR

TILLAR = ("uz", "ru", "tr")
_joriy = "uz"


def ornat(til):
    global _joriy
    _joriy = til if til in TILLAR else "uz"


def joriy():
    return _joriy


def _(matn, **qiymatlar):
    if _joriy != "uz":
        tarjima = TARJIMALAR.get(matn)
        if tarjima:
            matn = tarjima[TILLAR.index(_joriy) - 1]
    return matn.format(**qiymatlar) if qiymatlar else matn
