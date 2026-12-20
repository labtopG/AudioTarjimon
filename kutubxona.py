"""Kutubxona: qo'shilgan darslar va kitoblar ro'yxati (kutubxona.json faylida saqlanadi)."""
import shutil
from datetime import datetime
from pathlib import Path

from umumiy import json_oqi, json_yoz


class Kutubxona:
    def __init__(self, papka):
        self.papka = Path(papka)
        self.papka.mkdir(parents=True, exist_ok=True)
        self.fayl = self.papka / "kutubxona.json"
        malumot = json_oqi(self.fayl, {})
        self.oxirgi = malumot.get("oxirgi")
        self.sozlamalar = malumot.get("sozlamalar", {})
        self.elementlar = malumot.get("elementlar", [])

    def saqla(self):
        json_yoz(self.fayl, {"oxirgi": self.oxirgi, "sozlamalar": self.sozlamalar,
                             "elementlar": self.elementlar})

    def sozlama_yoz(self, kalit, qiymat):
        self.sozlamalar[kalit] = qiymat
        self.saqla()

    def papkasi(self, eid):
        papka = self.papka / eid
        papka.mkdir(exist_ok=True)
        return papka

    def top(self, eid):
        for element in self.elementlar:
            if element["id"] == eid:
                return element
        return None

    def qosh(self, element):
        element.setdefault("qoshilgan", datetime.now().isoformat(timespec="seconds"))
        self.elementlar.append(element)
        self.saqla()
        return element

    def yangila(self, eid, **ozgarishlar):
        element = self.top(eid)
        if element:
            element.update(ozgarishlar)
            self.saqla()
        return element

    def ochir(self, eid):
        self.elementlar = [e for e in self.elementlar if e["id"] != eid]
        if self.oxirgi == eid:
            self.oxirgi = None
        self.saqla()
        shutil.rmtree(self.papka / eid, ignore_errors=True)

    def oxirgi_belgila(self, eid):
        self.oxirgi = eid
        self.saqla()

    def _qoshni(self, eid, qadam):
        idlar = [e["id"] for e in self.elementlar]
        if eid not in idlar:
            return None
        joy = idlar.index(eid) + qadam
        if 0 <= joy < len(idlar):
            return self.elementlar[joy]
        return None

    def oldingi(self, eid):
        return self._qoshni(eid, -1)

    def keyingi(self, eid):
        return self._qoshni(eid, +1)
