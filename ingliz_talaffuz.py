"""Tarjimada inglizcha qolgan so'zlarni ovoz uchun avtomatik to'g'rilaydi: "while" -> "vayl".

Har bir so'zni qo'lda kiritish shart emas: 117 ming so'zning aytilishi malumot/ingliz_talaffuz.txt.gz da
(Carnegie Mellon universitetining ochiq CMUdict lug'atidan, dev/talaffuz_yasa.py yasagan).

So'z inglizcha ekanini ASL MATN aytadi: tarjimadagi so'z inglizcha gapda ham xuddi shunday turgan bo'lsa,
demak, u tarjima qilinmagan. O'zbekchada ham bor so'zlarga (men, son, video, internet) tegilmaydi.
Faqat ovozga beriladigan matn o'zgaradi, ekrandagisi emas."""
import functools
import gzip
import re

from umumiy import DASTUR_PAPKASI

import atamalar

FAYL = DASTUR_PAPKASI / "malumot" / "ingliz_talaffuz.txt.gz"

# O'zbekchada ham shunday yoziladigan yoki o'zbekcha o'qilishi to'g'ri bo'lgan so'zlar
_OZBEKCHA = set("""
men sen biz siz ham son kim tun tuz ish ot it et ol bir ber bor on in to or no ha yo uy oy och ona ota ana aka uka til
bosh kun yil bob bot gap hal har kam ko kuch kut lar ma mana mi min ming mos nom ni ning ong orta past rang sana shu
si soni sor surat ta tor turi turk uni ya yer yon zang zich jim joy jami ich ichi holda ga da dan de deb agar ama amal
band bas bat bay be bel besh bit bo boy bur but dam dard dil dim don dor dost gul gal gaz han hech hid hisob hol hop
i kabi kal kar kasb kat kel ket kir kishi kitob kon kop kor kul kunda lab lak lob lot mal mard marta mehr mix moy muz
nam nega nur obi ola olam olim osh osha oz pay pand pir pul qat ra raf rad sabab saf sal salt sari sar sen ser sir sim
sob sol son sot sovuq suv tam tan tar tash tez tik tim tish tog tom top tot tus un unda ur us vaqt xa xo yangi yo yoz
zar zor bank bar disk dollar evro film filtr forma format fond foto graf grant internet kanal kapital karta katalog
klub kod kredit kub lampa limit logo marker material media menyu metal metr metro mini minus model modul moment
monitor motor modem album alarm analog arab argument aroma asfalt atom audio avto avtor balans ball banan bandit
bankir barometr basketbol baton blok bomba bonus brend broker bufer direktor diplom dialog dizel dokument doktor
donor drama effekt ekran eksport element email fakt faks festival filial final firma forum futbol garant gazon
general generator gram gol gorizontal hotel import index indikator indeks individual inspektor instrument
integral interval interfeys jurnal kafe kalendar kamera kandidat kino klinika kollej kombinat komfort kompakt
kontakt kontekst kontinent kontrol konvert korpus kurs laborant lager lider lift magnit manual maksimal minimal
matematik memorial mikrofon million milliard mineral minut mister mitting monument museum muzey natural neytral
nol norma normal nota notebook novator nomer operator optik orbita original park parlament partner patent plan
planet plastik platforma plus port portal portfel portret post poster potensial premium press printer problem
produkt professor profil prognoz program progress protokol puls radar radio radius raketa reklama remont rezerv
restoran robot rol roman sekund sekretar sektor semestr sensor server servis sigma signal simbol sintez sport
standart start status stol stop student studio sum super start tablet taksi talant tank tarif teatr telefon
temperatura tennis terminal test tonna total transport trend trillion tunnel turist turnir ultra unikal
universal vagon variant vertikal veto video virtual virus visual vital vulkan zona zoom ok
""".split())
_QOSH = re.compile(r"[-'’ʼ]?(?:lar)?(?:imiz|ingiz|im|ing|si|i)?(?:ning|ni|ga|ka|qa|dagi|dan|da|cha|chi|dir|dek|day|lik|li)?"
                   r"(?:gi)?")
_QOSH_QISQA = re.compile(r"[-'’ʼ]?(?:lar)?(?:ning|ni|ga|ka|qa|dagi|dan|da|dir|dek)")     # "app" + "ni"; "end" + "i" emas
_SOZ = re.compile(r"[A-Za-z]+(?:[-'’ʼʻ][A-Za-z]+)*")


@functools.lru_cache(maxsize=1)
def lugat():
    try:
        with gzip.open(FAYL, "rt", encoding="utf-8") as f:
            return dict(q.rstrip("\n").split("\t") for q in f)
    except (OSError, ValueError):
        return {}                       # fayl yo'q — ovoz oldingidek o'qiydi


def _harflab(soz):
    nomlar = dict(atamalar.HARF_NOMLARI, a="ey", e="i", o="o", u="yu")
    return " ".join(nomlar[h] for h in soz.lower())


def inglizchani_soz(tarjima, asl, til="uz"):
    """tarjima — ovozga beriladigan matn, asl — shu gapning (yoki butun darsning) inglizcha matni."""
    if til != "uz" or not tarjima or not asl:
        return tarjima
    return _soz_almashtir(tarjima, asl_sozlar(asl))


def asl_sozlar(asl):
    """Asl matndagi so'zlar: {kichik harfli: matndagi ko'rinishlari}."""
    natija = {}
    for s in re.findall(r"[A-Za-z]+", asl):
        natija.setdefault(s.lower(), set()).add(s)
    return natija


@functools.lru_cache(maxsize=1)
def _tayyorlari():
    """Aytilishi boshqa joyda belgilangan so'zlar: atamalar lug'ati (C++, Linux) va kod so'zlari."""
    return {a.lower() for a in atamalar.STANDART_LUGAT} | set(atamalar.KOD_SOZLARI)


def _soz_almashtir(tarjima, asl):
    talaffuzlar, tayyor = lugat(), _tayyorlari()
    ozi = {a.lower() for a in atamalar.lugat()} | tayyor

    def aytilishi(soz):
        """Butun so'z inglizchami? Aytilishi yoki None."""
        kichik = soz.lower()
        if len(kichik) < 2 or kichik not in asl or kichik in _OZBEKCHA or kichik in ozi:
            return None
        if soz.isupper() and 2 <= len(soz) <= 5 and (kichik not in talaffuzlar or not re.search("[aeiou]", kichik)):
            return _harflab(soz)                # HTTP, AWS
        return talaffuzlar.get(kichik)

    def almashtir(m):
        soz = m.group(0)
        butun = aytilishi(soz)
        if butun:
            return butun[:1].upper() + butun[1:] if soz[0].isupper() and not soz.isupper() else butun
        for n in range(len(soz) - 1, 2, -1):    # "loopni" -> "loop" + "ni"
            ozak, qosh = soz[:n], soz[n:]
            if not (_QOSH if n >= 4 else _QOSH_QISQA).fullmatch(qosh) or soz.lower() in _OZBEKCHA:
                continue
            q = aytilishi(ozak)
            if q:
                return (q[:1].upper() + q[1:] if soz[0].isupper() else q) + qosh.lstrip("-'’ʼ")
        if "-" in soz:                          # open-source
            return "-".join(aytilishi(b) or b for b in soz.split("-"))
        return soz
    return _SOZ.sub(almashtir, tarjima)
