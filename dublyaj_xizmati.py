"""Dublyaj: tarjima ovozini videodagi nutq vaqtiga moslab, video bilan birlashtirish."""
import bisect
import io
from fractions import Fraction

import av
import av.filter
import numpy as np

import bekor
from klip_ombori import Trek

SR = 24000            # dublyaj ovozining chastotasi (Hz)
MAX_TEZLIK = 1.0      # gap sig'masa ham ovoz tezlashtirilmaydi (1.0) — video uni kutadi
MAX_SEKIN = 2.0       # video ko'pi bilan shuncha baravar sekinlashadi, aks holda rasm qotib turgandek ko'rinadi
UZUN_TREK = 3600      # natija bundan uzun bo'lsa (soniya), ovoz treki xotirada yig'ilmaydi
KECHIKISH = 0.8       # ovoz tasvirdan odatda shuncha soniyagacha kechikadi; juda zich joyda ko'proq, keyin yetib oladi


# ---------- Gaplarni guruhlash ----------
def guruhlarga_ajrat(bolaklar, max_davom=12.0):
    """Whisper bo'laklarini [{"bosh", "oxir", "matn"}] to'liq gaplarga yig'adi.

    Gap tinish belgisi bilan tugaguncha yoki guruh juda uzun bo'lguncha qo'shib boriladi.
    """
    guruhlar = []
    joriy = None
    for b in bolaklar:
        matn = b["matn"].strip()
        if not matn:
            continue
        if joriy is None:
            joriy = {"bosh": b["bosh"], "oxir": b["oxir"], "matn": matn}
        else:
            joriy["oxir"] = b["oxir"]
            joriy["matn"] += " " + matn
        if joriy["matn"].endswith((".", "!", "?", "؟", "…")) or joriy["oxir"] - joriy["bosh"] >= max_davom:
            guruhlar.append(joriy)
            joriy = None
    if joriy:
        guruhlar.append(joriy)
    return guruhlar


# ---------- Ovoz bilan ishlash ----------
def ovozni_ochish(baytlar_yoki_fayl):
    """MP3/WAV/M4A ni SR chastotali mono float32 massivga aylantiradi."""
    manba = io.BytesIO(baytlar_yoki_fayl) if isinstance(baytlar_yoki_fayl, bytes) else str(baytlar_yoki_fayl)
    qismlar = []
    with av.open(manba) as konteyner:
        qayta = av.AudioResampler(format="flt", layout="mono", rate=SR)
        for kadr in konteyner.decode(audio=0):
            for yangi in qayta.resample(kadr):
                qismlar.append(yangi.to_ndarray().reshape(-1))
        for yangi in qayta.resample(None):
            qismlar.append(yangi.to_ndarray().reshape(-1))
    return np.concatenate(qismlar).astype(np.float32) if qismlar else np.zeros(0, np.float32)


def chastotani_ozgartir(ovoz, eski_sr):
    """Ovozni eski_sr dan SR ga o'tkazadi (oddiy chiziqli interpolyatsiya)."""
    if eski_sr == SR or len(ovoz) == 0:
        return ovoz.astype(np.float32)
    yangi_uzunlik = int(len(ovoz) * SR / eski_sr)
    eski_vaqt = np.linspace(0, 1, len(ovoz))
    yangi_vaqt = np.linspace(0, 1, yangi_uzunlik)
    return np.interp(yangi_vaqt, eski_vaqt, ovoz).astype(np.float32)


def tezlashtir(ovoz, tezlik):
    """Ovozni ohangini o'zgartirmasdan tezlashtiradi (ffmpeg'ning atempo filtri)."""
    if tezlik <= 1.01 or len(ovoz) == 0:
        return ovoz
    graf = av.filter.Graph()
    manba = graf.add_abuffer(format="flt", sample_rate=SR, layout="mono", time_base=Fraction(1, SR))
    atempo = graf.add("atempo", f"{tezlik:.4f}")
    chiqish = graf.add("abuffersink")
    manba.link_to(atempo)
    atempo.link_to(chiqish)
    graf.configure()

    kadr = av.AudioFrame.from_ndarray(ovoz.reshape(1, -1).astype(np.float32), format="flt", layout="mono")
    kadr.sample_rate = SR
    kadr.pts = 0
    kadr.time_base = Fraction(1, SR)
    graf.push(kadr)
    graf.push(None)

    natija = []
    while True:
        try:
            natija.append(graf.pull().to_ndarray().reshape(-1))
        except (av.error.BlockingIOError, av.error.EOFError):
            break
    return np.concatenate(natija).astype(np.float32) if natija else ovoz


def joylashtir(guruhlar, kliplar, jami_davom):
    """Har bir gap ovozini (klipini) o'z joyiga qo'yadi. (trek, xarita, joylar) qaytaradi.

    Tarjima asl gapdan uzunroq bo'lsa, ovoz tezlashtirilmaydi (faqat sezilmas darajada) — o'sha joyda
    VIDEO sekinlashib (ko'pi bilan MAX_SEKIN baravar), ovozni kutadi:
      xarita — [[video vaqti, natija vaqti], ...]: oradagi vaqtlar chiziqli; qiyalik doim >= 1
      joylar — har bir gapning natijadagi [boshi, oxiri] (subtitr uchun) yoki None
    """
    xarita = [[0.0, 0.0]]
    joylar, qoyilgan = [], []
    ovoz_oxiri = 0.0
    BOSHLANISH = 0.6     # video ochilishi bilan karnay/quloqchin darhol uyg'onmaydi: birinchi so'z shundan oldin aytilmaydi

    def tugun(v, eng_kami):
        """Video v vaqtiga yetganda natijada kamida eng_kami soniya o'tgan bo'lsin."""
        v0, o0 = xarita[-1]
        tabiiy = o0 + (v - v0)
        if v - v0 >= 0.2 and v <= jami_davom:       # juda qisqa oraliqda cho'zmaymiz — keyingisi qoplaydi
            xarita.append([v, max(tabiiy, min(eng_kami, o0 + (v - v0) * MAX_SEKIN))])
            return xarita[-1][1]
        return tabiiy

    for i, (guruh, klip) in enumerate(zip(guruhlar, kliplar)):
        bekor.tekshir()
        if len(klip) == 0:
            joylar.append(None)
            continue
        bosh = max(tugun(float(guruh["bosh"]), ovoz_oxiri - KECHIKISH), ovoz_oxiri, BOSHLANISH)
        if MAX_TEZLIK > 1:
            keyingi = next((g["bosh"] for g, k in zip(guruhlar[i + 1:], kliplar[i + 1:]) if len(k)), jami_davom)
            joy = max(keyingi - guruh["bosh"], 0.3)
            if len(klip) / SR > joy:
                klip = tezlashtir(np.asarray(klip), min(len(klip) / SR / joy, MAX_TEZLIK))
        ovoz_oxiri = bosh + len(klip) / SR
        qoyilgan.append((bosh, klip))
        joylar.append([round(bosh, 3), round(ovoz_oxiri, 3)])

    tabiiy = xarita[-1][1] + max(0.0, jami_davom - xarita[-1][0])
    oxir = max(tabiiy, ovoz_oxiri)
    if jami_davom - xarita[-1][0] >= 0.2:
        v0, o0 = xarita[-1]
        xarita.append([float(jami_davom), max(tabiiy, min(oxir, o0 + (jami_davom - v0) * MAX_SEKIN))])
    xarita = [[round(v, 3), round(o, 3)] for v, o in xarita]
    if oxir > UZUN_TREK:
        return Trek([(int(bosh * SR), klip) for bosh, klip in qoyilgan], int(oxir * SR) + SR), xarita, joylar
    trek = np.zeros(int(oxir * SR) + SR, np.float32)
    for bosh, klip in qoyilgan:
        boshi = int(bosh * SR)
        qism = klip[:len(trek) - boshi]
        trek[boshi:boshi + len(qism)] += qism
    return np.clip(trek, -1.0, 1.0), xarita, joylar


# ---------- Video ----------
def asosiy_video_oqimi(konteyner):
    """Asosiy video oqimi (muqova rasmi kabi bitta kadrli oqimlarni o'tkazib yuboradi)."""
    for oqim in konteyner.streams.video:
        if oqim.codec_context.name not in ("mjpeg", "png", "bmp") or len(konteyner.streams.video) == 1:
            return oqim
    return konteyner.streams.video[0]


def video_davomi(video_fayl):
    with av.open(str(video_fayl)) as k:
        oqim = asosiy_video_oqimi(k)
        if oqim.duration and oqim.time_base:
            return float(oqim.duration * oqim.time_base)
        return float(k.duration / av.time_base) if k.duration else 0.0


def _paket_vaqti(paket):
    belgi = paket.dts if paket.dts is not None else paket.pts
    return float(belgi * paket.time_base) if belgi is not None else 0.0


def _vaqt_ozgartir(xarita):
    """(belgi, time_base) -> yangi belgi: kadr vaqtini xarita bo'yicha suradi (video shunday sekinlashadi)."""
    if not xarita or all(abs(v - o) < 0.001 for v, o in xarita):
        return lambda belgi, asos: belgi
    v, o = ([float(x) for x in ustun] for ustun in zip(*xarita))

    def ozgartir(belgi, asos):
        if belgi is None:
            return None
        t = float(belgi * asos)
        if t <= v[0]:
            yangi = t + o[0] - v[0]
        elif t >= v[-1]:
            yangi = t + o[-1] - v[-1]
        else:
            i = bisect.bisect_right(v, t)               # millionlab kadr uchun np.interp juda sekin
            yangi = o[i - 1] + (t - v[i - 1]) * (o[i] - o[i - 1]) / (v[i] - v[i - 1])
        return int(round(yangi / float(asos)))
    return ozgartir


def _nusxa_paketlari(kirish, v_kirish, v_chiqish, vaqt):
    """Tasvirni o'zgartirmasdan nusxalash (tez, sifat yo'qolmaydi); faqat kadr vaqtlari suriladi."""
    for paket in kirish.demux(v_kirish):
        if paket.size == 0:
            continue
        asos, dts, davom = paket.time_base, paket.dts, paket.duration
        if dts is not None and davom:
            paket.duration = max(1, vaqt(dts + davom, asos) - vaqt(dts, asos))
        paket.pts = vaqt(paket.pts, asos)
        paket.dts = vaqt(dts, asos)
        paket.stream = v_chiqish
        yield paket


def _kodlangan_paketlar(kirish, v_kirish, v_chiqish, vaqt):
    """Tasvirni H.264 ga qayta kodlash (MP4 qabul qilmaydigan eski kodeklar uchun)."""
    eni, boyi = v_chiqish.codec_context.width, v_chiqish.codec_context.height
    for kadr in kirish.decode(v_kirish):
        yangi = kadr.reformat(width=eni, height=boyi, format="yuv420p")
        if kadr.pts is not None and kadr.time_base:
            yangi.time_base = kadr.time_base
            yangi.pts = vaqt(kadr.pts, kadr.time_base)
        yield from v_chiqish.encode(yangi)
    yield from v_chiqish.encode(None)


def _yigish(video_fayl, trek, natija_fayl, qayta_kodlash, xarita=None, foiz=lambda n: None):
    vaqt_ozgartir = _vaqt_ozgartir(xarita)
    with av.open(str(video_fayl)) as kirish, av.open(str(natija_fayl), "w") as chiqish:
        v_kirish = asosiy_video_oqimi(kirish)
        if qayta_kodlash:
            kodek = "libx264" if "libx264" in av.codecs_available else "mpeg4"
            v_chiqish = chiqish.add_stream(kodek, rate=v_kirish.average_rate or 25)
            v_chiqish.codec_context.width = v_kirish.codec_context.width // 2 * 2
            v_chiqish.codec_context.height = v_kirish.codec_context.height // 2 * 2
            v_chiqish.codec_context.pix_fmt = "yuv420p"
            paketlar = _kodlangan_paketlar(kirish, v_kirish, v_chiqish, vaqt_ozgartir)
        else:
            v_chiqish = chiqish.add_stream_from_template(v_kirish)
            paketlar = _nusxa_paketlari(kirish, v_kirish, v_chiqish, vaqt_ozgartir)

        a_chiqish = chiqish.add_stream("aac", rate=SR)
        a_chiqish.codec_context.layout = "mono"

        def ovoz_paketlari():
            kadr_hajmi = 1024
            for boshi in range(0, len(trek), kadr_hajmi):
                qism = trek[boshi:boshi + kadr_hajmi]
                kadr = av.AudioFrame.from_ndarray(qism.reshape(1, -1), format="fltp", layout="mono")
                kadr.sample_rate = SR
                kadr.pts = boshi
                kadr.time_base = Fraction(1, SR)
                yield from a_chiqish.encode(kadr)
            yield from a_chiqish.encode(None)

        ovozlar = ovoz_paketlari()
        navbatdagi = next(ovozlar, None)
        jami, oxirgi = max(1.0, len(trek) / SR), 0
        for paket in paketlar:
            bekor.tekshir()
            vaqt = _paket_vaqti(paket)
            if int(vaqt * 100 / jami) > oxirgi:
                oxirgi = int(vaqt * 100 / jami)
                foiz(min(99, oxirgi))
            # video paketidan oldin keladigan ovoz paketlarini yozamiz (aralash tartibda)
            while navbatdagi is not None and _paket_vaqti(navbatdagi) <= vaqt:
                chiqish.mux(navbatdagi)
                navbatdagi = next(ovozlar, None)
            chiqish.mux(paket)
        while navbatdagi is not None:
            chiqish.mux(navbatdagi)
            navbatdagi = next(ovozlar, None)


def birlashtir(video_fayl, trek, natija_fayl, xarita=None, foiz=lambda n: None):
    """Video tasviriga yangi ovozni (trek) qo'shib MP4 yaratadi.

    Avval tasvirni o'zgartirmasdan nusxalashga urinadi. Kodek MP4'ga to'g'ri kelmasa
    (masalan eski WMV/FLV), tasvirni H.264 ga qayta kodlaydi (sekinroq).
    """
    try:
        _yigish(video_fayl, trek, natija_fayl, qayta_kodlash=False, xarita=xarita, foiz=foiz)
    except ValueError:
        _yigish(video_fayl, trek, natija_fayl, qayta_kodlash=True, xarita=xarita, foiz=foiz)
    return natija_fayl


# ---------- Oldinga/orqaga o'tkazganda qotmasligi ----------
def tayanch_oraligi(video_fayl):
    """Ikki tayanch (to'liq) kadr orasidagi eng katta masofa, soniyada.

    Pleyer faqat tayanch kadrdan boshlay oladi. Masofa katta bo'lsa, o'tkazganda oradagi hamma kadrni
    ochib chiqadi va kuchsiz kompyuterda bir necha soniya qotadi."""
    with av.open(str(video_fayl)) as k:
        oqim = asosiy_video_oqimi(k)
        try:                                    # MP4 mundarijasidan: faylni o'qib chiqmasdan
            vaqtlar = [float(e.timestamp * oqim.time_base) for e in oqim.index_entries if e.is_keyframe]
        except AttributeError:                  # eski PyAV
            vaqtlar = []
        if not vaqtlar:
            vaqtlar = [_paket_vaqti(p) for p in k.demux(oqim) if p.is_keyframe and p.size]
    vaqtlar = sorted(vaqtlar) + [video_davomi(video_fayl)]
    return max((b - a for a, b in zip(vaqtlar, vaqtlar[1:])), default=0.0)


def qotgan_vaqt(video_fayl, chegara=0.25):
    """Bitta rasm "chegara" soniyadan uzoq turib qolgan joylarning jami davomi (soniya)."""
    with av.open(str(video_fayl)) as k:
        oqim = asosiy_video_oqimi(k)
        try:
            vaqtlar = sorted(float(e.timestamp * oqim.time_base) for e in oqim.index_entries)
        except AttributeError:
            vaqtlar = sorted(_paket_vaqti(p) for p in k.demux(oqim) if p.size)
    return sum(b - a for a, b in zip(vaqtlar, vaqtlar[1:]) if b - a > chegara)


def silliqla(video_fayl, natija_fayl, foiz=lambda n: None):
    """Tasvirni har soniyada bitta tayanch kadr bilan H.264 ga qayta yozadi. Ovoz va kadr vaqtlari o'zgarmaydi."""
    davom = video_davomi(video_fayl) or 1.0
    with av.open(str(video_fayl)) as kirish, av.open(str(natija_fayl), "w") as chiqish:
        v_kirish = asosiy_video_oqimi(kirish)
        a_kirish = kirish.streams.audio[0] if kirish.streams.audio else None
        kodek = "libx264" if "libx264" in av.codecs_available else "mpeg4"
        v_chiqish = chiqish.add_stream(kodek, rate=v_kirish.average_rate or 25)
        c = v_chiqish.codec_context
        c.width, c.height = v_kirish.codec_context.width // 2 * 2, v_kirish.codec_context.height // 2 * 2
        c.pix_fmt = "yuv420p"
        c.time_base = v_kirish.time_base
        if kodek == "libx264":
            c.options = {"preset": "veryfast", "crf": "23"}
        else:
            c.bit_rate = 2_500_000
        v_kirish.thread_type = "AUTO"
        a_chiqish = chiqish.add_stream_from_template(a_kirish) if a_kirish else None
        keyingi = 0.0
        for paket in kirish.demux([o for o in (v_kirish, a_kirish) if o]):
            bekor.tekshir()
            if a_kirish is not None and paket.stream.index == a_kirish.index:
                if paket.size:
                    paket.stream = a_chiqish
                    chiqish.mux(paket)
                continue
            for kadr in paket.decode():
                if kadr.pts is None:
                    continue
                t = float(kadr.pts * kadr.time_base)
                yangi = kadr.reformat(width=c.width, height=c.height, format="yuv420p")
                yangi.pts, yangi.time_base = kadr.pts, kadr.time_base
                yangi.pict_type = av.video.frame.PictureType.NONE
                if t >= keyingi:
                    yangi.pict_type = av.video.frame.PictureType.I
                    keyingi = t + 1.0
                    foiz(min(99, int(t * 100 / davom)))
                chiqish.mux(v_chiqish.encode(yangi))
        chiqish.mux(v_chiqish.encode(None))
    return natija_fayl


def _energiya(ovoz, qadam):
    """Har qadam (10 ms) uchun ovoz kuchi, 50 ms bo'yicha silliqlangan."""
    n = len(ovoz) // qadam
    if n == 0:
        return np.zeros(0, np.float32)
    kuch = np.sqrt(np.mean(ovoz[:n * qadam].reshape(n, qadam) ** 2, axis=1))
    return np.convolve(kuch, np.ones(5) / 5, mode="same")


def _gaplar_pauzasi(jim, kutilgan):
    """Jim kadrlar orasidan ikki gap o'rtasidagi pauzani tanlaydi: (boshi, oxiri) yoki None.

    Faqat uzunligiga emas, TUGASHI kutilgan gap boshiga yaqinligiga ham qaraladi. Aks holda "Xo'sh, ..." dagi vergul pauzasi gap chegarasi deb olinib,
    birinchi so'z tushib qolishi mumkin."""
    pauzalar, i, n = [], 0, len(jim)
    while i < n:
        if jim[i]:
            j = i
            while j < n and jim[j]:
                j += 1
            pauzalar.append((i, j))
            i = j
        else:
            i += 1
    pauzalar = [p for p in pauzalar if p[1] - p[0] >= 8]        # kamida 80 ms
    return min(pauzalar, key=lambda p: abs(p[1] - kutilgan) - (p[1] - p[0]), default=None)


def oraliqlarni_aniqla(ovoz, oraliqlar):
    """Microsoft bergan gap vaqtlarini ovozning o'ziga qarab aniqlashtiradi.

    Microsoft aytgan gap boshlanish vaqti biroz kechikadi, uzun matnda bu xato yig'ilib boradi.
    Aynan o'sha vaqtdan kesilsa, gap boshidagi harflar tushib qoladi. Shuning uchun har bir
    chegara atrofida eng JIM joyni (gaplar orasidagi pauzani) topib, o'sha yerdan kesamiz va
    topilgan farqni (kechikishni) keyingi gaplar uchun hisobga olib boramiz.
    Natija: har bir guruh uchun (boshi, oxiri) soniyalarda yoki None — chetlaridagi ortiqcha jimliksiz.
    """
    qadam = SR // 100
    kuch = _energiya(ovoz, qadam)
    if len(kuch) == 0:
        return oraliqlar
    # Chegara past bo'lishi kerak: gap boshidagi "s", "h", "sh" juda sekin eshitiladi, ular jimlik emas
    eng_baland = float(np.percentile(kuch, 99))
    jimlik = min(max(float(np.percentile(kuch, 2)) * 3, eng_baland * 0.004), eng_baland * 0.02)
    soni = len(kuch)

    def kadr(soniya):
        return min(max(int(round(soniya * 100)), 0), soni - 1)

    bor = [i for i, o in enumerate(oraliqlar) if o]
    kesimlar = {}                       # guruh -> uning boshlanishidagi kesish nuqtasi (kadr)
    siljish = 0.0                       # Microsoft vaqti bilan haqiqiy ovoz orasidagi farq (soniya)
    oldingi = 0
    for tartib, g in enumerate(bor):
        if tartib == 0:
            kesimlar[g] = 0
            continue
        kutilgan = oraliqlar[g][0] + siljish
        # pauza oldingi gap tugashi bilan bu gap boshlanishi orasida bo'ladi (ikkalasi ham taxminiy)
        oldingi_oxiri = min(oraliqlar[bor[tartib - 1]][1] + siljish, kutilgan)
        a = kadr(max(kutilgan - 1.5, min(oldingi_oxiri, kutilgan - 0.3) - 0.3, oldingi / 100 + 0.15))
        b = kadr(kutilgan + 0.35)
        if b <= a:
            a, b = kadr(oldingi / 100 + 0.05), kadr(oldingi / 100 + 0.6)
        pauza = None
        for marta in (1, 2, 4):         # kutilgan joyda pauza ko'rinmasa (shovqinli ovoz) — chegarani biroz ko'taramiz
            nomzod = _gaplar_pauzasi(kuch[a:b + 1] <= jimlik * marta, kutilgan * 100 - a)
            pauza = pauza or nomzod
            if nomzod and abs(nomzod[1] - (kutilgan * 100 - a)) <= 20:
                pauza = nomzod
                break
        if pauza:                       # gaplar orasidagi pauzaning o'rtasidan kesamiz
            p_bosh, p_oxir = a + pauza[0], a + pauza[1]
            eng_jim = (p_bosh + p_oxir) // 2
            haqiqiy = p_oxir / 100      # pauza tugagan joyda nutq boshlanadi
            siljish = 0.5 * siljish + 0.5 * (haqiqiy - oraliqlar[g][0])
        else:                           # pauza yo'q (juda tez nutq) — eng jim nuqta
            eng_jim = a + int(np.argmin(kuch[a:b + 1]))
        kesimlar[g] = eng_jim
        oldingi = eng_jim

    natija = [None] * len(oraliqlar)
    for tartib, g in enumerate(bor):
        bosh_k = kesimlar[g]
        oxir_k = kesimlar[bor[tartib + 1]] if tartib + 1 < len(bor) else soni
        # chetlaridagi ortiqcha jimlikni olib tashlaymiz; boshida 200 ms, oxirida 150 ms zaxira qoladi —
        # sekin boshlanadigan harf ham, so'nib boradigan oxirgi harf ham butun chiqadi
        ichida = np.nonzero(kuch[bosh_k:oxir_k] > jimlik)[0]
        if len(ichida):
            bosh_k, oxir_k = max(bosh_k, bosh_k + ichida[0] - 20), min(oxir_k, bosh_k + ichida[-1] + 1 + 15)
        natija[g] = (bosh_k / 100, oxir_k / 100)
    return natija


def yumshat(klip, ms=5):
    """Kesilgan joyda "chiqillash" bo'lmasligi uchun boshi va oxirini 5 ms da yumshoq kiritadi."""
    n = min(len(klip) // 2, SR * ms // 1000)
    if n > 0:
        klip = klip.copy()
        oyna = np.linspace(0.0, 1.0, n, dtype=np.float32)
        klip[:n] *= oyna
        klip[-n:] *= oyna[::-1]
    return klip


def chegaralarni_guruhlarga(chegaralar, matnlar):
    """edge-tts gap chegaralarini [{offset, duration, text}] bizning guruhlarimizga moslaydi.

    Belgilar sonini sanab boriladi: chegara matnining o'rtasi qaysi guruh ichiga tushsa, o'shanga tegishli.
    Natija: har bir guruh uchun (boshlanish, tugash) soniyalarda yoki None.
    """
    def sana(matn):
        return sum(1 for b in matn if not b.isspace())

    guruh_chegarasi = []
    jami = 0
    for matn in matnlar:
        jami += sana(matn)
        guruh_chegarasi.append(jami)

    def zich(matn):
        return "".join(matn.split())

    butun = "".join(zich(m) for m in matnlar)
    oraliqlar = [None] * len(matnlar)
    hisob = 0
    for ch in chegaralar:
        n = sana(ch["text"])
        # Microsoft matnni biroz o'zgartirib qaytarsa, hisob asta-sekin adashadi — matnning o'zidan topib to'g'rilaymiz
        joy = butun.find(zich(ch["text"]), max(0, hisob - 40), hisob + n + 300) if n >= 6 else -1
        if joy >= 0:
            hisob = joy
        orta = hisob + n / 2
        hisob += n
        g = next((i for i, oxir in enumerate(guruh_chegarasi) if orta < oxir), len(matnlar) - 1)
        boshi = ch["offset"] / 1e7
        oxiri = (ch["offset"] + ch["duration"]) / 1e7
        if oraliqlar[g] is None:
            oraliqlar[g] = [boshi, oxiri]
        else:
            oraliqlar[g][1] = max(oraliqlar[g][1], oxiri)
    return oraliqlar


def trekni_yoz(trek, fayl):
    """Tayyor ovoz trekini mp3 faylga yozadi (64 kbit/s, mono)."""
    with av.open(str(fayl), "w", format="mp3") as chiqish:
        oqim = chiqish.add_stream("libmp3lame", rate=SR)
        oqim.codec_context.layout = "mono"
        oqim.bit_rate = 64000
        qadam = 1152 * 20
        for i in range(0, len(trek), qadam):
            bekor.tekshir()
            kadr = av.AudioFrame.from_ndarray(np.ascontiguousarray(trek[i:i + qadam].reshape(1, -1)),
                                              format="fltp", layout="mono")
            kadr.sample_rate = SR
            kadr.pts = i
            for paket in oqim.encode(kadr):
                chiqish.mux(paket)
        for paket in oqim.encode(None):
            chiqish.mux(paket)
    return fayl
