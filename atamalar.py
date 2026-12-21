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
    bosh = r"(?<![\w+#.])"
    oxir = r"(?=" + _QOSHIMCHA + r"(?![\w+#]))" if qoshimcha_bilan else r"(?![\w+#])"
    if len(atama) <= 3 or atama.isupper():
        tana = re.escape(atama)
    else:
        tana = re.escape(atama[0]) + "(?i:" + re.escape(atama[1:]) + ")"
    return re.compile(bosh + tana + oxir)


def _atamalar_tartibda(lugat_):
    # Uzunlari oldin: "Linus Torvalds" "Torvalds" dan, "C++" "C" dan oldin almashtirilsin
    return sorted(lugat_, key=len, reverse=True)


def himoya(matn):
    """Atamalarni XQ<n>X belgilariga almashtiradi. (yangi_matn, {n: asl_atama}) qaytaradi."""
    xarita = {}
    for atama in _atamalar_tartibda(lugat()):
        def almashtir(m):
            n = len(xarita)
            xarita[n] = m.group(0)
            return f"XQ{n}X"
        matn = _naqsh(atama, False).sub(almashtir, matn)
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


def raqamlarni_soz(matn, til):
    """Matndagi raqamlarni so'z bilan yozadi (faqat ovoz uchun)."""
    if til not in ("uz", "ru", "tr"):
        return matn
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


def talaffuz(matn, til):
    """Ovozga beriladigan matn: atamalar aytilishi bo'yicha, raqamlar so'z bilan yoziladi."""
    lug = lugat()
    for atama in _atamalar_tartibda(lug):
        aytilishi = lug[atama].get(til)
        if aytilishi:
            matn = _naqsh(atama, True).sub(lambda _m, a=aytilishi: a, matn)
    matn = raqamlarni_soz(matn, til)
    return uz_imlo(matn) if til == "uz" else matn
