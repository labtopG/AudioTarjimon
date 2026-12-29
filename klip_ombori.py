"""Uzun videolar uchun: ovoz bo'laklari (kliplar) xotirada emas, diskda turadi.

32 soatlik darsning ovozi xotirada o'nlab GB joy oladi va tizim ilovani majburan yopadi. Shuning uchun kliplar
bitta vaqtinchalik faylga ketma-ket yoziladi va faqat kerak bo'lganda o'qiladi. Ish yarmida to'xtasa,
keyingi safar tayyor kliplardan davom etadi."""
import bisect
import hashlib
import json
import os
import shutil
from pathlib import Path

import numpy as np


class Klip:
    """Diskdagi bitta klip. numpy massivi kabi: len(klip), klip[a:b], np.asarray(klip)."""

    def __init__(self, fayl, boshi, soni):
        self.fayl, self.boshi, self.soni = fayl, boshi, soni

    def __len__(self):
        return self.soni

    def oqi(self):
        if not self.soni:
            return np.zeros(0, np.float32)
        return np.fromfile(self.fayl, np.int16, self.soni, offset=self.boshi * 2).astype(np.float32) / 32767

    def __getitem__(self, kesim):
        return self.oqi()[kesim]

    def __array__(self, dtype=None, copy=None):
        massiv = self.oqi()
        return massiv if dtype is None else massiv.astype(dtype)


class KlipOmbori:
    """Papkadagi kliplar. Matn, ovoz yoki sur'at o'zgarsa, eski kliplar tashlab yuboriladi."""

    def __init__(self, papka, *kalit):
        self.papka = Path(papka)
        nom = hashlib.sha1(json.dumps(kalit, ensure_ascii=False).encode()).hexdigest()[:16]
        self.ovoz, self.royxat = self.papka / f"{nom}.raw", self.papka / f"{nom}.json"
        if self.papka.exists() and not self.royxat.exists():
            shutil.rmtree(self.papka, ignore_errors=True)
        self.papka.mkdir(parents=True, exist_ok=True)
        try:
            self.uzunliklar = json.loads(self.royxat.read_text(encoding="utf-8"))
            if self.ovoz.stat().st_size < sum(self.uzunliklar) * 2:
                raise ValueError
        except (OSError, ValueError):
            self.uzunliklar = []

    def __len__(self):
        return len(self.uzunliklar)

    def qosh(self, kliplar):
        """Navbatdagi kliplarni yozadi. Ro'yxat oxirida yangilanadi: yozish yarmida uzilsa, ular qayta yoziladi."""
        joy = sum(self.uzunliklar) * 2
        with open(self.ovoz, "r+b" if self.ovoz.exists() else "w+b") as f:
            f.truncate(joy)
            f.seek(joy)
            for klip in kliplar:
                f.write((np.clip(klip, -1, 1) * 32767).astype(np.int16).tobytes())
        self.uzunliklar += [len(k) for k in kliplar]
        vaqtinchalik = self.royxat.with_suffix(".yangi")
        vaqtinchalik.write_text(json.dumps(self.uzunliklar), encoding="utf-8")
        os.replace(vaqtinchalik, self.royxat)

    def kliplar(self):
        natija, joy = [], 0
        for soni in self.uzunliklar:
            natija.append(Klip(self.ovoz, joy, soni))
            joy += soni
        return natija


class Trek:
    """Uzun ovoz treki: butunligicha hech qayerda yig'ilmaydi, so'ralgan qismi [a:b] kliplardan tuziladi."""

    def __init__(self, qoyilgan, uzunlik):
        """qoyilgan — [(boshlanish namunasi, klip)], tartib bilan, ustma-ust tushmaydi."""
        self.qoyilgan, self.uzunlik = qoyilgan, uzunlik
        self._boshlar = [b for b, _k in qoyilgan]
        self._oxirgi = (None, None)

    def __len__(self):
        return self.uzunlik

    def _klip(self, i):
        if self._oxirgi[0] != i:
            self._oxirgi = (i, np.asarray(self.qoyilgan[i][1], np.float32))
        return self._oxirgi[1]

    def __getitem__(self, kesim):
        a, b, _q = kesim.indices(self.uzunlik)
        natija = np.zeros(max(0, b - a), np.float32)
        i = max(0, bisect.bisect_right(self._boshlar, a) - 1)
        while i < len(self.qoyilgan) and self._boshlar[i] < b:
            boshi, uzun = self._boshlar[i], len(self.qoyilgan[i][1])
            p, q = max(a, boshi), min(b, boshi + uzun)
            if q > p:
                natija[p - a:q - a] += self._klip(i)[p - boshi:q - boshi]
            i += 1
        return np.clip(natija, -1.0, 1.0)
