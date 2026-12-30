"""Matn tarjima qilish: Google Tarjimon, u bloklasa — oflayn tarjimon (NLLB).

Usullar (sozlamalarda tanlanadi):
  "google" — avval Google (sifatliroq). Google bloklasa yoki internet bo'lmasa, xato bermasdan
             oflayn tarjimonga o'tadi va 15 daqiqa davomida shu bilan ishlaydi.
  "oflayn" — doim oflayn: Google ishlatilmaydi, matn kompyuterdan chiqmaydi.
  "ai"     — sun'iy intellekt (Claude, API kalit bilan): adabiy, ravon tarjima. Ishlamasa — Google/oflayn.
O'zbekcha natija har doim imlo va tinish belgilari bo'yicha tahrir qilinadi (uz_tahrir.py).
Tarjima qilingan bo'laklar faylga saqlab boriladi: ish to'xtasa, keyingi safar o'sha joydan davom etadi.
"""
import hashlib
import json
import os
import re
import textwrap
import time

import requests

import ai_tarjima
import bekor
import oflayn_tarjima
import atamalar
import kod_sozlari
import texnik_lugat
import uz_tahrir
from sodda_til import soddalashtir
from til import _


class GoogleBand(Exception):
    """Google vaqtincha so'rovlarni qabul qilmayapti (429)."""


class TarjimaXizmati:
    URL = "https://translate.googleapis.com/translate_a/single"

    GOOGLE_KUTISH = (30, 60, 120)      # uzun ishda Google bloklasa, oflaynga o'tishdan oldin shuncha kutamiz
    GOOGLE_TANAFFUS = 15 * 60          # Google bloklasa, shuncha vaqt oflayn ishlaymiz

    AI_TANAFFUS = 10 * 60              # sun'iy intellekt ishlamasa, shuncha vaqt Google bilan ishlaymiz

    def __init__(self, xabar=print, chegara=1800, usul="google", ai_kalit="", ai_model="sifatli"):
        self.xabar = xabar
        self.chegara = chegara
        self.usul = usul                 # "google", "oflayn" yoki "ai"
        self.ai_kalit = ai_kalit
        self.ai_model = ai_model
        self._google_toxtagan = 0.0
        self._ai_toxtagan = 0.0
        self._texnik = False             # hozirgi dars dasturlash haqidami (texnik_lugat)
        self._dars_ichida = False
        self._uzun = False               # ko'p bo'lakli ish: sifat tezlikdan muhimroq

    def _ai_ishlaydimi(self):
        return self.usul == "ai" and bool(self.ai_kalit) and time.monotonic() >= self._ai_toxtagan

    def _ai(self, qatorlar, manba, maqsad, dublyaj=False):
        """Sun'iy intellekt tarjimasi yoki None (ishlamasa — foydalanuvchiga aytib, Google'ga qaytamiz)."""
        if not self._ai_ishlaydimi():
            return None
        try:
            natija = ai_tarjima.AiTarjimon(self.ai_kalit, self.ai_model, self.xabar).tarjima(
                qatorlar, manba, maqsad, dublyaj=dublyaj)
        except ai_tarjima.AiXatosi as xato:
            self._ai_toxtagan = time.monotonic() + self.AI_TANAFFUS
            self.xabar(_("⚠️ Sun'iy intellekt ishlamadi ({sabab}) — Google bilan davom etamiz", sabab=xato))
            ai_tarjima.jurnal.warning("AI ishlamadi: %s", xato)
            return None
        return [uz_tahrir.tahrir(q) for q in natija] if maqsad == "uz" else natija

    def oflayn_ishlayaptimi(self):
        return self.usul == "oflayn" or time.monotonic() < self._google_toxtagan

    def _oflayn(self, matn, manba, maqsad):
        qatorlar = matn.split("\n")
        return "\n".join(oflayn_tarjima.tarjimon(self.xabar).tarjima(qatorlar, manba, maqsad))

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

    def _xavfsiz_sorov(self, matn, manba, maqsad, urinishlar=2):
        if self.oflayn_ishlayaptimi():
            return self._oflayn(matn, manba, maqsad)
        kutishlar = list(self.GOOGLE_KUTISH) if self._uzun else []
        urinish = 0
        while True:
            urinish += 1
            try:
                return self._sorov(matn, manba, maqsad)
            except (GoogleBand, requests.RequestException, ValueError, IndexError) as xato:
                if isinstance(xato, GoogleBand) and kutishlar:
                    # Oflayn tarjima sifati pastroq: uzun darsda avval Google bo'shashini kutamiz
                    n = kutishlar.pop(0)
                    self.xabar(_("⚠️ Google band. {n} soniya kutamiz ({i}/{jami})...", n=n, i=urinish,
                                 jami=len(self.GOOGLE_KUTISH)))
                    bekor.kut(n)
                    continue
                if urinish >= urinishlar:
                    # Google bloklagan yoki internet yo'q — xato bermasdan oflayn tarjimonga o'tamiz
                    self._google_toxtagan = time.monotonic() + self.GOOGLE_TANAFFUS
                    self.xabar(_("⚠️ Google javob bermayapti — oflayn tarjimon bilan davom etamiz"))
                    oflayn_tarjima.jurnal.info("Google ishlamadi (%s), oflayn tarjimonga o'tildi", xato)
                    return self._oflayn(matn, manba, maqsad)
                if isinstance(xato, GoogleBand):
                    self.xabar(_("⚠️ Google band. {n} soniya kutamiz ({i}/{jami})...", n=5, i=urinish, jami=urinishlar))
                bekor.kut(5)

    def _himoyali_sorov(self, matn, manba, maqsad):
        """Butunlay dastur kodidan iborat qatorlar tarjima qilinmaydi, qolgani himoya bilan tarjima qilinadi."""
        qatorlar = matn.split("\n")
        gaplar = [i for i, q in enumerate(qatorlar) if not kod_sozlari.kod_qatorimi(q)]
        if len(gaplar) == len(qatorlar):
            return self._gaplarni_tarjima(matn, manba, maqsad)
        if any(qatorlar[i].strip() for i in gaplar):
            tarjima = self._gaplarni_tarjima("\n".join(qatorlar[i] for i in gaplar), manba, maqsad).split("\n")
            if len(tarjima) != len(gaplar):          # qatorlar qo'shilib ketgan: har birini alohida
                tarjima = [self._gaplarni_tarjima(qatorlar[i], manba, maqsad).replace("\n", " ")
                           if qatorlar[i].strip() else "" for i in gaplar]
            for i, q in zip(gaplar, tarjima):
                qatorlar[i] = q
        return "\n".join(qatorlar)

    def _gaplarni_tarjima(self, matn, manba, maqsad):
        """Atamalarni (Rust, Linux, C++ ...) tarjimadan himoyalab tarjima qiladi.
        Google belgilarni buzib yuborsa, xavfsizlik uchun himoyasiz tarjimaga qaytamiz."""
        natija = None
        oldingi = None
        # Avval texnik atamalar bilan; belgilar buzilsa — faqat nomlar himoyasi bilan
        for texnik in (maqsad, None) if self._texnik else (None,):
            himoyalangan, xarita = atamalar.himoya(matn, texnik)
            if not xarita or himoyalangan == oldingi:
                continue
            oldingi = himoyalangan
            natija, joyida = atamalar.tikla(self._xavfsiz_sorov(himoyalangan, manba, maqsad), xarita)
            if joyida:
                break
            natija = None
        if natija is None:
            natija = self._xavfsiz_sorov(matn, manba, maqsad)
        if maqsad == "uz":
            natija = atamalar.uz_imlo(natija)
            if self._texnik:                         # "print" — qog'ozga emas, ekranga
                natija = re.sub(r"(?i:\bekran(?:da|ga)\s+)?\b([Cc])hop\s+et",
                                lambda m: ("E" if m.group(0)[0].isupper() else "e") + "kranga chiqar", natija)
        natija = soddalashtir(natija, maqsad)     # kitobiy so'zlar -> oddiy so'zlar
        return uz_tahrir.tahrir(natija) if maqsad == "uz" else natija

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

    def qatorlarni_tarjima(self, qatorlar, manba, maqsad, kesh_fayl=None):
        """Qatorlar ro'yxatini tarjima qiladi. Natija AYNAN shuncha qatordan iborat bo'ladi
        (dublyajda har bir gap o'z vaqtiga mos kelishi uchun).
        kesh_fayl berilsa, har bir tayyor bo'lak shu faylga yoziladi: ish yarmida to'xtasa,
        keyingi safar tayyor bo'laklar qayta tarjima qilinmaydi."""
        kesh = {}
        if kesh_fayl and os.path.exists(kesh_fayl):
            try:
                with open(kesh_fayl, encoding="utf-8") as f:
                    kesh = json.load(f)
            except (OSError, ValueError):
                kesh = {}
        guruhlar, joriy, uzunlik = [], [], 0
        for qator in qatorlar:
            if joriy and uzunlik + len(qator) + 1 > self.chegara:
                guruhlar.append(joriy)
                joriy, uzunlik = [], 0
            joriy.append(qator)
            uzunlik += len(qator) + 1
        if joriy:
            guruhlar.append(joriy)

        self._texnik = texnik_lugat.texnikmi("\n".join(qatorlar))
        self._uzun = len(guruhlar) > 1
        natija = []
        for raqam, guruh in enumerate(guruhlar, start=1):
            kalit = hashlib.sha1((maqsad + "\n" + "\n".join(guruh)).encode("utf-8")).hexdigest()
            if isinstance(kesh.get(kalit), list) and len(kesh[kalit]) == len(guruh):
                natija.extend(kesh[kalit])            # oldingi safar tarjima qilingan
                continue
            if len(guruhlar) > 1:
                self.xabar(_("🔄 Tarjima: {i}/{jami}-bo'lak...", i=raqam, jami=len(guruhlar)))
            tarjima = self._ai(guruh, manba, maqsad, dublyaj=True)
            if tarjima is not None:
                pass
            elif len(guruh) == 1 and len(guruh[0]) >= self.chegara:
                self._dars_ichida = True
                try:
                    tarjima = [self.tarjima(guruh[0], manba, maqsad).replace("\n", " ")]
                finally:
                    self._dars_ichida = False
            else:
                tarjima = [q.strip() for q in self._himoyali_sorov("\n".join(guruh), manba, maqsad).split("\n")]
            if len(tarjima) != len(guruh):
                # Google qatorlarni birlashtirib yuborgan: har birini alohida tarjima qilamiz
                tarjima = []
                for qator in guruh:
                    tarjima.append(self._himoyali_sorov(qator, manba, maqsad).strip() if qator.strip() else "")
                    bekor.kut(0.3)
            tarjima = self._qolganlarni_tarjima(guruh, tarjima, maqsad)
            natija.extend(tarjima)
            if kesh_fayl:
                kesh[kalit] = tarjima
                vaqtinchalik = f"{kesh_fayl}.yozilmoqda"
                with open(vaqtinchalik, "w", encoding="utf-8") as f:
                    json.dump(kesh, f, ensure_ascii=False)
                os.replace(vaqtinchalik, kesh_fayl)
            if raqam < len(guruhlar) and not self.oflayn_ishlayaptimi():
                bekor.kut(1)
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
        if self.oflayn_ishlayaptimi():           # oflayn tarjimonda "auto" yo'q — qayta urinish foydasiz
            return tarjima
        if self._ai_ishlaydimi():                # sun'iy intellekt nomlar va kodni ataylab o'zgartirmaydi
            return tarjima
        qolgan = [i for i, (a, b) in enumerate(zip(asl, tarjima)) if self._tarjima_qilinmaganmi(a, b)]
        if not qolgan:
            return tarjima
        tarjima = list(tarjima)
        yangi = [q.strip() for q in self._himoyali_sorov("\n".join(asl[i] for i in qolgan), "auto", maqsad).split("\n")]
        if len(yangi) != len(qolgan):
            yangi = []
            for i in qolgan:
                yangi.append(self._himoyali_sorov(asl[i], "auto", maqsad).strip())
                bekor.kut(0.3)
        for i, matn in zip(qolgan, yangi):
            if matn:
                tarjima[i] = matn
        return tarjima

    def tarjima(self, matn, manba, maqsad):
        """matn: tarjima qilinadigan matn; manba: asl til ("en" yoki "auto"); maqsad: "uz"/"ru"/"tr"."""
        if self._ai_ishlaydimi():
            ai = self._ai(matn.split("\n"), manba, maqsad)
            if ai is not None:
                return "\n".join(ai)
        bolaklar = self._bolaklarga_bol(matn)
        if not self._dars_ichida:        # kitob sahifasi yoki "Tez tarjima"
            self._texnik = texnik_lugat.texnikmi(matn, 4 if len(matn) > 300 else 2)
        natijalar = []
        for raqam, bolak in enumerate(bolaklar, start=1):
            if len(bolaklar) > 1:
                self.xabar(_("🔄 Tarjima: {i}/{jami}-bo'lak...", i=raqam, jami=len(bolaklar)))
            natijalar.append(self._himoyali_sorov(bolak, manba, maqsad))
            if raqam < len(bolaklar) and not self.oflayn_ishlayaptimi():
                bekor.kut(1)
        return "\n".join(natijalar)
