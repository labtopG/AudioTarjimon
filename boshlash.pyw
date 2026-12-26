"""Audio Tarjimon — yorliqdan (Ish stoli / Ilovalar menyusi) ishga tushiruvchi.

Terminal oynasisiz ochiladi (.pyw). Oyna ochilishidan oldin:
  1. requirements.txt o'zgargan bo'lsa (yangilanishdan keyin) — yangi kutubxonalarni o'rnatadi;
  2. kuniga bir marta YouTube yuklovchisini (yt-dlp) yangilaydi — YouTube tez-tez o'zgaradi;
  3. Deno'ni topadi (YouTube'dan yuklash uchun kerak).
Bu ishlar paytida kichik "kuting" oynasi ko'rinadi.
"""
import os
import subprocess
import sys
import threading
import time
import tkinter as tk
from pathlib import Path

PAPKA = Path(__file__).resolve().parent
os.chdir(PAPKA)
sys.path.insert(0, str(PAPKA))

MUHIT = Path(sys.prefix)                      # .venv papkasi
BELGI = MUHIT / "tayyor"                      # o'rnatilgan requirements.txt nusxasi
YT_BELGI = MUHIT / "yt-dlp-yangilangan"
VC_HAVOLA = "https://aka.ms/vc14/vc_redist.x64.exe"      # Microsoft Visual C++ (faqat Windows)
YASHIRIN = 0x08000000 if os.name == "nt" else 0   # Windows: qora oyna ochilmasin

try:                                   # "kuting" oynasi ham ilova tilida bo'lsin
    import json
    import til as til_tizimi
    from til import _
    from umumiy import KUTUBXONA_PAPKASI
    _sozlamalar = json.loads((KUTUBXONA_PAPKASI / "kutubxona.json").read_text(encoding="utf-8"))
    _sozlamalar = _sozlamalar.get("sozlamalar", {})
    til_tizimi.ornat(_sozlamalar.get("til", "uz"))
except Exception:                      # noqa: BLE001 — birinchi ishga tushish yoki buzilgan fayl
    try:
        from til import _
    except Exception:                  # noqa: BLE001
        def _(matn, **q):
            return matn.format(**q) if q else matn


def _deno_yoli():
    """Yorliqdan ochilganda PATH qisqa bo'ladi — Deno'ni o'zimiz qo'shamiz."""
    for papka in (Path.home() / ".deno" / "bin",):
        if papka.is_dir() and str(papka) not in os.environ.get("PATH", ""):
            os.environ["PATH"] = str(papka) + os.pathsep + os.environ.get("PATH", "")


def _pip(*args, vaqt=900):
    return subprocess.run([sys.executable, "-m", "pip", *args], capture_output=True, text=True,
                          timeout=vaqt, creationflags=YASHIRIN)


def _vazifalar():
    """(xabar, funksiya) ro'yxati: faqat kerak bo'lganlari."""
    ishlar = []
    talablar = PAPKA / "requirements.txt"
    if talablar.exists() and (not BELGI.exists() or BELGI.read_bytes() != talablar.read_bytes()):
        def ornat():
            natija = _pip("install", "-q", "-r", str(talablar))
            if natija.returncode != 0:
                raise RuntimeError(_("Kutubxonalarni o'rnatib bo'lmadi:") + "\n" + natija.stderr.strip()[-600:])
            BELGI.write_bytes(talablar.read_bytes())
        ishlar.append((_("Yangi kutubxonalar o'rnatilmoqda..."), ornat))

    if not YT_BELGI.exists() or time.time() - YT_BELGI.stat().st_mtime > 24 * 3600:
        def yt_dlp():
            try:
                _pip("install", "-q", "-U", "yt-dlp[default]", "--retries", "0", "--timeout", "5", vaqt=60)
            except subprocess.TimeoutExpired:
                return                      # internet yo'q yoki sekin — keyingi safar
            YT_BELGI.touch()
        ishlar.append((_("YouTube yuklovchisi tekshirilmoqda..."), yt_dlp))
    return ishlar


def _kutish_oynasi(ishlar):
    """Ishlarni bajaradi va shu paytda kichik oyna ko'rsatadi. Xato bo'lsa — matnini qaytaradi."""
    oyna = tk.Tk(className="AudioTarjimon")
    oyna.title("Audio Tarjimon")
    oyna.resizable(False, False)
    oyna.configure(bg="#fafafa")
    try:
        logo = tk.PhotoImage(file=str(PAPKA / "rasmlar" / "logo_64.png"))
        oyna.iconphoto(True, logo)
        tk.Label(oyna, image=logo, bg="#fafafa").pack(padx=60, pady=(24, 8))
    except tk.TclError:
        pass
    tk.Label(oyna, text="Audio Tarjimon", font=("TkDefaultFont", 13, "bold"), bg="#fafafa").pack()
    matn = tk.StringVar(value=_("Tayyorlanmoqda..."))
    tk.Label(oyna, textvariable=matn, bg="#fafafa", fg="#555").pack(padx=30, pady=(6, 24))
    oyna.update_idletasks()
    x = (oyna.winfo_screenwidth() - oyna.winfo_width()) // 2
    y = (oyna.winfo_screenheight() - oyna.winfo_height()) // 3
    oyna.geometry(f"+{x}+{y}")

    holat = {"xato": None, "tugadi": False}

    def ish():
        try:
            for xabar, funksiya in ishlar:
                oyna.after(0, matn.set, xabar)
                funksiya()
        except Exception as xato:          # noqa: BLE001 — foydalanuvchiga ko'rsatamiz
            holat["xato"] = str(xato)
        holat["tugadi"] = True

    def tekshir():
        if holat["tugadi"]:
            oyna.destroy()
        else:
            oyna.after(200, tekshir)

    threading.Thread(target=ish, daemon=True).start()
    oyna.after(200, tekshir)
    oyna.mainloop()
    return holat["xato"]


def _xato_korsat(matn):
    oyna = tk.Tk()
    oyna.withdraw()
    from tkinter import messagebox
    messagebox.showerror("Audio Tarjimon", matn)
    oyna.destroy()


def _vc_yetishmaydi(xato):
    """Windows'da Microsoft Visual C++ fayllari (msvcp140.dll va boshqalar) yo'qligi belgisi."""
    return os.name == "nt" and isinstance(xato, ImportError) and "DLL load failed" in str(xato)


def main():
    _deno_yoli()
    ishlar = _vazifalar()
    if ishlar:
        xato = _kutish_oynasi(ishlar)
        if xato and not BELGI.exists():
            _xato_korsat(xato + "\n\n" + _("Internetni tekshirib, qayta oching."))
            return
    try:
        import ilova
        ilova.main()
    except Exception as xato:              # noqa: BLE001
        import traceback
        try:
            from umumiy import JURNAL_FAYLI, jurnalni_sozla
            jurnalni_sozla()
            import logging
            logging.getLogger("boshlash").exception("Ilova ochilmadi")
            qayerda = "\n\n" + _("Batafsil: {fayl}", fayl=JURNAL_FAYLI)
        except Exception:                  # noqa: BLE001
            qayerda = "\n\n" + traceback.format_exc()[-800:]
        if _vc_yetishmaydi(xato):
            _xato_korsat(_("Windows'da Microsoft Visual C++ yetishmayapti. OK ni bossangiz, u Microsoft saytidan "
                           "yuklanadi. Uni o'rnating va ilovani qayta oching.") + "\n\n" + VC_HAVOLA
                         + "\n\n" + str(xato) + qayerda)
            import webbrowser
            webbrowser.open(VC_HAVOLA)
            return
        _xato_korsat(_("Ilova ochilmadi: {xato}", xato=xato) + qayerda)


if __name__ == "__main__":
    main()
