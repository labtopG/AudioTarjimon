"""Audio Tarjimon — asosiy oyna. Ishga tushirish: python ilova.py"""
import logging
import platform
import queue
import re
import shutil
import subprocess
import threading
import time
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, font as tkfont, messagebox as tk_messagebox, ttk

try:
    import sv_ttk                      # zamonaviy (Windows 11 uslubidagi) ko'rinish
except ImportError:                    # o'rnatilmagan bo'lsa ham ilova ishlayveradi
    sv_ttk = None

import izohlar
import ai_tarjima
from tarjima_xizmati import TarjimaXizmati
import arab_matn
import sayt_xizmati
import bekor
import oflayn_tarjima
import statistika
import kochirish
import til as til_tizimi
import vlc_xizmati
import yangilash
from boshqaruvchi import Boshqaruvchi
from til import _
from umumiy import JURNAL_FAYLI, MALUMOTLAR, NOMI, RASMLAR, TILLAR, VERSIYA, faylni_och, jurnalni_sozla

jurnal = logging.getLogger("ilova")

TEZ_ISH = 8           # ish shuncha soniyadan uzoq cho'zilsa, natija o'zi ochilmaydi, "Ko'rish" tugmasi chiqadi

# Mavzuga qarab matn maydoni ranglari
MATN_RANGLARI = {
    "light": {"bg": "#ffffff", "fg": "#1c1c1c", "tanlov": "#cfe3ff", "kursor": "#1c1c1c", "xira": "#6b6b6b"},
    "dark": {"bg": "#262626", "fg": "#f2f2f2", "tanlov": "#2f4f73", "kursor": "#f2f2f2", "xira": "#a0a0a0"},
}


# O'qish sahifasi ranglari: (nomi, orqa fon, matn, belgilash)
OQISH_RANGLARI = {
    "sariq": ("Sariq", "#f6eedb", "#3b2f22", "#e6d3a8"),       # qog'oz rangi, ko'z charchamaydi
    "oq": ("Oq", "#ffffff", "#1c1c1c", "#cfe3ff"),
    "kulrang": ("Kulrang", "#e7e7e4", "#202020", "#c9d6e6"),
    "tun": ("Tun", "#1f1d1a", "#d9d2c3", "#4a4232"),
}
SHRIFT_MIN, SHRIFT_MAX = 9, 30


def _shrift_oilasi(root):
    """Kompyuterdagi eng chiroyli shriftni tanlaydi."""
    bor = set(tkfont.families(root))
    for nom in ("Segoe UI Variable Text", "Segoe UI", "Ubuntu", "Inter", "Noto Sans", "Cantarell", "DejaVu Sans"):
        if nom in bor:
            return nom
    return "TkDefaultFont"


class _Maslahat:
    """Sichqoncha tugma ustida turganda kichik izoh ko'rsatadi."""

    def __init__(self, vidjet, matn):
        self.vidjet, self.matn, self.oyna = vidjet, matn, None
        vidjet.bind("<Enter>", self._korsat, add="+")
        vidjet.bind("<Leave>", self._yashir, add="+")

    def _korsat(self, _h=None):
        if self.oyna:
            return
        x = self.vidjet.winfo_rootx()
        y = self.vidjet.winfo_rooty() + self.vidjet.winfo_height() + 4
        self.oyna = tk.Toplevel(self.vidjet)
        self.oyna.wm_overrideredirect(True)
        self.oyna.wm_geometry(f"+{x}+{y}")
        tk.Label(self.oyna, text=self.matn, bg="#333333", fg="#ffffff", padx=8, pady=3).pack()

    def _yashir(self, _h=None):
        if self.oyna:
            self.oyna.destroy()
            self.oyna = None


class _HolatMatni(tk.StringVar):
    """Pastki holat qatori: arabcha matn ham bitta qatorda ko'rsatiladi."""
    def set(self, qiymat):
        super().set(til_tizimi.bir_qator(qiymat))
    initialize = set


class messagebox:
    """tkinter.messagebox, faqat sarlavha oyna boshqaruvchisiga oddiy tartibdagi matnda beriladi."""
    showinfo, showerror, showwarning, askyesno, askyesnocancel = (
        staticmethod(lambda sarlavha, matn, _f=f, **k: _f(til_tizimi.asl(sarlavha), matn, **k))
        for f in (tk_messagebox.showinfo, tk_messagebox.showerror, tk_messagebox.showwarning,
                  tk_messagebox.askyesno, tk_messagebox.askyesnocancel))


class _IzohOynasi:
    """Matndagi belgilangan atama ustiga sichqoncha borganda (yoki bosilganda) uning izohini ko'rsatadi."""

    def __init__(self, matn):
        self.matn, self.oyna, self.joriy = matn, None, None
        matn.tag_bind("atama", "<Enter>", lambda _h: matn.configure(cursor="question_arrow"))
        matn.tag_bind("atama", "<Motion>", self._harakat)
        matn.tag_bind("atama", "<Button-1>", self._harakat)
        matn.tag_bind("atama", "<Leave>", self._yashir)

    def _harakat(self, hodisa):
        joy = self.matn.index(f"@{hodisa.x},{hodisa.y}")
        teg = next((t for t in self.matn.tag_names(joy) if t.startswith("atama_")), None)
        if teg is None or teg == self.joriy:
            return
        self._yashir()
        soz, izoh = getattr(self.matn, "_izohlar", {}).get(teg, (None, None))
        if not izoh:
            return
        self.joriy = teg
        self.oyna = tk.Toplevel(self.matn)
        self.oyna.wm_overrideredirect(True)
        self.oyna.wm_geometry(f"+{hodisa.x_root + 14}+{hodisa.y_root + 18}")
        ichki = tk.Frame(self.oyna, bg="#2b2b2b", padx=12, pady=8)
        ichki.pack()
        tk.Label(ichki, text=soz, bg="#2b2b2b", fg="#8fbfff", font=("TkDefaultFont", 11, "bold"),
                 anchor="w").pack(fill="x")
        tk.Label(ichki, text=izoh, bg="#2b2b2b", fg="#f2f2f2", wraplength=340, justify="left",
                 font=("TkDefaultFont", 11), anchor="w").pack(fill="x", pady=(2, 0))

    def _yashir(self, _h=None):
        if _h is not None:
            self.matn.configure(cursor="xterm")
        if self.oyna:
            self.oyna.destroy()
        self.oyna, self.joriy = None, None


def _hajm(bayt):
    if bayt >= 1e9:
        return f"{bayt / 1e9:.1f} GB"
    if bayt >= 1e6:
        return f"{bayt / 1e6:.0f} MB"
    return f"{max(bayt / 1e3, 1):.0f} KB"


class Ilova:
    def __init__(self, root):
        self.root = root
        self.root.title(NOMI)
        self.root.option_add("*Dialog.msg.wrapLength", "7i")
        self.root.geometry("1180x740")
        self.root.minsize(980, 600)

        self.navbat = queue.Queue()
        self.b = Boshqaruvchi(xabar=self._xabar)
        self.b.pleyer.sayt_sorovi = self._sayt_sorovi
        self.band = False
        self._kutayotganlar = []        # navbatdagi ishlar: [(nom, vazifa, tayyor, bekorda)]
        self._xabarnomalar = []         # [(matn, tugma bosilganda)] — pastdagi "Tayyor" qatorlari
        self._ish_boshi, self._ish_nomi = 0.0, None
        self._bekor_mumkin, self._bekor_soralgan = True, False
        self._sayt_ishlari, self._oxirgi_xabar = {}, ""
        self.joriy = None          # ochiq turgan element ID'si
        self.sahifa = 0            # PDF uchun joriy sahifa (0 dan)
        self._rasmlar = {}         # PhotoImage'lar (yo'qolib qolmasligi uchun shu yerda saqlanadi)
        self._ikonkali = []        # (vidjet, ikonka nomi, urg'uli tugmami) — mavzu almashganda yangilanadi
        self._matn_maydonlari = []

        sozlamalar = self.b.kutubxona.sozlamalar
        self.til = tk.StringVar(value=sozlamalar.get("til", "uz"))
        til_tizimi.ornat(self.til.get())      # ilova interfeysi ham shu tilda
        self.mavzu = sozlamalar.get("mavzu", "light")
        self.oqish_rangi = tk.StringVar(value=sozlamalar.get("oqish_rangi", "sariq"))
        if self.oqish_rangi.get() not in OQISH_RANGLARI:
            self.oqish_rangi.set("sariq")
        self.filtr = tk.StringVar(value="hammasi")
        self.kutubxona_qidiruv = tk.StringVar()
        self.kutubxona_qidiruv.trace_add("write", lambda *_a: self._royxatni_yangila())
        self.izoh_korsat = tk.BooleanVar(value=sozlamalar.get("izohlar", True))
        self.holat = _HolatMatni(value=_("Tayyor"))

        self._uslub()
        self.oqish_shrift = tkfont.Font(root=self.root, family=self.shrift[0],
                                        size=min(max(int(sozlamalar.get("shrift_olchami", 13)), SHRIFT_MIN), SHRIFT_MAX))
        self._qur()
        self._royxatni_yangila()
        self.til.trace_add("write", lambda *_: self._til_ozgardi())
        self.root.after(100, self._navbatni_tekshir)
        self.root.after(1500, self._yangilanishni_jim_tekshir)
        self.root.after(2500, self._statistikani_ol)
        self.root.after(300, self._eski_kutubxonalarni_ol)

        oxirgi = self.b.kutubxona.oxirgi
        if oxirgi and self.b.kutubxona.top(oxirgi):
            self.och(oxirgi)
        else:
            self._bosh_sahifa()
        jurnal.info("Ilova ochildi, versiya %s", VERSIYA)

    # ================= USLUB VA IKONKALAR =================
    def _uslub(self):
        if sv_ttk is not None:
            sv_ttk.set_theme(self.mavzu, self.root)
        else:
            ttk.Style().theme_use("clam")
            self.mavzu = "light"

        oila = _shrift_oilasi(self.root)
        qalin = "Segoe UI Variable Text Semibold" if oila == "Segoe UI Variable Text" else oila
        self.shrift = (oila, 12)
        for nom, olcham, vazn in (("SunValleyCaptionFont", 9, "normal"), ("SunValleyBodyFont", 10, "normal"),
                                  ("SunValleyBodyStrongFont", 10, "bold"), ("SunValleyBodyLargeFont", 13, "normal"),
                                  ("SunValleySubtitleFont", 15, "bold"), ("SunValleyTitleFont", 20, "bold")):
            try:
                tkfont.nametofont(nom, self.root).configure(
                    family=qalin if vazn == "bold" else oila, size=olcham,
                    weight="normal" if qalin != oila else vazn)
            except tk.TclError:
                tkfont.Font(root=self.root, name=nom, family=oila, size=olcham, weight=vazn)

        uslub = ttk.Style()
        uslub.configure("Sarlavha.TLabel", font="SunValleySubtitleFont")
        uslub.configure("Katta.TLabel", font="SunValleyTitleFont")
        uslub.configure("Qalin.TLabel", font="SunValleyBodyStrongFont")
        uslub.configure("Xira.TLabel", font="SunValleyCaptionFont", foreground=MATN_RANGLARI[self.mavzu]["xira"])
        uslub.configure("Yashil.TLabel", font="SunValleyBodyStrongFont", foreground="#22a06b")
        uslub.configure("Kutubxona.Treeview", rowheight=34)
        uslub.configure("Natijalar.Treeview", rowheight=30)

        logo = self._rasm("logo_64")
        if logo:
            self.root.iconphoto(True, logo, *(r for r in (self._rasm("logo_256"), self._rasm("logo_32")) if r))

    def _rasm(self, nom):
        if nom not in self._rasmlar:
            fayl = RASMLAR / f"{nom}.png"
            try:
                self._rasmlar[nom] = tk.PhotoImage(master=self.root, file=str(fayl)) if fayl.exists() else None
            except tk.TclError:
                self._rasmlar[nom] = None
        return self._rasmlar[nom]

    def _ikonka_nomi(self, nom, urgu):
        # Yorug' mavzuda: oddiy tugma — qora ikonka, urg'uli (ko'k) tugma — oq ikonka. Qorong'ida teskari.
        qora = (self.mavzu == "light") != urgu
        return f"{nom}_{'qora' if qora else 'oq'}"

    def _ikonka_rasmi(self, nom, urgu):
        """Tugma rasmi; o'chirilgan holat uchun xira nusxasi ham beriladi."""
        rasm = self._rasm(self._ikonka_nomi(nom, urgu))
        xira = self._rasm(self._ikonka_nomi(nom, urgu) + "_xira")
        if rasm and xira:
            return (rasm, "disabled", xira)
        return rasm

    def _ikonka(self, vidjet, nom, urgu=False):
        self._ikonkali.append((vidjet, nom, urgu))
        rasm = self._ikonka_rasmi(nom, urgu)
        if rasm:
            vidjet.configure(image=rasm, compound="left")
        return vidjet

    def _tugma(self, ota, matn, buyruq, ikonka=None, urgu=False, uslub=None):
        tugma = ttk.Button(ota, text=matn, command=buyruq,
                           style=uslub or ("Accent.TButton" if urgu else "TButton"))
        if ikonka:
            self._ikonka(tugma, ikonka, urgu)
        return tugma

    def _mavzuni_almashtir(self):
        self.mavzu = "dark" if self.mavzu == "light" else "light"
        if sv_ttk is not None:
            sv_ttk.set_theme(self.mavzu, self.root)
        self.b.kutubxona.sozlama_yoz("mavzu", self.mavzu)
        self._uslub()
        for vidjet, nom, urgu in self._ikonkali:
            rasm = self._ikonka_rasmi(nom, urgu)
            if rasm and vidjet.winfo_exists():
                vidjet.configure(image=rasm)
        self._mavzu_tugmasini_yangila()
        for maydon in self._matn_maydonlari:
            self._matnni_boya(maydon)

    def _mavzu_tugmasini_yangila(self):
        nom = "oy" if self.mavzu == "light" else "quyosh"
        self._ikonkali = [(v, nom if v is self.mavzu_tugma else n, u) for v, n, u in self._ikonkali]
        rasm = self._rasm(self._ikonka_nomi(nom, False))
        if rasm:
            self.mavzu_tugma.configure(image=rasm)

    def _matnni_boya(self, maydon):
        _nom, fon, rang, tanlov = OQISH_RANGLARI[self.oqish_rangi.get()]
        olcham = self.oqish_shrift.cget("size")
        maydon.tag_configure("atama", underline=True,
                             foreground="#8fbfff" if self.oqish_rangi.get() == "tun" else "#1a5fb4")
        maydon.configure(background=fon, foreground=rang, insertbackground=rang, selectbackground=tanlov,
                         selectforeground=rang, highlightthickness=0,
                         padx=max(18, olcham * 2), spacing2=max(3, olcham // 3), spacing3=max(8, olcham))

    def _matn_maydoni(self, ota):
        ramka = ttk.Frame(ota, style="Card.TFrame", padding=2)
        # width/height=1: maydon oynani kengaytirib yubormasin, faqat bor joyni egallasin
        matn = tk.Text(ramka, wrap="word", font=self.oqish_shrift, width=1, height=1, pady=16, borderwidth=0,
                       relief="flat", state="disabled", spacing1=2)
        matn._izohlar = {}
        _IzohOynasi(matn)
        self._matnni_boya(matn)
        self._matn_maydonlari.append(matn)
        matn.bind("<Configure>", lambda _h: self._arabchani_rejala(matn), add="+")
        aylantirgich = ttk.Scrollbar(ramka, command=matn.yview)
        matn.configure(yscrollcommand=aylantirgich.set)
        aylantirgich.pack(side="right", fill="y")
        matn.pack(side="left", fill="both", expand=True)
        # Ctrl + sichqoncha g'ildiragi bilan kattalashtirish (Windows / Linux)
        matn.bind("<Control-MouseWheel>", lambda h: (self._shrift_olchami(+1 if h.delta > 0 else -1), "break")[1])
        matn.bind("<Control-Button-4>", lambda h: (self._shrift_olchami(+1), "break")[1])
        matn.bind("<Control-Button-5>", lambda h: (self._shrift_olchami(-1), "break")[1])
        return ramka, matn

    # ---------- O'qish qulayligi: rang va o'lcham ----------
    def _rang_namunasi(self, kalit):
        """Rang tanlash tugmasi uchun kichik doiracha rasm."""
        nom = f"namuna_{kalit}"
        if nom not in self._rasmlar:
            _nom, fon, rang, _tanlov = OQISH_RANGLARI[kalit]
            r = tk.PhotoImage(master=self.root, width=18, height=18)
            for y in range(18):
                for x in range(18):
                    d = (x - 8.5) ** 2 + (y - 8.5) ** 2
                    if d <= 72:
                        r.put("#8a8a8a" if d > 52 else fon, (x, y))
            r.put(rang, to=(6, 9, 12, 10))          # matn chizig'i
            self._rasmlar[nom] = r
        return self._rasmlar[nom]

    def _oqish_boshqaruvi(self, ota):
        """A− / A+ va rang tanlovi: [A−] 13 [A+]  (●)(●)(●)(●)"""
        ramka = ttk.Frame(ota)
        ttk.Button(ramka, text="A−", width=3, style="Toolbutton",
                   command=lambda: self._shrift_olchami(-1)).pack(side="left")
        ttk.Label(ramka, textvariable=self._olcham_matni, width=3, anchor="center",
                  style="Xira.TLabel").pack(side="left")
        ttk.Button(ramka, text="A+", width=3, style="Toolbutton",
                   command=lambda: self._shrift_olchami(+1)).pack(side="left", padx=(0, 10))
        for kalit, (nomi, *_rest) in OQISH_RANGLARI.items():
            tugma = ttk.Radiobutton(ramka, image=self._rang_namunasi(kalit), value=kalit, variable=self.oqish_rangi,
                                    style="Toggle.TButton", command=self._oqish_rangi_ozgardi)
            tugma.pack(side="left", padx=1)
            _Maslahat(tugma, _("{nomi} sahifa", nomi=_(nomi)))
        return ramka

    def _shrift_olchami(self, qadam):
        if qadam == 0:
            yangi = 13
        else:
            yangi = min(max(self.oqish_shrift.cget("size") + qadam, SHRIFT_MIN), SHRIFT_MAX)
        self.oqish_shrift.configure(size=yangi)
        self._olcham_matni.set(str(yangi))
        for maydon in self._matn_maydonlari:
            self._matnni_boya(maydon)
            self._arabchani_rejala(maydon)
        self.b.kutubxona.sozlama_yoz("shrift_olchami", yangi)

    def _oqish_rangi_ozgardi(self):
        for maydon in self._matn_maydonlari:
            self._matnni_boya(maydon)
        self.b.kutubxona.sozlama_yoz("oqish_rangi", self.oqish_rangi.get())

    # ================= KO'RINISH =================
    def _qur(self):
        self._olcham_matni = tk.StringVar(value=str(self.oqish_shrift.cget("size")))
        for tugmalar, qadam in (("<Control-plus>", 1), ("<Control-equal>", 1), ("<Control-KP_Add>", 1),
                                ("<Control-minus>", -1), ("<Control-KP_Subtract>", -1), ("<Control-0>", 0)):
            self.root.bind(tugmalar, lambda _h, q=qadam: self._shrift_olchami(q))
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(2, weight=1)

        # --- Yuqori panel ---
        yuqori = ttk.Frame(self.root, padding=(18, 12, 14, 12))
        yuqori.grid(row=0, column=0, columnspan=2, sticky="ew")
        logo = self._rasm("logo_32")
        if logo:
            ttk.Label(yuqori, image=logo).pack(side="left", padx=(0, 10))
        nom_yozuvi = ttk.Label(yuqori, text=NOMI, style="Sarlavha.TLabel")
        nom_yozuvi.pack(side="left")
        versiya = ttk.Label(yuqori, text=f"v{VERSIYA}", style="Xira.TLabel", cursor="hand2")
        versiya.pack(side="left", padx=(8, 0), pady=(5, 0))
        versiya.bind("<Button-1>", lambda _h: self._haqida())

        self.mavzu_tugma = ttk.Button(yuqori, command=self._mavzuni_almashtir, style="Toolbutton")
        self._ikonka(self.mavzu_tugma, "oy")
        self._mavzu_tugmasini_yangila()
        self.mavzu_tugma.pack(side="right")
        self._ikonka(ttk.Button(yuqori, command=self._haqida, style="Toolbutton"), "malumot").pack(side="right")
        self._tugma(yuqori, _("Sozlamalar"), self._sozlamalar, "sozlama", uslub="Toolbutton").pack(
            side="right", padx=(0, 2))
        self.yangilash_tugma = self._tugma(yuqori, _("Yangilash"), self._yangilashni_tekshir, "yangilash",
                                           uslub="Toolbutton")
        self.yangilash_tugma.pack(side="right", padx=(0, 4))

        til_ramka = ttk.Frame(yuqori)
        til_ramka.pack(side="right", padx=(0, 18))
        til_yozuvi = ttk.Label(til_ramka, text=_("Tarjima tili"), style="Xira.TLabel")
        til_yozuvi.pack(side="left", padx=(0, 8))
        til_tugmalari = []
        for kod, nom in TILLAR.items():
            if arab_matn.shakllantirish_kerakmi(self.root):
                nom = arab_matn.korinish(nom)
            tugma = ttk.Radiobutton(til_ramka, text=nom, value=kod, variable=self.til,
                                    style="Toggle.TButton", width=9)
            tugma.pack(side="left", padx=2)
            til_tugmalari.append(tugma)

        def sigdir(_h=None):
            """Oyna tor bo'lsa, yuqori panel yozuvlari ustma-ust tushmasin: avval izoh, keyin nom yashirinadi."""
            bolalar = [v for v in yuqori.winfo_children() if v not in (til_ramka, nom_yozuvi)]
            tugmalar = sum(t.winfo_reqwidth() + 4 for t in til_tugmalari)
            bosh = yuqori.winfo_width() - 32 - tugmalar - sum(v.winfo_reqwidth() + 8 for v in bolalar) - 30
            nom_kerak = nom_yozuvi.winfo_reqwidth()
            izoh = bosh >= nom_kerak + til_yozuvi.winfo_reqwidth() + 8
            if izoh != bool(til_yozuvi.winfo_manager()):
                til_yozuvi.pack(side="left", padx=(0, 8), before=til_tugmalari[0]) if izoh else til_yozuvi.pack_forget()
            if (bosh >= nom_kerak) != bool(nom_yozuvi.winfo_manager()):
                nom_yozuvi.pack(side="left", before=versiya) if bosh >= nom_kerak else nom_yozuvi.pack_forget()
        yuqori.bind("<Configure>", sigdir)
        self.yangilash_tugma.bind("<Configure>", sigdir)

        ttk.Separator(self.root).grid(row=1, column=0, columnspan=2, sticky="ew")

        # --- Chap: kutubxona ---
        chap = ttk.Frame(self.root, padding=(14, 14, 10, 10), width=300)
        chap.grid(row=2, column=0, sticky="ns")
        chap.grid_propagate(False)
        chap.columnconfigure(0, weight=1)
        chap.columnconfigure(1, weight=1)
        chap.rowconfigure(5, weight=1)

        self._tugma(chap, _("Yangi YouTube dars"), self._bosh_sahifa, "qosh", urgu=True).grid(
            row=0, column=0, columnspan=2, sticky="ew", ipady=4)
        qoshimcha = ttk.Frame(chap)
        qoshimcha.grid(row=1, column=0, columnspan=2, sticky="ew")
        qoshimcha.columnconfigure((0, 1), weight=1, uniform="q")
        self._tugma(qoshimcha, _("Video fayl"), self._fayl_tanla, "video").grid(row=0, column=0, sticky="ew", pady=(8, 0), padx=(0, 4))
        self._tugma(qoshimcha, _("PDF kitob"), self._pdf_tanla, "kitob").grid(row=0, column=1, sticky="ew", pady=(8, 0), padx=(4, 0))
        self._tugma(qoshimcha, _("Veb-sayt"), self._sayt_oynasi, "sayt").grid(row=1, column=0, sticky="ew", pady=(8, 0), padx=(0, 4))
        self._tugma(qoshimcha, _("Tez tarjima"), self._tez_tarjima, "tarjima").grid(
            row=1, column=1, sticky="ew", pady=(8, 0), padx=(4, 0))

        sarlavha = ttk.Frame(chap)
        sarlavha.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(20, 6))
        ttk.Label(sarlavha, text=_("Kutubxona"), style="Qalin.TLabel").pack(side="left")
        self.soni = tk.StringVar()
        ttk.Label(sarlavha, textvariable=self.soni, style="Xira.TLabel").pack(side="left", padx=6)

        filtr = ttk.Frame(chap)
        filtr.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        filtr.columnconfigure(0, weight=1)
        filtr.columnconfigure(1, weight=1)
        for ustun, (qiymat, matn, ikonka) in enumerate((("hammasi", _("Hammasi"), "hammasi"),
                                                        ("internetsiz", _("Internetsiz"), "internetsiz"))):
            tugma = ttk.Radiobutton(filtr, text=matn, value=qiymat, variable=self.filtr,
                                    style="Toggle.TButton", command=self._filtr_ozgardi)
            self._ikonka(tugma, ikonka)
            tugma.grid(row=0, column=ustun, sticky="ew", padx=(0, 4) if ustun == 0 else (4, 0))

        qidir = ttk.Frame(chap)
        qidir.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        kirish = ttk.Entry(qidir, textvariable=self.kutubxona_qidiruv)
        kirish.pack(fill="x")
        kirish.bind("<Escape>", lambda _h: self.kutubxona_qidiruv.set(""))
        yozuv = ttk.Label(qidir, text=" " + _("Kutubxonadan qidirish"), style="Xira.TLabel", cursor="xterm")
        self._ikonka(yozuv, "qidirish")
        yozuv.bind("<Button-1>", lambda _h: kirish.focus_set())

        def yozuvni_yangila(*_a):
            if self.kutubxona_qidiruv.get() or self.root.focus_get() is kirish:
                yozuv.place_forget()
            else:
                yozuv.place(in_=kirish, x=8, rely=0.5, anchor="w")
        kirish.bind("<FocusIn>", yozuvni_yangila, add="+")
        kirish.bind("<FocusOut>", yozuvni_yangila, add="+")
        if getattr(self, "_qidiruv_izi", None):            # qayta qurishda eski kuzatuvchini olib tashlash
            self.kutubxona_qidiruv.trace_remove("write", self._qidiruv_izi)
        self._qidiruv_izi = self.kutubxona_qidiruv.trace_add("write", yozuvni_yangila)
        self.root.after(50, yozuvni_yangila)

        royxat_ramka = ttk.Frame(chap)
        royxat_ramka.grid(row=5, column=0, columnspan=2, sticky="nsew")
        self.royxat = ttk.Treeview(royxat_ramka, show="tree", selectmode="browse", style="Kutubxona.Treeview")
        aylantirgich = ttk.Scrollbar(royxat_ramka, command=self.royxat.yview)
        self.royxat.configure(yscrollcommand=aylantirgich.set)
        aylantirgich.pack(side="right", fill="y")
        self.royxat.pack(side="left", fill="both", expand=True)
        self.royxat.bind("<<TreeviewSelect>>", self._royxatdan_tanlandi)
        self.bosh_royxat = ttk.Label(chap, style="Xira.TLabel", justify="center", wraplength=250)

        self._tugma(chap, _("O'chirish"), self._ochir, "ochirish", uslub="Toolbutton").grid(
            row=6, column=0, sticky="w", pady=(8, 0))

        # --- O'ng: tanlangan element ---
        ong = ttk.Frame(self.root, padding=(22, 14, 22, 10))
        ong.grid(row=2, column=1, sticky="nsew")
        ong.columnconfigure(0, weight=1)
        ong.rowconfigure(1, weight=1)

        bosh = ttk.Frame(ong)
        bosh.grid(row=0, column=0, sticky="ew")
        self.oldingi_tugma = self._ikonka(ttk.Button(bosh, command=lambda: self._qoshni(-1), style="Toolbutton"), "chap")
        self.oldingi_tugma.pack(side="left")
        self.keyingi_tugma = self._ikonka(ttk.Button(bosh, command=lambda: self._qoshni(+1), style="Toolbutton"), "ong")
        self.keyingi_tugma.pack(side="right")
        self.sarlavha = tk.StringVar()
        ttk.Label(bosh, textvariable=self.sarlavha, style="Sarlavha.TLabel", anchor="w").pack(
            side="left", fill="x", expand=True, padx=8)

        self.sahna = ttk.Frame(ong)
        self.sahna.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        self.sahna.rowconfigure(0, weight=1)
        self.sahna.columnconfigure(0, weight=1)
        self.bosh_kor = self._bosh_korinish(self.sahna)
        self.video_kor = self._video_korinish(self.sahna)
        self.pdf_kor = self._pdf_korinish(self.sahna)
        self.internetsiz_kor = self._internetsiz_korinish(self.sahna)
        self._korinishlar = (self.bosh_kor, self.video_kor, self.pdf_kor, self.internetsiz_kor)

        # --- Pastki holat qatori ---
        pastki = ttk.Frame(self.root)
        pastki.grid(row=3, column=0, rowspan=2, columnspan=2, sticky="ew")
        self._xabarnoma_joyi = ttk.Frame(pastki)
        self._xabarnoma_joyi.pack(fill="x")
        self._xabarnomani_chiz()
        ttk.Separator(pastki).pack(fill="x")
        past = ttk.Frame(pastki, padding=(18, 7))
        past.pack(fill="x")
        self.progress = ttk.Progressbar(past, mode="determinate", length=200)
        self.progress.pack(side="right")
        self.bekor_tugma = ttk.Button(past, text="✕ " + _("Bekor qilish"), command=self._bekor_qil)
        self._bekor_tugmasini_yangila()
        self._holat_yozuvi = ttk.Label(past, textvariable=self.holat)
        self._holat_yozuvi.pack(side="left", fill="x", expand=True)
        self.navbat_belgi = ttk.Label(past, style="Xira.TLabel")
        self._navbat_belgisini_yangila()
        # Necha kishi yuklab oldi — faqat ilova egasida ko'rinadi (statistika.py)
        self.statistika_belgi = ttk.Label(past, style="Xira.TLabel", cursor="hand2")
        self.statistika_belgi.bind("<Button-1>", lambda _h: self._statistika_haqida())
        self._statistika = None

        self.root.bind("<Prior>", lambda e: self._sahifaga_ot(self.sahifa - 1))
        self.root.bind("<Next>", lambda e: self._sahifaga_ot(self.sahifa + 1))

    def _bosh_korinish(self, ota):
        ramka = ttk.Frame(ota)
        ttk.Label(ramka, style="Xira.TLabel", text=(
            _("Inglizcha yoki arabcha darsni toping yoki havolasini qo'ying — video tarjima ovozi va subtitr bilan "
              "brauzerda ochiladi."))).pack(anchor="w", pady=(0, 10))

        qator = ttk.Frame(ramka)
        qator.pack(fill="x")
        self.qidiruv = tk.StringVar()
        maydon = ttk.Entry(qator, textvariable=self.qidiruv, font=self.shrift)
        maydon.pack(side="left", fill="x", expand=True, ipady=3)
        maydon.bind("<Return>", lambda e: self._qidir())
        self._tugma(qator, _("Qidirish"), self._qidir, "qidirish", urgu=True).pack(side="left", padx=(8, 0), ipady=3)

        jadval = ttk.Frame(ramka)
        jadval.pack(fill="both", expand=True, pady=12)
        self.natijalar = ttk.Treeview(jadval, columns=("nom", "kanal", "davom"), show="headings",
                                      selectmode="browse", style="Natijalar.Treeview")
        for ustun, sarlavha, eni in (("nom", _("Nomi"), 430), ("kanal", _("Kanal"), 170), ("davom", _("Davomi"), 80)):
            self.natijalar.heading(ustun, text=sarlavha, anchor="w")
            self.natijalar.column(ustun, width=eni, stretch=(ustun == "nom"))
        aylantirgich = ttk.Scrollbar(jadval, command=self.natijalar.yview)
        self.natijalar.configure(yscrollcommand=aylantirgich.set)
        aylantirgich.pack(side="right", fill="y")
        self.natijalar.pack(side="left", fill="both", expand=True)
        self.natijalar.bind("<Double-1>", lambda e: self._video_boshlash())
        self._qidiruv_natijalari = {}

        qator2 = ttk.Frame(ramka)
        qator2.pack(fill="x")
        ttk.Label(qator2, text=_("yoki havola")).pack(side="left", padx=(0, 8))
        self.havola = tk.StringVar()
        ttk.Entry(qator2, textvariable=self.havola, font=self.shrift).pack(side="left", fill="x", expand=True, ipady=2)
        self._tugma(qator2, _("Qo'yish"), self._qoyish, "qoyish").pack(side="left", padx=(8, 0))

        pastki = ttk.Frame(ramka)
        pastki.pack(fill="x", pady=(14, 0))
        self.natija_turi = tk.StringVar(value="audio")
        for qiymat, matn, ikonka in (("audio", _("Video + tarjima ovozi"), "play"), ("matn", _("Faqat matn"), "tarjima")):
            tugma = ttk.Radiobutton(pastki, text=matn, value=qiymat, variable=self.natija_turi, style="Toggle.TButton")
            self._ikonka(tugma, ikonka)
            tugma.pack(side="left", padx=(0, 6))
        self._tugma(pastki, _("Boshlash"), self._video_boshlash, "play", urgu=True).pack(side="right", ipadx=18, ipady=4)
        return ramka

    def _video_korinish(self, ota):
        ramka = ttk.Frame(ota)
        tugmalar = ttk.Frame(ramka)
        tugmalar.pack(fill="x", pady=(0, 10))
        self.asosiy_tugma = self._tugma(tugmalar, "", self._asosiy_tugma_bosildi, "play", urgu=True)
        self.asosiy_tugma.pack(side="left", ipadx=6, ipady=2)
        self.ovoz_tugma = self._tugma(tugmalar, _("Faqat ovoz"), self._audio_eshit, "ovoz")
        self.yuklash_tugma = self._tugma(tugmalar, _("Internetsiz ko'rish uchun yuklash"), self._yuklab_dublyaj, "yuklash")
        self._tugma(tugmalar, _("Papka"), lambda: faylni_och(self.b.papka(self.joriy)), "papka",
                    uslub="Toolbutton").pack(side="right")
        self._tugma(tugmalar, _("Qayta tarjima"), self._qayta_tarjima, "tarjima", uslub="Toolbutton").pack(side="right")

        ikkinchi = ttk.Frame(ramka)
        ikkinchi.pack(fill="x", pady=(0, 10))
        self.asl_korsat = tk.BooleanVar(value=False)
        ttk.Checkbutton(ikkinchi, text=_("Asl matnni ko'rsatish"), variable=self.asl_korsat,
                        style="Switch.TCheckbutton", command=self._video_matnini_korsat).pack(side="left")
        self._izoh_kaliti(ikkinchi).pack(side="left", padx=(16, 0))
        self._oqish_boshqaruvi(ikkinchi).pack(side="right")
        self.internetsiz_belgi = ttk.Label(ikkinchi, text=_("✓ Internetsiz ko'rsa bo'ladi"), style="Yashil.TLabel")

        maydon, self.video_matn = self._matn_maydoni(ramka)
        maydon.pack(fill="both", expand=True)
        return ramka

    def _pdf_korinish(self, ota):
        ramka = ttk.Frame(ota)
        tugmalar = ttk.Frame(ramka)
        tugmalar.pack(fill="x", pady=(0, 10))
        self._ikonka(ttk.Button(tugmalar, command=lambda: self._sahifaga_ot(self.sahifa - 1)), "chap").pack(side="left")
        self.sahifa_kirish = tk.StringVar()
        kirish = ttk.Entry(tugmalar, textvariable=self.sahifa_kirish, width=5, justify="center")
        kirish.pack(side="left", padx=(8, 4))
        kirish.bind("<Return>", self._sahifa_raqamidan)
        self.sahifa_jami = tk.StringVar()
        ttk.Label(tugmalar, textvariable=self.sahifa_jami, style="Xira.TLabel").pack(side="left", padx=(0, 8))
        self._ikonka(ttk.Button(tugmalar, command=lambda: self._sahifaga_ot(self.sahifa + 1)), "ong").pack(side="left")
        self._tugma(tugmalar, _("Papka"), lambda: faylni_och(self.b.papka(self.joriy)), "papka",
                    uslub="Toolbutton").pack(side="right")
        self._tugma(tugmalar, _("Sahifani eshitish"), self._sahifa_eshit, "ovoz", urgu=True).pack(side="right", padx=6)
        self._oqish_boshqaruvi(tugmalar).pack(side="right", padx=(0, 14))

        ikki = ttk.Frame(ramka)
        ikki.pack(fill="both", expand=True)
        ikki.columnconfigure(0, weight=1, uniform="pdf")
        ikki.columnconfigure(1, weight=1, uniform="pdf")
        ikki.rowconfigure(1, weight=1)
        for ustun, nom in enumerate(("asl", "tarjima")):
            bosh = ttk.Frame(ikki)
            bosh.grid(row=0, column=ustun, sticky="ew", pady=(0, 6), padx=(0, 6) if ustun == 0 else (6, 0))
            ttk.Label(bosh, text=_("Asl matn") if nom == "asl" else _("Tarjima"), style="Qalin.TLabel").pack(side="left")
            if nom == "tarjima":
                self._izoh_kaliti(bosh).pack(side="right")
            maydon, matn = self._matn_maydoni(ikki)
            maydon.grid(row=1, column=ustun, sticky="nsew", padx=(0, 6) if ustun == 0 else (6, 0))
            setattr(self, f"pdf_{nom}", matn)
        return ramka

    def _internetsiz_korinish(self, ota):
        ramka = ttk.Frame(ota)
        ttk.Label(ramka, style="Xira.TLabel", text=(
            _("Bu videolar kompyuteringizda saqlangan — tasviri ham, tarjima ovozi ham internetsiz ochiladi."))
        ).pack(anchor="w", pady=(0, 10))
        jadval = ttk.Frame(ramka)
        jadval.pack(fill="both", expand=True)
        self.offline_jadval = ttk.Treeview(jadval, columns=("nom", "til", "hajm"), show="headings",
                                           selectmode="browse", style="Natijalar.Treeview")
        for ustun, sarlavha, eni in (("nom", _("Nomi"), 460), ("til", _("Til"), 110), ("hajm", _("Hajmi"), 90)):
            self.offline_jadval.heading(ustun, text=sarlavha, anchor="w")
            self.offline_jadval.column(ustun, width=eni, stretch=(ustun == "nom"))
        self.offline_jadval.pack(fill="both", expand=True)
        self.offline_jadval.bind("<Double-1>", lambda e: self._offline_kor())
        self._offline_fayllar = {}
        self.offline_bosh = ttk.Label(ramka, style="Xira.TLabel", justify="left", text=(
            _("Hozircha yuklangan video yo'q.\n\n"
              "Videoni internetsiz ko'rish uchun: kutubxonadan YouTube darsini oching va\n"
              "\"Internetsiz ko'rish uchun yuklash\" tugmasini bosing. Kompyuterdagi videolar\n"
              "(\"Video fayl\" tugmasi) dublyaj qilingach ham shu yerda chiqadi.")))
        tugmalar = ttk.Frame(ramka)
        tugmalar.pack(fill="x", pady=(10, 0))
        self._tugma(tugmalar, _("Ko'rish"), self._offline_kor, "play", urgu=True).pack(side="left", ipadx=10, ipady=2)
        self._tugma(tugmalar, _("Darsni ochish"), self._offline_dars, "hammasi").pack(side="left", padx=8)
        self.offline_jami = tk.StringVar()
        ttk.Label(tugmalar, textvariable=self.offline_jami, style="Xira.TLabel").pack(side="right")
        return ramka

    # ================= YORDAMCHI =================
    def _korsat(self, korinish):
        """Faqat bitta sahifani ko'rsatadi, qolganlarini yashiradi."""
        for k in self._korinishlar:
            if k is not korinish:
                k.grid_remove()
        korinish.grid(row=0, column=0, sticky="nsew")
        self.root.update_idletasks()      # yangi sahifa darhol chizilsin

    def _xabar(self, matn):
        bekor.tekshir()                          # "Bekor qilish" bosilgan bo'lsa, ish shu yerda to'xtaydi
        jurnal.info(til_tizimi.asl(matn))
        self._oxirgi_xabar = matn
        self.navbat.put(("xabar", None, matn))

    def _yoz(self, maydon, matn):
        matn = maydon._asl = til_tizimi.asl(matn)
        maydon.configure(state="normal")
        maydon.delete("1.0", "end")
        arabcha = bool(matn) and arab_matn._ARAB.search(matn) is not None
        if arabcha and arab_matn.shakllantirish_kerakmi(maydon):
            matn = arab_matn.korinish(matn, *self._matn_kengligi(maydon))
            maydon._kenglik = self._kenglik_belgisi(maydon)
        maydon.insert("1.0", matn)
        if arabcha:                              # arabcha qatorlar o'ng tomondan boshlanadi
            maydon.tag_configure("ong", justify="right")
            for i, qator in enumerate(matn.split("\n"), start=1):
                if arab_matn._ARAB.search(qator) or (qator.strip() and not re.search(r"[A-Za-zА-Яа-я]", qator)):
                    maydon.tag_add("ong", f"{i}.0", f"{i}.end")
        maydon.configure(state="disabled")
        maydon.yview_moveto(0)
        maydon._izohlar = {}

    def _arabchani_qayta_bol(self, maydon):
        """Oyna yoki harf kattaligi o'zgarsa, arabcha qatorlarni yangi kenglikka qarab qayta bo'ladi."""
        asl = getattr(maydon, "_asl", "")
        if not asl or not arab_matn._ARAB.search(asl) or not arab_matn.shakllantirish_kerakmi(maydon):
            return
        kenglik = self._kenglik_belgisi(maydon)
        if kenglik == getattr(maydon, "_kenglik", None):
            return
        maydon._kenglik = kenglik
        joy = maydon.yview()[0]
        self._yoz(maydon, asl)
        maydon.yview_moveto(joy)

    def _kenglik_belgisi(self, maydon):
        kenglik, olcha = self._matn_kengligi(maydon)
        return kenglik, olcha("ab")

    def _arabchani_rejala(self, maydon):
        if getattr(maydon, "_reja", None):
            maydon.after_cancel(maydon._reja)
        maydon._reja = maydon.after(200, lambda: self._arabchani_qayta_bol(maydon))

    @staticmethod
    def _matn_kengligi(maydon):
        """(kenglik pikselda, o'lchash funksiyasi) — arabcha qatorlarni o'zimiz bo'lishimiz uchun."""
        shrift = tkfont.Font(root=maydon, font=maydon.cget("font"))
        chet = 2 * (int(str(maydon.cget("padx"))) + int(str(maydon.cget("borderwidth")))
                    + int(str(maydon.cget("highlightthickness"))))
        kenglik = maydon.winfo_width() - chet - 6
        return (kenglik if kenglik > 80 else 500), shrift.measure

    def _yoz_tarjima(self, maydon, matn):
        """Tarjima matnini yozadi va undagi murakkab atamalarni belgilaydi."""
        self._yoz(maydon, matn)
        self._atamalarni_belgila(maydon)

    def _atamalarni_belgila(self, maydon):
        for teg in maydon.tag_names():
            if teg.startswith("atama"):
                maydon.tag_remove(teg, "1.0", "end")
        maydon._izohlar = {}
        if not self.izoh_korsat.get():
            return
        matn = maydon.get("1.0", "end-1c")
        for i, (bosh, oxir, izoh) in enumerate(izohlar.topish(matn, self.til.get())):
            boshi, oxiri = f"1.0+{bosh}c", f"1.0+{oxir}c"
            maydon.tag_add("atama", boshi, oxiri)
            maydon.tag_add(f"atama_{i}", boshi, oxiri)
            maydon._izohlar[f"atama_{i}"] = (matn[bosh:oxir], izoh)

    def _izoh_kaliti(self, ota):
        kalit = ttk.Checkbutton(ota, text=_("Atamalar izohi"), variable=self.izoh_korsat,
                                style="Switch.TCheckbutton", command=self._izohlar_ozgardi)
        _Maslahat(kalit, _("Murakkab so'zlar belgilanadi — sichqonchani ustiga olib boring, "
                           "oddiy tilda ma'nosi chiqadi."))
        return kalit

    def _izohlar_ozgardi(self):
        self.b.kutubxona.sozlama_yoz("izohlar", self.izoh_korsat.get())
        for maydon in (self.video_matn, self.pdf_tarjima):
            if not (maydon is self.video_matn and self.asl_korsat.get()):
                self._atamalarni_belgila(maydon)

    def _bekor_qil(self):
        if self.band and self._bekor_mumkin and not self._bekor_soralgan:
            self._bekor_soralgan = True
            bekor.sora()
            self.holat.set(_("Bekor qilinmoqda... (boshlangan qadam tugashi bilan to'xtaydi)"))
            self._bekor_tugmasini_yangila()

    def _bekor_tugmasini_yangila(self):
        """Tugma faqat ish ketayotganda ko'rinadi."""
        if self.band and self._bekor_mumkin:
            self.bekor_tugma.state(["disabled"] if self._bekor_soralgan else ["!disabled"])
            self.bekor_tugma.pack(side="right", padx=(8, 12), after=self.progress)
        else:
            self.bekor_tugma.pack_forget()

    def _band_qil(self, holat, bekor_mumkin=None):
        self.band = holat
        if bekor_mumkin is not None:
            self._bekor_mumkin = bekor_mumkin
        if not holat:
            self._bekor_soralgan = False
        self._bekor_tugmasini_yangila()
        if holat:
            self.progress.configure(mode="indeterminate")
            self.progress.start(12)
        else:
            self.progress.stop()
            self.progress.configure(mode="determinate", value=0)

    def _jarayonni_korsat(self, matn):
        """Xabarda "45%" yoki "75/97" bo'lsa — pastdagi chiziq aniq foizni ko'rsatadi."""
        if not self.band:
            return
        m = (re.search(r"(\d+)\s*[%٪]", matn) or re.search(r"[%٪]\s*(\d+)", matn)) or re.search(r"(?<![\d.])(\d+)\s*/\s*(\d+)(?![\d.]*\s*MB)", matn)
        foiz = None
        if m and m.lastindex == 1:
            foiz = int(m.group(1))
        elif m and int(m.group(2)):
            foiz = int(m.group(1)) * 100 // int(m.group(2))
        if foiz is None:
            if str(self.progress.cget("mode")) != "indeterminate":
                self.progress.configure(mode="indeterminate")
                self.progress.start(12)
            return
        if str(self.progress.cget("mode")) != "determinate":
            self.progress.stop()
            self.progress.configure(mode="determinate")
        self.progress.configure(value=max(0, min(100, foiz)))

    # ---------- Tayyor bo'lgan natija: foydalanuvchini chalg'itmasdan ----------
    def _natijani_och(self, eid, nom, kor=None):
        """Yangi dars yoki video tayyor bo'ldi.

        Ish tez tugagan bo'lsa, darhol ochiladi. Uzoq cho'zilgan bo'lsa, foydalanuvchi boshqa videoni ko'rayotgan
        bo'lishi mumkin: hech narsa o'zi ochilmaydi, pastda "Ko'rish" tugmasi chiqadi."""
        tez = time.monotonic() - self._ish_boshi < TEZ_ISH and not self._kutayotganlar
        self._royxatni_yangila()
        if tez:
            self.och(eid)
            if kor:
                kor()
            return
        if self.joriy == eid:                       # shu dars ochiq turibdi — tugmalari yangilansin
            self.och(eid)

        def ochish():
            self.och(eid)
            if kor:
                kor()
        self._xabarnoma_ber(_("✓ Tayyor: {nom}", nom=nom), ochish)

    def _xabarnoma_ber(self, matn, ochish=None, bildir=True):
        """Pastda xabar qatori. Oxirgi uchtasi turadi. bildir — tizim bildirishnomasi ham chiqsin."""
        self._xabarnomalar = [x for x in self._xabarnomalar if not x[0].startswith("🕒")][-2:] + [(matn, ochish)]
        self._xabarnomani_chiz()
        if bildir and platform.system() == "Linux" and shutil.which("notify-send"):  # boshqa oynada bo'lsa ham ko'rinadi
            try:
                subprocess.Popen(["notify-send", "-a", NOMI, NOMI, til_tizimi.asl(matn)],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError:
                pass

    def _xabarnomani_chiz(self):
        for vidjet in self._xabarnoma_joyi.winfo_children():
            vidjet.destroy()
        if not self._xabarnomalar:
            self._xabarnoma_joyi.configure(height=1)
            return

        def yop(xabar, keyin=None):
            if xabar in self._xabarnomalar:
                self._xabarnomalar.remove(xabar)
            self._xabarnomani_chiz()
            if keyin:
                keyin()
        ttk.Separator(self._xabarnoma_joyi).pack(fill="x")
        for xabar in self._xabarnomalar:
            matn, ochish = xabar
            qator = ttk.Frame(self._xabarnoma_joyi, padding=(18, 5))
            qator.pack(fill="x")
            ttk.Button(qator, text="✕", width=3, command=lambda x=xabar: yop(x)).pack(side="right", padx=(8, 0))
            if ochish:
                ttk.Button(qator, text=_("Ko'rish"), style="Accent.TButton",
                           command=lambda x=xabar: yop(x, x[1])).pack(side="right")
            ttk.Label(qator, text=matn if len(matn) <= 95 else matn[:94] + "…", style="Qalin.TLabel").pack(side="left")

    # ---------- Navbat: bir ish ketayotganda keyingisini qo'shib qo'yish ----------
    def _navbat_belgisini_yangila(self):
        if self._kutayotganlar:
            self.navbat_belgi.configure(text=_("Navbatda: {n}", n=len(self._kutayotganlar)))
            self.navbat_belgi.pack(side="right", padx=(12, 12))
        else:
            self.navbat_belgi.pack_forget()

    def _navbatdagini_boshla(self):
        if self.band or not self._kutayotganlar:
            return
        nom, vazifa, tayyor, bekorda = self._kutayotganlar.pop(0)
        self._navbat_belgisini_yangila()
        self.holat.set(_("Navbatdagi ish boshlandi: {nom}", nom=nom))
        self._fonda(vazifa, tayyor, bekorda, nom=nom)

    def _fonda(self, vazifa, tayyor=None, bekorda=None, bekor_mumkin=True, nom=None):
        """Uzoq ishni alohida oqimda bajaradi; tugagach tayyor(natija) oynada chaqiriladi.
        Foydalanuvchi bekor qilsa — bekorda(). bekor_mumkin=False: yarmida to'xtatib bo'lmaydigan ish."""
        if self.band and nom:                       # nomi bor ish navbatda kutishi mumkin
            if nom not in [k[0] for k in self._kutayotganlar]:
                self._kutayotganlar.append((nom, vazifa, tayyor, bekorda))
                self._navbat_belgisini_yangila()
            self._xabarnoma_ber(_("🕒 Navbatga qo'shildi: {nom}. Hozirgi ish tugagach o'zi boshlanadi.", nom=nom), bildir=False)
            return True
        if self.band:
            messagebox.showinfo(_("Kuting"), _("Hozir boshqa ish bajarilmoqda. U tugashini kuting."))
            return False
        bekor.tozala()
        self._bekor_soralgan = False
        self._ish_boshi, self._ish_nomi = time.monotonic(), nom
        self._band_qil(True, bekor_mumkin)

        def ish():
            if bekor_mumkin:
                bekor.boshla()
            try:
                self.navbat.put(("natija", tayyor, vazifa()))
            except bekor.Bekor:
                jurnal.info("Ish bekor qilindi")
                self.navbat.put(("bekor", bekorda, None))
            except Exception as xato:
                jurnal.exception("Xato")
                self.navbat.put(("xato", None, str(xato) or xato.__class__.__name__))
            finally:
                bekor.tugadi()

        threading.Thread(target=ish, daemon=True).start()
        return True

    def _navbatni_tekshir(self):
        while not self.navbat.empty():
            tur, tayyor, qiymat = self.navbat.get()
            if tur == "xabar":
                if not self._bekor_soralgan:
                    self.holat.set(qiymat)
                    self._jarayonni_korsat(til_tizimi.asl(qiymat))
            elif tur == "sayt_och":
                self._sayt_ishini_boshla(*qiymat)
            elif tur == "sayt_saqla":
                self.b.saytni_saqla(qiymat)
                self._royxatni_yangila()
            elif tur == "bekor":
                self._band_qil(False)
                self.holat.set(_("Bekor qilindi"))
                self._royxatni_yangila()         # yangi dars kutubxonaga tushib ulgurgan bo'lishi mumkin
                if tayyor:
                    tayyor()
            elif tur == "natija":
                self._band_qil(False)
                self.holat.set(_("✓ Tayyor"))
                if tayyor:
                    tayyor(qiymat)
            elif tur == "xato":
                self._band_qil(False)
                self.holat.set("✗ " + qiymat.split("\n")[0])
                if self._kutayotganlar:             # xato oynasi navbatni to'xtatib qo'ymasin
                    self._xabarnoma_ber("✗ " + (f"{self._ish_nomi}: " if self._ish_nomi else "") + qiymat.split("\n")[0])
                    continue
                messagebox.showerror(_("Xatolik"), qiymat + "\n\n" + _("Batafsil: {fayl}", fayl=JURNAL_FAYLI))
            elif tur == "yon":                      # asosiy ishga aloqasi yo'q kichik ish natijasi
                tayyor(qiymat)
            elif tur == "kochirildi":
                soni = kochirish.kutubxonaga_qosh(self.b.kutubxona, *qiymat)
                if soni:
                    self._royxatni_yangila()
                    self.holat.set(_("♻️ Oldingi versiyadan {n} ta dars kutubxonaga qo'shildi", n=soni))
            elif tur == "statistika":
                self._statistika = qiymat
                self.statistika_belgi.configure(text=_("⬇️ {n} kishi yukladi", n=qiymat["jami"]))
                self.statistika_belgi.pack(side="right", padx=(12, 16), before=self._holat_yozuvi)
            elif tur == "yangilanish":
                self._yangi_versiya = qiymat
                self.yangilash_tugma.configure(text=_("Yangi versiya: v{v}", v=qiymat), style="Accent.TButton")
                self._ikonkali = [(v, n, v is self.yangilash_tugma or u) for v, n, u in self._ikonkali]
                rasm = self._rasm(self._ikonka_nomi("yangilash", True))
                if rasm:
                    self.yangilash_tugma.configure(image=rasm)
        self._navbatdagini_boshla()
        self.root.after(100, self._navbatni_tekshir)

    # ================= KUTUBXONA =================
    def _royxatni_yangila(self):
        if not hasattr(self, "royxat") or not self.royxat.winfo_exists():
            return
        self.royxat.delete(*self.royxat.get_children())
        elementlar = self.b.kutubxona.elementlar
        if self.filtr.get() == "internetsiz":
            tayyorlar = {v["element"]["id"] for v in self.b.internetsiz_videolar()}
            elementlar = [e for e in elementlar if e["id"] in tayyorlar]
        qidiruv = self.kutubxona_qidiruv.get().strip().casefold()
        if qidiruv:
            elementlar = [e for e in elementlar if qidiruv in e["sarlavha"].casefold()]
        for element in elementlar:
            if element["tur"] == "pdf":
                rasm = "r_kitob"
            elif element["tur"] == "sayt":
                rasm = "r_sayt"
            else:
                rasm = "r_fayl" if element.get("manba_turi") == "fayl" else "r_youtube"
                if self.b.internetsiz_fayllar(element["id"]):
                    rasm += "_tayyor"
            nom = element["sarlavha"]
            if len(nom) > 34:
                nom = nom[:33] + "…"
            self.royxat.insert("", "end", iid=element["id"], text=f"  {nom}", image=self._rasm(rasm) or "")
        self.soni.set(str(len(elementlar)))
        if elementlar:
            self.bosh_royxat.grid_forget()
        else:
            self.bosh_royxat.configure(text=(
                _("Mos dars topilmadi.") if qidiruv else
                _("Internetsiz ko'rsa bo'ladigan video hali yo'q.") if self.filtr.get() == "internetsiz"
                else _("Kutubxona bo'sh.\nYuqoridagi tugma bilan birinchi darsni qo'shing.")))
            self.bosh_royxat.grid(row=5, column=0, columnspan=2, pady=30, sticky="n")
        if self.joriy and self.royxat.exists(self.joriy):
            self.royxat.selection_set(self.joriy)

    def _filtr_ozgardi(self):
        self._royxatni_yangila()
        if self.filtr.get() == "internetsiz":
            self._internetsiz_sahifa()
        elif self.joriy:
            self.och(self.joriy)
        else:
            self._bosh_sahifa()

    def _royxatdan_tanlandi(self, _hodisa):
        tanlangan = self.royxat.selection()
        if tanlangan and tanlangan[0] != self.joriy:
            self.och(tanlangan[0])

    def _qoshni(self, qadam):
        if not self.joriy:
            return
        element = self.b.kutubxona.keyingi(self.joriy) if qadam > 0 else self.b.kutubxona.oldingi(self.joriy)
        if element:
            self.och(element["id"])

    def _tugmalarni_yangila(self):
        k = self.b.kutubxona
        self.oldingi_tugma.state(["!disabled"] if self.joriy and k.oldingi(self.joriy) else ["disabled"])
        self.keyingi_tugma.state(["!disabled"] if self.joriy and k.keyingi(self.joriy) else ["disabled"])

    def _ochir(self):
        if not self.joriy or self.band:
            return
        element = self.b.kutubxona.top(self.joriy)
        if messagebox.askyesno(_("O'chirish"), _("\"{nom}\" va uning barcha fayllari o'chirilsinmi?", nom=element['sarlavha'])):
            self.b.ochir(self.joriy)
            self.joriy = None
            self._royxatni_yangila()
            self._bosh_sahifa()

    # ================= OCHISH =================
    def _bosh_sahifa(self):
        self.joriy = None
        if self.filtr.get() != "hammasi":
            self.filtr.set("hammasi")
            self._royxatni_yangila()
        self.royxat.selection_remove(*self.royxat.selection())
        self.sarlavha.set(_("Yangi YouTube dars"))
        self._korsat(self.bosh_kor)
        self._tugmalarni_yangila()

    def _internetsiz_sahifa(self):
        self.joriy = None
        self.royxat.selection_remove(*self.royxat.selection())
        self.sarlavha.set(_("Internetsiz videolar"))
        self.offline_jadval.delete(*self.offline_jadval.get_children())
        self._offline_fayllar = {}
        jami = 0
        for v in self.b.internetsiz_videolar():
            for til, fayl in v["fayllar"].items():
                iid = f"{v['element']['id']}:{til}"
                hajm = fayl.stat().st_size
                jami += hajm
                self.offline_jadval.insert("", "end", iid=iid, values=(
                    v["element"]["sarlavha"], TILLAR.get(til, til), _hajm(hajm)))
                self._offline_fayllar[iid] = (v["element"]["id"], fayl)
        bor = bool(self._offline_fayllar)
        if bor:
            self.offline_bosh.pack_forget()
            self.offline_jadval.focus_set()
            birinchi = self.offline_jadval.get_children()[0]
            self.offline_jadval.selection_set(birinchi)
        else:
            self.offline_bosh.pack(anchor="w", pady=20, before=self.offline_jadval.master)
        self.offline_jami.set(_("{n} ta video, jami {hajm}", n=len(self._offline_fayllar), hajm=_hajm(jami)) if bor else "")
        self._korsat(self.internetsiz_kor)
        self._tugmalarni_yangila()

    def _offline_tanlangan(self):
        tanlangan = self.offline_jadval.selection()
        return self._offline_fayllar.get(tanlangan[0]) if tanlangan else None

    def _offline_kor(self):
        tanlangan = self._offline_tanlangan()
        if tanlangan:
            til = Path(tanlangan[1]).stem.removeprefix("dublyaj_")
            if not self._eski_tarjima_yangilansinmi(tanlangan[0], til):
                self._video_och(tanlangan[1])

    def _offline_dars(self):
        tanlangan = self._offline_tanlangan()
        if tanlangan:
            self.och(tanlangan[0])

    def _til_ozgardi(self):
        self.b.kutubxona.sozlama_yoz("til", self.til.get())
        oldingi = til_tizimi.joriy()
        til_tizimi.ornat(self.til.get())
        if til_tizimi.joriy() != oldingi:
            # Tugma o'z buyrug'i ichida o'chirilmasligi uchun — bir lahzadan keyin
            self.root.after_idle(self._qayta_qur)
        elif self.joriy:
            self.och(self.joriy)

    def _qayta_qur(self):
        """Interfeys tili o'zgardi: oynani yangi tilda qayta quradi, holatni saqlaydi."""
        qidiruv, havola = self.qidiruv.get(), self.havola.get()
        natijalar = list(self._qidiruv_natijalari.values())
        joriy, filtr = self.joriy, self.filtr.get()
        for vidjet in self.root.winfo_children():
            vidjet.destroy()
        self._ikonkali, self._matn_maydonlari = [], []
        self.holat.set(_("Tayyor"))
        self._qur()
        self.qidiruv.set(qidiruv)
        self.havola.set(havola)
        if natijalar:
            self._natijalarni_korsat(natijalar)
        self._royxatni_yangila()
        if filtr == "internetsiz":
            self._internetsiz_sahifa()
        elif joriy and self.b.kutubxona.top(joriy):
            self.och(joriy)
        else:
            self._bosh_sahifa()
        if self.band:
            self._band_qil(True)
        if getattr(self, "_yangi_versiya", None):
            self.navbat.put(("yangilanish", None, self._yangi_versiya))

    def och(self, eid):
        element = self.b.kutubxona.top(eid)
        if not element:
            return
        self.joriy = eid
        self.b.kutubxona.oxirgi_belgila(eid)
        if self.royxat.exists(eid):
            if self.royxat.selection() != (eid,):
                self.royxat.selection_set(eid)
            self.royxat.see(eid)
        self.sarlavha.set(element["sarlavha"] if len(element["sarlavha"]) <= 70 else element["sarlavha"][:69] + "…")
        self._tugmalarni_yangila()
        if element["tur"] in ("video", "sayt"):
            self._video_tugmalari(eid)
            self._korsat(self.video_kor)
            self._video_matnini_korsat()
        else:
            self._korsat(self.pdf_kor)
            self.sahifa_jami.set(f"/ {element['sahifalar_soni']}")
            self._sahifaga_ot(element.get("oxirgi_sahifa", 0))

    def _video_tugmalari(self, eid):
        youtube = self.b.youtube_mi(eid)
        video_bor = self.b.video_bormi(eid)
        if self.b.saytmi(eid):
            matn, ikonka = _("Brauzerda o'qish"), "sayt"
        elif video_bor or self.b.joylash_taqiqlanganmi(eid):
            matn, ikonka = _("Dublyajni ko'rish"), "video"
        elif youtube:
            matn, ikonka = _("Videoni ko'rish"), "play"
        else:
            matn, ikonka = _("Tarjimani eshitish"), "ovoz"
        self.asosiy_tugma.configure(text=matn)
        self._ikonkali = [(v, ikonka if v is self.asosiy_tugma else n, u) for v, n, u in self._ikonkali]
        rasm = self._rasm(self._ikonka_nomi(ikonka, True))
        if rasm:
            self.asosiy_tugma.configure(image=rasm)

        self.ovoz_tugma.pack_forget()
        self.yuklash_tugma.pack_forget()
        if youtube or self.b.saytmi(eid):
            self.ovoz_tugma.pack(side="left", padx=(8, 0))
        if youtube and not video_bor and not self.b.joylash_taqiqlanganmi(eid):
            self.yuklash_tugma.pack(side="left", padx=(8, 0))
        if self.b.internetsiz_fayllar(eid):
            self.internetsiz_belgi.pack(side="right", padx=(0, 16))
        else:
            self.internetsiz_belgi.pack_forget()

    # ================= HAQIDA, SOZLAMALAR VA YANGILASH =================
    def _haqida(self):
        oyna = tk.Toplevel(self.root)
        oyna.title(til_tizimi.asl(_("{nom} haqida", nom=NOMI)))
        oyna.resizable(False, False)
        oyna.transient(self.root)
        ichki = ttk.Frame(oyna, padding=26)
        ichki.pack(fill="both", expand=True)
        logo = self._rasm("logo_64")
        if logo:
            ttk.Label(ichki, image=logo).pack()
        ttk.Label(ichki, text=NOMI, style="Sarlavha.TLabel").pack(pady=(10, 0))
        ttk.Label(ichki, text=_("Versiya {v}", v=VERSIYA), style="Xira.TLabel").pack()
        ttk.Label(ichki, justify="center", text=(
            "\n" + _("Inglizcha va arabcha video darslar, PDF kitoblar va saytlarni\no'zbek, rus, turk va arab tiliga tarjima qiladi.") + "\n")).pack()
        self._tugma(ichki, _("Sozlamalar"), lambda: (oyna.destroy(), self._sozlamalar()), "sozlama").pack(
            fill="x", pady=(4, 0))
        oyna.bind("<Escape>", lambda _h: oyna.destroy())

    def _sozlamalar(self):
        eski = getattr(self, "_sozlama_oynasi", None)
        if eski is not None and eski.winfo_exists():
            eski.lift()
            eski.focus_force()
            return
        oyna = self._sozlama_oynasi = tk.Toplevel(self.root)
        oyna.title(til_tizimi.asl(_("Sozlamalar")))
        oyna.resizable(False, False)
        oyna.transient(self.root)
        ichki = ttk.Frame(oyna, padding=(26, 22, 26, 24))
        ichki.pack(fill="both", expand=True)

        def bolim(matn, birinchi=False):
            if not birinchi:
                ttk.Separator(ichki).pack(fill="x", pady=(14, 12))
            ttk.Label(ichki, text=matn, style="Qalin.TLabel").pack(anchor="w", pady=(0, 4))

        # --- Tarjima ---
        bolim(_("Tarjima usuli"), birinchi=True)
        usul = tk.StringVar(value=self.b.tarjimon.usul if self.b.tarjimon.usul in ("oflayn", "ai") else "google")
        ai_ramka = ttk.Frame(ichki)

        def usul_tanlandi():
            self.b.tarjima_usulini_ornat(usul.get())
            if usul.get() == "ai":
                ai_ramka.pack(fill="x", padx=(30, 0), pady=(4, 0), after=ai_tugma_izoh)
            else:
                ai_ramka.pack_forget()
        ai_tugma_izoh = None
        for qiymat, matn, izoh in (
                ("google", _("Avtomatik (tavsiya)"),
                 _("Google bilan tarjima qiladi. Google to'xtasa yoki internet uzilsa — o'zi oflayn tarjimonga o'tib, "
                   "ishni oxirigacha yetkazadi.")),
                ("ai", _("Sun'iy intellekt — adabiy tarjima"),
                 _("Claude matnni haqiqiy kitoblardagidek ravon, imlosi to'g'ri o'zbek tiliga tarjima qiladi. "
                   "Anthropic API kaliti kerak (pullik). Ishlamasa — o'zi Google'ga qaytadi.")),
                ("oflayn", _("Doim oflayn"),
                 _("Google ishlatilmaydi, matn kompyuterdan chiqmaydi. Sifati biroz soddaroq."))):
            ttk.Radiobutton(ichki, text=matn, value=qiymat, variable=usul, command=usul_tanlandi).pack(
                anchor="w", pady=(4, 0))
            yozuv = ttk.Label(ichki, text=izoh, style="Xira.TLabel", wraplength=470, justify="right" if til_tizimi.joriy() == "ar" else "left")
            yozuv.pack(anchor="w", padx=(30, 0))
            if qiymat == "ai":
                ai_tugma_izoh = yozuv

        # --- Sun'iy intellekt sozlamalari ---
        ttk.Label(ai_ramka, text=_("API kalit (console.anthropic.com):")).pack(anchor="w")
        kalit = tk.StringVar(value=self.b.tarjimon.ai_kalit)
        kalit_qator = ttk.Frame(ai_ramka)
        kalit_qator.pack(fill="x", pady=(2, 4))
        maydon = ttk.Entry(kalit_qator, textvariable=kalit, show="•", width=34)
        maydon.pack(side="left", fill="x", expand=True)
        maydon.bind("<FocusOut>", lambda _h: self.b.ai_sozla(kalit=kalit.get()))
        model = tk.StringVar(value=self.b.tarjimon.ai_model)
        model_qator = ttk.Frame(ai_ramka)
        model_qator.pack(anchor="w")
        for qiymat, matn in (("sifatli", _("Eng sifatli")), ("tez", _("Tez va arzon"))):
            ttk.Radiobutton(model_qator, text=matn, value=qiymat, variable=model,
                            command=lambda: self.b.ai_sozla(model=model.get())).pack(side="left", padx=(0, 14))
        ai_holat = tk.StringVar()
        ttk.Label(ai_ramka, textvariable=ai_holat, style="Xira.TLabel", wraplength=440, justify="right" if til_tizimi.joriy() == "ar" else "left").pack(
            anchor="w", pady=(2, 0))

        def tekshir():
            self.b.ai_sozla(kalit=kalit.get(), model=model.get())
            ai_holat.set(_("Tekshirilmoqda..."))

            def ish():
                try:
                    ai_tarjima.AiTarjimon(kalit.get(), model.get()).tekshir()
                    javob = _("✓ Kalit ishlayapti")
                except ai_tarjima.AiXatosi as xato:
                    javob = f"✗ {xato}"
                try:
                    oyna.after(0, lambda: ai_holat.set(javob))
                except tk.TclError:
                    pass
            threading.Thread(target=ish, daemon=True).start()
        ttk.Button(kalit_qator, text=_("Tekshirish"), command=tekshir).pack(side="left", padx=(6, 0))
        if usul.get() == "ai":
            ai_ramka.pack(fill="x", padx=(30, 0), pady=(4, 0), after=ai_tugma_izoh)

        holat = tk.StringVar()
        ttk.Label(ichki, textvariable=holat, style="Xira.TLabel", wraplength=490, justify="right" if til_tizimi.joriy() == "ar" else "left").pack(
            anchor="w", pady=(12, 4))
        yuklash = self._tugma(ichki, _("Oflayn tarjimonni hozir yuklab olish"),
                              lambda: (oyna.destroy(), self._fonda(
                                  lambda: oflayn_tarjima.tarjimon(self._xabar).yuklab_ol(),
                                  lambda _n: self.holat.set(_("✓ Oflayn tarjimon o'rnatilgan")))), "yuklash")
        yuklash.pack(fill="x")
        tayyor = oflayn_tarjima.tarjimon().tayyormi()
        holat.set(_("✓ Oflayn tarjimon o'rnatilgan") if tayyor else
                  _("Oflayn tarjimon hali yuklanmagan (~600 MB, kerak bo'lganda o'zi yuklanadi)"))
        if tayyor:
            yuklash.pack_forget()
        elif self.band:
            yuklash.state(["disabled"])

        # --- Tarjima ovozi ---
        bolim(_("Tarjima ovozi"))
        surat = tk.StringVar(value=self.b.ovoz.surat)
        surat_qator = ttk.Frame(ichki)
        surat_qator.pack(anchor="w")
        for qiymat, matn in (("sekin", _("Sekin")), ("xotirjam", _("Xotirjam")), ("oddiy", _("Oddiy tezlik"))):
            ttk.Radiobutton(surat_qator, text=matn, value=qiymat, variable=surat,
                            command=lambda: self.b.ovoz_suratini_ornat(surat.get())).pack(side="left", padx=(0, 16))
        ttk.Label(ichki, text=_("Eski ovozlar ochilganda tanlangan tezlikda qayta yasaladi."),
                  style="Xira.TLabel", wraplength=490, justify="right" if til_tizimi.joriy() == "ar" else "left").pack(anchor="w", pady=(2, 0))

        # --- Video pleyer ---
        bolim(_("Tayyor videoni ochish"))
        pleyer = tk.StringVar(value=self.b.kutubxona.sozlamalar.get("video_pleyer", "sora"))
        pleyer_qator = ttk.Frame(ichki)
        pleyer_qator.pack(anchor="w")
        for qiymat, matn in (("sora", _("Har safar so'ralsin")), ("vlc", "VLC"), ("oddiy", _("Oddiy pleyer"))):
            ttk.Radiobutton(pleyer_qator, text=matn, value=qiymat, variable=pleyer,
                            command=lambda: self.b.kutubxona.sozlama_yoz("video_pleyer", pleyer.get())).pack(
                side="left", padx=(0, 16))

        # --- Ko'rinish ---
        ttk.Separator(ichki).pack(fill="x", pady=(14, 12))
        korinish_qator = ttk.Frame(ichki)
        korinish_qator.pack(fill="x")
        ttk.Label(korinish_qator, text=_("Ko'rinish"), style="Qalin.TLabel").pack(side="left")
        qorongi = tk.BooleanVar(value=self.mavzu == "dark")

        def mavzu():
            if qorongi.get() != (self.mavzu == "dark"):
                self._mavzuni_almashtir()
        ttk.Checkbutton(korinish_qator, text=_("Qorong'i mavzu"), variable=qorongi, command=mavzu,
                        style="Switch.TCheckbutton").pack(side="right")

        # --- Boshqa ---
        bolim(_("Boshqa"))
        self._tugma(ichki, _("Yangilanishni tekshirish"), lambda: (oyna.destroy(), self._yangilashni_tekshir()),
                    "yangilash").pack(fill="x", pady=3)
        boshqa_qator = ttk.Frame(ichki)
        boshqa_qator.pack(fill="x")
        for ustun, (matn, buyruq, ikonka) in enumerate((
                (_("Xatolar jurnalini ochish"), lambda: faylni_och(JURNAL_FAYLI) if JURNAL_FAYLI.exists() else None, "malumot"),
                (_("Ma'lumotlar papkasi"), lambda: faylni_och(MALUMOTLAR), "papka"))):
            boshqa_qator.columnconfigure(ustun, weight=1)
            self._tugma(boshqa_qator, matn, buyruq, ikonka).grid(
                row=0, column=ustun, sticky="ew", pady=3, padx=(0, 3) if ustun == 0 else (3, 0))
        ttk.Label(ichki, text=f"{NOMI} v{VERSIYA}", style="Xira.TLabel").pack(pady=(10, 0))
        oyna._ozgaruvchilar = (surat, pleyer, usul, holat, qorongi, kalit, model, ai_holat)     # Python ularni xotiradan tozalab yubormasligi uchun
        def yop(_h=None):
            self.b.ai_sozla(kalit=kalit.get())
            oyna.destroy()
        oyna.bind("<Escape>", yop)
        oyna.protocol("WM_DELETE_WINDOW", yop)

    # ================= VEB-SAYT =================
    def _sayt_oynasi(self):
        eski = getattr(self, "_sayt_oyna", None)
        if eski is not None and eski.winfo_exists():
            eski.lift()
            eski.focus_force()
            return
        oyna = self._sayt_oyna = tk.Toplevel(self.root)
        oyna.title(til_tizimi.asl(_("Veb-sayt")))
        oyna.resizable(False, False)
        oyna.transient(self.root)
        ichki = ttk.Frame(oyna, padding=(26, 22, 26, 24))
        ichki.pack(fill="both", expand=True)
        ong = "right" if til_tizimi.joriy() == "ar" else "left"
        ttk.Label(ichki, text=_("Sayt havolasi"), style="Qalin.TLabel").pack(anchor="w")
        qator = ttk.Frame(ichki)
        qator.pack(fill="x", pady=(6, 4))
        havola = tk.StringVar()
        maydon = ttk.Entry(qator, textvariable=havola, width=52)
        maydon.pack(side="left", fill="x", expand=True)

        def qoy():
            try:
                havola.set(self.root.clipboard_get().strip())
            except tk.TclError:
                pass
        ttk.Button(qator, text=_("Qo'yish"), command=qoy).pack(side="left", padx=(6, 0))
        ttk.Label(ichki, style="Xira.TLabel", wraplength=560, justify=ong, text=_(
            "Masalan: ardupilot.org yoki learncpp.com dagi dars. Sahifa rasmlari va kod namunalari bilan tanlangan "
            "tilda brauzerda ochiladi, ichidagi havolalarni bossangiz, ular ham tarjima bilan ochiladi. "
            "Dastur kodi tarjima qilinmaydi.")).pack(anchor="w", pady=(2, 12))

        def boshla(fayl=None):
            matn, til = havola.get().strip(), self.til.get()
            if not fayl and not matn:
                maydon.focus_set()
                return
            if not fayl and re.search(r"(youtube\.com|youtu\.be)/", matn):
                messagebox.showinfo(_("Veb-sayt"), _("Bu YouTube havolasi. Uni \"Yangi YouTube dars\" tugmasi bilan oching."))
                return

            def ish():
                eid = self.b.sayt_qosh(matn, til, fayl=fayl)
                return eid, self.b.sayt_sahifasi(eid, til)

            def tayyor(natija):
                self._royxatni_yangila()
                self.och(natija[0])
                self.b.pleyer.och(natija[1])
            if self._fonda(ish, tayyor):
                oyna.destroy()

        def fayl_tanla():
            yol = filedialog.askopenfilename(parent=oyna, title=til_tizimi.asl(_("Saqlangan sahifa")),
                                             filetypes=[("HTML", "*.html *.htm *.xhtml"), (_("Hamma fayllar"), "*.*")])
            if yol:
                boshla(yol)
        tugmalar = ttk.Frame(ichki)
        tugmalar.pack(fill="x")
        ttk.Button(tugmalar, text=_("Saqlangan sahifa"), command=fayl_tanla).pack(side="left")
        ttk.Button(tugmalar, text=_("O'qish"), style="Accent.TButton", width=16, command=boshla).pack(side="right")
        maydon.bind("<Return>", lambda _h: boshla())
        oyna.bind("<Escape>", lambda _h: oyna.destroy())
        oyna._ozgaruvchilar = (havola,)
        maydon.focus_set()

    def _sayt_sorovi(self, url, eid, til, amal):
        """Brauzerdagi tarjima sahifasidan kelgan so'rov (server oqimida ishlaydi — oynaga tegmaydi)."""
        if til not in TILLAR:
            raise ValueError
        if url:
            try:
                url = sayt_xizmati.manzil(url)
            except RuntimeError as xato:
                return {"holat": "xato", "xabar": til_tizimi.asl(xato)}
            eid = sayt_xizmati.sahifa_id(url)
        elif not re.fullmatch(r"s_[0-9a-f]{12}", eid) or self.b.sayt_malumoti(eid) is None:
            raise ValueError
        if amal == "saqla":
            self.navbat.put(("sayt_saqla", None, eid))
            return {"holat": "tayyor"}
        kalit = (eid, til)
        ish = self._sayt_ishlari.get(kalit)
        if ish["holat"] == "tayyor" if ish else self.b.sayt_tayyormi(eid, til):
            self._sayt_ishlari.pop(kalit, None)
            return {"holat": "tayyor", "manzil": self.b.pleyer.yol(self.b.sayt_sahifasi(eid, til))}
        if amal == "och" and (ish is None or ish["holat"] == "xato"):
            self._sayt_ishlari[kalit] = {"holat": "navbatda"}
            self.navbat.put(("sayt_och", None, (kalit, url)))
        elif ish and ish["holat"] == "xato":
            return ish
        if (ish or {}).get("holat") == "ishda":
            return {"holat": "ishda", "xabar": til_tizimi.asl(self._oxirgi_xabar)}
        return {"holat": "ishda", "xabar": til_tizimi.asl(
            _("Ilova boshqa ish bilan band. Tugashi bilan sahifa tarjima qilinadi.") if self.band else _("Sahifa tarjima qilinmoqda..."))}

    def _sayt_tayyorla(self, eid, til, url=""):
        manzil = url or (self.b.sayt_malumoti(eid) or {}).get("url")
        if manzil:
            self.b.sayt_qosh(manzil, til, saqla=False, eid=eid)
        else:
            self.b.video_tarjimasi(eid, til)

    def _sayt_ishini_boshla(self, kalit, url):
        if self.band:                            # joriy ish tugashini kutamiz
            self.root.after(700, lambda: self._sayt_ishini_boshla(kalit, url))
            return
        eid, til = kalit
        self._sayt_ishlari[kalit] = {"holat": "ishda"}
        self._oxirgi_xabar = _("Sahifa tarjima qilinmoqda...")

        def ish():
            try:
                self._sayt_tayyorla(eid, til, url)
                self._sayt_ishlari[kalit] = {"holat": "tayyor"}
            except Exception as xato:            # noqa: BLE001 — xato brauzerdagi sahifada ko'rsatiladi
                jurnal.warning("Sahifa ochilmadi: %s", url, exc_info=True)
                self._sayt_ishlari[kalit] = {"holat": "xato", "xabar": str(til_tizimi.asl(xato))}

        def bekorda():
            self._sayt_ishlari[kalit] = {"holat": "xato", "xabar": til_tizimi.asl(_("Bekor qilindi"))}
        self._fonda(ish, lambda _n: None, bekorda)

    # ================= TEZ TARJIMA =================
    @staticmethod
    def _tez_tillar():
        nom = {"auto": _("Tilni aniqlash"), "en": _("Inglizcha"), "ar": _("Arabcha"), "ru": _("Ruscha"),
               "tr": _("Turkcha"), "uz": _("O'zbekcha")}
        return ([(k, nom[k]) for k in ("auto", "en", "ar", "ru", "tr", "uz")],
                [(k, nom[k]) for k in ("uz", "ru", "tr", "en", "ar")])

    def _tez_tarjima(self):
        """Google Tarjimon'ga o'xshash kichik oyna: matn yoki so'zni tezda tarjima qilish."""
        eski = getattr(self, "_tez_oyna", None)
        if eski is not None and eski.winfo_exists():
            eski.lift()
            eski.focus_force()
            return
        oyna = self._tez_oyna = tk.Toplevel(self.root)
        oyna.title(til_tizimi.asl(_("Tez tarjima")))
        oyna.geometry("920x480")
        oyna.minsize(640, 340)
        ichki = ttk.Frame(oyna, padding=16)
        ichki.pack(fill="both", expand=True)
        ichki.columnconfigure((0, 2), weight=1, uniform="t")
        ichki.rowconfigure(1, weight=1)

        TEZ_MANBA, TEZ_MAQSAD = self._tez_tillar()
        manba_nomlari = [n for _k, n in TEZ_MANBA]
        maqsad_nomlari = [n for _k, n in TEZ_MAQSAD]
        sozlama = self.b.kutubxona.sozlamalar
        manba = tk.StringVar(value=dict(TEZ_MANBA).get(sozlama.get("tez_manba", "auto")))
        maqsad = tk.StringVar(value=dict(TEZ_MAQSAD).get(
            sozlama.get("tez_maqsad", self.til.get()), maqsad_nomlari[0]))

        def kod(nom, juftlar):
            return next((k for k, n in juftlar if n == nom), juftlar[0][0])

        ttk.Combobox(ichki, textvariable=manba, values=manba_nomlari, state="readonly").grid(
            row=0, column=0, sticky="w", pady=(0, 8))
        almashtir = ttk.Button(ichki, text="⇄", width=3, style="Toolbutton")
        almashtir.grid(row=0, column=1, padx=8, pady=(0, 8))
        ttk.Combobox(ichki, textvariable=maqsad, values=maqsad_nomlari, state="readonly").grid(
            row=0, column=2, sticky="w", pady=(0, 8))

        shrift = (self.shrift[0], 13)
        kirish = tk.Text(ichki, wrap="word", font=shrift, undo=True, relief="flat", padx=12, pady=10,
                         highlightthickness=1)
        kirish.grid(row=1, column=0, sticky="nsew")
        chiqish = tk.Text(ichki, wrap="word", font=shrift, relief="flat", padx=12, pady=10,
                          highlightthickness=1, state="disabled")
        chiqish.grid(row=1, column=2, sticky="nsew")
        _nom, fon, rang, tanlov = OQISH_RANGLARI[self.oqish_rangi.get()]
        chegara = "#3a3d42" if self.mavzu == "dark" else "#d0d4da"
        for maydon in (kirish, chiqish):
            maydon.configure(background=fon, foreground=rang, insertbackground=rang, selectbackground=tanlov,
                             selectforeground=rang, highlightbackground=chegara, highlightcolor="#1a73e8",
                             spacing3=6)

        past = ttk.Frame(ichki)
        past.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(10, 0))
        holat = tk.StringVar(value=_("Matnni yozing yoki joylang — tarjima o'zi chiqadi (Ctrl+Enter)"))
        ttk.Label(past, textvariable=holat, style="Xira.TLabel").pack(side="left")
        ttk.Button(past, text=_("Tozalash"), style="Toolbutton",
                   command=lambda: (kirish.delete("1.0", "end"), natijani_yoz(""))).pack(side="right")
        nusxa = ttk.Button(past, text=_("Nusxa olish"))
        nusxa.pack(side="right", padx=(0, 6))
        tarjima_tugma = ttk.Button(past, text=_("Tarjima qilish"), style="Accent.TButton")
        tarjima_tugma.pack(side="right", padx=(0, 6))

        holatlar = {"kutish": None, "raqam": 0, "natija": ""}

        def natijani_yoz(matn):
            holatlar["natija"] = matn
            self._yoz(chiqish, matn)
            chiqish.configure(state="disabled")

        def tarjima_qil(_h=None):
            matn = kirish.get("1.0", "end-1c").strip()
            if holatlar["kutish"]:
                oyna.after_cancel(holatlar["kutish"])
                holatlar["kutish"] = None
            if not matn:
                natijani_yoz("")
                return "break"
            m, q = kod(manba.get(), TEZ_MANBA), kod(maqsad.get(), TEZ_MAQSAD)
            self.b.kutubxona.sozlama_yoz("tez_manba", m)
            self.b.kutubxona.sozlama_yoz("tez_maqsad", q)
            if m == q:
                natijani_yoz(matn)
                return "break"
            holatlar["raqam"] += 1
            raqam = holatlar["raqam"]
            holat.set(_("Tarjima qilinmoqda..."))
            asl = self.b.tarjimon
            xabarlar = []
            xizmat = TarjimaXizmati(xabarlar.append, usul=asl.usul, ai_kalit=asl.ai_kalit, ai_model=asl.ai_model)
            xizmat._google_toxtagan, xizmat._ai_toxtagan = asl._google_toxtagan, asl._ai_toxtagan

            def ish():
                try:
                    natija, xato = xizmat.tarjima(matn, m, q), None
                except Exception as x:                  # noqa: BLE001
                    natija, xato = None, x
                    jurnal.warning("Tez tarjima xatosi", exc_info=True)

                def tayyor():
                    if raqam != holatlar["raqam"] or not oyna.winfo_exists():
                        return                           # foydalanuvchi bu orada yana yozgan
                    if xato is not None:
                        holat.set(_("Tarjima qilib bo'lmadi: {x}", x=xato))
                        return
                    natijani_yoz(natija)
                    usul = (_("sun'iy intellekt") if xizmat._ai_ishlaydimi() else
                            _("oflayn tarjimon") if xizmat.oflayn_ishlayaptimi() else "Google")
                    holat.set(_("✓ Tarjima qilindi ({usul})", usul=usul))
                try:
                    self.root.after(0, tayyor)
                except (tk.TclError, RuntimeError):
                    pass
            threading.Thread(target=ish, daemon=True).start()
            return "break"

        def yozilmoqda(_h=None):
            if holatlar["kutish"]:
                oyna.after_cancel(holatlar["kutish"])
            holatlar["kutish"] = oyna.after(900, tarjima_qil)

        def almashtirish():
            m, q = kod(manba.get(), TEZ_MANBA), kod(maqsad.get(), TEZ_MAQSAD)
            natija = holatlar["natija"]
            holatlar["almashmoqda"] = True
            if m == "auto":
                m = "en"
            yangi_manba = dict(TEZ_MANBA).get(q)
            yangi_maqsad = dict(TEZ_MAQSAD).get(m)
            if yangi_manba and yangi_maqsad:
                manba.set(yangi_manba)
                maqsad.set(yangi_maqsad)
                kirish.delete("1.0", "end")
                kirish.insert("1.0", natija)
            holatlar["almashmoqda"] = False
            tarjima_qil()

        def nusxala():
            oyna.clipboard_clear()
            oyna.clipboard_append(holatlar["natija"])
            holat.set(_("✓ Nusxa olindi"))

        almashtir.configure(command=almashtirish)
        nusxa.configure(command=nusxala)
        tarjima_tugma.configure(command=tarjima_qil)
        kirish.bind("<KeyRelease>", lambda h: None if h.keysym in ("Control_L", "Control_R", "Return") else yozilmoqda())
        kirish.bind("<<Paste>>", lambda _h: oyna.after(50, tarjima_qil), add="+")
        kirish.bind("<Control-Return>", tarjima_qil)
        manba.trace_add("write", lambda *_a: None if holatlar.get("almashmoqda") else tarjima_qil())
        maqsad.trace_add("write", lambda *_a: None if holatlar.get("almashmoqda") else tarjima_qil())
        oyna.bind("<Escape>", lambda _h: oyna.destroy())
        oyna._ozgaruvchilar = (manba, maqsad, holat)
        chiqish.bind("<Configure>", lambda _h: self._arabchani_rejala(chiqish), add="+")
        kirish.focus_set()

    def _eski_kutubxonalarni_ol(self):
        """Oldingi versiyalarda (boshqa papkalarda) qolgan darslarni topib, kutubxonaga qo'shadi."""
        kutubxona = self.b.kutubxona

        def ish():
            try:
                papkalar = kochirish.eski_malumotlar()
                tayyor = kochirish.darslarni_tayyorla(kutubxona, papkalar)
                self.navbat.put(("kochirildi", None, (tayyor, papkalar)))
            except Exception:
                jurnal.warning("Eski kutubxonalarni olib bo'lmadi", exc_info=True)
        threading.Thread(target=ish, daemon=True).start()

    def _statistikani_ol(self):
        def ish():
            natija = statistika.foydalanuvchilar()
            if natija:
                self.navbat.put(("statistika", None, natija))
        threading.Thread(target=ish, daemon=True).start()

    def _statistika_haqida(self):
        d = self._statistika or {}
        messagebox.showinfo(_("Yuklab olganlar"), "\n".join([
            _("Ilova jami {n} marta yuklab olingan", n=d.get("jami", 0)),
            _("Windows: {w}   Linux: {l}", w=d.get("windows", 0), l=d.get("linux", 0)),
            "",
            _("Son GitHub'dan olinadi: yuklab olish sahifasidagi o'rnatuvchi har safar yuklanganda GitHub uni "
              "sanaydi. Foydalanuvchilar haqida hech qanday ma'lumot yig'ilmaydi. Bu son faqat sizda — "
              "repozitoriy egasida ko'rinadi.")]))

    def _yangilanishni_jim_tekshir(self):
        """Ilova ochilganda orqa fonda yangi versiya bor-yo'qligini bilib qo'yadi (xato bo'lsa — jim)."""
        def ish():
            try:
                tayyor, _sabab = yangilash.holat()
                if tayyor:
                    natija = yangilash.tekshir()
                    if natija["bor"]:
                        self.navbat.put(("yangilanish", None, natija["versiya"]))
            except Exception:
                jurnal.info("Yangilanishni tekshirib bo'lmadi", exc_info=True)
        threading.Thread(target=ish, daemon=True).start()

    def _yangilashni_tekshir(self):
        def natija(n):
            if not n["bor"]:
                messagebox.showinfo(_("Yangilash"), _("Sizda eng yangi versiya o'rnatilgan (v{v}).", v=VERSIYA))
                return
            ozgarishlar = "\n".join(f"• {o}" for o in n["ozgarishlar"]) or "—"
            if messagebox.askyesno(_("Yangi versiya bor"),
                                   f"v{VERSIYA}  →  v{n['versiya']}\n\n" + _("Nimalar o'zgardi:") + f"\n{ozgarishlar}\n\n"
                                   + _("Hozir yangilansinmi? Kutubxonangiz va sozlamalaringiz saqlanib qoladi.")):
                self._fonda(lambda: yangilash.yangila(self._xabar), yangilandi, bekor_mumkin=False)

        def yangilandi(versiya):
            if messagebox.askyesno(_("Yangilandi"), _("v{v} o'rnatildi. Ilova qayta ochilsinmi?", v=versiya)):
                yangilash.qayta_ishga_tushir()
                self.root.destroy()

        self._fonda(yangilash.tekshir, natija, bekor_mumkin=False)

    # ================= VIDEO =================
    def _qoyish(self):
        try:
            self.havola.set(self.root.clipboard_get().strip())
        except tk.TclError:
            messagebox.showinfo(_("Bo'sh"), _("Buferda matn yo'q. Avval havolani nusxalang."))

    def _qidir(self):
        soz = self.qidiruv.get().strip()
        if not soz:
            return

        self._fonda(lambda: self.b.qidir(soz), self._natijalarni_korsat)

    def _natijalarni_korsat(self, natijalar):
        self.natijalar.delete(*self.natijalar.get_children())
        self._qidiruv_natijalari = {}
        for n in natijalar:
            davom = f"{n['davom'] // 60}:{n['davom'] % 60:02d}" if n["davom"] else ""
            self.natijalar.insert("", "end", iid=n["id"], values=(n["sarlavha"], n["kanal"], davom))
            self._qidiruv_natijalari[n["id"]] = n
        if not natijalar:
            self.holat.set(_("Hech narsa topilmadi"))

    def _video_boshlash(self):
        tanlangan = self.natijalar.selection()
        havola = self.havola.get().strip()
        if tanlangan:
            havola = self._qidiruv_natijalari[tanlangan[0]]["havola"]
        if not havola.startswith("http"):
            messagebox.showwarning(_("Dars tanlanmagan"), _("Qidiruv natijasidan darsni tanlang yoki havolani qo'ying."))
            return
        til = self.til.get()
        audio_kerak = self.natija_turi.get() == "audio"

        def tayyor(eid):
            if self.havola.get().strip() == havola:     # bu orada boshqa havola qo'yilgan bo'lsa, tegmaymiz
                self.havola.set("")
            nomi = self.b.kutubxona.top(eid)["sarlavha"]
            self._natijani_och(eid, nomi, (lambda: self._videoni_kor(til)) if audio_kerak else None)

        nom = self._qidiruv_natijalari[tanlangan[0]].get("sarlavha", havola) if tanlangan else havola
        self._fonda(lambda: self.b.video_qosh(havola, til, audio_kerak), tayyor, nom=nom)

    def _video_matnini_korsat(self):
        eid, til = self.joriy, self.til.get()
        if not eid:
            return
        if self.asl_korsat.get():
            self._yoz(self.video_matn, self.b.asl_matn(eid))
            return
        tayyor = self.b.tayyor_tarjima(eid, til)
        if tayyor is not None:
            self._yoz_tarjima(self.video_matn, tayyor)
            return
        self._yoz(self.video_matn, _("Tarjima tayyorlanmoqda..."))

        def korsat(matn):
            if self.joriy == eid and self.til.get() == til and not self.asl_korsat.get():
                self._yoz_tarjima(self.video_matn, matn)

        if not self._fonda(lambda: self.b.video_tarjimasi(eid, til), korsat,
                           lambda: self._tarjima_bekor_boldi(eid, til)):
            self._yoz(self.video_matn, _("Tarjima hali tayyor emas. Joriy ish tugagach, qayta oching."))

    def _eski_tarjima_yangilansinmi(self, eid, til):
        """Eski qoidalar bilan tarjima qilingan dasturlash darsini yangilashni taklif qiladi.
        Rozi bo'lsa, yangilab o'zi ochadi va True qaytaradi."""
        if self.band or not self.b.tarjima_eskimi(eid, til):
            return False
        if not messagebox.askyesno(_("Tarjimani yangilash"), _(
                "Bu dars eski qoidalar bilan tarjima qilingan: unda if, true, std, bit kabi so'zlar xato bo'lishi mumkin.\n\n"
                "Yangidan tarjima qilinsinmi? Video qayta tinglanmaydi, matn va ovoz yangilanadi. "
                "Yangisi tayyor bo'lguncha eskisi saqlanadi.")):
            self.b.tarjimani_belgila(eid, til)          # bu dars uchun qayta so'ramaymiz
            return False
        nom = self.b.kutubxona.top(eid)["sarlavha"]

        def tayyor(fayl):
            kor = (lambda: self._video_och(fayl)) if fayl else self._asosiy_tugma_bosildi
            self._natijani_och(eid, nom, kor)
        self._fonda(lambda: self.b.tarjimani_yangila(eid, til), tayyor, nom=nom)
        return True

    def _asosiy_tugma_bosildi(self):
        eid, til = self.joriy, self.til.get()
        if self._eski_tarjima_yangilansinmi(eid, til):
            return
        if self.b.saytmi(eid):
            self._fonda(lambda: (self._sayt_tayyorla(eid, til), self.b.sayt_sahifasi(eid, til))[1], self.b.pleyer.och,
                        lambda: self._tarjima_bekor_boldi(eid, til))
        elif self.b.video_bormi(self.joriy):
            self._dublyaj_kor()
        elif self.b.youtube_mi(self.joriy):
            self._videoni_kor()
        else:
            self._audio_eshit()

    def _videoni_kor(self, til=None):
        """YouTube videosi brauzerda, ovozi o'chirilgan, yonida tarjima ovozi.
        Video egasi buni taqiqlagan bo'lsa, video yuklab olinib dublyaj qilinadi."""
        eid, til = self.joriy, til or self.til.get()
        if self.band and self.b.youtube_mi(eid) and self.b.tayyor_audio(eid, til):
            # Boshqa video tayyorlanyapti, bunisi esa tayyor: kutmasdan yon oqimda ochamiz
            def yonda():
                try:
                    self.navbat.put(("yon", self.b.pleyer.och, self.b.pleyer_tayyorla(eid, til)))
                except Exception as xato:           # noqa: BLE001
                    jurnal.exception("Pleyer ochilmadi")
                    self.navbat.put(("yon", lambda x: self._xabarnoma_ber("✗ " + x), str(xato)))
            if not self.b.joylash_taqiqlanganmi(eid):
                threading.Thread(target=yonda, daemon=True).start()
                return
        if self.b.joylash_taqiqlanganmi(eid):
            self.holat.set(_("Video egasi boshqa joyda ko'rsatishni taqiqlagan, video yuklanib dublyaj qilinadi"))
            self._dublyaj_kor()
        else:
            self._fonda(lambda: self.b.pleyer_tayyorla(eid, til), self.b.pleyer.och)

    def _tarjima_bekor_boldi(self, eid, til):
        if (self.joriy == eid and self.til.get() == til and not self.asl_korsat.get()
                and self.b.tayyor_tarjima(eid, til) is None):
            self._yoz(self.video_matn, _("Tarjima bekor qilindi. Davom ettirish uchun \"Qayta tarjima\" ni bosing — "
                                         "tayyor bo'lgan qismi saqlangan."))

    def _qayta_tarjima(self):
        eid, til = self.joriy, self.til.get()
        if not messagebox.askyesno(
                _("Qayta tarjima"),
                _("Bu darsning tarjimasi yangidan qilinadi (lug'atdagi nomlar himoyalanadi).\n"
                  "Eski tarjima ovozi va dublyaj o'chiriladi, kerak bo'lganda qayta yasaladi.\n\n"
                  "Lug'atga so'z qo'shish: malumotlar/lugat.json\n\nDavom etaymi?")):
            return
        self._fonda(lambda: self.b.qayta_tarjima(eid, til), lambda _n: (self._royxatni_yangila(), self.och(eid)),
                    lambda: self._tarjima_bekor_boldi(eid, til))

    def _yuklab_dublyaj(self):
        eid, til = self.joriy, self.til.get()

        nom = self.b.kutubxona.top(eid)["sarlavha"]
        self._fonda(lambda: self.b.dublyaj_yarat(eid, til),
                    lambda fayl: self._natijani_och(eid, nom, lambda: self._video_och(fayl)), nom=nom)

    def _audio_eshit(self):
        eid, til = self.joriy, self.til.get()
        tayyor = self.b.tayyor_audio(eid, til)
        if tayyor:
            faylni_och(tayyor)
        else:
            self._fonda(lambda: self.b.audio_yarat(eid, til), faylni_och)

    def _dublyaj_kor(self):
        eid, til = self.joriy, self.til.get()
        tayyor = self.b.tayyor_dublyaj(eid, til)
        if tayyor and not self.band and self.b.dublyaj_eskimi(eid, til):
            if messagebox.askyesno(_("Dublyajni ko'rish"),
                                   _("Bu dublyajning ovozi eski usulda yasalgan: ba'zi atamalar noto'g'ri o'qilishi yoki ovoz tezroq gapirishi mumkin.\n"
                                     "Ovoz sur'ati ⚙ Sozlamalardagi \"Tarjima ovozi\" bo'limida tanlanadi.\n\n"
                                     "Yangidan yasalsinmi? (tarjima matni o'zgarmaydi)")):
                self._fonda(lambda: self.b.dublyajni_yangila(eid, til), lambda f: self._fayl_tayyor(eid, f))
                return
            self.b.dublyajni_belgila(eid, til)      # qayta so'ramaymiz
        if tayyor:
            self._video_och(tayyor)
        else:
            self._yuklab_dublyaj()

    # ================= VIDEO PLEYER (VLC yoki kompyuterdagi) =================
    def _fayl_tayyor(self, eid, fayl):
        element = self.b.kutubxona.top(eid)
        self._natijani_och(eid, element["sarlavha"] if element else Path(fayl).name, lambda: self._video_och(fayl))

    def _video_och(self, fayl):
        """Tayyor videoni ochadi: sozlamaga qarab VLC da, oddiy pleyerda yoki so'rab."""
        if Path(fayl).suffix.lower() not in (".mp4", ".mkv", ".webm", ".avi", ".mov"):
            faylni_och(fayl)                    # faqat ovoz
            return
        eid, til = Path(fayl).parent.name, Path(fayl).stem.removeprefix("dublyaj_")
        soralgan = self.__dict__.setdefault("_qotish_soralgan", set())
        if not self.band and str(fayl) not in soralgan and til in TILLAR and self.b.papka(eid) == Path(fayl).parent:
            soralgan.add(str(fayl))
            if self.b.rasmi_qotadimi(eid, til) and messagebox.askyesno(_("Video tayyor"), _(
                    "Bu videoning ba'zi joylarida rasm qotib turadi: u ilovaning eski versiyasida yig'ilgan.\n\n"
                    "Yangidan yig'ilsa, tuzaladi. Tarjima matni o'zgarmaydi, faqat ovoz qayta yoziladi. "
                    "Uzun videoda bu ancha vaqt oladi.\n\nHozir yangidan yig'ilsinmi?")):
                self._fonda(lambda: self.b.dublyajni_yangila(eid, til), lambda f: self._fayl_tayyor(eid, f))
                return
        if not self.band and self.b.silliqlash_kerakmi(fayl):
            if messagebox.askyesno(_("Video tayyor"), _(
                    "Bu videoni oldinga yoki orqaga o'tkazganda qotib qolishi mumkin.\n\n"
                    "Bir marta qayta ishlansa, qotmaydi. Uzun videoda bu ancha vaqt oladi, jarayon foizda ko'rinadi.\n\n"
                    "Hozir qayta ishlansinmi?")):
                self._fonda(lambda: self.b.videoni_silliqla(fayl), lambda f: self._fayl_tayyor(eid, f))
                return
            Path(fayl).with_suffix(".silliqsiz").touch()        # bu video uchun qayta so'ramaymiz
        tanlov = self.b.kutubxona.sozlamalar.get("video_pleyer", "sora")
        if tanlov == "oddiy":
            faylni_och(fayl)
        elif tanlov == "vlc" and vlc_xizmati.topildi():
            self._vlc_da_och(fayl)
        else:
            self._pleyer_sora(fayl)

    def _vlc_da_och(self, fayl):
        try:
            element = self.b.kutubxona.top(Path(fayl).parent.name)
            vlc_xizmati.och(fayl, tez=not Path(fayl).with_suffix(".silliqsiz").exists(),
                            nom=element and element["sarlavha"])
        except OSError as xato:
            logging.getLogger("ilova").warning("VLC ochilmadi: %s", xato)
            faylni_och(fayl)

    def _pleyer_sora(self, fayl):
        eski = getattr(self, "_pleyer_oyna", None)
        if eski is not None and eski.winfo_exists():
            eski.destroy()
        oyna = self._pleyer_oyna = tk.Toplevel(self.root)
        oyna.title(til_tizimi.asl(_("Video tayyor")))
        oyna.resizable(False, False)
        oyna.transient(self.root)
        ichki = ttk.Frame(oyna, padding=(26, 22, 26, 22))
        ichki.pack(fill="both", expand=True)
        ong = "right" if til_tizimi.joriy() == "ar" else "left"
        bor = vlc_xizmati.topildi()
        ttk.Label(ichki, text=_("Video qaysi pleyerda ochilsin?"), style="Qalin.TLabel").pack(anchor="w")
        ttk.Label(ichki, style="Xira.TLabel", wraplength=430, justify=ong, text=(
            _("Oldinga yoki orqaga o'tkazganda video qotsa, VLC ni tanlang.") if bor else
            _("Oldinga yoki orqaga o'tkazganda video qotsa, VLC yordam berishi mumkin. U bepul, lekin bu kompyuterda "
              "hali o'rnatilmagan."))).pack(anchor="w", pady=(4, 14))
        doim = tk.BooleanVar(value=False)

        def tanla(qaysi):
            if doim.get():
                self.b.kutubxona.sozlama_yoz("video_pleyer", qaysi)
            oyna.destroy()
            self._vlc_da_och(fayl) if qaysi == "vlc" else faylni_och(fayl)

        if bor:
            vlc = self._tugma(ichki, _("VLC da ochish"), lambda: tanla("vlc"), "play", urgu=True)
        else:
            vlc = self._tugma(ichki, _("VLC ni o'rnatish"), lambda: (oyna.destroy(), self._vlc_ornatish()), "yuklash")
        oddiy = self._tugma(ichki, _("Oddiy pleyerda ochish"), lambda: tanla("oddiy"), "play", urgu=not bor)
        for tugma in (vlc, oddiy) if bor else (oddiy, vlc):
            tugma.pack(fill="x", pady=3)
        ttk.Checkbutton(ichki, text=_("Tanlovimni eslab qol, boshqa so'rama"), variable=doim).pack(
            anchor="w", pady=(12, 0))
        ttk.Label(ichki, text=_("Buni ⚙ Sozlamalarda o'zgartirish mumkin."), style="Xira.TLabel").pack(anchor="w")
        oyna._ozgaruvchilar = (doim,)
        oyna.bind("<Escape>", lambda _h: oyna.destroy())
        (vlc if bor else oddiy).focus_set()

    def _vlc_ornatish(self):
        if platform.system() == "Linux":
            self.root.clipboard_clear()
            self.root.clipboard_append(vlc_xizmati.LINUX_BUYRUQ)
            messagebox.showinfo(_("VLC ni o'rnatish"), _(
                "1. Terminalni oching (Ctrl+Alt+T)\n2. Ctrl+Shift+V ni bosing, buyruq allaqachon nusxalangan:\n\n"
                "{buyruq}\n\n3. Enter bosing va parolingizni yozing\n\nTugagach, videoni ilovada qayta oching.",
                buyruq=vlc_xizmati.LINUX_BUYRUQ))
        else:
            webbrowser.open(vlc_xizmati.SAYT)
            messagebox.showinfo(_("VLC ni o'rnatish"), _(
                "Brauzerda VLC ning rasmiy sayti ochildi. Uni yuklab o'rnating va videoni ilovada qayta oching."))

    # ================= KOMPYUTERDAGI VIDEO =================
    def _fayl_tanla(self):
        turlar = "*.mp4 *.mkv *.webm *.avi *.mov *.m4v *.wmv *.flv *.mpg *.mpeg *.mp3 *.m4a *.wav *.ogg"
        yol = filedialog.askopenfilename(
            title=til_tizimi.asl(_("Video faylni tanlang")),
            filetypes=[(_("Video va audio"), f"{turlar} {turlar.upper()}"), (_("Hamma fayllar"), "*.*")])
        if not yol:
            return
        javob = messagebox.askyesnocancel(
            _("Nima kerak?"),
            _("Dublyaj ham tayyorlansinmi?\n\n"
              "Ha — dublyaj video + tarjima matni\n"
              "      (faqat ovozli fayl bo'lsa: tarjima ovozi)\n"
              "Yo'q — faqat tarjima matni (tezroq)"))
        if javob is None:
            return
        til = self.til.get()

        def tayyor(eid):
            fayl = javob and (self.b.tayyor_dublyaj(eid, til) or self.b.tayyor_audio(eid, til))
            self._natijani_och(eid, Path(yol).name, (lambda: self._video_och(fayl)) if fayl else None)

        self._fonda(lambda: self.b.fayl_qosh(yol, til, dublyaj=javob), tayyor, nom=Path(yol).name)

    # ================= PDF =================
    def _pdf_tanla(self):
        yol = filedialog.askopenfilename(title=til_tizimi.asl(_("PDF kitobni tanlang")),
                                         filetypes=[(_("PDF fayllar"), "*.pdf"), (_("Hamma fayllar"), "*.*")])
        if yol:
            def tayyor(eid):
                self._royxatni_yangila()
                self.och(eid)
            self._fonda(lambda: self.b.pdf_qosh(yol), tayyor)

    def _sahifa_raqamidan(self, _hodisa=None):
        try:
            self._sahifaga_ot(int(self.sahifa_kirish.get()) - 1)
        except ValueError:
            self.sahifa_kirish.set(str(self.sahifa + 1))

    def _sahifaga_ot(self, raqam):
        element = self.b.kutubxona.top(self.joriy) if self.joriy else None
        if not element or element["tur"] != "pdf":
            return
        raqam = max(0, min(raqam, element["sahifalar_soni"] - 1))
        self.sahifa = raqam
        self.sahifa_kirish.set(str(raqam + 1))
        self.b.pdf_sahifa_belgila(self.joriy, raqam)

        eid, til = self.joriy, self.til.get()
        asl = self.b.pdf_asl(eid, raqam)
        self._yoz(self.pdf_asl, asl or _("(Bu sahifada matn topilmadi: bo'sh yoki rasm bo'lishi mumkin.)"))

        tayyor = self.b.pdf_tayyor_tarjima(eid, raqam, til)
        if tayyor is not None:
            self._yoz_tarjima(self.pdf_tarjima, tayyor)
            return
        if not asl.strip():
            self._yoz(self.pdf_tarjima, "")
            return
        self._yoz(self.pdf_tarjima, _("Tarjima tayyorlanmoqda..."))

        def korsat(matn):
            if self.joriy == eid and self.sahifa == raqam and self.til.get() == til:
                self._yoz_tarjima(self.pdf_tarjima, matn)

        def bekorda():
            if self.joriy == eid and self.sahifa == raqam and self.til.get() == til:
                self._yoz(self.pdf_tarjima, _("Tarjima bekor qilindi. Tarjima qilish uchun sahifani qayta oching."))

        if not self._fonda(lambda: self.b.pdf_tarjima(eid, raqam, til), korsat, bekorda):
            self._yoz(self.pdf_tarjima, _("Joriy ish tugagach, sahifani qayta oching."))

    def _sahifa_eshit(self):
        eid, raqam, til = self.joriy, self.sahifa, self.til.get()
        tayyor = self.b.pdf_tayyor_audio(eid, raqam, til)
        if tayyor:
            faylni_och(tayyor)
        else:
            self._fonda(lambda: self.b.pdf_audio(eid, raqam, til), faylni_och)


def main():
    jurnalni_sozla()
    try:                                   # Windows: oyna xira chiqmasligi uchun (yuqori DPI)
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except (ImportError, AttributeError, OSError):
        pass
    root = tk.Tk(className="AudioTarjimon")   # Linux: panelda to'g'ri ikonka chiqishi uchun
    Ilova(root)
    root.mainloop()


if __name__ == "__main__":
    main()
