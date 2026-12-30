"""Atamalar lug'ati: nomlarni tarjimadan himoyalash va ovozda to'g'ri talaffuz qilish.

Muammo:
  * Google "Rust" ni "zang", "Windows" ni "derazalar" deb tarjima qilib yuboradi.
  * Ovoz "C++" yoki "Linux" ni o'zbekcha harflar bo'yicha noto'g'ri o'qiydi.
  * O'zbekcha g' va o' harflari oddiy apostrof (') bilan yozilsa, ovoz ularni tanimaydi.

Yechim:
  1. himoya()  — tarjimadan OLDIN har bir atama XQ0X, XQ1X ... belgisiga almashtiriladi.
                 Google bunday belgilarni tarjima qilmaydi.
  2. tikla()   — tarjimadan KEYIN belgilar o'rniga asl atamalar qaytariladi.
  3. talaffuz() — FAQAT ovozga beriladigan matnda atamalar aytilishi bo'yicha yoziladi
                 ("C++" -> "si plyus plyus"). Ekrandagi matn o'zgarmaydi.
  4. uz_imlo() — o'zbekcha matnda g' / o' ni to'g'ri belgi (gʻ / oʻ) bilan yozadi.

Lug'at: malumotlar/lugat.json. Unga o'zingiz yangi so'z qo'shishingiz mumkin:
  "Kotlin": {"uz": "Kotlin", "ru": "Котлин"}
"""
import json
import re

import kod_sozlari
import texnik_lugat
from umumiy import MALUMOTLAR

LUGAT_FAYLI = MALUMOTLAR / "lugat.json"

# atama: {til: qanday aytiladi}
STANDART_LUGAT = {
    # Dasturlash tillari
    "C++": {"uz": "si plyus plyus", "ru": "си плюс плюс"},
    "C#": {"uz": "si sharp", "ru": "си шарп"},
    "C": {"uz": "si", "ru": "си"},
    "Rust": {"uz": "Rast", "ru": "Раст"},
    "Python": {"uz": "Payton", "ru": "Пайтон"},
    "JavaScript": {"uz": "Java skript", "ru": "Джаваскрипт"},
    "TypeScript": {"uz": "Tayp skript", "ru": "Тайпскрипт"},
    "Java": {"uz": "Java", "ru": "Джава"},
    "Golang": {"uz": "Go lang", "ru": "Голанг"},
    "Kotlin": {"uz": "Kotlin", "ru": "Котлин"},
    "Swift": {"uz": "Svift", "ru": "Свифт"},
    "Ruby": {"uz": "Rubi", "ru": "Руби"},
    "PHP": {"uz": "pi eych pi", "ru": "пи эйч пи"},
    "SQL": {"uz": "es kyu el", "ru": "эс кью эль"},
    "HTML": {"uz": "eych ti em el", "ru": "эйч ти эм эль"},
    "CSS": {"uz": "si es es", "ru": "си эс эс"},
    "Bash": {"uz": "Bash", "ru": "Баш"},
    # Tizimlar va dasturlar
    "Linux": {"uz": "Linuks", "ru": "Линукс"},
    "Unix": {"uz": "Yuniks", "ru": "Юникс"},
    "Ubuntu": {"uz": "Ubuntu", "ru": "Убунту"},
    "Windows": {"uz": "Vindovs", "ru": "Виндоус"},
    "macOS": {"uz": "mak o es", "ru": "мак о эс"},
    "Android": {"uz": "Android", "ru": "Андроид"},
    "iPhone": {"uz": "ayfon", "ru": "айфон"},
    "Git": {"uz": "Git", "ru": "Гит"},
    "GitHub": {"uz": "Githab", "ru": "Гитхаб"},
    "Docker": {"uz": "Doker", "ru": "Докер"},
    "Kubernetes": {"uz": "Kubernetis", "ru": "Кубернетис"},
    "PyCharm": {"uz": "Paycharm", "ru": "Пайчарм"},
    "VS Code": {"uz": "vi es kod", "ru": "ви эс код"},
    "Visual Studio": {"uz": "Vijual studio", "ru": "Вижуал студио"},
    "Django": {"uz": "Janga", "ru": "Джанго"},
    "Flask": {"uz": "Flask", "ru": "Фласк"},
    "React": {"uz": "Riakt", "ru": "Риакт"},
    "Node.js": {"uz": "Nod jey es", "ru": "Нод джей эс"},
    "Chrome": {"uz": "Krom", "ru": "Хром"},
    "Firefox": {"uz": "Fayrfoks", "ru": "Файрфокс"},
    "Arduino": {"uz": "Arduino", "ru": "Ардуино"},
    "ArduPilot": {"uz": "Ardupaylot", "ru": "Ардупайлот"},
    "Stack Overflow": {"uz": "Stek overflou", "ru": "Стек оверфлоу"},
    "W3Schools": {"uz": "dabl yu tri skuls", "ru": "дабл ю три скулз"},
    "W3 Schools": {"uz": "dabl yu tri skuls", "ru": "дабл ю три скулз"},
    "ChatGPT": {"uz": "chat ji pi ti", "ru": "чат джи пи ти"},
    "OpenAI": {"uz": "Open ey ay", "ru": "Оупен эй ай"},
    # Kompaniyalar
    "Microsoft": {"uz": "Maykrosoft", "ru": "Майкрософт"},
    "Google": {"uz": "Gugl", "ru": "Гугл"},
    "YouTube": {"uz": "Yutub", "ru": "Ютуб"},
    "Apple": {"uz": "Epl", "ru": "Эппл"},
    "Nvidia": {"uz": "Envidia", "ru": "Энвидиа"},
    "Intel": {"uz": "Intel", "ru": "Интел"},
    "AMD": {"uz": "ey em di", "ru": "эй эм ди"},
    # Qisqartmalar
    "CPU": {"uz": "si pi yu", "ru": "си пи ю"},
    "GPU": {"uz": "ji pi yu", "ru": "джи пи ю"},
    "API": {"uz": "ey pi ay", "ru": "эй пи ай"},
    "AI": {"uz": "ey ay", "ru": "эй ай"},
    "USB": {"uz": "yu es bi", "ru": "ю эс би"},
    # Ismlar
    "Linus Torvalds": {"uz": "Linus Torvalds", "ru": "Линус Торвальдс"},
    "Torvalds": {"uz": "Torvalds", "ru": "Торвальдс"},
    "Bjarne Stroustrup": {"uz": "Byarne Straustrup", "ru": "Бьярне Страуструп"},
    "Stroustrup": {"uz": "Straustrup", "ru": "Страуструп"},
    "Guido van Rossum": {"uz": "Gido van Rossum", "ru": "Гвидо ван Россум"},
    "Bill Gates": {"uz": "Bill Geyts", "ru": "Билл Гейтс"},
    "Steve Jobs": {"uz": "Stiv Jobs", "ru": "Стив Джобс"},
    "Elon Musk": {"uz": "Ilon Mask", "ru": "Илон Маск"},
    "Cherno": {"uz": "Cherno", "ru": "Черно"},
}

# Turkcha talaffuz (turk harflari bilan qanday o'qilishi)
_TURKCHA = {
    "C++": "si plas plas", "C#": "si şarp", "C": "si", "Rust": "Rast", "Python": "Paytın",
    "JavaScript": "Cava skript", "TypeScript": "Tayp skript", "Java": "Cava", "Golang": "Go leng",
    "Kotlin": "Kotlin", "Swift": "Svift", "Ruby": "Rubi", "PHP": "pi eyç pi", "SQL": "es kyu el",
    "HTML": "eyç ti em el", "CSS": "si es es", "Bash": "Beş", "Linux": "Linuks", "Unix": "Yuniks",
    "Ubuntu": "Ubuntu", "Windows": "Vindovs", "macOS": "mek o es", "Android": "Android", "iPhone": "ayfon",
    "Git": "Git", "GitHub": "Git hab", "Docker": "Doker", "Kubernetes": "Kubernetis", "PyCharm": "Pay çarm",
    "VS Code": "vi es kod", "Visual Studio": "Vijual stüdyo", "Django": "Cengo", "Flask": "Flask",
    "React": "Riekt", "Node.js": "Nod cey es", "Chrome": "Krom", "Firefox": "Fayırfoks", "Arduino": "Arduino",
    "ArduPilot": "Ardu paylot", "Stack Overflow": "Stek overflov", "W3Schools": "dabılyu tri skuls",
    "W3 Schools": "dabılyu tri skuls", "ChatGPT": "çet ci pi ti", "OpenAI": "Opın ey ay",
    "Microsoft": "Maykrosoft", "Google": "Gugıl", "YouTube": "Yutub", "Apple": "Epıl", "Nvidia": "Envidya",
    "Intel": "İntel", "AMD": "ey em di", "CPU": "si pi yu", "GPU": "ci pi yu", "API": "ey pi ay", "AI": "ey ay",
    "USB": "yu es bi", "Linus Torvalds": "Linus Torvalds", "Torvalds": "Torvalds",
    "Bjarne Stroustrup": "Byarne Straustrup", "Stroustrup": "Straustrup", "Guido van Rossum": "Gido van Rossum",
    "Bill Gates": "Bil Geyts", "Steve Jobs": "Stiv Cobs", "Elon Musk": "İlon Mask", "Cherno": "Çerno",
}
for _atama, _aytilishi in _TURKCHA.items():
    STANDART_LUGAT.setdefault(_atama, {})["tr"] = _aytilishi

# O'zbekcha / ruscha qo'shimchalar: "Linuxda", "C++ni", "Linux-е" ham tanilsin
_QOSHIMCHA = (r"(?:[-'’ʼ]?(?:larning|larni|larda|lardan|larga|lar|ning|dagi|dan|da|ga|ka|qa|ni|dir|dek|day|cha|chi|"
              r"ами|ах|ам|ом|ой|ов|ем|ым|а|у|е|ы|ю|я))?")
_BELGI = re.compile(r"X\s?Q\s?(\d+)\s?X", re.IGNORECASE)


def lugat():
    """Standart lug'at + foydalanuvchi lug'ati (malumotlar/lugat.json). Har safar yangidan o'qiladi,
    shuning uchun faylni o'zgartirsangiz, dasturni qayta ochish shart emas."""
    natija = {k: dict(v) for k, v in STANDART_LUGAT.items()}
    try:
        if not LUGAT_FAYLI.exists():
            LUGAT_FAYLI.parent.mkdir(parents=True, exist_ok=True)
            LUGAT_FAYLI.write_text(json.dumps(STANDART_LUGAT, ensure_ascii=False, indent=2), encoding="utf-8")
        foydalanuvchi = json.loads(LUGAT_FAYLI.read_text(encoding="utf-8"))
        for atama, talaffuzlar in foydalanuvchi.items():
            if isinstance(talaffuzlar, dict):
                natija.setdefault(atama, {}).update({t: str(m) for t, m in talaffuzlar.items()})
    except (OSError, ValueError):
        pass   # fayl buzilgan bo'lsa ham dastur ishlayversin
    return natija


def _naqsh(atama, qoshimcha_bilan):
    """Atama uchun qidiruv naqshi.
    Birinchi harf aynan mos kelishi kerak: "Rust" (til) topiladi, "rust" (zang) esa yo'q.
    Qolgan harflar katta-kichikligi muhim emas: "Javascript", "Github" ham topiladi.
    Qisqa va bosh harfli atamalar (C, AI, CPU) faqat aynan shunday yozilganda topiladi."""
    bosh = r"(?<![\w+#.°])"
    oxir = r"(?=" + _QOSHIMCHA + r"(?![\w+#]))" if qoshimcha_bilan else r"(?![\w+#])"
    if len(atama) <= 3 or atama.isupper():
        tana = re.escape(atama)
    else:
        tana = re.escape(atama[0]) + "(?i:" + re.escape(atama[1:]) + ")"
    return re.compile(bosh + tana + oxir)


def _atamalar_tartibda(lugat_):
    # Uzunlari oldin: "Linus Torvalds" "Torvalds" dan, "C++" "C" dan oldin almashtirilsin
    return sorted(lugat_, key=len, reverse=True)


def himoya(matn, texnik=None):
    """Atamalarni XQ<n>X belgilariga almashtiradi. (yangi_matn, {n: asl_atama}) qaytaradi.
    texnik — maqsad til (faqat dasturlash darsida beriladi): kod so'zlari ("if", "bool", "true") ham o'z holida
    qoladi, "uz" bo'lsa atamalarning o'zbekchasi ("loop" -> "sikl") qo'yiladi."""
    xarita = {}

    def belgi(asl):
        n = len(xarita)
        xarita[n] = asl
        return f"XQ{n}X"
    if texnik:
        matn = kod_sozlari.kodni_himoyala(matn, belgi)
    for atama in _atamalar_tartibda(lugat()):
        matn = _naqsh(atama, False).sub(lambda m: belgi(m.group(0)), matn)
    if texnik == "uz":
        matn = texnik_lugat.NAQSH.sub(lambda m: belgi(texnik_lugat.ozbekchasi(m.group(0))), matn)
    if texnik:
        matn = kod_sozlari.himoyala(matn, belgi, texnik)
    return matn, xarita


def tikla(matn, xarita):
    """Belgilarni asl atamalarga qaytaradi. (matn, hammasi_joyidami) qaytaradi."""
    topilgan = set()

    def almashtir(m):
        n = int(m.group(1))
        if n not in xarita:
            return m.group(0)
        topilgan.add(n)
        return xarita[n]

    natija = _BELGI.sub(almashtir, matn)
    return natija, topilgan == set(xarita) and not _BELGI.search(natija)


def uz_imlo(matn):
    """O'zbekcha imlo: g' / o' -> gʻ / oʻ, so'z ichidagi tutuq belgisi -> ʼ (ma'lumot -> maʼlumot)."""
    matn = re.sub(r"([oOgG])[’'‘`ʼʻ]", "\\1ʻ", matn)
    return re.sub(r"(?<=\w)[’'`‘](?=\w)", "ʼ", matn)


# ---------- Raqamlarni so'z bilan yozish ----------
# Ovoz "1400" ni ba'zan "14 O O" deb o'qiydi. So'z bilan yozilsa, adashmaydi.
_BIRLAR = ["nol", "bir", "ikki", "uch", "to'rt", "besh", "olti", "yetti", "sakkiz", "to'qqiz"]
_ONLAR = ["", "o'n", "yigirma", "o'ttiz", "qirq", "ellik", "oltmish", "yetmish", "sakson", "to'qson"]
_KATTA = [(10 ** 12, "trillion"), (10 ** 9, "milliard"), (10 ** 6, "million"), (1000, "ming")]


def son_uz(n):
    """Butun sonni o'zbekcha so'z bilan: 1400 -> "bir ming to'rt yuz"."""
    if n == 0:
        return "nol"
    qismlar = []
    for qiymat, nom in _KATTA:
        if n >= qiymat:
            qismlar += [son_uz(n // qiymat), nom]
            n %= qiymat
    if n >= 100:
        if n // 100 > 1:
            qismlar.append(_BIRLAR[n // 100])
        qismlar.append("yuz")
        n %= 100
    if n >= 10:
        qismlar.append(_ONLAR[n // 10])
        n %= 10
    if n:
        qismlar.append(_BIRLAR[n])
    return " ".join(qismlar)


def tartib_uz(n):
    """Tartib son: 1 -> birinchi, 2 -> ikkinchi, 1400 -> bir ming to'rt yuzinchi."""
    soz = son_uz(n)
    return soz + ("nchi" if soz[-1] in "aeiou" else "inchi")


_BIRLAR_TR = ["sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
_ONLAR_TR = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
_KATTA_TR = [(10 ** 12, "trilyon"), (10 ** 9, "milyar"), (10 ** 6, "milyon"), (1000, "bin")]


def son_tr(n):
    """Butun sonni turkcha so'z bilan: 1400 -> "bin dört yüz" (yüz va bin oldidan "bir" aytilmaydi)."""
    if n == 0:
        return "sıfır"
    qismlar = []
    for qiymat, nom in _KATTA_TR:
        if n >= qiymat:
            if not (nom == "bin" and n // qiymat == 1):
                qismlar.append(son_tr(n // qiymat))
            qismlar.append(nom)
            n %= qiymat
    if n >= 100:
        if n // 100 > 1:
            qismlar.append(_BIRLAR_TR[n // 100])
        qismlar.append("yüz")
        n %= 100
    if n >= 10:
        qismlar.append(_ONLAR_TR[n // 10])
        n %= 10
    if n:
        qismlar.append(_BIRLAR_TR[n])
    return " ".join(qismlar)


def _son_ru(n, tartib=False):
    try:
        from num2words import num2words
        return num2words(n, lang="ru", to="ordinal" if tartib else "cardinal")
    except (ImportError, NotImplementedError, ValueError):
        return None


_SON = re.compile(
    r"(?<![\w.,:+#])"
    r"(?P<butun>\d{1,3}(?:,\d{3})+|\d+)"          # 1400, 1,400 (inglizcha minglik vergul)
    r"(?:(?P<vaqt>:\d{2})|(?P<kasr>[.,]\d+))?"     # 14:00 yoki 14.5 / 14,5
    r"(?P<foiz>\s?%)?"
    r"(?P<tartib>-(?:(?:i?n)?chi(?!\w)|(?=[^\W\d_])))?"   # 1400-yil, 2-dars, 3-chi (1400-1500 emas)
    r"(?(tartib)|(?![\w]))")


# ---------- O'lchov birliklari va pul ----------
# Ovoz "16km" ni harflab o'qiydi. Son + birlik to'liq so'z bilan yoziladi: "o'n olti kilometr".
# uz/tr: "{n}" o'rniga son qo'yiladi (bu tillarda sondan keyin ko'plik qo'shimchasi yo'q).
# ru: (1 ta uchun, 2–4 ta uchun, 5+ ta uchun) — "1 километр", "2 километра", "16 километров".
_BIRLIKLAR = {
    "km": ("{n} kilometr", ("{n} километр", "{n} километра", "{n} километров"), "{n} kilometre"),
    "km/h": ("soatiga {n} kilometr", ("{n} километр в час", "{n} километра в час", "{n} километров в час"), "saatte {n} kilometre"),
    "mph": ("soatiga {n} mil", ("{n} миля в час", "{n} мили в час", "{n} миль в час"), "saatte {n} mil"),
    "cm": ("{n} santimetr", ("{n} сантиметр", "{n} сантиметра", "{n} сантиметров"), "{n} santimetre"),
    "mm": ("{n} millimetr", ("{n} миллиметр", "{n} миллиметра", "{n} миллиметров"), "{n} milimetre"),
    "kg": ("{n} kilogramm", ("{n} килограмм", "{n} килограмма", "{n} килограммов"), "{n} kilogram"),
    "mg": ("{n} milligramm", ("{n} миллиграмм", "{n} миллиграмма", "{n} миллиграммов"), "{n} miligram"),
    "TB": ("{n} terabayt", ("{n} терабайт", "{n} терабайта", "{n} терабайт"), "{n} terabayt"),
    "GB": ("{n} gigabayt", ("{n} гигабайт", "{n} гигабайта", "{n} гигабайт"), "{n} gigabayt"),
    "MB": ("{n} megabayt", ("{n} мегабайт", "{n} мегабайта", "{n} мегабайт"), "{n} megabayt"),
    "KB": ("{n} kilobayt", ("{n} килобайт", "{n} килобайта", "{n} килобайт"), "{n} kilobayt"),
    "GHz": ("{n} gigagers", ("{n} гигагерц", "{n} гигагерца", "{n} гигагерц"), "{n} gigahertz"),
    "MHz": ("{n} megagers", ("{n} мегагерц", "{n} мегагерца", "{n} мегагерц"), "{n} megahertz"),
    "Hz": ("{n} gers", ("{n} герц", "{n} герца", "{n} герц"), "{n} hertz"),
    "ms": ("{n} millisoniya", ("{n} миллисекунда", "{n} миллисекунды", "{n} миллисекунд"), "{n} milisaniye"),
    "min": ("{n} daqiqa", ("{n} минута", "{n} минуты", "{n} минут"), "{n} dakika"),
    "px": ("{n} piksel", ("{n} пиксель", "{n} пикселя", "{n} пикселей"), "{n} piksel"),
    "fps": ("soniyasiga {n} kadr", ("{n} кадр в секунду", "{n} кадра в секунду", "{n} кадров в секунду"), "saniyede {n} kare"),
    "mAh": ("{n} milliamper-soat", ("{n} миллиампер-час", "{n} миллиампер-часа", "{n} миллиампер-часов"), "{n} miliamper saat"),
    "W": ("{n} vatt", ("{n} ватт", "{n} ватта", "{n} ватт"), "{n} vat"),
    "°C": ("{n} daraja", ("{n} градус", "{n} градуса", "{n} градусов"), "{n} derece"),
    "°F": ("Farengeyt bo'yicha {n} daraja", ("{n} градус по Фаренгейту", "{n} градуса по Фаренгейту", "{n} градусов по Фаренгейту"), "{n} Fahrenhayt derece"),
    "$": ("{n} dollar", ("{n} доллар", "{n} доллара", "{n} долларов"), "{n} dolar"),
    "€": ("{n} yevro", ("{n} евро", "{n} евро", "{n} евро"), "{n} avro"),
    "£": ("{n} funt sterling", ("{n} фунт", "{n} фунта", "{n} фунтов"), "{n} sterlin"),
    "₽": ("{n} rubl", ("{n} рубль", "{n} рубля", "{n} рублей"), "{n} ruble"),
}
_RU_AYOLCHA = {"min", "ms"}          # "одна минута", "две минуты"
# Tarjimada uchraydigan yozilishlar -> asosiy birlik
_TAXALLUSLAR = {
    "km": "km", "км": "km", "km/h": "km/h", "km/soat": "km/h", "km/s": "km/h", "км/ч": "km/h", "km/sa": "km/h",
    "mph": "mph", "cm": "cm", "sm": "cm", "см": "cm", "mm": "mm", "мм": "mm", "kg": "kg", "кг": "kg",
    "mg": "mg", "мг": "mg", "tb": "TB", "тб": "TB", "gb": "GB", "гб": "GB", "mb": "MB", "мб": "MB",
    "kb": "KB", "кб": "KB", "ghz": "GHz", "ггц": "GHz", "mhz": "MHz", "мгц": "MHz", "hz": "Hz", "гц": "Hz",
    "ms": "ms", "мс": "ms", "min": "min", "мин": "min", "daq": "min", "dk": "min", "px": "px", "fps": "fps",
    "mah": "mAh", "мач": "mAh", "w": "W", "вт": "W", "°c": "°C", "°f": "°F",
}
_SON_QISMI = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:[.,]\d+)?"
_BIRLIK_NAQSHI = re.compile(
    r"(?<![\w.,:+#])(?P<son>" + _SON_QISMI + r")\s?(?P<birlik>"
    + "|".join(re.escape(t) for t in sorted(_TAXALLUSLAR, key=len, reverse=True)) + r")"
    r"(?P<qosh>dan|da|ga|ni|ning|dagi|lik|cha)?(?![\w/])",
    re.IGNORECASE)
_PUL_NAQSHI = re.compile(r"(?P<belgi>[$€£₽])\s?(?P<son>" + _SON_QISMI + r")(?![\w])|"
                         r"(?<![\w.,])(?P<son2>" + _SON_QISMI + r")\s?(?P<belgi2>[$€£₽])")


def _ru_shakl(son, shakllar):
    if not re.fullmatch(r"\d+", son):
        return shakllar[1]                      # kasr son: "16,5 километра"
    n = int(son)
    if 11 <= n % 100 <= 14:
        return shakllar[2]
    return shakllar[0] if n % 10 == 1 else shakllar[1] if 2 <= n % 10 <= 4 else shakllar[2]


def _birlik_bilan(son, birlik, til):
    """'16', 'km', 'uz' -> "o'n olti kilometr"."""
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+", son):        # 1,400 — inglizcha minglik vergul
        son = son.replace(",", "")
    sozda = raqamlarni_soz(son, til, birliklarsiz=True)
    uz, ru, tr = _BIRLIKLAR[birlik]
    if til == "ru":
        if birlik in _RU_AYOLCHA:
            sozda = re.sub(r"(?:^|(?<= ))один$", "одна", re.sub(r"(?:^|(?<= ))два$", "две", sozda))
        return _ru_shakl(son, ru).format(n=sozda)
    return (uz if til == "uz" else tr).format(n=sozda)


def raqamlarni_soz(matn, til, birliklarsiz=False):
    """Matndagi raqamlarni so'z bilan yozadi (faqat ovoz uchun)."""
    if til not in ("uz", "ru", "tr"):
        return matn
    if not birliklarsiz:                      # avval son + birlik ("16km", "$16") birga
        matn = _PUL_NAQSHI.sub(lambda m: _birlik_bilan(m.group("son") or m.group("son2"),
                                                       m.group("belgi") or m.group("belgi2"), til), matn)
        matn = _BIRLIK_NAQSHI.sub(lambda m: _birlik_bilan(m.group("son"), _TAXALLUSLAR[m.group("birlik").lower()], til)
                                  + (m.group("qosh") or ""), matn)
    if til == "tr":                          # turkchada foiz oldinda yoziladi: %50 -> yüzde elli
        matn = re.sub(r"%\s?(?=\d)", "yüzde ", matn)

    def almashtir(m):
        butun = int(m.group("butun").replace(",", ""))
        if til == "tr":
            if m.group("vaqt"):
                daqiqa = int(m.group("vaqt")[1:])
                natija = f"{son_tr(butun)} {son_tr(daqiqa) if daqiqa else 'sıfır sıfır'}"
            elif m.group("kasr"):
                kasr = m.group("kasr")[1:]
                natija = f"{son_tr(butun)} virgül " + (son_tr(int(kasr)) if not kasr.startswith("0")
                                                       else " ".join(_BIRLAR_TR[int(r)] for r in kasr))
            else:
                natija = son_tr(butun)
            if m.group("foiz"):
                natija = "yüzde " + natija
            return natija + (m.group("tartib") or "")
        if til == "ru":
            if m.group("vaqt"):
                daqiqa = int(m.group("vaqt")[1:])
                natija = f"{_son_ru(butun)} {_son_ru(daqiqa) if daqiqa else 'ноль ноль'}"
            elif m.group("kasr"):
                natija = _son_ru(float(m.group("butun").replace(",", "") + "." + m.group("kasr")[1:]))
            else:
                natija = _son_ru(butun)
            if natija is None:
                return m.group(0)
            if m.group("foiz"):
                natija += " процентов"
            return natija + (m.group("tartib") or "")

        if m.group("vaqt"):
            daqiqa = int(m.group("vaqt")[1:])
            natija = f"{son_uz(butun)} {son_uz(daqiqa) if daqiqa else 'nol-nol'}"
        elif m.group("kasr"):
            kasr = m.group("kasr")[1:]
            maxraj = {1: "o'ndan", 2: "yuzdan", 3: "mingdan"}.get(len(kasr))
            natija = (f"{son_uz(butun)} butun {maxraj} {son_uz(int(kasr))}" if maxraj
                      else f"{son_uz(butun)} butun " + " ".join(_BIRLAR[int(r)] for r in kasr))
        elif m.group("tartib"):
            return tartib_uz(butun) + ("" if m.group("tartib").endswith("chi") else " ")
        else:
            natija = son_uz(butun)
        return f"{natija} foiz" if m.group("foiz") else natija

    return _SON.sub(almashtir, matn)


# ---------- Yolg'iz harflar va kod so'zlari ----------
# O'zbekcha ovoz "x" ni "xi", "y" ni "yi" deb o'qiydi. Matematikadagi nomi bilan yozamiz.
# "a", "e", "o" o'zi ham to'g'ri o'qiladi; "u" esa o'zbekcha so'z (u keldi) — ularga tegmaymiz.
_HARFLAR = {
    "uz": {"x": "iks", "y": "igrek", "z": "zet", "b": "bi", "c": "si", "d": "di", "f": "ef", "g": "ji", "h": "eych",
           "i": "ay", "j": "jey", "k": "key", "l": "el", "m": "em", "n": "en", "p": "pi", "q": "kyu", "r": "ar",
           "s": "es", "t": "ti", "v": "vi", "w": "dabl yu"},
    "ru": {"x": "икс", "y": "игрек", "z": "зет", "i": "ай", "j": "джей", "k": "кей", "n": "эн"},
    "tr": {"x": "iks", "q": "kyu", "w": "dabılyu"},
}
HARF_NOMLARI = _HARFLAR["uz"]
# Tarjimada inglizcha qolib ketgan kod so'zlari. Lug'atdan farqi: bular tarjimadan HIMOYALANMAYDI
# ("list" oddiy gapda "ro'yxat" bo'laversin), faqat matnda inglizcha tursa, to'g'ri o'qiladi.
KOD_SOZLARI = {
    "print": "print", "input": "input", "while": "vayl", "for": "for", "if": "if", "else": "els", "elif": "elif",
    "true": "tru", "false": "fols", "none": "nan", "null": "nal", "return": "ritorn", "break": "breyk",
    "continue": "kontinyu", "def": "def", "class": "klas", "import": "import", "list": "list", "tuple": "tapl",
    "dict": "dikt", "string": "string", "int": "int", "integer": "intejer", "float": "flout", "double": "dabl",
    "bool": "bul", "boolean": "bulean", "char": "char", "void": "void", "array": "arrey", "loop": "lup",
    "range": "reynj", "file": "fayl", "code": "kod", "size": "sayz", "type": "tayp", "value": "velyu",
    "name": "neym", "key": "ki", "index": "indeks", "append": "append", "try": "tray", "except": "eksept",
    "update": "apdeyt", "download": "daunlod", "software": "softver", "hardware": "hardver", "framework": "freymvork",
    "compiler": "kompayler", "debug": "dibag", "frontend": "frontend", "backend": "bekend", "github": "githab",
    "json": "jeyson", "url": "yu ar el", "http": "eych ti ti pi", "https": "eych ti ti pi es", "ssh": "es es eych",
    "dns": "di en es", "xml": "eks em el", "pdf": "pi di ef", "csv": "si es vi", "ide": "ay di i", "id": "ay di",
    "ui": "yu ay", "gui": "gui", "oop": "o o pi", "ssd": "es es di", "gps": "ji pi es", "led": "led",
    "pwm": "pi dabl yu em", "cout": "si aut", "xor": "iks or", "and": "end", "bitwise": "bitvayz", "unsigned": "ansaynd", "signed": "saynd", "cin": "si in", "cerr": "si er", "endl": "end el", "std": "es ti di",
    "nullptr": "nal pointer", "printf": "print ef", "scanf": "skan ef", "str": "string", "const": "konst",
    "struct": "strakt", "enum": "inam", "namespace": "neymspeys", "iostream": "ay ou strim", "sizeof": "sayz of",
    "len": "len", "main": "meyn", "init": "init", "self": "self", "switch": "svich", "case": "keys",
    "default": "difolt", "catch": "kech", "throw": "trou", "public": "pablik", "private": "prayvit",
    "protected": "protektid", "static": "statik", "lambda": "lambda", "yield": "yild", "raise": "reyz",
    "assert": "asert", "pass": "pas", "finally": "faynali", "args": "args", "kwargs": "kvargs", "async": "eysink",
    "await": "eveyt", "typedef": "tayp def", "constexpr": "konst ekspr", "bools": "bullar", "strings": "stringlar",
    "ints": "intlar", "chars": "charlar", "floats": "floutlar", "tuples": "tapllar", "booleans": "bulean qiymatlar", "wi-fi": "vay fay", "wifi": "vay fay",
}
_KOD_NAQSHI = re.compile(
    r"(?<![\w'’ʻʼ‘`])(" + "|".join(re.escape(k) for k in sorted(KOD_SOZLARI, key=len, reverse=True)) + r")"
    r"(?=" + _QOSHIMCHA + r"(?![\w'’ʻʼ‘`]))", re.IGNORECASE)
_KELISHIK = r"(?:ning|lar|dagi|dan|da|ga|ka|ni|chi|inchi|dir)"
_APOSTROF = "'’ʻʼ‘`"
# x, y, z — o'zgaruvchi va o'qlar: "2x", "x1", "x-ni", "self.x" ham tanilsin. "X asr" (rim raqami) esa yo'q
_XYZ = re.compile(rf"(?<![^\W\d])(?<![{_APOSTROF}])([xyzXYZ])(?=\d|[-{_APOSTROF}]?{_KELISHIK}?(?![^\W\d{_APOSTROF}]))"
                  r"(?!\s+(?:asr|bob\b))")
# Qolgan harflar faqat butunlay yolg'iz tursa. Sondan keyin birlik bo'ladi ("5 m"), "A. Navoiy" — ism
_HARF = re.compile(rf"(?<![\w.°/\\:{_APOSTROF}-])(?<!\d )([b-df-hj-np-tvwB-DF-HJ-NP-TVWi])"
                   rf"(?=[-{_APOSTROF}]{_KELISHIK}(?!\w)|(?![\w{_APOSTROF}:/\\-]))"
                   r"(?!\.\s?[A-ZА-Я]|\s+(?:asr|bob\b))")
_OLCHAM = re.compile(r"(?<=\d)\s?[xX×]\s?(?=\d)")            # 1920x1080


# O'zbekcha yozuvdagi aytilishni kirill va turk yozuviga o'tkazish ("vayl" -> "вайл")
_KIRILL = {"sh": "ш", "ch": "ч", "ya": "я", "yu": "ю", "yo": "ё", "ye": "е", "a": "а", "b": "б", "d": "д", "e": "э", "f": "ф", "g": "г",
           "h": "х", "i": "и", "j": "дж", "k": "к", "l": "л", "m": "м", "n": "н", "o": "о", "p": "п", "q": "к", "r": "р",
           "s": "с", "t": "т", "u": "у", "v": "в", "y": "й", "z": "з"}
_TURK = {"sh": "ş", "ch": "ç", "j": "c"}
_TURKCHA_SOZLAR = {"file", "def", "for", "main", "led", "class", "pass", "and", "string"}      # turkchada boshqa so'z yoki o'zi to'g'ri


def _kod_aytilishi(soz, til):
    uz = KOD_SOZLARI[soz.lower()]
    if til == "uz":
        return uz
    if til == "tr":
        return soz if soz.lower() in _TURKCHA_SOZLAR else re.sub("sh|ch|j", lambda m: _TURK[m.group(0)], uz)
    if uz.endswith("lar") and soz.lower().endswith("s"):
        return soz                                       # ruscha ko'plik boshqacha
    kirill = re.sub("|".join(sorted(_KIRILL, key=len, reverse=True)), lambda m: _KIRILL[m.group(0)], uz)
    return re.sub(r"(?<=[бвгдзклмнпрстфхчш])э", "е", kirill)


_AMALLAR = [("==", "teng"), ("!=", "teng emas"), (">=", "katta yoki teng"), ("<=", "kichik yoki teng"),
            ("&&", "end"), ("||", "or")]


def _belgilarni_soz(matn):
    """x == 5 -> x teng 5. Yolg'iz > va < faqat son yoki bitta harf oldida ("Sozlamalar > Ekran" emas)."""
    for belgi, soz in _AMALLAR:
        matn = re.sub(rf"(?<=[\w)\]\"'])\s*{re.escape(belgi)}\s*(?=[\w(\"'!-])", f" {soz} ", matn)
    matn = re.sub(r"(?<=[\w)\]])\s+=\s+(?=[\w(\"'\[-])", " teng ", matn)
    for belgi, soz in ((">", "katta"), ("<", "kichik")):
        matn = re.sub(rf"(?<=[\w)])\s+{belgi}\s+(?=\d|[a-zA-Z]\b)", f" {soz} ", matn)
    return re.sub(r"(?<=\w)::(?=\w)", " ", matn)


def harflarni_soz(matn, til):
    """Yolg'iz lotin harflari va kod so'zlarini aytilishi bo'yicha yozadi (faqat ovoz uchun)."""
    nomlar = _HARFLAR.get(til)
    if not nomlar:
        return matn
    if til == "uz":
        matn = _belgilarni_soz(matn)
    matn = _KOD_NAQSHI.sub(lambda m: _kod_aytilishi(m.group(1), til), matn)
    matn = _OLCHAM.sub({"uz": " ga ", "ru": " на ", "tr": " çarpı "}[til], matn)

    def almashtir(m):
        nom = nomlar.get(m.group(1).lower())
        if not nom:
            return m.group(0)
        oldi = " " if m.start() and matn[m.start() - 1].isdigit() else ""       # 2x -> 2 iks
        keyin = " " if matn[m.end():m.end() + 1].isdigit() else ""               # x1 -> iks 1
        return oldi + nom + keyin
    matn = _HARF.sub(almashtir, _XYZ.sub(almashtir, matn))
    # "iks-ni" -> "iksni": chiziqchada ovoz to'xtab qolmasin
    return re.sub(rf"\b({'|'.join(nomlar.values())})[-{_APOSTROF}](?={_KELISHIK}\b)", r"\1", matn)


def talaffuz(matn, til):
    """Ovozga beriladigan matn: atamalar aytilishi bo'yicha, raqamlar so'z bilan yoziladi."""
    lug = lugat()
    for atama in _atamalar_tartibda(lug):
        aytilishi = lug[atama].get(til)
        if aytilishi:
            matn = _naqsh(atama, True).sub(lambda _m, a=aytilishi: a, matn)
    matn = harflarni_soz(matn, til)
    matn = raqamlarni_soz(matn, til)
    return uz_imlo(matn) if til == "uz" else matn
