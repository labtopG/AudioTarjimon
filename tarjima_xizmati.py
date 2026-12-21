"""Google Tarjimon orqali matn tarjima qilish (bo'laklab, qayta urinish bilan)."""
import re
import textwrap
import time

import requests

import atamalar
from sodda_til import soddalashtir
from til import _


class GoogleBand(Exception):
    """Google vaqtincha so'rovlarni qabul qilmayapti (429)."""


class TarjimaXizmati:
    URL = "https://translate.googleapis.com/translate_a/single"

    def __init__(self, xabar=print, chegara=1800):
        self.xabar = xabar
        self.chegara = chegara

    def _sorov(self, matn, manba, maqsad):
        parametrlar = {"client": "gtx", "sl": manba, "tl": maqsad, "dt": "t", "q": matn}
        javob = requests.get(self.URL, params=parametrlar, timeout=30)
        if javob.status_code == 429:
            raise GoogleBand()
        javob.raise_for_status()

        natija = ""
        for qism in javob.json()[0]:
            if qism[0]:
                natija += qism[0]
        return natija

    def _xavfsiz_sorov(self, matn, manba, maqsad, urinishlar=3):
        for urinish in range(1, urinishlar + 1):
            try:
                return self._sorov(matn, manba, maqsad)
            except GoogleBand:
                if urinish == urinishlar:
                    break
                kutish = urinish * 10
                self.xabar(_("⚠️ Google band. {n} soniya kutamiz ({i}/{jami})...", n=kutish, i=urinish, jami=urinishlar))
                time.sleep(kutish)
        raise RuntimeError(_(
            "Google hozir tarjima qilishga ruxsat bermayapti. "
            "Birozdan keyin qayta urinib ko'ring (VPN yoqilgan bo'lsa, o'chirib ko'ring)."
        ))

    def _himoyali_sorov(self, matn, manba, maqsad):
        """Atamalarni (Rust, Linux, C++ ...) tarjimadan himoyalab tarjima qiladi.
        Google belgilarni buzib yuborsa, xavfsizlik uchun himoyasiz tarjimaga qaytamiz."""
        himoyalangan, xarita = atamalar.himoya(matn)
        natija = None
        if xarita:
            natija, joyida = atamalar.tikla(self._xavfsiz_sorov(himoyalangan, manba, maqsad), xarita)
            if not joyida:
                natija = None
        if natija is None:
            natija = self._xavfsiz_sorov(matn, manba, maqsad)
        if maqsad == "uz":
            natija = atamalar.uz_imlo(natija)
        return soddalashtir(natija, maqsad)       # kitobiy so'zlar -> oddiy so'zlar

    def _bolaklarga_bol(self, matn):
        """Matnni qatorlarini saqlagan holda, har biri chegaradan kichik bo'laklarga bo'ladi."""
        qatorlar = []
        for qator in matn.splitlines():
            if len(qator) < self.chegara:
                qatorlar.append(qator)
            else:
                qatorlar.extend(textwrap.wrap(qator, self.chegara - 1))

        bolaklar = []
        joriy = []
        uzunlik = 0
        for qator in qatorlar:
            if joriy and uzunlik + len(qator) + 1 > self.chegara:
                bolaklar.append("\n".join(joriy))
                joriy, uzunlik = [], 0
            joriy.append(qator)
            uzunlik += len(qator) + 1
        if joriy:
            bolaklar.append("\n".join(joriy))
        return [b for b in bolaklar if b.strip()]

    def qatorlarni_tarjima(self, qatorlar, manba, maqsad):
        """Qatorlar ro'yxatini tarjima qiladi. Natija AYNAN shuncha qatordan iborat bo'ladi
        (dublyajda har bir gap o'z vaqtiga mos kelishi uchun)."""
        guruhlar, joriy, uzunlik = [], [], 0
        for qator in qatorlar:
            if joriy and uzunlik + len(qator) + 1 > self.chegara:
                guruhlar.append(joriy)
                joriy, uzunlik = [], 0
            joriy.append(qator)
            uzunlik += len(qator) + 1
        if joriy:
            guruhlar.append(joriy)

        natija = []
        for raqam, guruh in enumerate(guruhlar, start=1):
            if len(guruhlar) > 1:
                self.xabar(_("🔄 Tarjima: {i}/{jami}-bo'lak...", i=raqam, jami=len(guruhlar)))
            if len(guruh) == 1 and len(guruh[0]) >= self.chegara:
                tarjima = [self.tarjima(guruh[0], manba, maqsad).replace("\n", " ")]
            else:
                tarjima = [q.strip() for q in self._himoyali_sorov("\n".join(guruh), manba, maqsad).split("\n")]
            if len(tarjima) != len(guruh):
                # Google qatorlarni birlashtirib yuborgan: har birini alohida tarjima qilamiz
                tarjima = []
                for qator in guruh:
                    tarjima.append(self._himoyali_sorov(qator, manba, maqsad).strip() if qator.strip() else "")
                    time.sleep(0.3)
            natija.extend(self._qolganlarni_tarjima(guruh, tarjima, maqsad))
            if raqam < len(guruhlar):
                time.sleep(1)
        return natija

    @staticmethod
    def _soz_izi(matn):
        return re.sub(r"[\W_]+", " ", matn).strip().casefold()

    @classmethod
    def _tarjima_qilinmaganmi(cls, asl, tarjima):
        """Tarjimadagi so'zlarning 60% dan ko'pi asl gapdagi so'zlar bo'lsa, Google uni tarjima qilmagan
        (yoki faqat bir-ikki so'zini o'zgartirgan, masalan portugalcha "o" -> "yoki")."""
        asl_sozlar = set(cls._soz_izi(asl).split())
        sozlar = cls._soz_izi(tarjima).split()
        if len(asl_sozlar) < 2 or not sozlar:
            return False
        return sum(s in asl_sozlar for s in sozlar) / len(sozlar) >= 0.6

    def _qolganlarni_tarjima(self, asl, tarjima, maqsad):
        """Google o'zgarishsiz qaytargan qatorlarni topib, tilni o'zi aniqlash ("auto") bilan qayta
        tarjima qiladi. Bu videoda ikki til aralash bo'lsa kerak (masalan, inglizcha va portugalcha):
        nutqni tanish tilni faqat boshidan aniqlaydi, boshqa tildagi gaplar esa tarjimasiz qolib ketadi."""
        qolgan = [i for i, (a, b) in enumerate(zip(asl, tarjima)) if self._tarjima_qilinmaganmi(a, b)]
        if not qolgan:
            return tarjima
        tarjima = list(tarjima)
        yangi = [q.strip() for q in self._himoyali_sorov("\n".join(asl[i] for i in qolgan), "auto", maqsad).split("\n")]
        if len(yangi) != len(qolgan):
            yangi = []
            for i in qolgan:
                yangi.append(self._himoyali_sorov(asl[i], "auto", maqsad).strip())
                time.sleep(0.3)
        for i, matn in zip(qolgan, yangi):
            if matn:
                tarjima[i] = matn
        return tarjima

    def tarjima(self, matn, manba, maqsad):
        """matn: tarjima qilinadigan matn; manba: asl til ("en" yoki "auto"); maqsad: "uz"/"ru"/"tr"."""
        bolaklar = self._bolaklarga_bol(matn)
        natijalar = []
        for raqam, bolak in enumerate(bolaklar, start=1):
            if len(bolaklar) > 1:
                self.xabar(_("🔄 Tarjima: {i}/{jami}-bo'lak...", i=raqam, jami=len(bolaklar)))
            natijalar.append(self._himoyali_sorov(bolak, manba, maqsad))
            if raqam < len(bolaklar):
                time.sleep(1)
        return "\n".join(natijalar)
