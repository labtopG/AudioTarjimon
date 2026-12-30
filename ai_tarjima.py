"""Sun'iy intellekt (Claude) bilan tarjima — adabiy, ravon o'zbek (rus, turk) tilida.

Ixtiyoriy: Sozlamalarda "Sun'iy intellekt" tanlanib, Anthropic API kaliti kiritilsa ishlaydi
(console.anthropic.com — pullik, kitob hajmiga qarab bir necha dollar).
Ishlamasa (kalit noto'g'ri, internet yo'q, limit tugagan) — ilova o'zi Google / oflayn tarjimaga qaytadi.

Qatorlar JSON ro'yxat sifatida yuboriladi va AYNAN shuncha qator qaytishi tekshiriladi:
dublyajda har bir gap o'z vaqtiga mos tushishi kerak.
"""
import json
import logging
import re

import bekor
from til import _

jurnal = logging.getLogger("ai_tarjima")

URL = "https://api.anthropic.com/v1/messages"
MODELLAR = {
    "sifatli": "claude-sonnet-5-6",     # eng sifatli adabiy tarjima
    "tez": "claude-haiku-5-5",          # tezroq va arzonroq
}
TOPLAM_HAJMI = 3500                      # bir so'rovdagi taxminiy belgilar soni

TILLAR = {"uz": "Uzbek (Latin script)", "ru": "Russian", "tr": "Turkish", "en": "English", "ar": "Arabic",
          "auto": "the source language (detect it)"}

_KORSATMA = {
    "uz": """You are a master literary translator into Uzbek. Write the way the best modern Uzbek books
and Uzbek-language textbooks are written: natural, eloquent and fluent Uzbek (fasohat va balog'at), not a
word-for-word calque of the source.
- Use the official Uzbek Latin alphabet with correct spelling: oʻ, gʻ (with ʻ) and the tutuq belgisi ʼ
  (maʼlumot, taʼlim). Correct punctuation; «» for quotes.
- Use clear modern literary Uzbek that both an ordinary reader and an educated reader understand. Prefer
  native Uzbek words over needless Russian or Arabic-Persian borrowings, but keep established terms.
- Keep product names, people's names, code, keywords and function names as they are (C++, Python, Linux,
  print, while, x). Keep code words in their original form whenever they mean the language construct or value:
  if, else, for, while, bool, true, false, int, string, return... ("if operatori", "true qaytaradi"), but
  translate an ordinary English "if" as agar. Translate the explanation around them. In programming lessons use the terms Uzbek
  programmers really say: loop = sikl, variable = oʻzgaruvchi, function = funksiya,
  thread = oqim, array = massiv; never calques such as halqa, haydovchi (driver = drayver) or
  chop etish for printing to the screen (= ekranga chiqarish). Keep numbers exactly.
- The text is often automatic speech recognition: silently repair obvious mishearings from context
  (in C++ lessons "STV", "C out", "end L" mean std, cout, endl). Logical and bitwise and/or/not stay in
  English; bit as a unit of data is bit, but "a bit" is biroz.
- Religious or classical Arabic texts: translate respectfully and accurately in the established Uzbek
  Islamic terminology (Alloh, Paygʻambar ﷺ, namoz, roʻza...). Do not add commentary.""",
    "ru": """You are a master literary translator into Russian. Write natural, literate, fluent Russian with
correct grammar and punctuation, not a word-for-word calque. Keep technical terms and names as they are.""",
    "tr": """You are a master literary translator into Turkish. Write natural, fluent, correct Turkish (Türkiye
Türkçesi), not a word-for-word calque. Keep technical terms and names as they are.""",
    "ar": """You are a master literary translator into Arabic. Write clear, eloquent, grammatically correct Modern
Standard Arabic (فصحى), not a word-for-word calque and no dialect. Use Arabic punctuation (، ؛ ؟). Keep
programming terms and product names in Latin script as they are.""",
}
_UMUMIY = """
You receive a JSON array of lines. Translate every line from {manba} into {maqsad}.
Return ONLY a JSON array of strings with EXACTLY {n} elements: element i is the translation of line i.
Never merge, split, drop or reorder lines; an empty line stays an empty string. No explanations.
{qoshimcha}"""
_DUBLYAJ = ("These lines are spoken sentences of a video that will be dubbed: keep each translation about as "
            "long as the original so it fits the same time.")


class AiXatosi(Exception):
    pass


class AiJavobXatosi(AiXatosi):
    """Javob keldi, lekin qatorlari mos emas — kichikroq to'plam bilan qayta so'rash mumkin."""


class AiTarjimon:
    def __init__(self, kalit, model="sifatli", xabar=print):
        self.kalit = (kalit or "").strip()
        self.model = MODELLAR.get(model, model or MODELLAR["sifatli"])
        self.xabar = xabar

    def _sorov(self, tizim, matn, max_tokens=8000):
        import requests
        for urinish in range(1, 4):
            try:
                javob = requests.post(URL, timeout=180, headers={
                    "x-api-key": self.kalit, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                    json={"model": self.model, "max_tokens": max_tokens,
                          "system": tizim, "messages": [{"role": "user", "content": matn}]})
            except requests.RequestException as xato:
                if urinish == 3:
                    raise AiXatosi(_("Sun'iy intellektga ulanib bo'lmadi: {x}", x=xato)) from xato
                bekor.kut(3 * urinish)
                continue
            if javob.status_code in (429, 500, 502, 503, 529) and urinish < 3:
                bekor.kut(10 * urinish)
                continue
            if javob.status_code == 401:
                raise AiXatosi(_("API kalit noto'g'ri. Sozlamalarda kalitni tekshiring."))
            if javob.status_code != 200:
                try:
                    sabab = javob.json().get("error", {}).get("message", "")
                except ValueError:
                    sabab = javob.text[:200]
                raise AiXatosi(f"Claude API {javob.status_code}: {sabab}")
            return "".join(b.get("text", "") for b in javob.json().get("content", []) if b.get("type") == "text")
        raise AiXatosi("Claude API javob bermadi")

    @staticmethod
    def _json_ajrat(matn):
        """Javobdan JSON ro'yxatni ajratib oladi (```json ... ``` ichida bo'lsa ham)."""
        m = re.search(r"\[.*\]", matn, re.S)
        if not m:
            raise AiJavobXatosi("javobda JSON ro'yxat yo'q")
        try:
            royxat = json.loads(m.group(0))
        except ValueError as xato:
            raise AiJavobXatosi("javobdagi JSON buzuq") from xato
        if not isinstance(royxat, list):
            raise AiJavobXatosi("javob ro'yxat emas")
        return ["" if q is None else str(q) for q in royxat]

    def _toplam(self, qatorlar, manba, maqsad, dublyaj):
        tizim = _KORSATMA.get(maqsad, _KORSATMA["ru"].replace("Russian", TILLAR.get(maqsad, maqsad))) + _UMUMIY.format(
            manba=TILLAR.get(manba, manba), maqsad=TILLAR.get(maqsad, maqsad), n=len(qatorlar),
            qoshimcha=_DUBLYAJ if dublyaj else "")
        natija = self._json_ajrat(self._sorov(tizim, json.dumps(qatorlar, ensure_ascii=False)))
        if len(natija) != len(qatorlar):
            raise AiJavobXatosi(f"qatorlar soni mos emas: {len(qatorlar)} -> {len(natija)}")
        # bo'sh qator bo'sh qolsin, bo'sh bo'lmagani bo'sh qolmasin
        for i, (a, t) in enumerate(zip(qatorlar, natija)):
            if not a.strip():
                natija[i] = ""
            elif not t.strip():
                raise AiJavobXatosi("bo'sh tarjima qaytdi")
        return [t.strip() for t in natija]

    def _ishonchli(self, toplam, manba, maqsad, dublyaj):
        """Qatorlar soni adashsa — to'plamni ikkiga bo'lib qayta so'raydi (kerak bo'lsa bittagacha)."""
        try:
            return self._toplam(toplam, manba, maqsad, dublyaj)
        except AiJavobXatosi as xato:
            if len(toplam) == 1:
                raise
            jurnal.info("AI to'plami qayta bo'linmoqda: %s", xato)
            yarim = len(toplam) // 2
            return (self._ishonchli(toplam[:yarim], manba, maqsad, dublyaj)
                    + self._ishonchli(toplam[yarim:], manba, maqsad, dublyaj))

    def tarjima(self, qatorlar, manba, maqsad, dublyaj=False):
        """Qatorlar ro'yxatini tarjima qiladi; natija aynan shuncha qator. Xato bo'lsa AiXatosi."""
        if not self.kalit:
            raise AiXatosi(_("Sun'iy intellekt uchun API kalit kiritilmagan."))
        toplamlar, joriy, hajm = [], [], 0
        for q in qatorlar:
            if joriy and hajm + len(q) > TOPLAM_HAJMI:
                toplamlar.append(joriy)
                joriy, hajm = [], 0
            joriy.append(q)
            hajm += len(q) + 4
        if joriy:
            toplamlar.append(joriy)
        natija = []
        for raqam, toplam in enumerate(toplamlar, start=1):
            if len(toplamlar) > 1:
                self.xabar(_("✨ Sun'iy intellekt tarjimasi: {i}/{jami}...", i=raqam, jami=len(toplamlar)))
            natija.extend(self._ishonchli(toplam, manba, maqsad, dublyaj))
        return natija

    def tekshir(self):
        """Kalit ishlayaptimi? (ha: True, yo'q: AiXatosi)."""
        self._sorov("Reply with the single word OK.", "ping", max_tokens=5)
        return True
