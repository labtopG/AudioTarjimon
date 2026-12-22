"""Ilovani necha kishi ishlatayotgani — FAQAT ilova egasining kompyuterida ko'rinadi.

Qanday ishlaydi: har bir o'rnatilgan ilova ochilganda GitHub'dan yangilanishni tekshiradi (git fetch).
GitHub bu murojaatlarni sanaydi va oxirgi 14 kundagi "alohida kompyuterlar" sonini faqat
repozitoriy egasiga ko'rsatadi. Ilova shu sonni o'qiydi, xolos.

  * Foydalanuvchilardan hech qanday ma'lumot yig'ilmaydi va hech qayerga yuborilmaydi.
  * Son faqat GitHub'ga `gh auth login` bilan kirgan egada chiqadi; boshqalarda hech narsa ko'rinmaydi.
  * "Necha kishi yuklab oldi" — GitHub Releases'dagi o'rnatuvchi fayllar necha marta yuklab olingani
    (GitHub buni muddatsiz sanaydi). Yuklab olish sahifasi: docs/index.html.
  * GitHub faqat 14 kunni saqlaydi, shuning uchun har kungi sonlar egasining kompyuterida
    (statistika.json) to'planib boradi — 14 kundan eski kunlar ham yo'qolmaydi.
"""
import json
import logging
import os
import re
import shutil
import subprocess

from umumiy import DASTUR_PAPKASI, MALUMOTLAR

TARIX_FAYLI = MALUMOTLAR / "statistika.json"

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


def _tarixni_oqi():
    try:
        return json.loads(TARIX_FAYLI.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _tarixni_yoz(tarix):
    TARIX_FAYLI.parent.mkdir(parents=True, exist_ok=True)
    vaqtinchalik = TARIX_FAYLI.with_suffix(".yozilmoqda")
    vaqtinchalik.write_text(json.dumps(tarix, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(vaqtinchalik, TARIX_FAYLI)


def tarix_bilan_birlashtir(javob, tarix):
    """GitHub'ning 14 kunlik javobini saqlangan tarixga qo'shadi va natijani hisoblaydi."""
    kunlar = tarix.setdefault("kunlar", {})
    for kun in javob.get("clones", []):
        sana = str(kun.get("timestamp", ""))[:10]
        if sana:
            kunlar[sana] = {"murojaat": int(kun.get("count", 0)), "kompyuter": int(kun.get("uniques", 0))}
    soni = int(javob.get("uniques", 0))
    eng = tarix.get("eng_kop") or {}
    if soni >= int(eng.get("soni", 0)):
        sanalar = sorted(kunlar)
        tarix["eng_kop"] = eng = {"soni": soni, "sana": sanalar[-1] if sanalar else ""}
    sanalar = sorted(kunlar)
    return {
        "soni": soni,                                                   # oxirgi 14 kun, alohida kompyuterlar
        "murojaat": int(javob.get("count", 0)),                         # oxirgi 14 kun, jami ochilishlar
        "jami_murojaat": sum(k["murojaat"] for k in kunlar.values()),   # sanash boshlangandan beri
        "eng_kop": int(eng.get("soni", 0)),
        "eng_kop_sana": eng.get("sana", ""),
        "boshlangan": sanalar[0] if sanalar else "",
        "kunlar_soni": len(sanalar),
    }


def _yuklaganlar(nom, token):
    """O'rnatuvchi fayllar (Releases) jami necha marta yuklab olingan; releaselar yo'q bo'lsa — None."""
    import requests
    jami, bor = 0, False
    for sahifa in range(1, 6):
        javob = requests.get(f"https://api.github.com/repos/{nom}/releases", timeout=20,
                             params={"per_page": 100, "page": sahifa},
                             headers={"Authorization": f"Bearer {token}",
                                      "Accept": "application/vnd.github+json"})
        if javob.status_code != 200:
            return None
        releaselar = javob.json()
        for r in releaselar:
            for fayl in r.get("assets", []):
                bor = True
                jami += int(fayl.get("download_count", 0))
        if len(releaselar) < 100:
            break
    return jami if bor else None


def foydalanuvchilar():
    """Statistika lug'ati (yuqoriga qarang) yoki None (bu kompyuter repozitoriy egasiniki emas)."""
    try:
        nom = ombor()
        token = _token() if nom else ""
        if not token:
            return None
        import requests
        javob = requests.get(f"https://api.github.com/repos/{nom}/traffic/clones", timeout=20,
                             params={"per": "day"},
                             headers={"Authorization": f"Bearer {token}",
                                      "Accept": "application/vnd.github+json"})
        if javob.status_code != 200:          # 403/404 — bu kompyuter repozitoriy egasiniki emas
            return None
        tarix = _tarixni_oqi()
        natija = tarix_bilan_birlashtir(javob.json(), tarix)
        natija["yuklaganlar"] = _yuklaganlar(nom, token)
        _tarixni_yoz(tarix)
        natija["ombor"] = nom
        return natija
    except Exception:                          # noqa: BLE001 — statistika ilovaga xalaqit bermasin
        jurnal.info("Statistikani olib bo'lmadi", exc_info=True)
        return None
