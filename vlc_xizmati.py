"""Videoni VLC pleyerida ochish. VLC bo'lmasa, topildi() None qaytaradi va oyna o'rnatishni taklif qiladi."""
import os
import platform
import re
import shutil
import subprocess
import time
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


_ochilganlar = []       # ilova ochgan VLC lar: [(jarayon, ochilgan vaqti, dastur)]


def _oynali_jarayonlar():
    """Ekranda oynasi bor dasturlarning raqamlari (faqat Linux, xprop bilan). Bilib bo'lmasa — None."""
    try:
        def xprop(*a):
            return subprocess.run(["xprop", *a], capture_output=True, text=True, timeout=2, check=True).stdout
        raqamlar = set()
        for oyna in re.findall(r"0x[0-9a-f]+", xprop("-root", "_NET_CLIENT_LIST")):
            try:
                raqamlar.update(int(x) for x in re.findall(r"= (\d+)", xprop("-id", oyna, "_NET_WM_PID")))
            except subprocess.CalledProcessError:       # oyna shu orada yopilgan
                continue
        return raqamlar or None
    except (OSError, subprocess.SubprocessError):
        return None


def _qoldiqlarni_yop():
    """Oynasi yopilgan, lekin o'zi osilib qolgan VLC larni to'xtatadi. Ko'rilayotgan videoga tegmaydi."""
    _ochilganlar[:] = [o for o in _ochilganlar if o[0].poll() is None]
    eskilar = [o for o in _ochilganlar if time.monotonic() - o[1] > 20 and o[2].startswith("/usr/")]
    oynalilar = _oynali_jarayonlar() if eskilar else None
    for jarayon, _vaqt, _dastur in eskilar if oynalilar else ():
        if jarayon.pid not in oynalilar:
            jarayon.kill()


def och(fayl, dastur=None, tez=True, nom=None):
    """Faylni VLC da YANGI oynada ochadi, ochiq turgan videolarga tegmaydi. nom — oyna sarlavhasi.

    VLC topilmasa yoki ishga tushmasa — OSError."""
    dastur = dastur or topildi()
    if not dastur:
        raise FileNotFoundError("VLC")
    if dastur.startswith("/snap/"):
        fayl = _snap_uchun(fayl)
    _qoldiqlarni_yop()
    # Tez o'tkazish: eng yaqin tayanch kadrdan darhol davom etadi. Busiz VLC oradagi hamma kadrni ochib
    # chiqadi va kuchsiz kompyuterda video bir necha soniya qotib turadi.
    # Tayanch kadrlari juda siyrak videoda (tez=False) bu rejim yaramaydi: 10 soniya oldinga bosilsa ham joyida qoladi.
    # Panelda belgi qolmasin: oyna yopilsa, VLC ham butunlay yopiladi.
    buyruq = [dastur, "--no-one-instance", "--no-qt-system-tray"]
    if nom:
        buyruq.append(f"--meta-title={nom}")
    if tez:
        buyruq.append("--input-fast-seek")
    muhit = dict(os.environ)
    if platform.system() == "Linux" and muhit.get("DISPLAY"):
        # Wayland'da VLC ning rasm oynasi ajralib, osilib qolishi mumkin (ortda qora oyna qoladi). Shuning uchun
        # X11 oynasida, videokartani ishlatmay chiqaramiz; bu usul yo'q bo'lsa, VLC o'zi boshqasini tanlaydi.
        muhit["QT_QPA_PLATFORM"] = "xcb"
        buyruq += ["--avcodec-hw=none", "--vout=xcb_x11,any"]
    jarayon = subprocess.Popen([*buyruq, str(Path(fayl).resolve())], env=muhit, stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               start_new_session=(os.name != "nt"))
    _ochilganlar.append((jarayon, time.monotonic(), dastur))
