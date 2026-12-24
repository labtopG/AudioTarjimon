"""PDF kitobdan sahifama-sahifa matn olish."""
import hashlib
import re
import threading
from pathlib import Path

from pypdf import PdfReader

import arab_matn


def fayl_izi(yol):
    """Faylning SHA-256 izi: bir xil kitob ikki marta qo'shilmasligi uchun."""
    h = hashlib.sha256()
    with open(yol, "rb") as fayl:
        for qism in iter(lambda: fayl.read(1024 * 1024), b""):
            h.update(qism)
    return h.hexdigest()


def sahifa_matnini_tozala(matn):
    """PDF qatorlarini o'qishga qulay xatboshilarga yig'adi."""
    matn = re.sub(r"(\w)-\n(\w)", r"\1\2", matn)   # qator oxirida bo'lingan so'zlar
    xatboshilar = []
    joriy = ""
    for qator in matn.splitlines():
        qator = qator.strip()
        if not qator:
            if joriy:
                xatboshilar.append(joriy)
                joriy = ""
            continue
        if not joriy and len(qator) < 50 and not qator.endswith((".", ",", ";", "?", "!", ":", "؟", "،", "؛")):
            xatboshilar.append(qator)   # qisqa alohida qator: sarlavha
            continue
        joriy = f"{joriy} {qator}" if joriy else qator
        if qator.endswith((".", "?", "!", ":", "؟")):
            xatboshilar.append(joriy)
            joriy = ""
    if joriy:
        xatboshilar.append(joriy)
    return "\n".join(xatboshilar)


class PdfXizmati:
    def __init__(self):
        self._oquvchilar = {}
        self._qulf = threading.Lock()

    def _oquvchi(self, yol):
        yol = str(Path(yol))
        if yol not in self._oquvchilar:
            self._oquvchilar[yol] = PdfReader(yol)
        return self._oquvchilar[yol]

    def malumot(self, yol):
        """(sahifalar_soni, sarlavha) qaytaradi."""
        with self._qulf:
            oquvchi = self._oquvchi(yol)
            sarlavha = None
            if oquvchi.metadata and oquvchi.metadata.title:
                sarlavha = str(oquvchi.metadata.title).strip()
            return len(oquvchi.pages), sarlavha

    def sahifa(self, yol, raqam):
        """raqam: 0 dan boshlanadi. Tozalangan matnni qaytaradi."""
        with self._qulf:
            oquvchi = self._oquvchi(yol)
            matn = oquvchi.pages[raqam].extract_text() or ""
        return sahifa_matnini_tozala(arab_matn.pdf_matnini_tuzat(matn))
