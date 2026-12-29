"""Matnni ovozga aylantirish: Microsoft (internet) va Piper (oflayn) dvigatellari. Faqat erkak ovozi."""
import asyncio
import wave
from pathlib import Path

import edge_tts
import numpy as np
from edge_tts.exceptions import EdgeTTSException
from piper_tts import PiperVoice
from piper_tts.download_voices import download_voice

import bekor
from atamalar import talaffuz
from dublyaj_xizmati import (SR, chastotani_ozgartir, chegaralarni_guruhlarga, oraliqlarni_aniqla,
                              ovozni_ochish, yumshat)
from klip_ombori import KlipOmbori
from til import _
from umumiy import MODELLAR_PAPKASI


try:
    from piper_tts.config import SynthesisConfig
except ImportError:                       # eski piper: sur'atni o'zgartirib bo'lmaydi
    SynthesisConfig = None


class OvozXatosi(Exception):
    """Ovoz dvigateli ishlamadi, keyingisiga o'tish kerak."""


def _gap_qil(matn):
    """Har bir bo'lak gap sifatida tugashi uchun oxiriga nuqta qo'yadi."""
    matn = matn.strip()
    return matn if matn.endswith((".", "!", "?", "؟", "…")) else matn + "."


# Gapirish sur'ati (foizda): sozlamalardagi tanlov -> oddiy tezlikdan qancha sekin
SURATLAR = {"sekin": -22, "xotirjam": -12, "oddiy": 0}


class EdgeOvoz:
    surat = 0                       # foiz; OvozXizmati har ishdan oldin o'rnatadi
    """Microsoft Edge ovozlari: internet orqali, sifati yuqori."""

    def __init__(self, nom):
        self.nom = nom
        self.til = nom[:2]          # "uz-UZ-SardorNeural" -> "uz"

    def __str__(self):
        return f"Microsoft ({self.nom})"

    async def _oqim(self, matn, jarayon=None, jami=0):
        tts = edge_tts.Communicate(matn, self.nom, rate=f"{self.surat:+d}%", boundary="SentenceBoundary")
        ovoz = bytearray()
        chegaralar = []
        async for bolak in tts.stream():
            bekor.tekshir()
            if bolak["type"] == "audio":
                ovoz.extend(bolak["data"])
            elif bolak["type"] == "SentenceBoundary":
                chegaralar.append(bolak)
                if jarayon and jami:
                    jarayon(len(chegaralar) / jami)
        return bytes(ovoz), chegaralar

    def yoz(self, matn, fayl_asosi):
        """Butun matnni bitta MP3 faylga yozadi (PDF sahifasini eshitish uchun)."""
        fayl = Path(fayl_asosi).with_suffix(".mp3")
        try:
            ovoz, _chegaralar = asyncio.run(self._oqim(talaffuz(matn, self.til)))
        except (EdgeTTSException, OSError) as xato:
            raise OvozXatosi(str(xato)) from xato
        fayl.write_bytes(ovoz)
        return fayl

    def kliplar(self, matnlar, jarayon=None):
        """Har bir matn (gap) uchun alohida ovoz bo'lagi. Hammasi BITTA so'rovda yaratiladi."""
        indekslar = [i for i, m in enumerate(matnlar) if m.strip()]
        gaplar = [_gap_qil(talaffuz(matnlar[i], self.til)) for i in indekslar]
        try:
            ovoz_baytlari, chegaralar = asyncio.run(self._oqim("\n".join(gaplar), jarayon, len(gaplar)))
        except (EdgeTTSException, OSError) as xato:
            raise OvozXatosi(str(xato)) from xato
        if not ovoz_baytlari:
            raise OvozXatosi("Ovoz kelmadi")

        ovoz = ovozni_ochish(ovoz_baytlari)
        oraliqlar = chegaralarni_guruhlarga(chegaralar, gaplar)
        oraliqlar = oraliqlarni_aniqla(ovoz, oraliqlar)      # gaplar orasidagi jimlikdan kesish
        natija = [np.zeros(0, np.float32) for _i in matnlar]
        for i, oraliq in zip(indekslar, oraliqlar):
            if oraliq:
                natija[i] = yumshat(ovoz[int(oraliq[0] * SR):int(oraliq[1] * SR)])
        return natija


class PiperOvoz:
    surat = 0
    """Piper ovozlari: kompyuterning o'zida, internetsiz ishlaydi."""

    def __init__(self, nom):
        self.nom = nom
        self.til = nom[:2]          # "ru_RU-dmitri-medium" -> "ru"
        self._ovoz = None

    def __str__(self):
        return _("Piper, oflayn ({nom})", nom=self.nom)

    def _yukla(self):
        if self._ovoz is None:
            try:
                MODELLAR_PAPKASI.mkdir(parents=True, exist_ok=True)
                haqiqiy_nom = download_voice(self.nom, MODELLAR_PAPKASI)
                self._ovoz = PiperVoice.load(MODELLAR_PAPKASI / f"{haqiqiy_nom}.onnx")
            except OSError as xato:
                raise OvozXatosi(f"Piper modelini yuklab bo'lmadi: {xato}") from xato
        return self._ovoz

    def _bitta(self, matn):
        qismlar, sr = [], SR
        sozlama = {}
        if self.surat and SynthesisConfig is not None:
            sozlama["syn_config"] = SynthesisConfig(length_scale=1 / (1 + self.surat / 100))
        for bolak in self._yukla().synthesize(talaffuz(matn, self.til), **sozlama):
            qismlar.append(bolak.audio_float_array)
            sr = bolak.sample_rate
        if not qismlar:
            return np.zeros(0, np.float32)
        return chastotani_ozgartir(np.concatenate(qismlar), sr)

    def yoz(self, matn, fayl_asosi):
        fayl = Path(fayl_asosi).with_suffix(".wav")
        ovoz = self._bitta(matn)
        with wave.open(str(fayl), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(SR)
            wav.writeframes((np.clip(ovoz, -1, 1) * 32767).astype(np.int16).tobytes())
        return fayl

    def kliplar(self, matnlar, jarayon=None):
        natija = []
        for i, m in enumerate(matnlar, start=1):
            bekor.tekshir()
            natija.append(self._bitta(m) if m.strip() else np.zeros(0, np.float32))
            if jarayon:
                jarayon(i / len(matnlar))
        return natija


BITTADA = 150        # bir so'rovda nechta gap: uzun darsning ovozi shunday bo'laklab yoziladi


class OvozXizmati:
    OVOZLAR = {
        "uz": [EdgeOvoz("uz-UZ-SardorNeural")],
        "ru": [EdgeOvoz("ru-RU-DmitryNeural"), PiperOvoz("ru_RU-dmitri-medium")],
        "tr": [EdgeOvoz("tr-TR-AhmetNeural"), PiperOvoz("tr_TR-fahrettin-medium")],
        "ar": [EdgeOvoz("ar-SA-HamedNeural"), PiperOvoz("ar_JO-kareem-medium")],
    }

    def __init__(self, xabar=print, surat="xotirjam"):
        self.xabar = xabar
        self.surat = surat                       # SURATLAR kalitlaridan biri

    def _dvigatellar_bilan(self, til, ish):
        for dvigatel in self.OVOZLAR[til]:
            dvigatel.surat = SURATLAR.get(self.surat, 0)
            self.xabar(_("🔊 Ovoz yozilmoqda: {nom}...", nom=dvigatel))
            oxirgi = [-1]

            def jarayon(ulush, nom=dvigatel):
                foiz = max(0, min(99, int(ulush * 100)))
                if foiz != oxirgi[0]:
                    oxirgi[0] = foiz
                    self.xabar(_("🔊 Ovoz yozilmoqda: {nom} — {foiz}%", nom=nom, foiz=foiz))
            try:
                return ish(dvigatel, jarayon)
            except OvozXatosi:
                self.xabar(_("⚠️ {nom} ishlamadi, keyingisiga o'tamiz.", nom=dvigatel))
        raise RuntimeError(_("Ovoz yaratib bo'lmadi. Internetni tekshirib, keyinroq urinib ko'ring."))

    def yoz(self, matn, fayl_asosi, til="uz"):
        """Bitta ovozli fayl (.mp3 yoki .wav) yaratadi."""
        return self._dvigatellar_bilan(til, lambda d, _j: d.yoz(matn, fayl_asosi))

    def kliplar(self, matnlar, til="uz", ombor=None):
        """Har bir gap uchun alohida ovoz bo'lagi (dublyaj uchun).

        Uzun darsda kliplar ombor papkasiga (diskka) yoziladi, to'xtab qolsa keyin davom etadi."""
        if len(matnlar) <= BITTADA:
            return self._dvigatellar_bilan(til, lambda d, j: d.kliplar(matnlar, j))
        return self._dvigatellar_bilan(til, lambda d, j: self._bolaklab(d, matnlar, j, ombor))

    def _bolaklab(self, dvigatel, matnlar, jarayon, ombor):
        joy = KlipOmbori(ombor, dvigatel.nom, dvigatel.surat, matnlar) if ombor is not None else None
        natija = []
        boshi = len(joy) if joy is not None else 0
        for i in range(boshi, len(matnlar), BITTADA):
            bekor.tekshir()
            qism = matnlar[i:i + BITTADA]

            def ichki(ulush, i=i, soni=len(qism)):
                jarayon((i + ulush * soni) / len(matnlar))
            yangi = [np.zeros(0, np.float32) for _m in qism]
            if any(m.strip() for m in qism):
                for kutish in (5, 20, 60, None):
                    try:
                        yangi = dvigatel.kliplar(qism, ichki)
                        break
                    except OvozXatosi:
                        if kutish is None or i == 0:     # boshidayoq ishlamasa — darhol keyingi dvigatelga
                            raise
                        bekor.kut(kutish)                # yarmida uzilsa — internet qaytishini kutamiz
            if joy is not None:
                joy.qosh(yangi)
            else:
                natija += yangi
        return joy.kliplar() if joy is not None else natija
