"""Butun ilova uchun umumiy sozlamalar va yordamchi funksiyalar."""
import json
import logging
import os
import platform
import subprocess
from pathlib import Path

VERSIYA = "2.11.2"
NOMI = "Audio Tarjimon"

DASTUR_PAPKASI = Path(__file__).resolve().parent
RASMLAR = DASTUR_PAPKASI / "rasmlar"


def _malumotlar_papkasi():
    """Kutubxona va sozlamalarning doimiy joyi — dastur papkasidan tashqarida, shuning uchun
    ilovani boshqa joyga ochsangiz yoki yangilasangiz ham ma'lumotlaringiz yo'qolmaydi.
      Linux:   ~/.local/share/AudioTarjimon
      Windows: %APPDATA%\\AudioTarjimon
      macOS:   ~/Library/Application Support/AudioTarjimon"""
    if os.environ.get("AUDIO_TARJIMON_MALUMOTLAR"):
        return Path(os.environ["AUDIO_TARJIMON_MALUMOTLAR"])
    if os.name == "nt":
        asos = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    elif platform.system() == "Darwin":
        asos = Path.home() / "Library" / "Application Support"
    else:
        asos = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return asos / "AudioTarjimon"


MALUMOTLAR = _malumotlar_papkasi()
KUTUBXONA_PAPKASI = MALUMOTLAR / "kutubxona"
MODELLAR_PAPKASI = MALUMOTLAR / "modellar"

# Har bir til o'z tilida yoziladi — tanlash tugmalari uchun
TILLAR = {"uz": "O'zbekcha", "ru": "Русский", "tr": "Türkçe", "ar": "العربية"}
WHISPER_MODELI = "base"
WHISPER_KOPTILLI = "small"      # inglizchadan boshqa tillar (arabcha...) uchun
JURNAL_FAYLI = MALUMOTLAR / "ilova.log"


def jurnalni_sozla():
    """Ilova jurnali: malumotlar/ilova.log. Xatolar shu yerga batafsil yoziladi —
    biror narsa ishlamasa, shu faylni ko'rib sababini topish mumkin.
    Fayl 1 MB dan oshsa, eskisi ilova.log.1 ga o'tadi (ko'pi bilan 3 ta)."""
    from logging.handlers import RotatingFileHandler
    MALUMOTLAR.mkdir(parents=True, exist_ok=True)
    jurnal = logging.getLogger()
    if any(isinstance(h, RotatingFileHandler) for h in jurnal.handlers):
        return
    ishlovchi = RotatingFileHandler(JURNAL_FAYLI, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    ishlovchi.setFormatter(logging.Formatter("%(asctime)s %(levelname)-7s %(name)s: %(message)s",
                                             "%Y-%m-%d %H:%M:%S"))
    jurnal.addHandler(ishlovchi)
    jurnal.setLevel(logging.INFO)
    for shovqinli in ("urllib3", "faster_whisper", "httpx", "asyncio"):
        logging.getLogger(shovqinli).setLevel(logging.WARNING)


def faylni_och(yol):
    """Fayl yoki papkani kompyuterdagi standart dasturda ochadi."""
    tizim = platform.system()
    if tizim == "Windows":
        os.startfile(str(yol))
    elif tizim == "Darwin":
        subprocess.run(["open", str(yol)])
    else:
        subprocess.run(["xdg-open", str(yol)])


def json_oqi(fayl, standart):
    """JSON faylni o'qiydi; fayl bo'lmasa yoki buzilgan bo'lsa, standart qiymatni qaytaradi."""
    try:
        return json.loads(Path(fayl).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return standart


def json_yoz(fayl, malumot):
    """JSON faylni xavfsiz yozadi: avval vaqtinchalik faylga, keyin almashtiradi."""
    fayl = Path(fayl)
    vaqtinchalik = fayl.with_suffix(".tmp")
    vaqtinchalik.write_text(json.dumps(malumot, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(vaqtinchalik, fayl)
