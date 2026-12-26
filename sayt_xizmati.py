"""Istalgan veb-sahifani (masalan, ardupilot.org, learncpp.com) tanlangan tilda o'qish.

Qanday ishlaydi:
  1. yukla()   — sahifani yuklab oladi (yoki kompyuterga saqlangan .html faylni o'qiydi).
  2. ajrat()   — asosiy matnni topadi (menyu, reklama va izohlarsiz) va uni "skelet" ga aylantiradi:
                 faqat xavfsiz teglar qoladi, har bir matn bo'lagi alohida qator bo'ladi.
                 Dastur kodi tarjima qilinmaydi: gap ichidagi kod ZK0Z kabi belgi bilan almashtiriladi.
  3. sahifa()  — tarjima qatorlarini skeletga qo'yib, o'qish uchun qulay HTML yasaydi.

Sayt bizga sahifani bermasa (403, "robot emasligingizni tasdiqlang") — himoyasini aylanib o'tmaymiz.
Foydalanuvchi sahifani o'z brauzerida ochib, Ctrl+S bilan saqlaydi va shu faylni ilovaga beradi.
"""
import hashlib
import html
import json
import re
import secrets
import shutil
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin, urlsplit

import bekor
import til as til_tizimi
from til import _
from umumiy import VERSIYA

USUL = 3                  # ajrat() natijasi o'zgarsa oshiriladi: eski sahifalar o'zi qayta yuklanadi
ENG_KATTA = 12 * 1024 * 1024
ILOVA_NOMI = f"Mozilla/5.0 (compatible; AudioTarjimon/{VERSIYA}; +https://github.com/labtopG/AudioTarjimon)"

KERAKSIZ = ["script", "style", "noscript", "template", "svg", "form", "button", "input", "select", "textarea",
            "nav", "aside", "footer", "object", "embed", "canvas", "link", "meta", "dialog"]
KERAKSIZ_JOY = ("#comments, #respond, .comments-area, .comment-respond, .wpdiscuz_wrapper, #wpdcom, .headerlink, "
                ".rst-breadcrumbs-aside, .wy-breadcrumbs, .rst-footer-buttons, .sharedaddy, .social-share, .adsbygoogle, "
                ".ad, .ads, .advertisement, .cookie-banner, .mw-editsection, .navbox, .toc-toggle, .breadcrumb, .breadcrumbs, "
                "[role=navigation], [role=search], [role=banner], [aria-hidden=true], [hidden], .screen-reader-text, .sr-only")
ASOSIY = ("[itemprop=articleBody]", ".entry-content", ".post-content", ".article-content", ".article-body",
          "#mw-content-text", ".markdown-body", "article", "[role=main]", "main", ".document", "#content", ".content")
ANIQ_JOYLAR = {"[itemprop=articleBody]", ".entry-content", "#mw-content-text", ".markdown-body", "[role=main]", "main"}
BLOKLAR = {"address", "article", "blockquote", "body", "center", "dd", "details", "div", "dl", "dt", "fieldset", "figcaption",
           "figure", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "iframe", "li", "main", "ol", "p", "pre", "section",
           "summary", "table", "tbody", "td", "tfoot", "th", "thead", "tr", "ul"}
QOLADI = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "ul", "ol", "li", "dl", "dt", "dd", "table", "thead", "tbody", "tfoot", "tr",
          "td", "th", "figure", "figcaption", "blockquote", "details", "summary"}
KODLAR = {"code", "kbd", "samp", "var", "tt"}
_BELGI = re.compile(r"[ZЗ]\s?[KК]\s?(\d+)\s?[ZЗ]", re.IGNORECASE)
# Matn ichidagi parametr va funksiya nomlari ham kod: LOIT_SPEED, std::cout, main(), --verbose
_NOM = re.compile(r"(?<![\w/.@-])(?:[A-Za-z]\w*(?:::\w+)+(?:\(\))?|[A-Za-z]\w*_\w+(?:\(\))?|[A-Za-z]\w*\(\)|--[a-z][\w-]+)(?![\w/@])")
_HARF = re.compile(r"[^\W\d_]{2}")
_e = html.escape


# ---------- Manzil va yuklash ----------
def manzil(havola):
    """Foydalanuvchi yozgan havolani to'liq manzilga aylantiradi ("ardupilot.org" -> "https://ardupilot.org")."""
    havola = havola.strip().strip("<>\"'")
    if havola and "://" not in havola:
        havola = "https://" + havola
    qism = urlsplit(havola)
    if qism.scheme not in ("http", "https") or not qism.hostname or ("." not in qism.hostname and qism.hostname != "localhost"):
        raise RuntimeError(_("Bu sayt havolasiga o'xshamaydi. Masalan: ardupilot.org"))
    return urldefrag(havola)[0]


def sahifa_id(url):
    q = urlsplit(url)
    return "s_" + hashlib.sha1(f"{(q.hostname or '').removeprefix('www.')}{q.path.rstrip('/')}?{q.query}".encode()).hexdigest()[:12]


def bosh_sahifa(url):
    q = urlsplit(url)
    return f"{q.scheme}://{q.netloc}/"


def yukla(url):
    """(html baytlari, oxirgi manzil, kodlash) qaytaradi."""
    import requests
    try:
        with requests.get(url, timeout=(15, 40), stream=True, headers={
                "User-Agent": ILOVA_NOMI, "Accept": "text/html,application/xhtml+xml", "Accept-Language": "en,ar;q=0.8"}) as j:
            if j.status_code in (401, 402, 403, 429, 503):
                raise RuntimeError(_("Bu sayt ilovaga sahifani bermadi ({kod}). Sahifani brauzeringizda oching, Ctrl+S bilan "
                                     "saqlang va \"Saqlangan sahifa\" tugmasi orqali shu faylni tanlang.", kod=j.status_code))
            if j.status_code == 404:
                raise RuntimeError(_("Bunday sahifa topilmadi. Havolani tekshiring."))
            j.raise_for_status()
            tur = j.headers.get("Content-Type", "").lower()
            if "pdf" in tur:
                raise RuntimeError(_("Bu havola PDF fayl. Uni yuklab oling va \"PDF kitob\" tugmasi bilan qo'shing."))
            if tur and "html" not in tur and "xml" not in tur:
                raise RuntimeError(_("Bu havolada o'qiladigan sahifa yo'q."))
            baytlar = bytearray()
            for bolak in j.iter_content(1 << 16):
                bekor.tekshir()
                baytlar += bolak
                if len(baytlar) > ENG_KATTA:
                    raise RuntimeError(_("Sahifa juda katta."))
            m = re.search(r"charset=[\"']?([\w-]+)", tur)
            return bytes(baytlar), j.url, m.group(1) if m else None
    except requests.RequestException as xato:
        raise RuntimeError(_("Saytga ulanib bo'lmadi. Havola va internetni tekshiring.")) from xato


def fayldan(yol):
    """Brauzerdan saqlangan sahifa: (baytlar, asl manzil yoki "")."""
    baytlar = Path(yol).read_bytes()
    bosh = baytlar[:200_000].decode("utf-8", "ignore")
    for naqsh in (r"saved from url=\(\d+\)(\S+)", r"<link[^>]+rel=[\"']?canonical[\"']?[^>]+href=[\"']?([^\"'\s>]+)",
                  r"<link[^>]+href=[\"']?([^\"'\s>]+)[\"']?[^>]+rel=[\"']?canonical",
                  r"<meta[^>]+property=[\"']?og:url[\"']?[^>]+content=[\"']?([^\"'\s>]+)"):
        m = re.search(naqsh, bosh, re.IGNORECASE)
        if m and m.group(1).startswith("http"):
            return baytlar, html.unescape(m.group(1))
    return baytlar, ""


# ---------- Asosiy matnni ajratish ----------
def _asosiy_qism(sahifa):
    butun = len(sahifa.get_text(" ", strip=True))
    for tanlov in ASOSIY:
        nomzodlar = sahifa.select(tanlov)
        if nomzodlar:
            eng = max(nomzodlar, key=lambda t: len(t.get_text(" ", strip=True)))
            uzunlik = len(eng.get_text(" ", strip=True))
            aniq = tanlov in ANIQ_JOYLAR                   # bular doim asosiy matn — sahifa qisqa bo'lsa ham
            if uzunlik >= (60 if aniq else 200) and (aniq or uzunlik >= butun * 0.25):
                return eng
    return sahifa.body or sahifa


class _Skelet:
    """Sahifa bo'laklarini xavfsiz HTML'ga aylantiradi: atributlar va notanish teglar o'tkazilmaydi."""

    def __init__(self, asos, papka=None, fayl_papkasi=None):
        self.asos, self.papka, self.fayl_papkasi = asos, papka, fayl_papkasi
        self.qatorlar, self.kodlar = [], []
        self._blok = {}

    def blokmi(self, tugun):
        nom = getattr(tugun, "name", None)
        if nom is None:
            return False
        k = id(tugun)
        if k not in self._blok:
            self._blok[k] = nom in BLOKLAR or any(self.blokmi(b) for b in tugun.children)
        return self._blok[k]

    def havola(self, tugun):
        h = (tugun.get("href") or "").strip()
        if not h or h.startswith("#"):
            return None
        toliq = urljoin(self.asos, h)
        if not toliq.startswith(("http://", "https://")) or (self.asos and urldefrag(toliq)[0] == urldefrag(self.asos)[0]):
            return None
        return toliq

    def rasm(self, tugun):
        manba = tugun.get("data-src") or tugun.get("data-lazy-src") or tugun.get("data-original") or tugun.get("src") or ""
        if (not manba or manba.startswith("data:")) and tugun.get("srcset"):
            manba = tugun["srcset"].split(",")[0].split()[0]
        if not manba or manba.startswith("data:"):
            return ""
        if self.fayl_papkasi and "://" not in manba and not manba.startswith("//"):      # saqlangan sahifa yonidagi rasm
            fayl = (self.fayl_papkasi / unquote(manba.split("?")[0])).resolve()
            if fayl.is_file() and self.fayl_papkasi.resolve() in fayl.parents \
                    and fayl.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".bmp"):
                nom = hashlib.sha1(str(fayl).encode()).hexdigest()[:10] + fayl.suffix.lower()
                (self.papka / "rasm").mkdir(parents=True, exist_ok=True)
                shutil.copyfile(fayl, self.papka / "rasm" / nom)
                return f'<img src="rasm/{nom}" alt="{_e(tugun.get("alt") or "")}" loading="lazy">'
        toliq = urljoin(self.asos, manba)
        if not toliq.startswith(("http://", "https://")):
            return ""
        kichik = ' class="kichik"' if re.fullmatch(r"\d{1,2}(px)?", str(tugun.get("width") or "")) else ""
        return f'<img src="{_e(toliq)}" alt="{_e(tugun.get("alt") or "")}" loading="lazy"{kichik}>'

    def _ichki(self, tugunlar, kodlar, havolalar, rasmlar):
        """Gap ichidagi tugunlar -> oddiy matn; kod o'rniga belgi, havola va rasmlar alohida yig'iladi."""
        qismlar = []
        for t in tugunlar:
            nom = getattr(t, "name", None)
            if nom is None:
                if type(t).__name__ == "NavigableString":
                    def nomi(m):
                        kodlar.append(m.group(0))
                        return f"ZK{len(kodlar) - 1}Z"
                    # HTML kodidagi qator ko'chirish — oddiy bo'shliq; yangi qatorni faqat <br> bildiradi
                    qismlar.append(_NOM.sub(nomi, re.sub(r"\s+", " ", str(t))))
            elif nom in KODLAR:
                kod = " ".join(t.get_text().split())
                if kod:
                    kodlar.append(kod)
                    qismlar.append(f"ZK{len(kodlar) - 1}Z")
            elif nom == "img":
                rasmlar.append(self.rasm(t))
            elif nom in ("br", "wbr"):
                qismlar.append("\n" if nom == "br" else "")
            else:
                ichi = self._ichki(t.children, kodlar, havolalar, rasmlar)
                if nom == "a" and ichi.strip():
                    h = self.havola(t)
                    if h:
                        havolalar.append((h, " ".join(ichi.split())))
                qismlar.append(ichi)
        return "".join(qismlar)

    def gap(self, tugunlar):
        """Bitta matn bo'lagi (abzas, sarlavha, katak ichi) -> skelet."""
        kodlar, havolalar, rasmlar = [], [], []
        matn = self._ichki(tugunlar, kodlar, havolalar, rasmlar)
        chiqish, matnli = "".join(rasmlar), False
        for qator in matn.split("\n"):
            qator = " ".join(qator.split())
            if not qator:
                continue
            ichida = [(h, m) for h, m in havolalar if m and m in qator]
            butun = next((h for h, m in ichida if len(m) >= len(qator) * 0.8), None)
            asl = _tikla(qator, kodlar)
            if _HARF.search(_BELGI.sub("", qator)):
                self.qatorlar.append(qator)
                self.kodlar.append(kodlar)
                ichi = f"\x00{len(self.qatorlar) - 1}\x00"
            else:
                ichi = asl                                       # faqat kod, raqam yoki belgi
            if butun:
                ichi = f'<a href="{_e(butun)}">{ichi}</a>'
            elif ichida:
                ichi += '<span class="havolalar">' + " ".join(
                    f'<a href="{_e(h)}" dir="ltr">{_tikla(m, kodlar)}</a>' for h, m in dict(ichida).items()) + "</span>"
            chiqish += ("<br>" if matnli else "") + ichi
            matnli = True
        return chiqish

    def blok(self, tugun):
        chiqish, joriy = [], []

        def yakunla():
            if joriy:
                gap = self.gap(joriy)
                if gap.strip():
                    chiqish.append(gap if tugun.name in QOLADI - {"ul", "ol", "table", "tr", "blockquote", "figure", "li", "td", "dd"}
                                   or (tugun.name in ("li", "td", "th", "dd") and not chiqish) else f"<p>{gap}</p>")
                joriy.clear()
        for t in tugun.children:
            if not self.blokmi(t):
                joriy.append(t)
                continue
            yakunla()
            chiqish.append(self._element(t))
        yakunla()
        return "".join(chiqish)

    def _element(self, t):
        if t.name == "pre":
            kod = t.get_text().strip("\n")
            return f'<pre dir="ltr"><code>{_e(kod)}</code></pre>' if kod.strip() else ""
        if t.name == "table" and t.select("pre"):                # raqamlangan kod jadvali — faqat kodning o'zi
            return self._element(t.select("pre")[-1])
        if t.name == "hr":
            return "<hr>"
        if t.name == "iframe":
            m = re.search(r"youtube(?:-nocookie)?\.com/embed/([\w-]{11})", t.get("src") or t.get("data-src") or "")
            u = f"https://www.youtube.com/watch?v={m.group(1)}" if m else ""
            return f'<p><a class="tashqi" href="{u}">▶ {u}</a></p>' if m else ""
        ichi = self.blok(t)
        if not ichi.strip():
            return "<td></td>" if t.name in ("td", "th") else ""
        if t.name not in QOLADI:
            return ichi
        atribut = "".join(f' {a}="{int(t[a])}"' for a in ("colspan", "rowspan") if str(t.get(a) or "").isdigit())
        if t.name == "table":
            return f'<div class="jadval"><table>{ichi}</table></div>'
        return f"<{t.name}{atribut}>{ichi}</{t.name}>"


def _tikla(matn, kodlar):
    """ZK0Z kabi belgilar o'rniga kodning o'zini qo'yadi (natija — xavfsiz HTML)."""
    def almashtir(m):
        n = int(m.group(1))
        return f'<code dir="ltr">{_e(kodlar[n])}</code>' if n < len(kodlar) else ""
    return _BELGI.sub(almashtir, _e(matn, quote=False))


def _tarjimani_tikla(tarjima, asl, kodlar):
    """Tarjimon biror belgini yo'qotgan bo'lsa ham kod yo'qolmaydi: gap oxiriga qo'shib qo'yamiz."""
    kerak = [int(n) for n in _BELGI.findall(asl)]
    bor = {int(n) for n in _BELGI.findall(tarjima)}
    yoqolgan = [f"ZK{n}Z" for n in dict.fromkeys(kerak) if n not in bor]
    return _tikla(tarjima + (" (" + ", ".join(yoqolgan) + ")" if yoqolgan else ""), kodlar)


def oddiy_matn(qator, kodlar):
    """Belgilarsiz oddiy matn (ilova oynasi va ovoz uchun)."""
    return _BELGI.sub(lambda m: kodlar[int(m.group(1))] if int(m.group(1)) < len(kodlar) else "", qator)


# ---------- Boblar menyusi ----------
MENYU_JOYLARI = (".wy-menu-vertical, .sphinxsidebar, .bd-sidebar-primary, .sidebar-tree, .md-nav--primary, .theme-doc-sidebar-menu, "
                 ".sidebar, #sidebar, .VPSidebar, #top-menu, #cssmenu, .navbar, .main-menu, .book-menu, .summary, .toc, .chapter, aside, nav, [role=navigation]")
ANIQ_MENYU = re.compile(r"wy-menu-vertical|sphinxsidebar|bd-sidebar-primary|sidebar-tree|md-nav--primary|theme-doc-sidebar-menu|VPSidebar|book-menu")
TEPA_MENYU = re.compile(r"\b(top|header|footer|foot|breadcrumb|lang|social|pagination)", re.IGNORECASE)


def host(url):
    return (urlsplit(url).hostname or "").removeprefix("www.")


def _havolalar_royxati(joy, asos, url, faqat_royxatda=False):
    """Element ichidagi shu saytning sahifalariga havolalar: [{"d": chuqurlik, "m": matn, "h": manzil yoki None}].
    "h": None — bob sarlavhasi. Bir xil sahifa bir marta olinadi."""
    biz, royxat, bor, kutilgan = host(url), [], set(), None
    for t in joy.find_all(True):
        sinf = " ".join(t.get("class") or [])
        if t.name in ("h1", "h2", "h3", "h4", "h5", "h6") or (t.name != "a" and re.search(r"caption|header-title|chapter-title", sinf)):
            matn = " ".join(t.get_text(" ").split())
            if matn and len(matn) < 120 and not t.find("a", href=re.compile(r"^[^#]")):
                kutilgan = matn                                 # ostida havola bo'lsagina qo'shiladi
            continue
        if t.name != "a" or t.get("href") is None:
            continue
        if faqat_royxatda and t.find_parent("li") is None:      # menyu ostidagi reklama va xayriya havolalari
            continue
        matn = " ".join(" ".join(x for x in t.strings if x.parent.name not in ("button", "script", "style")).split())
        h = t["href"].strip()
        joriy = h in ("", "#") and "current" in f"{sinf} {' '.join(t.parent.get('class') or [])}"
        toliq = url if joriy else urldefrag(urljoin(asos, h))[0]
        if not matn or len(matn) > 160 or (h.startswith("#") and not joriy) or host(toliq) != biz or not toliq.startswith("http") \
                or ("#" in h and not joriy and sahifa_id(toliq) in bor) \
                or re.search(r"\.(pdf|zip|png|jpe?g|gif|svg|xml)$", urlsplit(toliq).path, re.IGNORECASE):
            continue
        k = sahifa_id(toliq)
        if k in bor:
            continue
        bor.add(k)
        if kutilgan:
            royxat.append({"d": 0, "m": kutilgan, "h": None})
            kutilgan = None
        chuqurlik = 0
        for ota in t.parents:
            if ota is joy:
                break
            chuqurlik += ota.name in ("ul", "ol")
        royxat.append({"d": max(0, chuqurlik - (joy.name not in ("ul", "ol"))), "m": matn, "h": toliq})
    return royxat[:1500]


def boblar_menyusi(sahifa, asos, url):
    """Saytning yon tomonidagi boblar menyusini topadi: (royxat, aniqmi, zaxira) — topilmasa ([], False, ...).
    zaxira — saytning umumiy (odatda tepadagi) menyusi: boblar menyusi yo'q sahifalarda shu ko'rsatiladi."""
    eng, eng_ball, eng_aniq, zaxira = [], 0, False, []
    men = sahifa_id(url)
    for joy in sahifa.select(MENYU_JOYLARI):
        belgi = f"{joy.get('id') or ''} {' '.join(joy.get('class') or [])}"
        aniq = bool(ANIQ_MENYU.search(belgi))
        if not aniq and joy.find_parent("footer") is None and not re.search(r"foot|breadcrumb|lang|social|pagination", belgi, re.I):
            umumiy = _havolalar_royxati(joy, asos, url)
            if len(umumiy) > len(zaxira):
                zaxira = umumiy
        if not aniq and (TEPA_MENYU.search(belgi) or joy.find_parent(["header", "footer"])):
            continue
        royxat = _havolalar_royxati(joy, asos, url, faqat_royxatda=len(joy.select("li a")) >= 3)
        soni = sum(1 for b in royxat if b["h"])
        menda = any(b["h"] and sahifa_id(b["h"]) == men for b in royxat)
        if soni < (3 if aniq else 8) or not (aniq or menda):
            continue
        ball = min(soni, 300) + 500 * aniq + 100 * menda
        if ball > eng_ball:
            eng, eng_ball, eng_aniq = royxat, ball, aniq
    return eng, eng_aniq, zaxira if len(zaxira) >= 4 else []


def _yaqini(menyu, men, chegara=700):
    """Juda uzun menyudan joriy sahifa atrofini qoldiradi."""
    if len(menyu) <= chegara:
        return menyu
    joy = next((i for i, b in enumerate(menyu) if b["h"] and sahifa_id(b["h"]) == men), 0)
    bosh = max(0, min(joy - chegara // 2, len(menyu) - chegara))
    return menyu[bosh:bosh + chegara]


def _menyu_html(menyu, men, nomlar):
    """Ro'yxat -> ichma-ich ochiladigan boblar. Joriy sahifa turgan bob ochiq bo'ladi."""
    def daraxt(i, d):
        chiqish, ochiq = [], False
        while i < len(menyu) and menyu[i]["d"] >= d:
            b = menyu[i]
            matn = _e(nomlar.get(b["m"], b["m"]))
            if b["h"] is None:
                chiqish.append(f'<div class="bob" dir="auto">{matn}</div>')
                i += 1
                continue
            joriy = sahifa_id(b["h"]) == men
            havola = f'<a href="{_e(b["h"])}" title="{_e(b["m"])}" dir="auto"{" class=joriy" if joriy else ""}>{matn}</a>'
            i += 1
            if i < len(menyu) and menyu[i]["d"] > b["d"] and menyu[i]["h"]:
                ichi, i, ichida = daraxt(i, b["d"] + 1)
                chiqish.append(f'<details{" open" if ichida or joriy else ""}><summary>{havola}</summary><div class="ich">{ichi}</div></details>')
                joriy = joriy or ichida
            else:
                chiqish.append(havola)
            ochiq = ochiq or joriy
        return "".join(chiqish), i, ochiq
    return daraxt(0, 0)[0]


def ajrat(baytlar, url, kodlash=None, papka=None, fayl_papkasi=None):
    """HTML -> {"url", "sarlavha", "til", "skelet", "qatorlar", "kodlar", "oldingi", "keyingi"}."""
    from bs4 import BeautifulSoup
    import arab_matn
    sahifa = BeautifulSoup(baytlar, "html.parser", from_encoding=kodlash)
    asos_tegi = sahifa.find("base", href=True)
    asos = urljoin(url, asos_tegi["href"]) if asos_tegi and url else url
    sk = _Skelet(asos, papka, fayl_papkasi)

    def yonidagi(rel, naqsh):
        for t in sahifa.find_all(["link", "a"], href=True):
            if rel in (t.get("rel") or []):
                return sk.havola(t)
        for t in sahifa.find_all("a", href=True):
            if re.match(naqsh, " ".join(t.get_text(" ").split()), re.IGNORECASE):
                return sk.havola(t)
        return None
    oldingi, keyingi = yonidagi("prev", r"(prev(ious)?|السابق)\b"), yonidagi("next", r"(next|التالي)\b")
    sarlavha = " ".join((sahifa.title.get_text() if sahifa.title else "").split())
    sayt_tili = ((sahifa.html.get("lang") if sahifa.html else "") or "")[:2].lower()

    menyu, ishonchli, zaxira = boblar_menyusi(sahifa, asos, url)
    for t in sahifa.find_all(KERAKSIZ) + sahifa.select(KERAKSIZ_JOY):
        if not t.decomposed:
            t.decompose()
    asosiy = _asosiy_qism(sahifa)
    h1 = sahifa.find("h1")
    skelet = sk.blok(asosiy)
    if h1 is not None:
        sarlavha = " ".join(h1.get_text(" ").split()) or sarlavha
        if h1 not in asosiy.find_all("h1"):                       # sarlavha asosiy qismdan tashqarida turgan bo'lsa
            sk2 = sk.gap(h1.children)
            skelet = f"<h1>{sk2}</h1>" + skelet
    if len(sk.qatorlar) < 1 or sum(map(len, sk.qatorlar)) < 40:
        raise RuntimeError(_("Bu sahifada o'qiladigan matn topilmadi. Sahifani brauzeringizda oching, Ctrl+S bilan saqlang va "
                             "\"Saqlangan sahifa\" tugmasi orqali shu faylni tanlang."))
    butun = " ".join(sk.qatorlar)
    til = "ar" if arab_matn.arabchami(butun) else "en" if sayt_tili in ("", "en") else sayt_tili
    return {"url": url, "sarlavha": sarlavha or url, "til": til, "skelet": skelet, "qatorlar": sk.qatorlar,
            "kodlar": sk.kodlar, "oldingi": oldingi, "keyingi": keyingi,
            "menyu": menyu, "menyu_ishonchli": ishonchli, "zaxira": zaxira, "royxat": _havolalar_royxati(asosiy, asos, url), "usul": USUL}


# ---------- O'qish sahifasi ----------
def sahifa(d, eid, tarjima, til, tillar, saqlangan, menyu=(), nomlar=None):
    """O'qish uchun HTML. tarjima — d["qatorlar"] bilan bir xil sondagi qatorlar."""
    def joyla(m):
        i = int(m.group(1))
        return (f'<span class="t">{_tarjimani_tikla(tarjima[i], d["qatorlar"][i], d["kodlar"][i])}</span>'
                f'<span class="asl" dir="auto">{_tikla(d["qatorlar"][i], d["kodlar"][i])}</span>')
    tana = re.sub("\x00(\\d+)\x00", joyla, d["skelet"])
    M = {k: til_tizimi.asl(v) for k, v in {
        "asl": _("Asl matnni ko'rsatish"), "oldingi": _("Oldingi sahifa"), "keyingi": _("Keyingi sahifa"),
        "manba": _("Asl sahifa"), "saqla": _("Kutubxonaga qo'shish"), "saqlandi": _("✓ Kutubxonada"),
        "ochilmoqda": _("Sahifa tarjima qilinmoqda..."), "yopiq": _("Audio Tarjimon yopilgan. Ilovani oching va sahifani "
                                                                   "kutubxonadan qayta oching."),
        "bekor": _("Yopish"), "boblar": _("Boblar"), "qidir": _("Boblardan qidirish")}.items()}
    nomlar = nomlar or {}
    men = sahifa_id(d["url"]) if d["url"] else ""
    sahifalar = [b for b in menyu if b["h"]]
    joy = next((i for i, b in enumerate(sahifalar) if sahifa_id(b["h"]) == men), None)
    yonlar = {}                                  # sayt aytgan oldingi/keyingi, bo'lmasa — menyudagi tartib bo'yicha
    for k, siljish in (("oldingi", -1), ("keyingi", 1)):
        h = d.get(k)
        if not h and joy is not None and 0 <= joy + siljish < len(sahifalar):
            h = sahifalar[joy + siljish]["h"]
        if h:
            nom = next((nomlar.get(b["m"], b["m"]) for b in sahifalar if sahifa_id(b["h"]) == sahifa_id(h)), "")
            yonlar[k] = (h, nom)
    tepa = "".join(f'<a class="yon" href="{_e(yonlar[k][0])}" title="{_e(yonlar[k][1] or M[k])}">{matn}</a>' for k, matn in
                   (("oldingi", f"← {_e(M['oldingi'])}"), ("keyingi", f"{_e(M['keyingi'])} →")) if k in yonlar)
    menyu_html = _menyu_html(_yaqini(list(menyu), men), men, nomlar) if menyu else ""
    sirli = secrets.token_urlsafe(12)
    yon = "".join(f'<a class="yon {k}" href="{_e(yonlar[k][0])}"><small>{_e(M[k])}</small><b dir="auto">{_e(yonlar[k][1])}</b></a>'
                  for k in ("oldingi", "keyingi") if k in yonlar)
    malumot = json.dumps({"url": d["url"], "eid": eid, "til": til, "t": M}, ensure_ascii=False).replace("</", "<\\/")
    ruxsat = ("default-src 'none'; img-src http: https: 'self'; style-src 'unsafe-inline'; connect-src 'self'; "
              f"base-uri 'none'; form-action 'none'; script-src 'nonce-{sirli}'")
    return (SAHIFA.replace("__RUXSAT__", ruxsat).replace("__SIRLI__", sirli)
            .replace("__LANG__", til).replace("__DIR__", "rtl" if til == "ar" else "ltr")
            .replace("__TILLAR__", "".join(f'<button data-til="{k}"{" class=tanlangan" if k == til else ""}>{_e(n)}</button>'
                                           for k, n in tillar.items()))
            .replace("__ASL__", _e(M["asl"])).replace("__BEKOR__", _e(M["bekor"]))
            .replace("__SAQLA__", _e(M["saqlandi"] if saqlangan else M["saqla"])).replace("__BOR__", " disabled" if saqlangan else "")
            .replace("__MANBA__", f'<a class="tashqi" href="{_e(d["url"])}">{_e(M["manba"])} ↗</a>' if d["url"] else "")
            .replace("__YON__", yon).replace("__TEPA__", tepa)
            .replace("__MTUGMA__", f'<button id="mtugma">☰ {_e(M["boblar"])}</button>' if menyu_html else "")
            .replace("__MENYU__", f'<aside id="menyu"><input id="mqidir" type="search" placeholder="{_e(M["qidir"])}">'
                                  f'<nav>{menyu_html}</nav></aside>' if menyu_html else "").replace("__SARLAVHA__", _e(d["sarlavha"]))
            .replace("__MALUMOT__", malumot).replace("__TANA__", tana))


SAHIFA = r"""<!DOCTYPE html>
<html lang="__LANG__"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="__RUXSAT__">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer">
<title>__SARLAVHA__</title>
<style>
  :root { --fon:#f6eedb; --matn:#3b2f22; --xira:#7d6d58; --urgu:#0a58a8; --kod:#ece0c4; --chiziq:#dccfae; }
  :root[data-rang=oq] { --fon:#fff; --matn:#1c1c1c; --xira:#666; --urgu:#0a5ec0; --kod:#f3f4f6; --chiziq:#dfe2e6; }
  :root[data-rang=tun] { --fon:#17181b; --matn:#d9d6cf; --xira:#9a978f; --urgu:#79b8ff; --kod:#24262b; --chiziq:#34373d; }
  body { margin:0; background:var(--fon); color:var(--matn); font: var(--h, 19px)/1.7 "Noto Sans", Ubuntu, "Segoe UI", system-ui, sans-serif; }
  .panel { position:sticky; top:0; z-index:5; display:flex; flex-wrap:wrap; gap:6px 14px; align-items:center; padding:8px 18px;
           background:var(--fon); border-bottom:1px solid var(--chiziq); font-size:15px; }
  .panel button { font:inherit; color:var(--matn); background:var(--kod); border:1px solid var(--chiziq); border-radius:7px; padding:4px 11px; cursor:pointer; }
  .panel button.tanlangan { background:#0a58a8; border-color:#0a58a8; color:#fff; } .panel button:disabled { opacity:.65; cursor:default; }
  .guruh { display:flex; gap:4px; } .ong { margin-inline-start:auto; }
  .ikki { display:flex; align-items:flex-start; }
  main { flex:1; min-width:0; max-width:46em; margin:0 auto; padding:22px 24px 70px; overflow-wrap:break-word; }
  #menyu { flex:none; width:310px; box-sizing:border-box; position:sticky; top:var(--p,50px); height:calc(100vh - var(--p,50px)); overflow-y:auto;
           padding:12px 10px 40px; border-inline-end:1px solid var(--chiziq); font-size:15px; line-height:1.4; background:var(--fon); }
  .menyusiz #menyu { display:none; }
  #mqidir { width:100%; box-sizing:border-box; font:inherit; color:var(--matn); background:var(--kod); border:1px solid var(--chiziq); border-radius:7px; padding:6px 10px; margin-bottom:8px; }
  #menyu a { display:block; padding:5px 10px; border-radius:6px; color:var(--matn); text-decoration:none; } #menyu a:hover { background:var(--kod); }
  #menyu a.joriy { background:#0a58a8; color:#fff; } #menyu .bob { font-weight:700; margin:16px 10px 5px; color:var(--xira); }
  #menyu .ich { margin-inline-start:18px; } #menyu summary { display:flex; align-items:center; cursor:pointer; list-style:none; }
  #menyu summary::-webkit-details-marker { display:none; } #menyu summary::before { content:"▸"; width:14px; flex:none; text-align:center; color:var(--xira); }
  [dir=rtl] #menyu summary::before { content:"◂"; } #menyu details[open] > summary::before { content:"▾"; } #menyu summary a { flex:1; min-width:0; }
  #menyu nav > a, #menyu .ich > a { margin-inline-start:14px; } #menyu .yoq { display:none; }
  .panel .yon { text-decoration:none; padding:4px 11px; border:1px solid var(--chiziq); border-radius:7px; background:var(--kod); }
  @media (max-width:900px) { #menyu { position:fixed; z-index:4; inset-inline-start:0; box-shadow:0 0 24px rgba(0,0,0,.35); } }
  h1 { font-size:1.75em; line-height:1.3; } h2 { font-size:1.4em; margin-top:1.7em; } h3 { font-size:1.18em; margin-top:1.5em; }
  a { color:var(--urgu); } img { max-width:100%; height:auto; border-radius:6px; display:block; margin:14px auto; background:#fff; }
  img.kichik { display:inline-block; margin:0 4px; background:none; vertical-align:middle; }
  pre { direction:ltr; text-align:left; background:var(--kod); border:1px solid var(--chiziq); border-radius:8px; padding:14px 16px; overflow-x:auto; font-size:.84em; line-height:1.5; }
  code { font-family:"JetBrains Mono", "Ubuntu Mono", Consolas, monospace; } :not(pre) > code { background:var(--kod); border-radius:4px; padding:1px 5px; font-size:.92em; unicode-bidi:isolate; }
  .jadval { overflow-x:auto; } table { border-collapse:collapse; } td, th { border:1px solid var(--chiziq); padding:6px 10px; text-align:start; vertical-align:top; }
  blockquote { margin-inline:0; padding-inline-start:16px; border-inline-start:4px solid var(--chiziq); color:var(--xira); }
  li { margin:5px 0; } span > .t { display:inline; }
  .havolalar { display:block; font-size:.8em; line-height:1.6; } .havolalar a { margin-inline-end:14px; } .havolalar a::before { content:"↳ "; }
  .asl { display:none; } .aslbor .asl { display:block; color:var(--xira); font-size:.86em; line-height:1.5; font-weight:normal; }
  .yonlar { display:flex; justify-content:space-between; gap:12px; margin-top:44px; padding-top:18px; border-top:1px solid var(--chiziq); }
  .yonlar a { flex:0 1 48%; border:1px solid var(--chiziq); border-radius:10px; padding:10px 16px; text-decoration:none; background:var(--kod); } .yonlar small { display:block; color:var(--xira); }
  .yonlar .keyingi { text-align:end; margin-inline-start:auto; } .yonlar .oldingi small::before { content:"← "; } .yonlar .keyingi small::after { content:" →"; }
  #parda { position:fixed; inset:0; z-index:9; display:none; align-items:center; justify-content:center; background:rgba(0,0,0,.45); }
  #parda.bor { display:flex; } #parda > div { background:var(--fon); border-radius:12px; padding:24px 28px; max-width:30em; text-align:center; }
  #parda button { font:inherit; margin-top:12px; padding:5px 16px; }
</style></head>
<body>
<div class="panel">
  __MTUGMA__<div class="guruh tepa">__TEPA__</div>
  <div class="guruh" id="tillar">__TILLAR__</div>
  <label><input type="checkbox" id="aslkor"> __ASL__</label>
  <div class="guruh"><button id="kichik">A−</button><button id="katta">A+</button></div>
  <div class="guruh"><button data-rang="sariq" title="1">☕</button><button data-rang="oq" title="2">☀</button><button data-rang="tun" title="3">☾</button></div>
  <button id="saqla" class="ong"__BOR__>__SAQLA__</button> __MANBA__
</div>
<div class="ikki" dir="__DIR__">__MENYU__<main dir="__DIR__">__TANA__<div class="yonlar">__YON__</div></main></div>
<div id="parda"><div><div id="xabar" dir="auto"></div><button id="yop">__BEKOR__</button></div></div>
<script nonce="__SIRLI__">
const M = __MALUMOT__, el = (i) => document.getElementById(i), ildiz = document.documentElement;
const ol = (k, d) => { try { return localStorage.getItem(k) || d; } catch (e) { return d; } };
const yoz = (k, q) => { try { localStorage.setItem(k, q); } catch (e) {} };
let harf = +ol("harf", 19), navbat = 0;
const ornat = () => { ildiz.style.setProperty("--h", harf + "px"); };
ildiz.dataset.rang = ol("rang", "sariq"); ornat();
el("katta").onclick = () => { harf = Math.min(34, harf + 2); yoz("harf", harf); ornat(); };
el("kichik").onclick = () => { harf = Math.max(13, harf - 2); yoz("harf", harf); ornat(); };
document.querySelectorAll("[data-rang]").forEach((b) => { if (b !== ildiz) b.onclick = () => { ildiz.dataset.rang = b.dataset.rang; yoz("rang", b.dataset.rang); }; });
const aslKor = () => document.body.classList.toggle("aslbor", el("aslkor").checked);
el("aslkor").checked = ol("asl", "") === "1"; aslKor();
el("aslkor").onchange = () => { yoz("asl", el("aslkor").checked ? "1" : ""); aslKor(); };

const panel = document.querySelector(".panel"), olchov = () => ildiz.style.setProperty("--p", panel.offsetHeight + "px");
olchov(); new ResizeObserver(olchov).observe(panel);
if (el("menyu")) {
  const tor = matchMedia("(max-width:900px)").matches, m = (yoq) => document.body.classList.toggle("menyusiz", yoq);
  m(tor || ol("menyu", "1") === "0");
  const joriy = document.querySelector("#menyu a.joriy");
  const korsat = () => { if (joriy) el("menyu").scrollTop = joriy.getBoundingClientRect().top - el("menyu").getBoundingClientRect().top + el("menyu").scrollTop - innerHeight / 3; };
  korsat();
  el("mtugma").onclick = () => { const yoq = !document.body.classList.contains("menyusiz"); m(yoq); if (!tor) yoz("menyu", yoq ? "0" : "1"); korsat(); };
  const ochiq = [...document.querySelectorAll("#menyu details")].map((d) => [d, d.open]);
  el("mqidir").oninput = () => {
    const s = el("mqidir").value.trim().toLowerCase();
    document.querySelectorAll("#menyu nav a").forEach((a) => a.classList.toggle("yoq", !!s && !(a.textContent + " " + a.title).toLowerCase().includes(s)));
    document.querySelectorAll("#menyu .bob").forEach((b) => b.classList.toggle("yoq", !!s));
    ochiq.forEach(([d, o]) => { d.open = s ? true : o; d.classList.toggle("yoq", !!s && !d.querySelector("a:not(.yoq)")); });
  };
}

async function sora(url, til, amal) {        // faqat shu kompyuterdagi ilovaga so'rov
  const j = await fetch("/__sayt", { method: "POST", headers: { "Content-Type": "application/json", "X-Audio-Tarjimon": "1" },
                                     body: JSON.stringify({ url, eid: url ? "" : M.eid, til, amal }) });
  if (!j.ok) throw new Error(j.status);
  return j.json();
}
function parda(matn) { el("xabar").textContent = matn; el("parda").classList.add("bor"); }
el("yop").onclick = () => { navbat++; el("parda").classList.remove("bor"); };
async function och(url, til) {
  const men = ++navbat; let amal = "och"; parda(M.t.ochilmoqda);
  while (men === navbat) {
    let j;
    try { j = await sora(url, til, amal); } catch (e) { parda(M.t.yopiq); return; }
    if (men !== navbat) return;
    if (j.holat === "tayyor") { el("parda").classList.remove("bor"); location.href = j.manzil; return; }
    parda(j.xabar || M.t.ochilmoqda);
    if (j.holat === "xato") return;
    amal = "holat";
    await new Promise((r) => setTimeout(r, 700));
  }
}
document.querySelectorAll("#tillar button").forEach((b) => b.onclick = () => { if (b.dataset.til !== M.til) och("", b.dataset.til); });
const sayt = (u) => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch (e) { return ""; } };
document.addEventListener("click", (h) => {
  const a = h.target.closest("a[href]");
  if (!a || h.ctrlKey || h.metaKey || h.shiftKey || h.button) return;
  h.preventDefault();
  const fayl = /\.(pdf|zip|exe|png|jpe?g|gif|mp4|tar|gz|apj|hex|bin)(\?|$)/i.test(a.href);
  if (!a.classList.contains("tashqi") && !fayl && sayt(a.href) === sayt(M.url)) och(a.href, M.til);   // shu saytning boshqa sahifasi — tarjima bilan
  else window.open(a.href, "_blank", "noopener");
});
el("saqla").onclick = async () => { try { await sora("", M.til, "saqla"); el("saqla").textContent = M.t.saqlandi; el("saqla").disabled = true; } catch (e) { parda(M.t.yopiq); } };
</script></body></html>
"""
