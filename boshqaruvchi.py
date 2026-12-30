"""Ilova mantig'i: xizmatlarni kutubxona bilan bog'laydi. Oyna faqat shu class bilan ishlaydi."""
import arab_matn
import bekor
import sayt_xizmati
import logging
import os
import re
import shutil
import time
from pathlib import Path

import numpy as np

from dublyaj_xizmati import SR, birlashtir, guruhlarga_ajrat, joylashtir, qotgan_vaqt, silliqla, tayanch_oraligi, trekni_yoz, video_davomi
from kutubxona import Kutubxona
from ovoz_xizmati import OvozXizmati
from pdf_xizmati import PdfXizmati, fayl_izi
from pleyer import Pleyer
from tarjima_xizmati import TarjimaXizmati
from til import _
from umumiy import TILLAR, KUTUBXONA_PAPKASI, json_oqi, json_yoz
import nutq_tuzatish
import texnik_lugat
from ingliz_talaffuz import inglizchani_soz
from video_xizmati import VideoXizmati, oqimlarni_aniqla, video_id_ajrat

jurnal = logging.getLogger("boshqaruvchi")


# Sinxron ovoz yasash usulining raqami. Usul yaxshilanganda oshiriladi — shunda eski usulda
# yasalgan ovozlar (masalan, gap boshi kesilganlari) keyingi safar avtomatik qayta yasaladi.
#   1 — Microsoft vaqtlari bo'yicha kesish;  2 — gaplar orasidagi jimlikdan kesish (v1.6.1)
#   3 — o'lchov birliklari va pul so'z bilan aytiladi: "16km" -> "o'n olti kilometr" (v1.6.2)
#   7 — yolg'iz harflar va kod so'zlari to'g'ri o'qiladi: "x" -> "iks", "while" -> "vayl" (v2.9.1)
#   8 — tarjimada inglizcha qolgan so'zlar avtomatik to'g'ri o'qiladi: "thread" -> "tred" (v2.11.0)
#   9 — if, else, bool, true, cout va "==" kabi kod so'zlari hamma tilda to'g'ri aytiladi (v2.11.1)
OVOZ_USULI = "10"
# Dasturlash darslari tarjimasi qoidalarining raqami (kod_sozlari, texnik_lugat, nutq_tuzatish). Sezilarli
# yaxshilanganda oshiriladi: ilova eski darsni ochishda yangidan tarjima qilishni taklif qiladi.
TARJIMA_USULI = "1"
SIYRAK_KADR = 10.0    # tayanch kadrlar orasi bundan uzun bo'lsa (soniya), video o'tkazilganda sezilarli qotadi


class Boshqaruvchi:
    def __init__(self, xabar=print, kutubxona_papkasi=KUTUBXONA_PAPKASI):
        self.xabar = xabar
        self.kutubxona = Kutubxona(kutubxona_papkasi)
        sozlama = self.kutubxona.sozlamalar
        self.tarjimon = TarjimaXizmati(xabar, usul=sozlama.get("tarjima_usuli", "google"),
                                       ai_kalit=sozlama.get("ai_kalit", ""), ai_model=sozlama.get("ai_model", "sifatli"))
        self.video = VideoXizmati(xabar)
        self.pdf = PdfXizmati()
        self.ovoz = OvozXizmati(xabar, surat=self.kutubxona.sozlamalar.get("ovoz_surati", "xotirjam"))
        self.pleyer = Pleyer(self.kutubxona.papka)

    def papka(self, eid):
        return self.kutubxona.papkasi(eid)

    @staticmethod
    def _bor(fayl):
        return fayl if fayl.exists() and fayl.stat().st_size > 0 else None

    # ================= YOUTUBE =================
    def qidir(self, soz):
        self.xabar(_("🔎 \"{soz}\" qidirilmoqda...", soz=soz))
        natija = self.video.qidir(soz)
        self.xabar(_("🔎 {n} ta natija topildi", n=len(natija)))
        return natija

    def video_qosh(self, havola, til="uz", audio_kerak=True):
        """YouTube darsini qo'shadi: ovozini yuklaydi, tinglaydi, tarjima qiladi va kerak bo'lsa
        tarjimani ovozga (mp3) aylantiradi. Element ID'sini qaytaradi."""
        vid = video_id_ajrat(havola)
        eid = f"v_{vid}" if vid else None

        if eid and (self.kutubxona.papka / eid / "guruhlar.json").exists():
            self.xabar(_("♻️ Bu dars kutubxonada bor, tayyor matndan foydalanamiz."))
        else:
            try:
                yuklangan = self.video.yuklab_ol(havola, self.kutubxona.papka)
                eid = f"v_{yuklangan['id']}"
                self.xabar(f"📺 {yuklangan['sarlavha']}")
                asl_til = self._tingla_va_saqla(eid, yuklangan["ovoz"])
            except bekor.Bekor:
                self._chalasini_tozala(eid)
                raise
            yuklangan["ovoz"].unlink(missing_ok=True)   # tinglangan ovoz endi kerak emas

            if self.kutubxona.top(eid) is None:
                self.kutubxona.qosh({"id": eid, "tur": "video", "manba_turi": "youtube",
                                     "sarlavha": yuklangan["sarlavha"], "manba": havola,
                                     "asl_til": asl_til, "davom": yuklangan["davom"],
                                     "joylash": yuklangan["joylash"]})
            else:
                self.kutubxona.yangila(eid, asl_til=asl_til, davom=yuklangan["davom"],
                                       joylash=yuklangan["joylash"])

        self.video_tarjimasi(eid, til)
        if audio_kerak:
            self.audio_yarat(eid, til)
        self.xabar(_("✅ Tayyor!"))
        return eid

    def _chalasini_tozala(self, eid):
        """Bekor qilingan, kutubxonaga hali qo'shilmagan darsning papkasini o'chiradi."""
        if eid and self.kutubxona.top(eid) is None:
            shutil.rmtree(self.kutubxona.papka / eid, ignore_errors=True)

    def _tingla_va_saqla(self, eid, ovoz_fayl):
        """Nutqni tinglab, gaplarni (vaqtlari bilan) va asl matnni saqlaydi. Aniqlangan tilni qaytaradi."""
        papka = self.papka(eid)
        # Darsning o'z papkasida emas: bekor qilinganda u o'chadi, tinglangan qismi esa saqlanib qolsin
        chala = self.kutubxona.papka / "chala" / f"{eid}.json"
        chala.parent.mkdir(parents=True, exist_ok=True)
        bolaklar, asl_til = self.video.matnga(ovoz_fayl, chala)
        guruhlar = guruhlarga_ajrat(bolaklar)
        if not guruhlar:
            raise RuntimeError(_("Bu faylda nutq topilmadi (faqat musiqa yoki jimlik bo'lishi mumkin)."))
        json_yoz(papka / "guruhlar.json", guruhlar)
        (papka / "asl.txt").write_text("\n".join(g["matn"] for g in guruhlar), encoding="utf-8")
        chala.unlink(missing_ok=True)
        return asl_til

    # ================= KOMPYUTERDAGI FAYL =================
    def fayl_qosh(self, yol, til="uz", dublyaj=True):
        """Kompyuterdagi video (yoki audio) faylni qo'shadi, tarjima qiladi va dublyaj qiladi."""
        yol = Path(yol)
        tasvir_bor, ovoz_bor = oqimlarni_aniqla(yol)
        if not ovoz_bor:
            raise RuntimeError(_("Bu faylda ovoz topilmadi yoki fayl video emas."))

        self.xabar(_("📁 Fayl tekshirilmoqda..."))
        eid = f"f_{fayl_izi(yol)[:12]}"
        papka = self.papka(eid)
        if (papka / "guruhlar.json").exists():
            self.xabar(_("♻️ Bu fayl kutubxonada bor, tayyor matndan foydalanamiz."))
        else:
            joy = papka / (("video" if tasvir_bor else "ovoz") + yol.suffix.lower())
            if not joy.exists():
                try:
                    os.link(yol, joy)            # qattiq havola: diskda qo'shimcha joy olmaydi
                except OSError:
                    self.xabar(_("📁 Fayl kutubxonaga nusxalanmoqda..."))
                    shutil.copyfile(yol, joy)
            try:
                asl_til = self._tingla_va_saqla(eid, joy)
            except bekor.Bekor:
                self._chalasini_tozala(eid)      # foydalanuvchining asl fayliga tegilmaydi
                raise
            if self.kutubxona.top(eid) is None:
                self.kutubxona.qosh({"id": eid, "tur": "video", "manba_turi": "fayl",
                                     "sarlavha": yol.stem, "manba": str(yol), "asl_til": asl_til})
            else:
                self.kutubxona.yangila(eid, asl_til=asl_til)

        self.video_tarjimasi(eid, til)
        if dublyaj and tasvir_bor:
            self.dublyaj_yarat(eid, til)
        elif dublyaj:
            self.audio_yarat(eid, til)   # tasvirsiz fayl (ma'ruza): tarjima ovozi
        self.xabar(_("✅ Tayyor!"))
        return eid

    def _video_fayli(self, eid):
        topilgan = sorted(f for f in self.papka(eid).glob("video.*")
                          if f.suffix not in (".part", ".ytdl", ".olchov") and f.stat().st_size > 0)
        return topilgan[0] if topilgan else None

    def asl_matn(self, eid):
        fayl = self.papka(eid) / "asl.txt"
        return fayl.read_text(encoding="utf-8") if fayl.exists() else ""

    def tayyor_tarjima(self, eid, til):
        fayl = self.papka(eid) / f"tarjima_{til}.txt"
        return fayl.read_text(encoding="utf-8") if fayl.exists() else None

    # ---------- Veb-sahifalar ----------
    def saytmi(self, eid):
        return bool(eid) and eid.startswith("s_")

    def sayt_malumoti(self, eid):
        return json_oqi(self.papka(eid) / "sahifa.json", None) if self.saytmi(eid) else None

    def sayt_qosh(self, havola, til, saqla=True, fayl=None, eid=None):
        """Sahifani yuklaydi (yoki saqlangan fayldan oladi) va tarjima qiladi. saqla=False — sahifa ichidagi
        havola orqali ochilgan: tarjimasi saqlanadi, lekin kutubxona ro'yxatini to'ldirmaydi."""
        if fayl:
            baytlar, url = sayt_xizmati.fayldan(fayl)
            eid = sayt_xizmati.sahifa_id(url or Path(fayl).name)
            kodlash = None
        else:
            url = sayt_xizmati.manzil(havola)
            eid = eid or sayt_xizmati.sahifa_id(url)
        eski_d = self.sayt_malumoti(eid)
        yangi = eski_d is None
        if yangi or fayl or eski_d.get("usul") != sayt_xizmati.USUL:
            try:
                if not fayl:
                    self.xabar(_("🌐 Sahifa yuklanmoqda..."))
                    baytlar, url, kodlash = sayt_xizmati.yukla(url)
                papka = self.papka(eid)
                papka.mkdir(parents=True, exist_ok=True)
                d = sayt_xizmati.ajrat(baytlar, url, kodlash, papka, Path(fayl).parent if fayl else None)
                if yangi or eski_d["qatorlar"] != d["qatorlar"]:
                    for eski in papka.glob("tarjima_*.txt"):
                        eski.unlink()            # sahifa yangilangan — eski tarjima mos kelmaydi
                json_yoz(papka / "sahifa.json", d)
                (papka / "asl.txt").write_text("\n".join(map(sayt_xizmati.oddiy_matn, d["qatorlar"], d["kodlar"])),
                                               encoding="utf-8")
            except RuntimeError:
                if yangi or fayl:                # oldin ochilgan sahifa esa internetsiz ham o'qilaveradi
                    self._chalasini_tozala(eid)
                    raise
            except BaseException:
                if yangi:
                    self._chalasini_tozala(eid)
                raise
        if saqla:
            self.saytni_saqla(eid)
        self.video_tarjimasi(eid, til)
        self._sayt_menyusini_tayyorla(eid, til)
        return eid

    def _saytlar_fayli(self, url, nom):
        papka = self.kutubxona.papka / "saytlar"
        papka.mkdir(exist_ok=True)
        return papka / (re.sub(r"[^\w.-]", "_", sayt_xizmati.host(url)) + f"_{nom}.json")

    def sayt_menyusi(self, d):
        """Sahifaning boblar menyusi. Sahifaning o'zida bo'lmasa — sayt bosh sahifasidagi mundarija."""
        ozi = d.get("menyu") or []
        if not d["url"] or d.get("menyu_ishonchli"):
            return ozi
        men = sayt_xizmati.sahifa_id(d["url"])
        umumiy = json_oqi(self._saytlar_fayli(d["url"], "mundarija"), [])
        if len(umumiy) > len(ozi) and any(b["h"] and sayt_xizmati.sahifa_id(b["h"]) == men for b in umumiy):
            return umumiy
        if men == sayt_xizmati.sahifa_id(sayt_xizmati.bosh_sahifa(d["url"])):      # bosh sahifa: mundarija yoki umumiy menyu
            return max(ozi, umumiy, d.get("zaxira") or [], d.get("royxat") or [], key=len)
        return ozi or d.get("zaxira") or []

    def _sayt_menyusini_tayyorla(self, eid, til):
        """Menyuni topadi va boblar nomini tarjima qiladi (har bir sayt uchun bir marta). Xatosi sahifaga xalaqit bermaydi."""
        d = self.sayt_malumoti(eid)
        if not d["url"]:
            return
        try:
            fayl = self._saytlar_fayli(d["url"], "mundarija")
            bosh = sayt_xizmati.bosh_sahifa(d["url"])
            if not d.get("menyu_ishonchli") and (not fayl.exists() or time.time() - fayl.stat().st_mtime > 14 * 86400):
                if sayt_xizmati.sahifa_id(d["url"]) == sayt_xizmati.sahifa_id(bosh):
                    royxat = d.get("royxat") or []
                else:
                    self.xabar(_("📑 Sayt mundarijasi olinmoqda..."))
                    try:
                        baytlar, url, kodlash = sayt_xizmati.yukla(bosh)
                        royxat = sayt_xizmati.ajrat(baytlar, url, kodlash)["royxat"]
                    except RuntimeError:
                        royxat = []
                json_yoz(fayl, royxat if len(royxat) >= 10 else [])
            menyu = sayt_xizmati._yaqini(self.sayt_menyusi(d), sayt_xizmati.sahifa_id(d["url"]))
            if til == d["til"]:
                return
            nomlar_fayli = self._saytlar_fayli(d["url"], til)
            nomlar = json_oqi(nomlar_fayli, {})
            yangi = [m for m in dict.fromkeys(b["m"] for b in menyu) if m not in nomlar]
            if not yangi or (self.tarjimon.oflayn_ishlayaptimi() and len(yangi) > 80):
                return                           # oflayn tarjimon uchun uzoq — menyu asl tilida qoladi
            self.xabar(_("📑 Boblar nomi tarjima qilinmoqda..."))
            kesh = nomlar_fayli.with_suffix(".qisman.json")
            nomlar.update(zip(yangi, self.tarjimon.qatorlarni_tarjima(yangi, d["til"], til, kesh_fayl=str(kesh))))
            json_yoz(nomlar_fayli, nomlar)
            kesh.unlink(missing_ok=True)
        except Exception:                        # noqa: BLE001
            jurnal.warning("Sayt menyusi tayyor bo'lmadi: %s", d["url"], exc_info=True)

    def sayt_tayyormi(self, eid, til):
        d = self.sayt_malumoti(eid)
        return d is not None and d.get("usul") == sayt_xizmati.USUL and self.tayyor_tarjima(eid, til) is not None

    def saytni_saqla(self, eid):
        d = self.sayt_malumoti(eid)
        if d and not self.kutubxona.top(eid):
            self.kutubxona.qosh({"id": eid, "tur": "sayt", "manba_turi": "sayt", "sarlavha": d["sarlavha"],
                                 "manba": d["url"], "asl_til": d["til"]})

    def sayt_sahifasi(self, eid, til):
        """Tarjima qilingan sahifaning HTML fayli (tarjima bo'lmasa — avval tarjima qiladi)."""
        d = self.sayt_malumoti(eid)
        if d is None:
            raise RuntimeError(_("Bu darsning matni topilmadi. Darsni o'chirib, qayta qo'shing."))
        self.video_tarjimasi(eid, til)
        menyu = self.sayt_menyusi(d)
        nomlar = json_oqi(self._saytlar_fayli(d["url"], til), {}) if menyu else {}
        qatorlar = json_oqi(self.papka(eid) / f"sayt_{til}.json", d["qatorlar"])
        fayl = self.papka(eid) / f"sayt_{til}.html"
        fayl.write_text(sayt_xizmati.sahifa(d, eid, qatorlar, til, TILLAR, bool(self.kutubxona.top(eid)), menyu, nomlar), encoding="utf-8")
        return fayl

    def _sayt_tarjimasi(self, eid, til):
        d = self.sayt_malumoti(eid)
        papka = self.papka(eid)
        if d["til"] == til:
            tarjima = d["qatorlar"]
        else:
            self.xabar(_("🔄 Tarjima qilinmoqda..."))
            kesh = papka / f".tarjima_{til}.qisman.json"
            tarjima = self.tarjimon.qatorlarni_tarjima(d["qatorlar"], d["til"], til, kesh_fayl=str(kesh))
            kesh.unlink(missing_ok=True)
        json_yoz(papka / f"sayt_{til}.json", tarjima)
        matn = "\n".join(map(sayt_xizmati.oddiy_matn, tarjima, d["kodlar"]))
        (papka / f"tarjima_{til}.txt").write_text(matn, encoding="utf-8")
        self.xabar(_("✅ Tayyor!"))
        return matn

    def _sayt_audio(self, eid, til):
        """Sahifa matni ketma-ket o'qilgan mp3 (gaplar orasida qisqa pauza)."""
        gaplar = [q for q in self.video_tarjimasi(eid, til).split("\n") if q.strip()]
        d = self.sayt_malumoti(eid)
        if d.get("til") == "en":
            asl = "\n".join(d["qatorlar"])
            gaplar = [inglizchani_soz(g, asl, til) for g in gaplar]
        kliplar = self.ovoz.kliplar(gaplar, til)
        jim = np.zeros(int(0.35 * SR), np.float32)
        fayl = self.papka(eid) / f"audio_{til}.mp3"
        vaqtinchalik = fayl.with_name(f"audio_{til}.yozilmoqda.mp3")
        try:
            trekni_yoz(np.concatenate([q for k in kliplar for q in (k, jim)]), vaqtinchalik)
        except bekor.Bekor:
            vaqtinchalik.unlink(missing_ok=True)
            raise
        os.replace(vaqtinchalik, fayl)
        self._audio_belgila(fayl.with_suffix(""))
        return fayl

    def video_tarjimasi(self, eid, til):
        tayyor = self.tayyor_tarjima(eid, til)
        if tayyor is not None:
            return tayyor
        if self.saytmi(eid):
            return self._sayt_tarjimasi(eid, til)

        element = self.kutubxona.top(eid)
        qatorlar = nutq_tuzatish.tuzat(self.asl_matn(eid).split("\n"))
        if element.get("asl_til") == til:
            tarjima = qatorlar
        else:
            self.xabar(_("🔄 Tarjima qilinmoqda..."))
            kesh = self.papka(eid) / f".tarjima_{til}.qisman.json"
            tarjima = self.tarjimon.qatorlarni_tarjima(qatorlar, element.get("asl_til") or "auto", til,
                                                       kesh_fayl=str(kesh))
            kesh.unlink(missing_ok=True)
        matn = "\n".join(tarjima)
        (self.papka(eid) / f"tarjima_{til}.txt").write_text(matn, encoding="utf-8")
        self.tarjimani_belgila(eid, til)
        return matn

    def tarjimani_belgila(self, eid, til):
        (self.papka(eid) / f"tarjima_{til}.usul").write_text(TARJIMA_USULI, encoding="utf-8")

    def tarjima_eskimi(self, eid, til):
        """Dasturlash darsi eski qoidalar bilan tarjima qilinganmi (matnda "if", "std", "bit" xato bo'lishi mumkin)."""
        element = self.kutubxona.top(eid) or {}
        if element.get("tur") != "video" or element.get("asl_til", "en") != "en" or self.tayyor_tarjima(eid, til) is None:
            return False
        belgi = self.papka(eid) / f"tarjima_{til}.usul"
        if belgi.exists() and belgi.read_text(encoding="utf-8").strip() == TARJIMA_USULI:
            return False
        return texnik_lugat.texnikmi("\n".join(nutq_tuzatish.tuzat(self.asl_matn(eid).split("\n"))))

    def tarjimani_yangila(self, eid, til):
        """Yangi qoidalar bilan qayta tarjima; tayyor dublyaj video bo'lsa, uni ham yangidan yig'adi.
        Eski matn va video yangisi tayyor bo'lgandagina almashadi. Dublyaj faylini (yoki None) qaytaradi."""
        self.qayta_tarjima(eid, til, dublyaj_qolsin=True)
        return self.dublyajni_yangila(eid, til) if self.tayyor_dublyaj(eid, til) else None

    def tarjima_usulini_ornat(self, usul):
        """"google" (avtomatik: Google, to'xtasa — oflayn), "oflayn" (doim oflayn) yoki "ai" (sun'iy intellekt)."""
        self.tarjimon.usul = usul
        self.kutubxona.sozlama_yoz("tarjima_usuli", usul)

    def ai_sozla(self, kalit=None, model=None):
        if kalit is not None:
            self.tarjimon.ai_kalit = kalit.strip()
            self.tarjimon._ai_toxtagan = 0.0
            self.kutubxona.sozlama_yoz("ai_kalit", kalit.strip())
        if model is not None:
            self.tarjimon.ai_model = model
            self.kutubxona.sozlama_yoz("ai_model", model)

    def qayta_tarjima(self, eid, til, dublyaj_qolsin=False):
        """Yangidan tarjima qiladi va eski matndan yasalgan ovoz/dublyajni o'chiradi (masalan, lug'atga yangi so'z
        qo'shilgandan keyin). Yangi tarjima chiqmasa (internet yo'q, bekor qilindi), eskisi joyida qoladi."""
        papka = self.papka(eid)
        matn, zaxira = papka / f"tarjima_{til}.txt", papka / f"tarjima_{til}.eski"
        if matn.exists():
            os.replace(matn, zaxira)
        try:
            natija = self.video_tarjimasi(eid, til)
        finally:
            if matn.exists():
                zaxira.unlink(missing_ok=True)
            elif zaxira.exists():
                os.replace(zaxira, matn)
        for nom in (f"sinxron_{til}.mp3", f"sinxron_{til}.usul", f"sinxron_{til}.json", f"pleyer_{til}.html",
                    f"dublyaj_{til}.usul", f"audio_{til}.mp3", f"audio_{til}.wav",
                    *(() if dublyaj_qolsin else (f"dublyaj_{til}.mp4",))):
            (papka / nom).unlink(missing_ok=True)
        return natija

    def internetsiz_fayllar(self, eid):
        """Internetsiz ko'rsa bo'ladigan dublyaj videolar: {til: fayl}."""
        papka = self.papka(eid)
        return {til: papka / f"dublyaj_{til}.mp4" for til in TILLAR
                if (papka / f"dublyaj_{til}.mp4").is_file()}

    def internetsiz_videolar(self):
        """Kutubxonadagi, internetsiz ko'rsa bo'ladigan videolar ro'yxati."""
        royxat = []
        for element in self.kutubxona.elementlar:
            if element["tur"] != "video":
                continue
            fayllar = self.internetsiz_fayllar(element["id"])
            if fayllar:
                royxat.append({"element": element, "fayllar": fayllar,
                               "hajm": sum(f.stat().st_size for f in fayllar.values())})
        return royxat

    def video_bormi(self, eid):
        return self._video_fayli(eid) is not None

    def youtube_mi(self, eid):
        element = self.kutubxona.top(eid) or {}
        return element.get("manba_turi", "youtube") == "youtube" and eid.startswith("v_")

    def _sinxron_eskimi(self, papka, til):
        belgi = papka / f"sinxron_{til}.usul"
        return not belgi.exists() or belgi.read_text(encoding="utf-8").strip() != self.ovoz_usuli()

    def ovoz_usuli(self):
        """Ovoz qaysi usul va sur'atda yasalganini bildiruvchi belgi. O'zgarsa, eski ovozlar qayta yasaladi."""
        return f"{OVOZ_USULI}-{self.ovoz.surat}"

    def ovoz_suratini_ornat(self, surat):
        self.ovoz.surat = surat
        self.kutubxona.sozlama_yoz("ovoz_surati", surat)

    def _audio_yangimi(self, asos):
        """audio_... fayli hozirgi sur'atda yasalganmi (asos — kengaytmasiz yo'l)."""
        belgi = asos.with_name(asos.name + ".usul")
        return belgi.exists() and belgi.read_text(encoding="utf-8").strip() == self.ovoz_usuli()

    def _audio_belgila(self, asos):
        asos.with_name(asos.name + ".usul").write_text(self.ovoz_usuli(), encoding="utf-8")

    def tayyor_audio(self, eid, til):
        """Tarjima ovozi: avval videoga moslangani (sinxron), bo'lmasa eski uzluksiz mp3.
        Eski usulda yasalgan sinxron ovoz "tayyor emas" hisoblanadi — u qayta yasaladi."""
        papka = self.papka(eid)
        if (papka / f"sinxron_{til}.mp3").exists() and self._sinxron_eskimi(papka, til):
            return None
        if self.saytmi(eid) and not self._audio_yangimi(papka / f"audio_{til}"):
            return None
        for nom in (f"sinxron_{til}.mp3", f"audio_{til}.mp3", f"audio_{til}.wav"):
            fayl = self._bor(papka / nom)
            if fayl:
                return fayl
        return None

    def _ovozga(self, eid, guruhlar, tarjimalar, til):
        """Tarjimada inglizcha qolgan so'zlarni aytilishi bo'yicha yozadi (faqat ovoz uchun)."""
        if (self.kutubxona.top(eid) or {}).get("asl_til", "en") != "en":
            return tarjimalar
        asl = nutq_tuzatish.tuzat([g["matn"] for g in guruhlar])
        return [inglizchani_soz(t, a, til) for t, a in zip(tarjimalar, asl)]

    def audio_yarat(self, eid, til):
        """Tarjima ovozi: har bir gap videoda aytilgan vaqtga qo'yilgan bitta mp3 (sinxron_<til>.mp3).
        Shuning uchun uni video bilan bir vaqtda o'ynatsa, ovoz tasvirga mos keladi."""
        papka = self.papka(eid)
        tayyor = self._bor(papka / f"sinxron_{til}.mp3")
        if tayyor and not self._sinxron_eskimi(papka, til):
            return tayyor
        if self.saytmi(eid):
            eski = self._bor(papka / f"audio_{til}.mp3")
            try:
                return self.tayyor_audio(eid, til) or self._sayt_audio(eid, til)
            except RuntimeError:                 # internet yo'q — oldingi sur'atdagi ovoz ham bo'ladi
                if eski:
                    return eski
                raise
        guruhlar = json_oqi(papka / "guruhlar.json", [])
        if not guruhlar:
            raise RuntimeError(_("Bu darsning matni topilmadi. Darsni o'chirib, qayta qo'shing."))
        tarjimalar = self.video_tarjimasi(eid, til).split("\n")
        tarjimalar = (tarjimalar + [""] * len(guruhlar))[:len(guruhlar)]

        try:
            kliplar = self.ovoz.kliplar(self._ovozga(eid, guruhlar, tarjimalar, til), til, papka / f".kliplar_{til}")
        except RuntimeError:                     # internet yo'q — oldingi usuldagi ovoz ham bo'ladi
            if tayyor:
                return tayyor
            raise
        self.xabar(_("🎚 Ovoz videodagi nutq vaqtiga moslanmoqda..."))
        element = self.kutubxona.top(eid) or {}
        video = self._video_fayli(eid)
        davom = (video_davomi(video) if video else 0) or element.get("davom") or guruhlar[-1]["oxir"] + 1
        trek, xarita, joylar = joylashtir(guruhlar, kliplar, float(davom))
        vaqtinchalik = papka / f"sinxron_{til}.yozilmoqda.mp3"
        try:
            trekni_yoz(trek, vaqtinchalik)
        except bekor.Bekor:
            vaqtinchalik.unlink(missing_ok=True)
            raise
        os.replace(vaqtinchalik, papka / f"sinxron_{til}.mp3")
        json_yoz(papka / f"sinxron_{til}.json", {"xarita": xarita, "joylar": joylar})
        (papka / f"sinxron_{til}.usul").write_text(self.ovoz_usuli(), encoding="utf-8")
        shutil.rmtree(papka / f".kliplar_{til}", ignore_errors=True)
        return papka / f"sinxron_{til}.mp3"

    def joylash_taqiqlanganmi(self, eid):
        """Video egasi uni boshqa saytlarda (bizning pleyerda) ko'rsatishni taqiqlaganmi."""
        return (self.kutubxona.top(eid) or {}).get("joylash") is False

    def pleyer_tayyorla(self, eid, til):
        """YouTube videosi + tarjima ovozi pleyer sahifasini tayyorlaydi (video yuklanmaydi)."""
        if not self.youtube_mi(eid):
            raise RuntimeError(_("Bu dars YouTube'dan emas."))
        self.audio_yarat(eid, til)
        papka = self.papka(eid)
        guruhlar = json_oqi(papka / "guruhlar.json", [])
        tarjimalar = self.video_tarjimasi(eid, til).split("\n")
        element = self.kutubxona.top(eid)
        return self.pleyer.sahifa_yoz(papka, eid[2:], til, element["sarlavha"], guruhlar, tarjimalar,
                                      json_oqi(papka / f"sinxron_{til}.json", {}))

    def tayyor_dublyaj(self, eid, til):
        return self._bor(self.papka(eid) / f"dublyaj_{til}.mp4")

    def dublyaj_yarat(self, eid, til):
        """Videoning tasviri + tarjima ovozi (vaqtga moslangan) = dublyaj_<til>.mp4"""
        tayyor = self.tayyor_dublyaj(eid, til)
        if tayyor:
            return tayyor
        papka = self.papka(eid)

        video = self._video_fayli(eid)
        if video is None and self.youtube_mi(eid):
            video = self.video.video_yukla(self.kutubxona.top(eid)["manba"], papka)
        if video is None:
            raise RuntimeError(_("Bu faylda tasvir yo'q, dublyaj video yaratib bo'lmaydi. "
                                 "Tarjima ovozini eshitishingiz mumkin."))

        guruhlar = json_oqi(papka / "guruhlar.json", [])
        tarjimalar = self.video_tarjimasi(eid, til).split("\n")
        tarjimalar = (tarjimalar + [""] * len(guruhlar))[:len(guruhlar)]

        davom = video_davomi(video)
        self._joy_yetadimi(papka, davom, video.stat().st_size)
        kliplar = self.ovoz.kliplar(self._ovozga(eid, guruhlar, tarjimalar, til), til, papka / f".kliplar_{til}")
        self.xabar(_("🎚 Ovoz videodagi nutq vaqtiga moslanmoqda..."))
        trek, xarita, _joylar = joylashtir(guruhlar, kliplar, davom)

        self.xabar(_("🎬 Dublyaj video yig'ilmoqda..."))
        natija = papka / f"dublyaj_{til}.mp4"
        vaqtinchalik = papka / f"dublyaj_{til}.yigilmoqda.mp4"
        try:
            birlashtir(video, trek, vaqtinchalik, xarita,
                       lambda n: self.xabar(_("🎬 Dublyaj video yig'ilmoqda: {foiz}%", foiz=n)))
        except bekor.Bekor:
            vaqtinchalik.unlink(missing_ok=True)
            raise
        os.replace(vaqtinchalik, natija)
        self.dublyajni_belgila(eid, til)
        shutil.rmtree(papka / f".kliplar_{til}", ignore_errors=True)
        self._olchov(natija)                     # uzun videoda bir necha soniya oladi — oynani qotirmaslik uchun hozir
        self._olchov(video)
        return natija

    @staticmethod
    def _joy_yetadimi(papka, davom, video_hajmi):
        """Uzun videoda diskda joy yetishini oldindan tekshiradi (soatlab ishlab, oxirida to'xtab qolmasin)."""
        kerak = video_hajmi * 1.05 + davom * 1.4 * SR * 2
        bosh = shutil.disk_usage(papka).free
        if davom > 3600 and bosh < kerak:
            raise RuntimeError(_("Diskda joy yetmaydi: {kerak} GB kerak, {bosh} GB bo'sh. Keraksiz fayllarni o'chirib, "
                                 "qayta urinib ko'ring.", kerak=f"{kerak / 1e9:.1f}", bosh=f"{bosh / 1e9:.1f}"))

    def _olchov(self, fayl):
        """Videoning o'lchovlari {"qotgan", "oraliq"}. Bir marta hisoblanib, yonidagi faylda saqlanadi."""
        fayl = Path(fayl)
        belgi, izi = fayl.with_name(fayl.name + ".olchov"), [fayl.stat().st_size, int(fayl.stat().st_mtime)]
        d = json_oqi(belgi, {})
        if d.get("izi") != izi:
            d = {"izi": izi, "qotgan": round(qotgan_vaqt(fayl), 2), "oraliq": round(tayanch_oraligi(fayl), 2)}
            json_yoz(belgi, d)
        return d

    def rasmi_qotadimi(self, eid, til):
        """Dublyaj eski usulda (videoni haddan tashqari sekinlashtirib) yig'ilgan va rasmi joyida turib qoladimi."""
        fayl, asl = self.tayyor_dublyaj(eid, til), self._video_fayli(eid)
        if not fayl or not asl:
            return False
        try:                    # ekran yozuvlarida asl videoning o'zi ham "turib qolishi" mumkin — farqiga qaraymiz
            return self._olchov(fayl)["qotgan"] - 2 * self._olchov(asl)["qotgan"] > 3.0
        except Exception as xato:                       # noqa: BLE001
            jurnal.warning("Video tekshirilmadi: %s", xato)
            return False

    def silliqlash_kerakmi(self, fayl):
        """Oldinga/orqaga o'tkazganda uzoq qotadigan videomi (tayanch kadrlari juda siyrak)."""
        fayl = Path(fayl)
        if fayl.with_suffix(".silliqsiz").exists():     # foydalanuvchi rad etgan
            return False
        try:
            return self._olchov(fayl)["oraliq"] > SIYRAK_KADR
        except Exception as xato:                       # noqa: BLE001 — tekshiruv videoni ochishga xalaqit bermasin
            jurnal.warning("Tayanch kadrlar tekshirilmadi: %s", xato)
            return False

    def videoni_silliqla(self, fayl):
        fayl = Path(fayl)
        vaqtinchalik = fayl.with_name(fayl.stem + ".silliqlanmoqda.mp4")
        try:
            silliqla(fayl, vaqtinchalik, lambda n: self.xabar(_("🎬 Video qayta ishlanmoqda: {foiz}%", foiz=n)))
            os.replace(vaqtinchalik, fayl)
        finally:
            vaqtinchalik.unlink(missing_ok=True)
        return fayl

    def dublyaj_eskimi(self, eid, til):
        """Dublyaj eski usulda (ovozi tezlashtirilgan) yasalganmi."""
        belgi = self.papka(eid) / f"dublyaj_{til}.usul"
        return not belgi.exists() or belgi.read_text(encoding="utf-8").strip() != self.ovoz_usuli()

    def dublyajni_belgila(self, eid, til):
        (self.papka(eid) / f"dublyaj_{til}.usul").write_text(self.ovoz_usuli(), encoding="utf-8")

    def dublyajni_yangila(self, eid, til):
        """Dublyajni yangi usulda qaytadan yasaydi (tarjima matni o'zgarmaydi)."""
        eski = self.papka(eid) / f"dublyaj_{til}.mp4"
        zaxira = eski.with_name(f"eski_dublyaj_{til}.mp4")
        os.replace(eski, zaxira)
        try:
            return self.dublyaj_yarat(eid, til)
        finally:
            if eski.exists():
                zaxira.unlink(missing_ok=True)
            else:
                os.replace(zaxira, eski)         # xato yoki bekor qilindi — eskisi joyida qoladi

    # ================= PDF =================
    def pdf_qosh(self, yol):
        yol = Path(yol)
        eid = f"p_{fayl_izi(yol)[:12]}"
        if self.kutubxona.top(eid):
            self.xabar(_("♻️ Bu kitob kutubxonada bor."))
            return eid

        self.xabar(_("📄 Kitob qo'shilmoqda..."))
        kitob = self.papka(eid) / "kitob.pdf"
        shutil.copyfile(yol, kitob)
        sahifalar_soni, sarlavha = self.pdf.malumot(kitob)
        self.kutubxona.qosh({"id": eid, "tur": "pdf", "sarlavha": sarlavha or yol.stem,
                             "manba": yol.name, "sahifalar_soni": sahifalar_soni,
                             "oxirgi_sahifa": 0})
        self.xabar(_("✅ Kitob qo'shildi: {n} sahifa", n=sahifalar_soni))
        return eid

    def pdf_asl(self, eid, raqam):
        return self.pdf.sahifa(self.papka(eid) / "kitob.pdf", raqam)

    def _kesh_fayli(self, eid, til):
        return self.papka(eid) / f"sahifalar_{til}.json"

    def pdf_tayyor_tarjima(self, eid, raqam, til):
        return json_oqi(self._kesh_fayli(eid, til), {}).get(str(raqam))

    def pdf_tarjima(self, eid, raqam, til):
        tayyor = self.pdf_tayyor_tarjima(eid, raqam, til)
        if tayyor is not None:
            return tayyor

        asl = self.pdf_asl(eid, raqam)
        if til == "ar" and arab_matn.arabchami(asl):
            tarjima = asl                        # kitobning o'zi arabcha
        elif asl.strip():
            self.xabar(_("🔄 {n}-sahifa tarjima qilinmoqda...", n=raqam + 1))
            tarjima = self.tarjimon.tarjima(asl, "ar" if arab_matn.arabchami(asl) else "auto", til)
        else:
            tarjima = ""

        kesh = json_oqi(self._kesh_fayli(eid, til), {})
        kesh[str(raqam)] = tarjima
        json_yoz(self._kesh_fayli(eid, til), kesh)
        return tarjima

    def pdf_sahifa_belgila(self, eid, raqam):
        self.kutubxona.yangila(eid, oxirgi_sahifa=raqam)

    def pdf_tayyor_audio(self, eid, raqam, til):
        if not self._audio_yangimi(self.papka(eid) / f"audio_{til}_s{raqam + 1}"):
            return None                          # yo'q yoki boshqa sur'atda yasalgan
        for kengaytma in (".mp3", ".wav"):
            fayl = self._bor(self.papka(eid) / f"audio_{til}_s{raqam + 1}{kengaytma}")
            if fayl:
                return fayl
        return None

    def pdf_audio(self, eid, raqam, til):
        asos = self.papka(eid) / f"audio_{til}_s{raqam + 1}"
        if self.pdf_tayyor_audio(eid, raqam, til):
            return self.pdf_tayyor_audio(eid, raqam, til)
        eski = next((f for f in (self._bor(asos.with_name(asos.name + k)) for k in (".mp3", ".wav")) if f), None)
        tarjima = self.pdf_tarjima(eid, raqam, til)
        if not tarjima.strip():
            raise RuntimeError(_("Bu sahifada o'qiladigan matn yo'q."))
        try:
            fayl = self.ovoz.yoz(inglizchani_soz(tarjima, self.pdf_asl(eid, raqam), til), asos, til)
        except RuntimeError:                     # internet yo'q — oldingi sur'atdagi ovoz ham bo'ladi
            if eski:
                return eski
            raise
        if eski and eski != fayl:
            eski.unlink(missing_ok=True)
        self._audio_belgila(asos)
        return fayl

    # ================= UMUMIY =================
    def ochir(self, eid):
        self.kutubxona.ochir(eid)
