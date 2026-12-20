"""Dublyaj: tarjima ovozini videodagi nutq vaqtiga moslab, video bilan birlashtirish."""
import io
from fractions import Fraction

import av
import av.filter
import numpy as np

SR = 24000            # dublyaj ovozining chastotasi (Hz)
MAX_TEZLIK = 1.5      # gap o'z vaqtiga sig'masa, eng ko'pi shuncha marta tezlashtiriladi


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
        if joriy["matn"].endswith((".", "!", "?")) or joriy["oxir"] - joriy["bosh"] >= max_davom:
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
    """Har bir gap ovozini (klipini) videodagi o'sha gap boshlangan vaqtga qo'yadi.

    Klip keyingi gap boshlanguncha sig'masa, MAX_TEZLIK gacha tezlashtiriladi.
    Shunda ham sig'masa, keyingi gaplar biroz suriladi va pauzalarda vaqtga yetib oladi.
    """
    trek = np.zeros(int(jami_davom * SR) + SR, np.float32)
    bosh_vaqt = 0.0          # oldingi klip tugagan vaqt
    for i, (guruh, klip) in enumerate(zip(guruhlar, kliplar)):
        if len(klip) == 0:
            continue
        bosh = max(guruh["bosh"], bosh_vaqt)
        keyingi = guruhlar[i + 1]["bosh"] if i + 1 < len(guruhlar) else jami_davom
        joy = max(keyingi - bosh, 0.3)
        davom = len(klip) / SR
        if davom > joy:
            klip = tezlashtir(klip, min(davom / joy, MAX_TEZLIK))

        boshi = int(bosh * SR)
        oxiri = boshi + len(klip)
        if oxiri > len(trek):
            trek = np.pad(trek, (0, oxiri - len(trek)))
        trek[boshi:oxiri] += klip
        bosh_vaqt = bosh + len(klip) / SR
    return np.clip(trek, -1.0, 1.0)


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


def _nusxa_paketlari(kirish, v_kirish, v_chiqish):
    """Tasvirni o'zgartirmasdan nusxalash (tez, sifat yo'qolmaydi)."""
    for paket in kirish.demux(v_kirish):
        if paket.size == 0:
            continue
        paket.stream = v_chiqish
        yield paket


def _kodlangan_paketlar(kirish, v_kirish, v_chiqish):
    """Tasvirni H.264 ga qayta kodlash (MP4 qabul qilmaydigan eski kodeklar uchun)."""
    eni, boyi = v_chiqish.codec_context.width, v_chiqish.codec_context.height
    for kadr in kirish.decode(v_kirish):
        yield from v_chiqish.encode(kadr.reformat(width=eni, height=boyi, format="yuv420p"))
    yield from v_chiqish.encode(None)


def _yigish(video_fayl, trek, natija_fayl, qayta_kodlash):
    with av.open(str(video_fayl)) as kirish, av.open(str(natija_fayl), "w") as chiqish:
        v_kirish = asosiy_video_oqimi(kirish)
        if qayta_kodlash:
            kodek = "libx264" if "libx264" in av.codecs_available else "mpeg4"
            v_chiqish = chiqish.add_stream(kodek, rate=v_kirish.average_rate or 25)
            v_chiqish.codec_context.width = v_kirish.codec_context.width // 2 * 2
            v_chiqish.codec_context.height = v_kirish.codec_context.height // 2 * 2
            v_chiqish.codec_context.pix_fmt = "yuv420p"
            paketlar = _kodlangan_paketlar(kirish, v_kirish, v_chiqish)
        else:
            v_chiqish = chiqish.add_stream_from_template(v_kirish)
            paketlar = _nusxa_paketlari(kirish, v_kirish, v_chiqish)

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
        for paket in paketlar:
            vaqt = _paket_vaqti(paket)
            # video paketidan oldin keladigan ovoz paketlarini yozamiz (aralash tartibda)
            while navbatdagi is not None and _paket_vaqti(navbatdagi) <= vaqt:
                chiqish.mux(navbatdagi)
                navbatdagi = next(ovozlar, None)
            chiqish.mux(paket)
        while navbatdagi is not None:
            chiqish.mux(navbatdagi)
            navbatdagi = next(ovozlar, None)


def birlashtir(video_fayl, trek, natija_fayl):
    """Video tasviriga yangi ovozni (trek) qo'shib MP4 yaratadi.

    Avval tasvirni o'zgartirmasdan nusxalashga urinadi. Kodek MP4'ga to'g'ri kelmasa
    (masalan eski WMV/FLV), tasvirni H.264 ga qayta kodlaydi (sekinroq).
    """
    try:
        _yigish(video_fayl, trek, natija_fayl, qayta_kodlash=False)
    except ValueError:
        _yigish(video_fayl, trek, natija_fayl, qayta_kodlash=True)
    return natija_fayl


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

    oraliqlar = [None] * len(matnlar)
    hisob = 0
    for ch in chegaralar:
        n = sana(ch["text"])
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
            kadr = av.AudioFrame.from_ndarray(np.ascontiguousarray(trek[i:i + qadam].reshape(1, -1)),
                                              format="fltp", layout="mono")
            kadr.sample_rate = SR
            kadr.pts = i
            for paket in oqim.encode(kadr):
                chiqish.mux(paket)
        for paket in oqim.encode(None):
            chiqish.mux(paket)
    return fayl
