"""Videoni VLC pleyerida ochish. VLC bo'lmasa, topildi() None qaytaradi va oyna o'rnatishni taklif qiladi."""
import os
import platform
import shutil
import subprocess
from pathlib import Path

SAYT = "https://www.videolan.org/vlc/"
LINUX_BUYRUQ = "sudo apt install vlc"


def _windows_joylari():
    joylar = []
    try:
        import winreg
        for korinish in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\VideoLAN\VLC", 0,
                                    winreg.KEY_READ | korinish) as kalit:
                    joylar.append(Path(winreg.QueryValueEx(kalit, "InstallDir")[0]) / "vlc.exe")
            except OSError:
                pass
    except ImportError:
        pass
    for nom in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)"):
        if os.environ.get(nom):
            joylar.append(Path(os.environ[nom]) / "VideoLAN" / "VLC" / "vlc.exe")
    return joylar


def topildi():
    """VLC dasturining yo'li yoki None."""
    tizim = platform.system()
    if tizim == "Windows":
        joylar = _windows_joylari()
    elif tizim == "Darwin":
        joylar = [Path("/Applications/VLC.app/Contents/MacOS/VLC")]
    else:       # oddiy (apt) VLC birinchi, keyin flatpak, oxirida snap
        joylar = [Path("/usr/bin/vlc"), Path("/usr/local/bin/vlc"),
                  Path("/var/lib/flatpak/exports/bin/org.videolan.VLC"),
                  Path.home() / ".local/share/flatpak/exports/bin/org.videolan.VLC", Path("/snap/bin/vlc")]
    for joy in joylar:
        if joy.is_file():
            return str(joy)
    return shutil.which("vlc")


def _snap_uchun(fayl):
    """Snap'dagi VLC yashirin papkalarni (~/.local/...) o'qiy olmaydi — unga ko'rinadigan joydan havola beramiz.

    Qattiq havola (hard link) diskda qo'shimcha joy olmaydi. Papkada faqat oxirgi ochilgan video turadi."""
    papka = Path.home() / "AudioTarjimon-VLC"
    papka.mkdir(exist_ok=True)
    for eski in papka.glob("*.mp4"):
        eski.unlink(missing_ok=True)
    yangi = papka / Path(fayl).name
    try:
        os.link(fayl, yangi)
    except OSError:             # boshqa disk — nusxa olamiz
        shutil.copyfile(fayl, yangi)
    return yangi


def och(fayl, dastur=None, tez=True):
    """Faylni VLC da ochadi. VLC topilmasa yoki ishga tushmasa — OSError."""
    dastur = dastur or topildi()
    if not dastur:
        raise FileNotFoundError("VLC")
    if dastur.startswith("/snap/"):
        fayl = _snap_uchun(fayl)
    # Tez o'tkazish: eng yaqin tayanch kadrdan darhol davom etadi. Busiz VLC oradagi hamma kadrni ochib
    # chiqadi va kuchsiz kompyuterda video bir necha soniya qotib turadi.
    # Tayanch kadrlari juda siyrak videoda (tez=False) bu rejim yaramaydi: 10 soniya oldinga bosilsa ham joyida qoladi.
    subprocess.Popen([dastur, *(["--input-fast-seek"] if tez else []), str(Path(fayl).resolve())], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=(os.name != "nt"))
