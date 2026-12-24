"""Oflayn tarjimon: Meta (Facebook) NLLB-200 modeli — kompyuterning o'zida, internetsiz ishlaydi.

Nega kerak: Google ko'p so'rovdan keyin vaqtincha bloklaydi. Shunda ilova xato bermasdan shu
tarjimonga o'tadi. "Doim oflayn" tanlansa — Google umuman ishlatilmaydi, matn kompyuterdan chiqmaydi.

  * Model: NLLB-200 distilled 600M, CTranslate2 int8 formatida (~600 MB, bir marta yuklanadi).
    200 ta til, jumladan o'zbek (uzn_Latn), rus va turk. Litsenziya: CC-BY-NC-4.0 (notijorat).
  * Ishlatish uchun: ctranslate2 (nutqni tanish uchun allaqachon o'rnatilgan) + sentencepiece.
  * NLLB gapma-gap tarjima qiladi, shuning uchun uzun qatorlar gaplarga bo'linadi.
"""
import logging
import os
import re
import shutil
import threading
import time
from pathlib import Path

import arab_matn
import bekor
from til import _
from umumiy import MODELLAR_PAPKASI

jurnal = logging.getLogger("oflayn_tarjima")

# Model qayerdan yuklanadi (birinchisi ishlamasa — keyingisi)
MODEL_OMBORLARI = ["JustFrederik/nllb-200-distilled-600M-ct2-int8"]
TOKENIZER_OMBORI = ("facebook/nllb-200-distilled-600M", "sentencepiece.bpe.model")
TAXMINIY_HAJM = 640_000_000
PAPKA = MODELLAR_PAPKASI / "nllb-200-600m"

# Whisper/Google til kodlari -> NLLB kodlari
NLLB_KODLARI = {
    "en": "eng_Latn", "uz": "uzn_Latn", "ru": "rus_Cyrl", "tr": "tur_Latn", "pt": "por_Latn",
    "es": "spa_Latn", "fr": "fra_Latn", "de": "deu_Latn", "it": "ita_Latn", "ar": "arb_Arab",
    "zh": "zho_Hans", "ja": "jpn_Jpan", "ko": "kor_Hang", "hi": "hin_Deva", "uk": "ukr_Cyrl",
    "kk": "kaz_Cyrl", "ky": "kir_Cyrl", "tg": "tgk_Cyrl", "az": "azj_Latn", "pl": "pol_Latn",
    "nl": "nld_Latn", "fa": "pes_Arab", "id": "ind_Latn", "vi": "vie_Latn", "sv": "swe_Latn",
}
GAP_CHEGARASI = 350          # bundan uzun qator gaplarga bo'linadi
TOPLAM = 12                  # bir martada nechta gap


class OflaynTarjimon:
    def __init__(self, xabar=print, papka=PAPKA):
        self.xabar = xabar
        self.papka = Path(papka)
        self._tarjimon = None
        self._sp = None
        self._format = None
        self._qulf = threading.Lock()

    # ---------- Model ----------
    def tayyormi(self):
        return (self.papka / "model.bin").is_file() and (self.papka / "sentencepiece.bpe.model").is_file()

    # ---------- Yuklab olish ----------
    HF = "https://huggingface.co"
    QAYTA_KUTISH = 10           # internet uzilsa, necha soniyadan keyin davom etamiz

    def _fayllar_royxati(self):
        """Qaysi fayllar yuklanishi kerak: [(url, nom, hajm), ...]."""
        import requests
        royxat = []
        for ombor in MODEL_OMBORLARI:
            try:
                javob = requests.get(f"{self.HF}/api/models/{ombor}", params={"blobs": "true"}, timeout=30)
                javob.raise_for_status()
                for f in javob.json().get("siblings", []):
                    nom = f.get("rfilename", "")
                    if nom in ("model.bin", "config.json") or "vocabulary" in nom:
                        royxat.append((f"{self.HF}/{ombor}/resolve/main/{nom}", nom, int(f.get("size") or 0)))
                if any(n == "model.bin" for _u, n, _h in royxat):
                    break
                royxat = []
            except Exception:                    # noqa: BLE001 — keyingi omborni sinaymiz
                jurnal.warning("Ombor ro'yxati olinmadi: %s", ombor, exc_info=True)
                royxat = []
        if not royxat:
            raise RuntimeError(_("Oflayn tarjimonni yuklab bo'lmadi. Internetni tekshirib, qayta urining."))
        ombor, nom = TOKENIZER_OMBORI
        royxat.append((f"{self.HF}/{ombor}/resolve/main/{nom}", nom, 0))    # ~5 MB
        return royxat

    def _faylni_yukla(self, url, nom, hajm, holat):
        """Bitta faylni yuklaydi. Uzilsa — .qism faylidan davom etadi (qayta boshlamaydi)."""
        import requests
        nishon = self.papka / nom
        if nishon.is_file() and (not hajm or nishon.stat().st_size == hajm):
            holat["tayyor"] += nishon.stat().st_size
            return
        qism = self.papka / (nom + ".qism")
        for urinish in range(1, 6):
            bor = qism.stat().st_size if qism.exists() else 0
            sarlavha = {"Range": f"bytes={bor}-"} if bor else {}
            try:
                with requests.get(url, headers=sarlavha, stream=True, timeout=(20, 60)) as javob:
                    if javob.status_code == 416:          # allaqachon to'liq
                        break
                    javob.raise_for_status()
                    if bor and javob.status_code != 206:  # server davom ettirishni bilmaydi — boshidan
                        bor = 0
                    holat["joriy"] = bor
                    with open(qism, "ab" if bor else "wb") as f:
                        for bolak in javob.iter_content(1 << 20):
                            f.write(bolak)
                            bekor.tekshir()
                            holat["joriy"] += len(bolak)
                break
            except (requests.RequestException, OSError) as xato:
                jurnal.warning("Yuklash uzildi (%s, %d-urinish): %s", nom, urinish, xato)
                if urinish == 5:
                    raise RuntimeError(_("Oflayn tarjimonni yuklab bo'lmadi. Internetni tekshirib, qayta urining.")
                                       + f"\n({xato})") from xato
                self.xabar(_("⚠️ Internet uzildi — {n} soniyadan keyin davom etamiz...", n=self.QAYTA_KUTISH))
                bekor.kut(self.QAYTA_KUTISH)
        if hajm and qism.stat().st_size != hajm:
            qism.unlink(missing_ok=True)
            raise RuntimeError(_("Oflayn tarjimonni yuklab bo'lmadi. Internetni tekshirib, qayta urining."))
        os.replace(qism, nishon)
        holat["tayyor"] += nishon.stat().st_size
        holat["joriy"] = 0

    def yuklab_ol(self):
        """Modelni bir marta yuklab oladi (~600 MB). Foiz, tezlik va qolgan vaqt ko'rsatiladi;
        internet uzilsa — to'xtagan joyidan davom etadi."""
        if self.tayyormi():
            return
        self.papka.mkdir(parents=True, exist_ok=True)
        shutil.rmtree(self.papka / ".cache", ignore_errors=True)    # v1.7.0–1.7.1 dan qolgan chala fayllar
        self.xabar(_("⬇️ Oflayn tarjimon yuklanmoqda (bir marta): {foiz}%", foiz=0))
        royxat = self._fayllar_royxati()
        jami = (sum(h for _u, _n, h in royxat) + 5_000_000) if royxat[0][2] else TAXMINIY_HAJM
        holat = {"tayyor": 0, "joriy": 0}
        tugadi = threading.Event()

        def kuzat():
            oldingi, vaqt = None, time.monotonic()
            while not tugadi.wait(1.0):
                hozir = holat["tayyor"] + holat["joriy"]
                t = time.monotonic()
                tezlik = (hozir - oldingi) / (t - vaqt) if oldingi is not None and t > vaqt else 0
                oldingi, vaqt = hozir, t
                foiz = min(99, int(hozir * 100 / jami))
                matn = _("⬇️ Oflayn tarjimon yuklanmoqda (bir marta): {foiz}%", foiz=foiz)
                matn += f"  —  {hozir / 1e6:.0f} / {jami / 1e6:.0f} MB"
                if tezlik > 1000:
                    qoldi = int((jami - hozir) / tezlik)
                    matn += f", {tezlik / 1e6:.1f} MB/s, ~{qoldi // 60}:{qoldi % 60:02d}"
                self.xabar(matn)
        threading.Thread(target=kuzat, daemon=True).start()
        try:
            for url, nom, hajm in royxat:
                self._faylni_yukla(url, nom, hajm, holat)
        finally:
            tugadi.set()
        if not self.tayyormi():
            raise RuntimeError(_("Oflayn tarjimonni yuklab bo'lmadi. Internetni tekshirib, qayta urining."))
        jurnal.info("Oflayn tarjimon yuklandi")
        self.xabar(_("✓ Oflayn tarjimon o'rnatilgan"))

    def _yukla(self):
        with self._qulf:
            if self._tarjimon is not None:
                return
            if not self.tayyormi():
                self.yuklab_ol()
            try:
                import ctranslate2
                import sentencepiece
            except ImportError as xato:
                raise RuntimeError(_("Oflayn tarjimon uchun kutubxona yetishmayapti: {nom}. "
                                     "Terminalda: pip install -r requirements.txt", nom=xato.name)) from xato
            self.xabar(_("⏳ Oflayn tarjimon ishga tushirilmoqda..."))
            self._sp = sentencepiece.SentencePieceProcessor(model_file=str(self.papka / "sentencepiece.bpe.model"))
            self._tarjimon = ctranslate2.Translator(str(self.papka), device="cpu", compute_type="int8",
                                                    intra_threads=max(1, (os.cpu_count() or 2) - 1))

    # ---------- Tarjima ----------
    @staticmethod
    def kod(til):
        return NLLB_KODLARI.get((til or "en").split("-")[0].lower(), "eng_Latn")

    @staticmethod
    def _gaplarga(qator):
        if len(qator) <= GAP_CHEGARASI:
            return [qator]
        gaplar = [g for g in re.split(r"(?<=[.!?…;])\s+", qator) if g.strip()]
        natija = []
        for g in gaplar:                         # nuqtasiz juda uzun "gap" — vergullardan bo'lamiz
            while len(g) > GAP_CHEGARASI * 2:
                kesim = g.rfind(", ", 0, GAP_CHEGARASI * 2)
                kesim = kesim + 1 if kesim > 0 else GAP_CHEGARASI * 2
                natija.append(g[:kesim].strip())
                g = g[kesim:].strip()
            natija.append(g)
        return natija

    # Model kirishni qaysi tartibda kutadi: yangi — [til] gap </s>, eski — gap </s> [til]
    FORMATLAR = ("yangi", "eski")

    def _toplamni_tarjima(self, toplam, manba_kod, maqsad_kod, fmt):
        manbalar = []
        for g in toplam:
            tokenlar = self._sp.encode(g, out_type=str)
            manbalar.append([manba_kod] + tokenlar + ["</s>"] if fmt == "yangi" else tokenlar + ["</s>", manba_kod])
        natijalar = self._tarjimon.translate_batch(
            manbalar, target_prefix=[[maqsad_kod]] * len(toplam), beam_size=2,
            max_decoding_length=256, repetition_penalty=1.1)
        chiqish = []
        for n in natijalar:
            tokenlar = [t for t in n.hypotheses[0] if t not in (maqsad_kod, "</s>", "<s>", "<unk>", "<pad>")]
            chiqish.append(self._sp.decode(tokenlar).strip())
        return chiqish

    @staticmethod
    def _yaroqlimi(manbalar, tarjimalar):
        """Tarjima ma'noli matnmi? (Buzilgan model hamma gapga bir xil "•" yoki bo'sh qaytaradi.)"""
        harfli = [(m, t) for m, t in zip(manbalar, tarjimalar) if re.search(r"[^\W\d_]{2}", m)]
        if not harfli:
            return True
        yaxshi = [t for _m, t in harfli if re.search(r"[^\W\d_]{2}", t)]
        if len(yaxshi) < max(1, len(harfli) * 0.7):
            return False
        return len(harfli) < 3 or len(set(yaxshi)) > 1

    def _formatni_aniqla(self, toplam, manba_kod, maqsad_kod):
        sinov = toplam[:4]
        for fmt in self.FORMATLAR:
            natija = self._toplamni_tarjima(sinov, manba_kod, maqsad_kod, fmt)
            jurnal.info("Oflayn tarjimon sinovi (%s): %r -> %r", fmt, sinov[:2], natija[:2])
            if self._yaroqlimi(sinov, natija):
                self._format = fmt
                return
        raise RuntimeError(_("Oflayn tarjimon noto'g'ri natija bermoqda (model buzilgan bo'lishi mumkin). "
                             "Sozlamalarda \"Avtomatik\" ni tanlang va xatolar jurnalini menga yuboring."))

    def tarjima(self, qatorlar, manba, maqsad):
        """Qatorlar ro'yxatini tarjima qiladi; natija aynan shuncha qator (bo'shlari bo'sh qoladi)."""
        self._yukla()
        if manba == "auto":                     # oflayn tarjimon tilni o'zi aniqlamaydi
            manba = "ar" if arab_matn.arabchami("\n".join(qatorlar)) else "en"
        manba_kod, maqsad_kod = self.kod(manba), self.kod(maqsad)
        gaplar, joylar = [], []                 # joylar: har bir gap qaysi qatorga tegishli
        for i, qator in enumerate(qatorlar):
            if qator.strip():
                for gap in self._gaplarga(qator.strip()):
                    gaplar.append(gap)
                    joylar.append(i)
        tarjimalar = []
        for bosh in range(0, len(gaplar), TOPLAM):
            if len(gaplar) > TOPLAM:
                self.xabar(_("🔄 Oflayn tarjima: {i}/{jami} gap...", i=min(bosh + TOPLAM, len(gaplar)), jami=len(gaplar)))
            bekor.tekshir()
            toplam = gaplar[bosh:bosh + TOPLAM]
            if self._format is None:
                self._formatni_aniqla(toplam, manba_kod, maqsad_kod)
            tarjimalar.extend(self._toplamni_tarjima(toplam, manba_kod, maqsad_kod, self._format))
        natija = [[] for _q in qatorlar]
        for i, matn in zip(joylar, tarjimalar):
            natija[i].append(matn)
        return [" ".join(q) for q in natija]


_YAGONA = None


def tarjimon(xabar=print):
    """Bitta umumiy nusxa: model xotiraga bir marta yuklanadi."""
    global _YAGONA
    if _YAGONA is None:
        _YAGONA = OflaynTarjimon(xabar)
    _YAGONA.xabar = xabar
    return _YAGONA


def _sinov():                                   # python oflayn_tarjima.py — tez tekshirish
    import ctranslate2
    t = tarjimon()
    t._yukla()
    print("ctranslate2:", ctranslate2.__version__, "| papka:", t.papka)
    for f in sorted(t.papka.iterdir()):
        print(f"   {f.name:32} {f.stat().st_size:>12,} bayt")
    gap = "Hello everyone, today we will learn about pointers in C++."
    print("tokenlar:", t._sp.encode(gap, out_type=str)[:12])
    for fmt in t.FORMATLAR:
        print(f"[{fmt}] ->", t._toplamni_tarjima([gap], "eng_Latn", "uzn_Latn", fmt))
    boshlandi = time.time()
    for til in ("uz", "ru", "tr", "ar"):
        print(til, "->", t.tarjima([gap, "A compiler translates source code into machine code."], "en", til))
    print(f"vaqt: {time.time() - boshlandi:.1f} s")


if __name__ == "__main__":
    _sinov()
