"""Ilovani necha kishi ishlatayotgani — FAQAT ilova egasining kompyuterida ko'rinadi.

Qanday ishlaydi: har bir o'rnatilgan ilova ochilganda GitHub'dan yangilanishni tekshiradi (git fetch).
GitHub bu murojaatlarni sanaydi va oxirgi 14 kundagi "alohida kompyuterlar" sonini faqat
repozitoriy egasiga ko'rsatadi. Ilova shu sonni o'qiydi, xolos.

  * Foydalanuvchilardan hech qanday ma'lumot yig'ilmaydi va hech qayerga yuborilmaydi.
  * Son faqat GitHub'ga `gh auth login` bilan kirgan egada chiqadi; boshqalarda hech narsa ko'rinmaydi.
"""
import logging
import os
import re
import shutil
import subprocess

from umumiy import DASTUR_PAPKASI

jurnal = logging.getLogger("statistika")


def _buyruq(*b):
    natija = subprocess.run(list(b), cwd=DASTUR_PAPKASI, capture_output=True, text=True, timeout=15,
                            encoding="utf-8", errors="replace")
    return natija.stdout.strip() if natija.returncode == 0 else ""


def ombor():
    """GitHub'dagi "egasi/nomi" (masalan, labtopG/AudioTarjimon) yoki None."""
    if not shutil.which("git"):
        return None
    url = _buyruq("git", "remote", "get-url", "origin")
    m = re.search(r"github\.com[:/]+([^/\s]+)/([^/\s]+?)(?:\.git)?/?$", url)
    return f"{m.group(1)}/{m.group(2)}" if m else None


def _token():
    for nom in ("GH_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(nom):
            return os.environ[nom]
    return _buyruq("gh", "auth", "token") if shutil.which("gh") else ""


def foydalanuvchilar():
    """{"soni": alohida kompyuterlar (14 kun), "murojaat": jami, "ombor": ...} yoki None (ega emas)."""
    try:
        nom = ombor()
        token = _token() if nom else ""
        if not token:
            return None
        import requests
        javob = requests.get(f"https://api.github.com/repos/{nom}/traffic/clones", timeout=20,
                             headers={"Authorization": f"Bearer {token}",
                                      "Accept": "application/vnd.github+json"})
        if javob.status_code != 200:          # 403/404 — bu kompyuter repozitoriy egasiniki emas
            return None
        d = javob.json()
        return {"soni": int(d.get("uniques", 0)), "murojaat": int(d.get("count", 0)), "ombor": nom}
    except Exception:                          # noqa: BLE001 — statistika ilovaga xalaqit bermasin
        jurnal.info("Statistikani olib bo'lmadi", exc_info=True)
        return None
