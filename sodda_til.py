"""Sodda til: tarjimadagi kitobiy, rasmiy so'zlarni kundalik so'zlarga almashtiradi.

Google Tarjimon ko'pincha rasmiy uslubda yozadi ("ushbu", "biroq", "amalga oshiriladi").
Bu so'zlar o'qimishli odamga tanish, lekin ko'pchilik uchun og'ir. Bu yerda faqat ma'nosi
o'zgarmaydigan, xavfsiz almashtirishlar bor — matn soddaroq bo'ladi, mazmuni o'sha-o'sha.
Ro'yxatga yangi juftlik qo'shish oson: ("eski", "yangi").
"""
import re

# (kitobiy so'z, oddiy so'z) — katta harf bilan boshlangani ham o'zi tuziladi
_ALMASHTIRISHLAR = {
    "uz": [
        ("ushbu", "bu"), ("mazkur", "bu"), ("biroq", "lekin"), ("binobarin", "shuning uchun"),
        ("chunonchi", "masalan"), ("lozim", "kerak"), ("zarur", "kerak"),
        ("amalga oshiriladi", "qilinadi"), ("amalga oshirildi", "qilindi"), ("amalga oshirilgan", "qilingan"),
        ("amalga oshiradi", "bajaradi"), ("amalga oshirish", "bajarish"), ("amalga oshirishi", "bajarishi"),
        ("taqdim etadi", "beradi"), ("taqdim etiladi", "beriladi"), ("taqdim etilgan", "berilgan"),
        ("mavjud emas", "yoʻq"), ("mavjud boʻlsa", "bor boʻlsa"), ("mavjud boʻlgan", "bor"),
        ("imkoniyatiga ega", "qila oladi"), ("hisobga olgan holda", "hisobga olib"),
        ("shu bilan birga", "bundan tashqari"), ("bunday holda", "bunda"), ("hozirgi vaqtda", "hozir"),
        ("qoʻllaniladi", "ishlatiladi"), ("qoʻllanilgan", "ishlatilgan"), ("qoʻllash", "ishlatish"),
    ],
    "ru": [
        ("в настоящее время", "сейчас"), ("в связи с тем, что", "потому что"), ("в случае если", "если"),
        ("необходимо", "нужно"), ("данный", "этот"), ("данная", "эта"), ("данное", "это"),
        ("данного", "этого"), ("данной", "этой"), ("осуществляется", "выполняется"),
        ("предоставляет", "даёт"), ("предоставляется", "даётся"), ("в целях", "для"), ("однако", "но"),
    ],
    "tr": [
        ("gerçekleştirilir", "yapılır"), ("gerçekleştirir", "yapar"), ("gerçekleştirmek", "yapmak"),
        ("gerçekleştirilmesi", "yapılması"), ("mevcut değildir", "yoktur"), ("mevcut değil", "yok"),
        ("sağlamaktadır", "sağlar"), ("bulunmaktadır", "vardır"), ("olmaktadır", "olur"),
        ("kullanılmaktadır", "kullanılır"), ("yapılmaktadır", "yapılır"), ("bu doğrultuda", "bu yüzden"),
        ("hâlihazırda", "şu anda"), ("halihazırda", "şu anda"),
    ],
}


def _naqshlar(til):
    natija = []
    for eski, yangi in _ALMASHTIRISHLAR.get(til, []):
        # "o'" ning har xil yozilishi (', ʻ, ’) ham tutilsin
        naqsh = re.escape(eski).replace("ʻ", "[ʻ'’`]")
        natija.append((re.compile(r"(?<![\w])" + naqsh + r"(?![\w])", re.IGNORECASE), yangi))
    return natija


_KESH = {}


def soddalashtir(matn, til):
    """Matndagi kitobiy so'zlarni oddiysiga almashtiradi (gap boshidagi katta harf saqlanadi)."""
    if til not in _KESH:
        _KESH[til] = _naqshlar(til)

    def almashtir(m, yangi):
        topilgan = m.group(0)
        return yangi[:1].upper() + yangi[1:] if topilgan[:1].isupper() else yangi

    for naqsh, yangi in _KESH[til]:
        matn = naqsh.sub(lambda m, y=yangi: almashtir(m, y), matn)
    return matn
