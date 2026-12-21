"""Ilovani yangilash: GitHub'dagi yangi versiyani git orqali olib keladi.

Qanday ishlaydi:
  * Ilova papkasi git repozitoriy bo'lishi va GitHub'ga ulangan bo'lishi kerak
    (README'dagi "GitHub'ga joylash" bo'limiga qarang).
  * tekshir()  — "git fetch" bilan GitHub'dagi o'zgarishlarni bilib oladi (hech narsani o'zgartirmaydi).
  * yangila()  — "git pull --ff-only" bilan yangi kodni oladi; requirements.txt o'zgargan bo'lsa,
                 yangi kutubxonalarni ham o'rnatadi.
  * Sizning ma'lumotlaringiz (malumotlar/ papkasi: kutubxona, lug'at) git'ga kirmaydi,
    shuning uchun yangilanishda ular o'zgarmaydi.
"""
import logging
import re
import shutil
import subprocess
import sys
from pathlib import Path

from til import _
from umumiy import DASTUR_PAPKASI, VERSIYA

jurnal = logging.getLogger("yangilash")


class YangilashXatosi(Exception):
    pass


def _git(*buyruq, vaqt=60):
    natija = subprocess.run(["git", *buyruq], cwd=DASTUR_PAPKASI, capture_output=True, text=True,
                            timeout=vaqt, encoding="utf-8", errors="replace")
    if natija.returncode != 0:
        raise YangilashXatosi((natija.stderr or natija.stdout).strip())
    return natija.stdout.strip()


def holat():
    """Yangilash mumkinmi? (tayyor: bool, sabab: str)"""
    if not shutil.which("git"):
        return False, (_("Kompyuterda git o'rnatilmagan.") + "\n"
                       "Linux: sudo apt install git\nWindows: https://git-scm.com/download/win")
    if not (DASTUR_PAPKASI / ".git").exists():
        return False, _("Ilova papkasi git repozitoriy emas (README: \"GitHub'ga joylash\").")
    try:
        _git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}", vaqt=10)
    except YangilashXatosi:
        return False, _("Ilova hali GitHub'ga ulanmagan.\n"
                        "README'dagi \"GitHub'ga joylash\" bo'limidagi 3 ta buyruqni bajaring.")
    return True, ""


def _versiya_matndan(matn):
    m = re.search(r'^VERSIYA\s*=\s*"([^"]+)"', matn, re.MULTILINE)
    return m.group(1) if m else None


def tekshir():
    """GitHub'da yangi versiya bormi. Natija: {"bor": bool, "versiya": str, "ozgarishlar": [str]}"""
    tayyor, sabab = holat()
    if not tayyor:
        raise YangilashXatosi(sabab)
    try:
        _git("fetch", "--quiet", "--tags", vaqt=40)
    except subprocess.TimeoutExpired as xato:
        raise YangilashXatosi(_("GitHub javob bermadi. Internetni tekshiring.")) from xato
    except YangilashXatosi as xato:
        raise YangilashXatosi(_("GitHub bilan bog'lanib bo'lmadi:") + f"\n{xato}") from xato
    soni = int(_git("rev-list", "--count", "HEAD..@{u}") or 0)
    if not soni:
        return {"bor": False, "versiya": VERSIYA, "ozgarishlar": []}
    yangi = _versiya_matndan(_git("show", "@{u}:umumiy.py")) or "?"
    ozgarishlar = _git("log", "--format=%s", "HEAD..@{u}").splitlines()[:15]
    jurnal.info("Yangilanish bor: %s -> %s (%d ta o'zgarish)", VERSIYA, yangi, soni)
    return {"bor": True, "versiya": yangi, "ozgarishlar": ozgarishlar}


def yangila(xabar=print):
    """Yangi versiyani o'rnatadi. Natija: yangi versiya raqami."""
    tayyor, sabab = holat()
    if not tayyor:
        raise YangilashXatosi(sabab)
    if _git("status", "--porcelain", "--untracked-files=no"):
        raise YangilashXatosi(_(
            "Ilova fayllarida o'zingiz qilgan o'zgarishlar bor, yangilash ularni bosib ketishi mumkin.\n"
            "Ularni saqlab qo'yish uchun terminalda:  git stash\n"
            "(keyin qaytarish:  git stash pop)"))
    eski = _git("rev-parse", "HEAD")
    xabar(_("⬇️ Yangi versiya yuklanmoqda..."))
    _git("pull", "--ff-only", "--quiet", vaqt=120)
    ozgargan = _git("diff", "--name-only", eski, "HEAD").splitlines()
    if "requirements.txt" in ozgargan:
        xabar(_("📦 Yangi kutubxonalar o'rnatilmoqda..."))
        natija = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"],
                                cwd=DASTUR_PAPKASI, capture_output=True, text=True)
        if natija.returncode != 0:
            jurnal.error("pip xatosi: %s", natija.stderr)
            raise YangilashXatosi(_("Kod yangilandi, lekin kutubxonalarni o'rnatib bo'lmadi:") + "\n"
                                  + natija.stderr.strip()[-500:])
        try:   # boshlash.pyw qayta o'rnatmasligi uchun belgini yangilaymiz
            (Path(sys.prefix) / "tayyor").write_bytes((DASTUR_PAPKASI / "requirements.txt").read_bytes())
        except OSError:
            pass
    yangi = _versiya_matndan((DASTUR_PAPKASI / "umumiy.py").read_text(encoding="utf-8")) or "?"
    jurnal.info("Yangilandi: %s -> %s", VERSIYA, yangi)
    return yangi


def qayta_ishga_tushir():
    """Ilovani yangi kod bilan qayta ochadi."""
    boshlovchi = DASTUR_PAPKASI / "boshlash.pyw"
    fayl = boshlovchi if boshlovchi.exists() else DASTUR_PAPKASI / "ilova.py"
    subprocess.Popen([sys.executable, str(fayl)], cwd=DASTUR_PAPKASI)
