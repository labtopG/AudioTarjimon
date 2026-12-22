"""Ilovani necha kishi yuklab olgani — FAQAT ilova egasining kompyuterida ko'rinadi.

Qanday ishlaydi: foydalanuvchilar ilovani yuklab olish sahifasidan (docs/index.html) o'rnatadi.
Sahifadagi tugmalar GitHub Releases'dagi o'rnatuvchi fayllarni yuklaydi, GitHub esa har bir
yuklab olinishini muddatsiz sanaydi. Ilova shu sonni o'qiydi, xolos.

  * Foydalanuvchilardan hech qanday ma'lumot yig'ilmaydi va hech qayerga yuborilmaydi.
  * Son faqat repozitoriy egasida (GitHub'ga `gh auth login` bilan kirgan) ko'rinadi.
  * "git clone" statistikasi ishlatilmaydi: ochiq repozitoriylarni robotlar ham klonlaydi,
    shuning uchun u son odamlar sonini ko'rsatmaydi.
"""
import logging
import os
import re
import shutil
import subprocess

from umumiy import DASTUR_PAPKASI

jurnal = logging.getLogger("statistika")
API = "https://api.github.com"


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
    """{"jami": N, "windows": N, "linux": N, "ombor": ...} yoki None (ega emas yoki o'rnatuvchi hali yo'q)."""
    try:
        nom = ombor()
        token = _token() if nom else ""
        if not token:
            return None
        import requests
        sarlavha = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
        javob = requests.get(f"{API}/repos/{nom}", headers=sarlavha, timeout=20)
        if javob.status_code != 200 or not (javob.json().get("permissions") or {}).get("push"):
            return None                       # bu kompyuter repozitoriy egasiniki emas
        natija = {"jami": 0, "windows": 0, "linux": 0, "ombor": nom}
        bor = False
        for sahifa in range(1, 6):
            javob = requests.get(f"{API}/repos/{nom}/releases", headers=sarlavha, timeout=20,
                                 params={"per_page": 100, "page": sahifa})
            if javob.status_code != 200:
                return None
            releaselar = javob.json()
            for r in releaselar:
                for fayl in r.get("assets", []):
                    bor = True
                    soni = int(fayl.get("download_count", 0))
                    natija["jami"] += soni
                    fayl_nomi = fayl.get("name", "").lower()
                    if "windows" in fayl_nomi or fayl_nomi.endswith((".bat", ".exe", ".msi")):
                        natija["windows"] += soni
                    elif "linux" in fayl_nomi or fayl_nomi.endswith(".sh"):
                        natija["linux"] += soni
            if len(releaselar) < 100:
                break
        return natija if bor else None
    except Exception:                          # noqa: BLE001 — statistika ilovaga xalaqit bermasin
        jurnal.info("Statistikani olib bo'lmadi", exc_info=True)
        return None
