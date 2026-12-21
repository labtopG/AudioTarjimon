"""Oldingi versiyalarning kutubxonalarini topib, doimiy kutubxonaga qo'shish.

Avval (v1.4.0 gacha) kutubxona dastur papkasining ichida — <dastur>/malumotlar/ da saqlanardi.
ZIP boshqa joyga ochilsa, yangi nusxa bo'sh kutubxona bilan ochilardi. Endi kutubxona doimiy
joyda (umumiy.MALUMOTLAR) turadi, bu modul esa eski joylardagi darslarni o'sha yerga olib keladi:

  * uy papkasida "malumotlar/kutubxona/kutubxona.json" bor papkalarni qidiradi
    (yashirin papkalar va .venv ga kirmaydi, ko'pi bilan bir necha soniya);
  * har bir darsning papkasini "qattiq havola" (hard link) bilan ko'chiradi — diskda qo'shimcha
    joy olmaydi, eski papka joyida qoladi;
  * bir marta olib kelingan darsni yana olib kelmaydi (siz o'chirsangiz, qaytib chiqmaydi).
"""
import logging
import os
import shutil
import time
from pathlib import Path

from umumiy import DASTUR_PAPKASI, MALUMOTLAR, json_oqi

jurnal = logging.getLogger("kochirish")
KIRILMAYDI = {".venv", "venv", "env", "node_modules", "__pycache__", "site-packages", "snap",
              "AppData", "Library", "Applications", "Windows", "Program Files"}


def eski_malumotlar(vaqt=8.0, chuqurlik=6, ildizlar=None):
    """Eski "malumotlar" papkalarini topadi (eng birinchi — shu dastur papkasidagisi)."""
    topilgan = []

    def qosh(papka):
        papka = Path(papka)
        try:
            if ((papka / "kutubxona" / "kutubxona.json").is_file()
                    and papka.resolve() != MALUMOTLAR.resolve()
                    and papka.resolve() not in [t.resolve() for t in topilgan]):
                topilgan.append(papka)
        except OSError:
            pass

    qosh(DASTUR_PAPKASI / "malumotlar")
    boshlandi = time.monotonic()
    for ildiz in ildizlar or [Path.home()]:
        ildiz = Path(ildiz)
        for joriy, papkalar, _fayllar in os.walk(ildiz, onerror=lambda _x: None):
            if time.monotonic() - boshlandi > vaqt:
                jurnal.info("Eski kutubxonalarni qidirish vaqti tugadi")
                return topilgan
            joriy = Path(joriy)
            if joriy.name == "malumotlar":
                qosh(joriy)
                papkalar[:] = []
                continue
            daraja = len(joriy.relative_to(ildiz).parts)
            papkalar[:] = [] if daraja >= chuqurlik else [
                p for p in papkalar if not p.startswith(".") and p not in KIRILMAYDI]
    return topilgan


def _boglash(manba, nusxa):
    """Fayl nusxasi o'rniga qattiq havola (joy olmaydi); bo'lmasa oddiy nusxa."""
    try:
        os.link(manba, nusxa)
    except OSError:
        shutil.copy2(manba, nusxa)


def darslarni_tayyorla(kutubxona, eski_papkalar):
    """Eski kutubxonalardagi yangi darslar papkasini ko'chiradi (fonda ishlasa bo'ladi).
    Natija: [(element, manba_papka)] — kutubxonaga qo'shish uchun tayyor."""
    olingan = set(kutubxona.sozlamalar.get("kochirilgan", []))
    bor = {e["id"] for e in kutubxona.elementlar}
    tayyor = []
    for eski in eski_papkalar:
        malumot = json_oqi(eski / "kutubxona" / "kutubxona.json", {})
        for element in malumot.get("elementlar", []):
            eid = element.get("id")
            if not eid or eid in bor or eid in olingan:
                continue
            manba = eski / "kutubxona" / eid
            if not manba.is_dir():
                continue
            yangi = kutubxona.papka / eid
            try:
                if not yangi.exists():
                    shutil.copytree(manba, yangi, copy_function=_boglash)
            except (OSError, shutil.Error):
                jurnal.warning("Darsni ko'chirib bo'lmadi: %s", manba, exc_info=True)
                continue
            bor.add(eid)
            tayyor.append((element, eski))
        # lug'at va ovoz modellari (yangi joyda yo'q bo'lsa)
        if (eski / "lugat.json").is_file() and not (MALUMOTLAR / "lugat.json").exists():
            shutil.copy2(eski / "lugat.json", MALUMOTLAR / "lugat.json")
        if (eski / "modellar").is_dir():
            for fayl in (eski / "modellar").iterdir():
                maqsad = MALUMOTLAR / "modellar" / fayl.name
                if fayl.is_file() and not maqsad.exists():
                    maqsad.parent.mkdir(parents=True, exist_ok=True)
                    _boglash(fayl, maqsad)
    return tayyor


def kutubxonaga_qosh(kutubxona, tayyor, eski_papkalar=()):
    """Tayyorlangan darslarni kutubxona ro'yxatiga qo'shadi (oyna oqimida chaqiriladi). Soni qaytadi."""
    if not kutubxona.elementlar and not kutubxona.sozlamalar.get("kochirilgan") and eski_papkalar:
        # Birinchi ishga tushish: eski sozlamalarni ham olamiz (til, mavzu, shrift...)
        eski = json_oqi(eski_papkalar[0] / "kutubxona" / "kutubxona.json", {}).get("sozlamalar", {})
        for kalit, qiymat in eski.items():
            kutubxona.sozlamalar.setdefault(kalit, qiymat)
    olingan = set(kutubxona.sozlamalar.get("kochirilgan", []))
    yangi = sorted((e for e, _m in tayyor if not kutubxona.top(e["id"])), key=lambda e: e.get("qoshilgan", ""))
    kutubxona.elementlar.extend(yangi)
    olingan.update(e["id"] for e, _m in tayyor)
    kutubxona.sozlamalar["kochirilgan"] = sorted(olingan)
    kutubxona.saqla()
    if yangi:
        jurnal.info("Oldingi versiyadan %d ta dars qo'shildi: %s", len(yangi),
                    ", ".join(sorted({str(m) for _e, m in tayyor})))
    return len(yangi)
