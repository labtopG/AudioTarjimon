"""O'zbekcha tarjimani tahrir qilish: imlo va tinish belgilari (qoidalar asosida, internetsiz).

Mashina tarjimasidan (Google, oflayn) keyin har doim ishlaydi:
  * oʻ / gʻ va tutuq belgisi (maʼlumot) — lotin alifbosi qoidasiga ko'ra;
  * qo'shtirnoq "..." -> «...», chiziqcha " - " -> " — ";
  * tinish belgilari oldidagi ortiqcha bo'shliq, ulardan keyin tushib qolgan bo'shliq;
  * ketma-ket takrorlangan so'z ("va va"), qo'sh bo'shliq;
  * gap boshidagi kichik harf -> katta harf;
  * mashina tarjimasidagi tez-tez uchraydigan noto'g'ri qo'shimchalar va g'aliz iboralar.

Adabiy uslubni (fasohat, balog'at) qoidalar bilan to'liq berib bo'lmaydi — buning uchun
"Sun'iy intellekt" tarjima usuli bor (ai_tarjima.py).
"""
import re

import atamalar

# Mashina tarjimasidagi g'aliz/xato iboralar -> to'g'ri o'zbekcha (kichik harf bilan; katta harf saqlanadi)
_IBORALAR = {
    "shu bilan birga": "shu bilan birga",
    "bunga qo'shimcha ravishda": "bundan tashqari",
    "shuni ta'kidlash kerakki": "taʼkidlash joizki",
    "shuni ta'kidlash kerak": "taʼkidlash joiz",
    "hisobga olgan holda": "inobatga olib",
    "foydalanish orqali": "yordamida",
    "amalga oshirish uchun": "bajarish uchun",
    "ko'rib turganingizdek": "koʻrib turganingizdek",
    "boshqacha qilib aytganda": "boshqacha aytganda",
    "bu degani": "yaʼni",
    "bilan bog'liq holda": "munosabati bilan",
    "dan foydalangan holda": "yordamida",
    "o'z navbatida": "oʻz navbatida",
    "eng muhimi,": "eng muhimi,",
}
_IBORA_NAQSHI = re.compile(
    r"\b(" + "|".join(re.escape(k).replace("'", "[’'ʻʼ‘`]") for k in sorted(_IBORALAR, key=len, reverse=True)) + r")",
    re.IGNORECASE)


def _ibora(m):
    asl = m.group(0)
    kalit = re.sub(r"[’'ʻʼ‘`]", "'", asl.lower())
    yangi = _IBORALAR.get(kalit, asl)
    return yangi[:1].upper() + yangi[1:] if asl[:1].isupper() else yangi


def _qoshtirnoq(qator):
    """Juft "..." -> «...» (faqat juftlari to'liq bo'lsa)."""
    if qator.count('"') % 2:
        return qator
    ochiq = [True]

    def almashtir(_m):
        belgi = "«" if ochiq[0] else "»"
        ochiq[0] = not ochiq[0]
        return belgi
    return re.sub(r'"', almashtir, qator)


def _gap_boshi(qator):
    """Gap boshidagi kichik harfni katta qiladi (qator boshi va . ! ? dan keyin)."""
    def katta(m):
        return m.group(1) + m.group(2).upper()
    qator = re.sub(r"^(\s*[«\"(]?)([a-zʻ])", katta, qator)
    return re.sub(r"([.!?…]\s+[«\"(]?)([a-z])", katta, qator)


def tahrir(matn):
    """O'zbekcha tarjimani imlo va tinish belgilari bo'yicha tahrir qiladi (qatorlar soni saqlanadi)."""
    if not matn:
        return matn
    chiqish = []
    for qator in matn.split("\n"):
        if not qator.strip():
            chiqish.append(qator)
            continue
        q = atamalar.uz_imlo(qator)
        q = _IBORA_NAQSHI.sub(_ibora, q)
        q = atamalar.uz_imlo(q)
        q = re.sub(r"[ \t]{2,}", " ", q)                              # qo'sh bo'shliq
        q = re.sub(r"\s+([,.;:!?…»)])", r"\1", q)                      # belgidan oldingi bo'shliq
        q = re.sub(r"([«(])\s+", r"\1", q)
        q = re.sub(r"([,;:!?])(?=[A-Za-zʻʼ«(])", r"\1 ", q)            # belgidan keyin bo'shliq
        q = re.sub(r"(?<=[a-zʻ])\.(?=[A-Z][a-z])", ". ", q)           # "gap.Keyingi" -> "gap. Keyingi"
        q = re.sub(r"(?<=\S) - (?=\S)", " — ", q)                     # chiziqcha
        q = re.sub(r"\b(\w+)( \1\b)+", r"\1", q, flags=re.IGNORECASE)  # "va va" -> "va"
        q = _qoshtirnoq(q)
        q = _gap_boshi(q)
        chiqish.append(q.strip() if qator.strip() == qator else q)
    return "\n".join(chiqish)
