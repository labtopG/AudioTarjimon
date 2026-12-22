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
import threading
import time
from pathlib import Path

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
        self._qulf = threading.Lock()

    # ---------- Model ----------
    def tayyormi(self):
        return (self.papka / "model.bin").is_file() and (self.papka / "sentencepiece.bpe.model").is_file()

    def yuklab_ol(self):
        """Modelni bir marta yuklab oladi (~600 MB). Jarayon foizda ko'rsatiladi."""
        if self.tayyormi():
            return
        try:
            from huggingface_hub import hf_hub_download, snapshot_download
        except ImportError as xato:
            raise RuntimeError(_("Oflayn tarjimon uchun huggingface_hub kutubxonasi kerak.")) from xato
        self.papka.mkdir(parents=True, exist_ok=True)
        tugadi = threading.Event()

        def kuzat():                  # papka hajmiga qarab foizni ko'rsatib turamiz
            while not tugadi.wait(1.5):
                hajm = sum(f.stat().st_size for f in self.papka.rglob("*") if f.is_file())
                self.xabar(_("⬇️ Oflayn tarjimon yuklanmoqda (bir marta): {foiz}%",
                             foiz=min(99, int(hajm * 100 / TAXMINIY_HAJM))))
        threading.Thread(target=kuzat, daemon=True).start()
        oxirgi_xato = None
        try:
            for ombor in MODEL_OMBORLARI:
                try:
                    snapshot_download(ombor, local_dir=str(self.papka),
                                      allow_patterns=["model.bin", "config.json", "*vocabulary*"])
                    hf_hub_download(TOKENIZER_OMBORI[0], TOKENIZER_OMBORI[1], local_dir=str(self.papka))
                    if self.tayyormi():
                        jurnal.info("Oflayn tarjimon yuklandi: %s", ombor)
                        return
                except Exception as xato:          # noqa: BLE001 — keyingi omborni sinaymiz
                    jurnal.warning("Oflayn tarjimon yuklanmadi (%s)", ombor, exc_info=True)
                    oxirgi_xato = xato
        finally:
            tugadi.set()
        raise RuntimeError(_("Oflayn tarjimonni yuklab bo'lmadi. Internetni tekshirib, qayta urining.")
                           + (f"\n({oxirgi_xato})" if oxirgi_xato else ""))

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

    def tarjima(self, qatorlar, manba, maqsad):
        """Qatorlar ro'yxatini tarjima qiladi; natija aynan shuncha qator (bo'shlari bo'sh qoladi)."""
        self._yukla()
        manba_kod, maqsad_kod = self.kod(manba if manba != "auto" else "en"), self.kod(maqsad)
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
            toplam = gaplar[bosh:bosh + TOPLAM]
            manbalar = [[manba_kod] + self._sp.encode(g, out_type=str) + ["</s>"] for g in toplam]
            natijalar = self._tarjimon.translate_batch(
                manbalar, target_prefix=[[maqsad_kod]] * len(toplam), beam_size=2,
                max_decoding_length=256, repetition_penalty=1.1)
            for n in natijalar:
                tokenlar = [t for t in n.hypotheses[0] if t != maqsad_kod and t != "</s>"]
                tarjimalar.append(self._sp.decode(tokenlar).strip())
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
    t = tarjimon()
    boshlandi = time.time()
    for til in ("uz", "ru", "tr"):
        print(til, "->", t.tarjima(["Hello everyone, today we will learn about pointers in C++.",
                                    "A compiler translates source code into machine code."], "en", til))
    print(f"vaqt: {time.time() - boshlandi:.1f} s")


if __name__ == "__main__":
    _sinov()
