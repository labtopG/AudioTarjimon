"""Oldingi versiyalarning kutubxonalarini topib, doimiy kutubxonaga qo'shish.

Avval (v1.4.0 gacha) kutubxona dastur papkasining ichida — <dastur>/malumotlar/ da saqlanardi.
ZIP boshqa joyga ochilsa, yangi nusxa bo'sh kutubxona bilan ochilardi. Endi kutubxona doimiy
joyda (umumiy.MALUMOTLAR) turadi, bu modul esa eski joylardagi darslarni o'sha yerga olib keladi:

  * uy papkasida "malumotlar/kutubxona/kutubxona.json" bor papkalarni qidiradi
    (yashirin papkalar va .venv ga kirmaydi, ko'pi bilan bir necha soniya);
  * har bir darsning papkasini "qattiq havola" (hard link) bilan ko'chiradi — diskda qo'shimcha
    joy olmaydi, eski papka joyida qoladi;
  * bir marta olib kelingan darsni yana olib kelmaydi (siz o'chirsangiz, qaytib chiqmaydi);
  * dars papkasi boshqa papka ichiga tushib qolgan bo'lsa ham topadi, ro'yxatdan (kutubxona.json)
    yozuvi yo'qolgan bo'lsa — papkaning o'zidan tiklaydi.
"""
import logging
import os
import re
import shutil
import time
from datetime import datetime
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


DARS_PAPKASI = re.compile(r"^(v_[A-Za-z0-9_-]{11}|f_[0-9a-f]{12}|p_[0-9a-f]{12})$")


def _dars_papkalari(kutubxona_papkasi, chuqurlik=3):
    """Kutubxona ichidagi barcha dars papkalari {id: yo'l} — ichma-ich tushib qolganlari ham."""
    topilgan = {}
    for joriy, papkalar, _fayllar in os.walk(kutubxona_papkasi, onerror=lambda _x: None):
        daraja = len(Path(joriy).relative_to(kutubxona_papkasi).parts)
        for nom in papkalar:
            if DARS_PAPKASI.match(nom):
                topilgan.setdefault(nom, Path(joriy) / nom)
        if daraja >= chuqurlik:
            papkalar[:] = []
    return topilgan


def _tikla(eid, papka):
    """Ro'yxatda yozuvi yo'q dars papkasidan elementni qayta tuzadi. Yaroqsiz bo'lsa — None."""
    sana = datetime.fromtimestamp(papka.stat().st_mtime)
    if eid.startswith("p_"):
        if not (papka / "kitob.pdf").is_file():
            return None
        try:
            from pypdf import PdfReader
            oquvchi = PdfReader(str(papka / "kitob.pdf"))
            soni = len(oquvchi.pages)
            nom = (oquvchi.metadata.title or "").strip() if oquvchi.metadata else ""
        except Exception:                   # noqa: BLE001 — buzilgan PDF
            return None
        return {"id": eid, "tur": "pdf", "sarlavha": nom or f"PDF {sana:%Y-%m-%d}", "manba": "kitob.pdf",
                "sahifalar_soni": soni, "oxirgi_sahifa": 0, "qoshilgan": sana.isoformat(timespec="seconds")}
    if not (papka / "guruhlar.json").is_file():
        return None
    asl = (papka / "asl.txt").read_text(encoding="utf-8").strip().split("\n")[0] if (papka / "asl.txt").is_file() else ""
    boshi = (asl[:50] + "…") if len(asl) > 50 else asl
    element = {"id": eid, "tur": "video", "qoshilgan": sana.isoformat(timespec="seconds")}
    if eid.startswith("v_"):
        element.update(manba_turi="youtube", manba=f"https://www.youtube.com/watch?v={eid[2:]}",
                       sarlavha=f"YouTube: {boshi}" if boshi else f"YouTube {eid[2:]}")
    else:
        element.update(manba_turi="fayl", manba="video", sarlavha=f"Video {sana:%Y-%m-%d %H:%M}"
                       + (f": {boshi}" if boshi else ""))
    return element


def darslarni_tayyorla(kutubxona, eski_papkalar):
    """Eski kutubxonalardagi yangi darslar papkasini ko'chiradi (fonda ishlasa bo'ladi).
    Natija: [(element, manba_papka)] — kutubxonaga qo'shish uchun tayyor."""
    olingan = set(kutubxona.sozlamalar.get("kochirilgan", []))
    bor = {e["id"] for e in kutubxona.elementlar}
    tayyor = []
    for eski in eski_papkalar:
        malumot = json_oqi(eski / "kutubxona" / "kutubxona.json", {})
        papkalar = _dars_papkalari(eski / "kutubxona")
        elementlar = list(malumot.get("elementlar", []))
        royxatdagilar = {e.get("id") for e in elementlar}
        for eid, papka in papkalar.items():          # ro'yxatda yo'q, lekin papkasi bor darslar
            if eid not in royxatdagilar and eid not in bor and eid not in olingan:
                tiklangan = _tikla(eid, papka)
                if tiklangan:
                    elementlar.append(tiklangan)
        for element in elementlar:
            eid = element.get("id")
            if not eid or eid in bor or eid in olingan:
                continue
            manba = papkalar.get(eid)
            if manba is None or not manba.is_dir():
                continue
            yangi = kutubxona.papka / eid
            try:
                if not yangi.exists():
                    shutil.copytree(manba, yangi, copy_function=_boglash,
                                    ignore=lambda _p, nomlar: [n for n in nomlar if DARS_PAPKASI.match(n)])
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
