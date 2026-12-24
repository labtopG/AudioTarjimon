"""Fondagi ishni bekor qilish.

Oynadagi "Bekor qilish" bosilganda sora() belgi qo'yadi. Uzoq ishlarning har bir qadamida tekshir()
chaqiriladi (xabar berishda, yuklash, ovoz va video bo'laklari orasida) va u Bekor'ni ko'taradi.
Ish shu sabab faqat xavfsiz joyda to'xtaydi: fayllar yarmida buzilib qolmaydi.

Bekor — BaseException: oddiy "except Exception" uni xato deb ushlab, ishni davom ettirib yubormaydi.
Faqat boshla() chaqirgan oqim to'xtaydi (masalan, "Tez tarjima" oynasiga ta'sir qilmaydi).
"""
import threading
import time

_belgi = threading.Event()
_oqim = None


class Bekor(BaseException):
    """Foydalanuvchi ishni bekor qildi."""


def boshla():
    """Ish oqimining boshida chaqiriladi."""
    global _oqim
    _oqim = threading.get_ident()


def tugadi():
    """Ish tugadi (yangi ish allaqachon boshlangan bo'lsa, unga tegmaydi)."""
    global _oqim
    if _oqim == threading.get_ident():
        _oqim = None


def tozala():
    """Yangi ish boshlashdan oldin eski bekor qilish belgisini olib tashlaydi."""
    _belgi.clear()


def sora():
    _belgi.set()


def tekshir(*_a):
    if _belgi.is_set() and threading.get_ident() == _oqim:
        raise Bekor()


def kut(soniya):
    """time.sleep, lekin bekor qilinsa darhol to'xtaydi."""
    oxir = time.monotonic() + soniya
    while threading.get_ident() == _oqim:
        qoldi = oxir - time.monotonic()
        if qoldi <= 0:
            return
        if _belgi.wait(min(qoldi, 1.0)):
            raise Bekor()
    time.sleep(max(0.0, oxir - time.monotonic()))
