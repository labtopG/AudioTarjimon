"""YouTube: qidirish, video/ovoz yuklash va nutqni vaqt belgilari bilan matnga aylantirish."""
import re
import time
from pathlib import Path

import av
import numpy as np
import yt_dlp
from faster_whisper import WhisperModel

import bekor
from til import _
from umumiy import WHISPER_KOPTILLI, WHISPER_MODELI, json_oqi, json_yoz


def _av_moslash():
    """Yangi PyAV (av) 'metadata_errors' parametrini olib tashlagan, faster-whisper esa hali
    uni yuboradi. Shu parametr qabul qilinmasa, uni jimgina olib tashlab chaqiramiz."""
    asl_open = av.open
    if getattr(asl_open, "_moslangan", False):
        return

    def open_(*args, **kwargs):
        try:
            return asl_open(*args, **kwargs)
        except TypeError as xato:
            if "metadata_errors" not in str(xato) or "metadata_errors" not in kwargs:
                raise
            kwargs.pop("metadata_errors")
            return asl_open(*args, **kwargs)

    open_._moslangan = True
    av.open = open_


_av_moslash()

YOUTUBE_ORALIGI = 8   # YouTube so'rovlari orasida kamida shuncha soniya (bloklanmaslik uchun)
RANG_KODLARI = re.compile(r"\x1b\[[0-9;]*m")


def tushunarli_xato(xato):
    """yt-dlp xatosini rang kodlarisiz, o'zbekcha tushuntirish bilan qaytaradi."""
    matn = RANG_KODLARI.sub("", str(xato))
    if "not a bot" in matn or "confirm you" in matn or "429" in matn:
        return RuntimeError(_(
            "YouTube bu internet manzilidan yuklashga vaqtincha ruxsat bermayapti "
            "(\"bot emasligingizni tasdiqlang\").\n\n"
            "Nima qilish kerak:\n"
            "• VPN yoqilgan bo'lsa, o'chiring yoki boshqa serverga o'ting\n"
            "• yoki telefon internetiga (hotspot) ulanib ko'ring\n"
            "• yoki 1-2 soat kutib, qayta urining"))
    return RuntimeError(matn)


def video_id_ajrat(havola):
    """YouTube havolasidan 11 belgili video ID'ni ajratadi (topilmasa None)."""
    topildi = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})", havola)
    return topildi.group(1) if topildi else None


def oqimlarni_aniqla(fayl):
    """Faylda (tasvir bormi, ovoz bormi)."""
    try:
        with av.open(str(fayl)) as k:
            return bool(k.streams.video), bool(k.streams.audio)
    except av.error.FFmpegError:
        return False, False


TINGLASH_SR = 16000
PARCHA = 600          # nutq shuncha soniyalik parchalarda tinglanadi: 1 soat ovoz birdaniga ~3,3 GB xotira oladi


def ovoz_parchalari(fayl, boshidan=0, parcha=PARCHA):
    """Faylning ovozini parchalab beradi: (boshlanish namunasi, 16 kHz mono float32, umumiy davom soniyada).

    Parcha so'z o'rtasidan emas, oxirgi 20 soniyadagi eng jim joydan kesiladi. boshidan — shu namunadan davom etish."""
    kerak = parcha * TINGLASH_SR
    qismlar, yigilgan, joy = [], 0, 0           # joy — qismlar boshining fayldagi o'rni
    with av.open(str(fayl)) as k:
        oqim = k.streams.audio[0]
        davom = float(k.duration / av.time_base) if k.duration else 0.0
        qayta = av.AudioResampler(format="s16", layout="mono", rate=TINGLASH_SR)

        def kadrlar():
            for paket in k.demux(oqim):
                bekor.tekshir()
                try:
                    ochilgan = paket.decode()
                except av.error.InvalidDataError:           # buzuq joyni o'tkazib yuboramiz
                    continue
                for kadr in ochilgan:
                    kadr.pts = None
                    yield from qayta.resample(kadr)
            yield from qayta.resample(None)

        def ber(massiv, boshi):
            return boshi, massiv.astype(np.float32) / 32768, davom

        for kadr in kadrlar():
            m = kadr.to_ndarray().reshape(-1)
            if joy < boshidan:                              # oldin tinglangan joyni o'tkazib yuboramiz
                tashla = min(len(m), boshidan - joy)
                joy, m = joy + tashla, m[tashla:]
                if not len(m):
                    continue
            qismlar.append(m)
            yigilgan += len(m)
            if yigilgan >= kerak + TINGLASH_SR:             # bir oz ortiq: qisqa video ikkiga bo'linmasin
                butun = np.concatenate(qismlar)
                kadrcha = TINGLASH_SR // 50                 # 20 ms
                a = max(0, kerak - 20 * TINGLASH_SR)
                n = (kerak - a) // kadrcha
                kuch = np.abs(butun[a:a + n * kadrcha].astype(np.float32)).reshape(n, kadrcha).mean(axis=1)
                kuch = np.convolve(kuch, np.ones(15) / 15, mode="valid")
                kesim = a + (int(np.argmin(kuch)) + 7) * kadrcha
                yield ber(butun[:kesim], joy)
                qismlar, yigilgan, joy = [butun[kesim:].copy()], len(butun) - kesim, joy + kesim
        if yigilgan >= TINGLASH_SR // 10 or joy == 0 and yigilgan:
            yield ber(np.concatenate(qismlar), joy)


def _soat(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


class VideoXizmati:
    def __init__(self, xabar=print, model_olchami=WHISPER_MODELI):
        self.xabar = xabar
        self.model_olchami = model_olchami
        self._model = None
        self._koptilli = None         # inglizchadan boshqa tillar (arabcha...) uchun kattaroq model
        self._oxirgi_sorov = 0.0

    def _navbat_kut(self):
        """YouTube'ga so'rovlarni ketma-ket tez yubormaslik uchun kutadi."""
        qoldi = self._oxirgi_sorov + YOUTUBE_ORALIGI - time.monotonic()
        if qoldi > 0:
            self.xabar(_("⏳ YouTube'ni ortiqcha bezovta qilmaslik uchun {n} soniya kutamiz...", n=f"{qoldi:.0f}"))
            bekor.kut(qoldi)

    def qidir(self, soz, soni=15):
        """YouTube'da qidiradi. [{id, sarlavha, kanal, davom, havola}] qaytaradi."""
        sozlama = {"quiet": True, "no_color": True, "extract_flat": True, "skip_download": True}
        self._navbat_kut()
        try:
            with yt_dlp.YoutubeDL(sozlama) as ydl:
                natija = ydl.extract_info(f"ytsearch{soni}:{soz}", download=False)
        except yt_dlp.utils.DownloadError as xato:
            raise tushunarli_xato(xato) from xato
        finally:
            self._oxirgi_sorov = time.monotonic()
        royxat = []
        for e in natija.get("entries") or []:
            if not e or not e.get("id"):
                continue
            royxat.append({
                "id": e["id"],
                "sarlavha": e.get("title") or e["id"],
                "kanal": e.get("channel") or e.get("uploader") or "",
                "davom": e.get("duration") or 0,
                "havola": f"https://www.youtube.com/watch?v={e['id']}",
            })
        return royxat

    def yuklab_ol(self, havola, kutubxona_papkasi):
        """YouTube'dan darsning faqat ovozini yuklaydi (eng sodda va ishonchli usul).

        Natija: {"id", "sarlavha", "ovoz": Path, "davom": soniya yoki None}
        """
        self.xabar(_("⬇️ YouTube'dan ovoz yuklanmoqda..."))
        sozlama = {
            "format": "bestaudio/best",
            "outtmpl": str(Path(kutubxona_papkasi) / "v_%(id)s" / "manba.%(ext)s"),
            "quiet": True,
            "no_color": True,
            "noplaylist": True,
            "progress_hooks": [bekor.tekshir],
        }
        self._navbat_kut()
        try:
            with yt_dlp.YoutubeDL(sozlama) as ydl:
                malumot = ydl.extract_info(havola, download=True)
                fayl = Path(ydl.prepare_filename(malumot))
        except yt_dlp.utils.DownloadError as xato:
            raise tushunarli_xato(xato) from xato
        finally:
            self._oxirgi_sorov = time.monotonic()
        return {"id": malumot["id"], "sarlavha": malumot.get("title") or malumot["id"], "ovoz": fayl,
                "davom": malumot.get("duration"),
                # False bo'lsa, video egasi uni boshqa saytlarda ko'rsatishni taqiqlagan
                "joylash": malumot.get("playable_in_embed")}

    def video_yukla(self, havola, papka):
        """Faqat videoning tasvirini (720p gacha) yuklaydi: papka/video.<kengaytma>.
        Kerak bo'ladi, agar video egasi uni boshqa saytlarda ko'rsatishni taqiqlagan bo'lsa."""
        self.xabar(_("⬇️ Videoning tasviri yuklanmoqda (bu biroz vaqt oladi)..."))
        sozlama = {
            "format": "bv[height<=720][vcodec^=avc1]/bv[height<=720][ext=mp4]/bv[height<=720]/b[height<=720]/b",
            "outtmpl": str(Path(papka) / "video.%(ext)s"),
            "quiet": True,
            "no_color": True,
            "noplaylist": True,
            "progress_hooks": [bekor.tekshir],
        }
        self._navbat_kut()
        try:
            with yt_dlp.YoutubeDL(sozlama) as ydl:
                malumot = ydl.extract_info(havola, download=True)
                fayl = Path(ydl.prepare_filename(malumot))
        except yt_dlp.utils.DownloadError as xato:
            raise tushunarli_xato(xato) from xato
        finally:
            self._oxirgi_sorov = time.monotonic()
        if not oqimlarni_aniqla(fayl)[0]:
            fayl.unlink(missing_ok=True)
            raise RuntimeError(_("Videoning tasvirini yuklab bo'lmadi."))
        return fayl

    def matnga(self, ovoz_fayl, chala_fayl=None):
        """Nutqni matnga aylantiradi. ([{"bosh", "oxir", "matn"}], aniqlangan_til) qaytaradi.

        Parchalab tinglaydi, shuning uchun video necha soat bo'lsa ham xotira yetadi. chala_fayl berilsa, har bir
        parchadan keyin natija unga yoziladi: ish to'xtab qolsa, keyingi safar o'sha joydan davom etadi."""
        chala = json_oqi(chala_fayl, {}) if chala_fayl else {}
        natija, til, boshidan = chala.get("bolaklar", []), chala.get("til"), chala.get("joy", 0)
        if self._model is None:
            self.xabar(_("⏳ Nutqni tanish modeli yuklanmoqda (birinchi marta ~140 MB)..."))
            self._model = WhisperModel(self.model_olchami, device="cpu", compute_type="int8")

        if boshidan:
            self.xabar(_("♻️ Oldin {vaqt} gacha tinglangan, o'sha joydan davom etamiz...",
                         vaqt=_soat(boshidan / TINGLASH_SR)))
        else:
            self.xabar(_("🎧 Nutq tinglanmoqda, bu bir necha daqiqa olishi mumkin..."))
        for joy, ovoz, davom in ovoz_parchalari(ovoz_fayl, boshidan):
            kattasi = WHISPER_KOPTILLI and WHISPER_KOPTILLI != self.model_olchami
            bolaklar = None
            if til is None or til == "en" or not kattasi:
                bolaklar, malumot = self._model.transcribe(ovoz, language=til)
                til = til or malumot.language
            if til != "en" and kattasi:
                # Kichik model inglizchani yaxshi taniydi, arabcha va boshqa tillarni esa yomonroq
                if self._koptilli is None:
                    self.xabar(_("🌍 Til: {til}. Aniqroq tanish uchun kattaroq model yuklanmoqda (bir marta ~480 MB)...",
                                 til=til))
                    self._koptilli = WhisperModel(WHISPER_KOPTILLI, device="cpu", compute_type="int8")
                    self.xabar(_("🎧 Nutq tinglanmoqda ({til}), bu biroz uzoqroq davom etadi...", til=til))
                bolaklar, malumot = self._koptilli.transcribe(ovoz, language=til)
            boshi, oxiri = joy / TINGLASH_SR, (joy + len(ovoz)) / TINGLASH_SR
            for b in bolaklar:
                bekor.tekshir()
                bosh, oxir = min(boshi + b.start, oxiri), min(boshi + b.end, oxiri)
                natija.append({"bosh": round(bosh, 2), "oxir": round(oxir, 2), "matn": b.text.strip()})
                if davom:
                    self.xabar(_("🎧 Tinglanmoqda: {vaqt} / {jami} ({foiz}%)", vaqt=_soat(oxir), jami=_soat(davom),
                                 foiz=min(99, int(oxir * 100 / davom))))
                else:
                    self.xabar(_("🎧 Tinglanmoqda: {vaqt}", vaqt=_soat(oxir)))
            if chala_fayl:
                json_yoz(chala_fayl, {"til": til, "joy": joy + len(ovoz), "bolaklar": natija})
        return natija, til or "en"
