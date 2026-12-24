"""YouTube videosini yuklamasdan, brauzerda tarjima ovozi bilan birga ko'rsatish.

Qanday ishlaydi:
  * Video YouTube'ning rasmiy o'rnatiladigan pleyerida (youtube-nocookie.com) o'ynaydi,
    uning o'z ovozi o'chirib qo'yiladi.
  * Yonida tarjima ovozi (sinxron_<til>.mp3) o'ynaydi. Sahifadagi kichik JavaScript har
    0.2 soniyada videoning vaqtini tekshirib, ovozni unga moslab turadi: pauza, oldinga /
    orqaga o'tkazish, tezlikni o'zgartirish — hammasida ovoz videodan qolmaydi.
  * Sahifa kompyuterning ichidagi kichik serverdan ochiladi (faqat 127.0.0.1, tashqaridan
    unga hech kim ulana olmaydi). YouTube pleyeri file:// manzilidan ochilgan sahifada ishlamaydi.
"""
import html
import json
import os
import re
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import til as til_tizimi
from til import _



class _Ishlovchi(SimpleHTTPRequestHandler):
    """Fayllarni beradi va Range so'rovlarini qo'llaydi (ovozni istalgan joyga o'tkazish uchun)."""

    def log_message(self, *args):          # terminalni so'rovlar bilan to'ldirmaslik uchun
        pass

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_head(self):
        oraliq = self.headers.get("Range")
        yol = self.translate_path(self.path)
        if not oraliq or not os.path.isfile(yol):
            return super().send_head()
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", oraliq.strip())
        hajm = os.path.getsize(yol)
        if not m or (m.group(1) == "" and m.group(2) == ""):
            return super().send_head()
        if m.group(1) == "":
            bosh, oxir = max(hajm - int(m.group(2)), 0), hajm - 1
        else:
            bosh = int(m.group(1))
            oxir = min(int(m.group(2)), hajm - 1) if m.group(2) else hajm - 1
        if bosh >= hajm or bosh > oxir:
            self.send_error(416)
            return None
        f = open(yol, "rb")
        f.seek(bosh)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(yol))
        self.send_header("Content-Range", f"bytes {bosh}-{oxir}/{hajm}")
        self.send_header("Content-Length", str(oxir - bosh + 1))
        self.end_headers()
        self._qolgan = oxir - bosh + 1
        return f

    def copyfile(self, manba, chiqish):
        qolgan = getattr(self, "_qolgan", None)
        if qolgan is None:
            return super().copyfile(manba, chiqish)
        while qolgan > 0:
            bolak = manba.read(min(64 * 1024, qolgan))
            if not bolak:
                break
            chiqish.write(bolak)
            qolgan -= len(bolak)


class Pleyer:
    def __init__(self, kutubxona_papkasi):
        self.ildiz = str(kutubxona_papkasi)
        self._server = None
        self._qulf = threading.Lock()

    def _manzil(self):
        with self._qulf:
            if self._server is None:
                ishlovchi = partial(_Ishlovchi, directory=self.ildiz)
                self._server = ThreadingHTTPServer(("127.0.0.1", 0), ishlovchi)
                threading.Thread(target=self._server.serve_forever, daemon=True).start()
            return f"http://127.0.0.1:{self._server.server_address[1]}"

    def sahifa_yoz(self, papka, video_id, til, sarlavha, guruhlar, tarjimalar):
        """pleyer_<til>.html ni yozadi va uning faylini qaytaradi."""
        subtitrlar = [{"b": g["bosh"], "o": g["oxir"], "m": m}
                      for g, m in zip(guruhlar, tarjimalar) if m.strip()]
        malumot = json.dumps({"id": video_id, "audio": f"sinxron_{til}.mp3", "sub": subtitrlar},
                             ensure_ascii=False).replace("</", "<\\/")
        matnlar = {   # sahifadagi yozuvlar — ilova tilida
            "boshla": _("▶ Tarjima ovozi bilan ko'rish"),
            "ovoz": _("Tarjima ovozi"),
            "asl": _("Asl inglizcha ovozni ham past eshitish"),
            "sub": _("Subtitr"),
            "taqiq": _("Bu video egasi uni boshqa saytlarda ko'rsatishni taqiqlagan. Ilovaga qayting va "
                       "\"Internetsiz ko'rish uchun yuklash\" tugmasini bosing: video yuklanib, tarjima ovozi "
                       "bilan pleyerda ochiladi. Yoki \"Faqat ovoz\" bilan tarjimani eshiting."),
            "xato": _("YouTube videoni ocha olmadi (xato kodi {kod})."),
        }
        matnlar = {k: til_tizimi.asl(m) for k, m in matnlar.items()}
        malumot = malumot[:-1] + ', "t": ' + json.dumps(matnlar, ensure_ascii=False).replace("</", "<\\/") + "}"
        matn = (SAHIFA.replace("__SARLAVHA__", html.escape(sarlavha))
                      .replace("__LANG__", til_tizimi.joriy())
                      .replace("__DIR__", "rtl" if til_tizimi.joriy() == "ar" else "ltr")
                      .replace("__T_BOSHLA__", html.escape(matnlar["boshla"]))
                      .replace("__T_OVOZ__", html.escape(matnlar["ovoz"]))
                      .replace("__T_ASL__", html.escape(matnlar["asl"]))
                      .replace("__T_SUB__", html.escape(matnlar["sub"]))
                      .replace("__MALUMOT__", malumot))
        fayl = papka / f"pleyer_{til}.html"
        fayl.write_text(matn, encoding="utf-8")
        return fayl

    def och(self, fayl):
        nisbiy = os.path.relpath(fayl, self.ildiz).replace(os.sep, "/")
        manzil = f"{self._manzil()}/{nisbiy}"
        brauzer = firefox()
        if brauzer is not None:
            brauzer.open_new(manzil)          # Firefox'da alohida oynada (uBlock u yerda ishlaydi)
        else:
            webbrowser.open(manzil)           # Firefox yo'q bo'lsa — standart brauzer


def firefox():
    """Kompyuterdagi Firefox (Linux, Windows). Topilmasa None."""
    try:
        return webbrowser.get("firefox")
    except webbrowser.Error:
        pass
    if os.name == "nt":                       # Windows: odatiy o'rnatish joylari
        for asos in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"),
                     os.environ.get("LOCALAPPDATA")):
            yol = os.path.join(asos or "", "Mozilla Firefox", "firefox.exe")
            if asos and os.path.isfile(yol):
                return webbrowser.BackgroundBrowser(yol)
    return None


SAHIFA = r"""<!DOCTYPE html>
<html lang="__LANG__" dir="__DIR__"><head><meta charset="utf-8">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>__SARLAVHA__</title>
<style>
  body { margin: 0; background: #111; color: #eee; font-family: system-ui, sans-serif; }
  .ust { max-width: 1100px; margin: 0 auto; padding: 14px 16px; }
  h1 { font-size: 20px; margin: 4px 0 12px; font-weight: 600; }
  .ekran { direction: ltr; position: relative; aspect-ratio: 16 / 9; max-width: calc(72vh * 16 / 9); margin: 0 auto; background: #000; border-radius: 8px; overflow: hidden; }
  #yt { position: absolute; inset: 0; width: 100%; height: 100%; }
  #boshla { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
            background: rgba(0,0,0,.55); cursor: pointer; font-size: 26px; border: 0; color: #fff; width: 100%; }
  #boshla span { background: #c00; padding: 16px 30px; border-radius: 12px; }
  #sub { min-height: 3.2em; margin: 12px 0; font-size: 21px; line-height: 1.5; text-align: center; color: #fff; }
  .boshqaruv { display: flex; gap: 22px; align-items: center; flex-wrap: wrap; color: #bbb; font-size: 15px; }
  input[type=range] { vertical-align: middle; width: 140px; }
  #xato { display: none; background: #5a1d1d; padding: 12px 14px; border-radius: 8px; margin-top: 12px; }
</style></head>
<body><div class="ust">
  <h1 dir="auto">__SARLAVHA__</h1>
  <div class="ekran">
    <div id="yt"></div>
    <button id="boshla"><span>__T_BOSHLA__</span></button>
  </div>
  <div id="sub" dir="auto"></div>
  <div class="boshqaruv">
    <label>__T_OVOZ__ <input id="tovush" type="range" min="0" max="1" step="0.05" value="1"></label>
    <label><input id="asl" type="checkbox"> __T_ASL__</label>
    <label><input id="subkor" type="checkbox" checked> __T_SUB__</label>
  </div>
  <div id="xato"></div>
  <audio id="ovoz" preload="auto"></audio>
</div>
<script>
const M = __MALUMOT__;
const ovoz = document.getElementById("ovoz");
ovoz.src = M.audio;
let pleyer = null, tayyor = false, ruxsat = false;

function xato(matn) { const e = document.getElementById("xato"); e.textContent = matn; e.style.display = "block"; }

window.onYouTubeIframeAPIReady = function () {
  pleyer = new YT.Player("yt", {
    host: "https://www.youtube-nocookie.com",
    videoId: M.id,
    playerVars: { rel: 0, playsinline: 1, cc_load_policy: 0, origin: location.origin },
    events: {
      onReady: () => { tayyor = true; pleyer.mute(); },
      onError: (h) => {
        if (h.data === 101 || h.data === 150 || h.data === 153)
          xato(M.t.taqiq);
        else xato(M.t.xato.replace("{kod}", h.data));
      },
    },
  });
};

document.getElementById("boshla").onclick = async function () {
  this.style.display = "none";
  try { await ovoz.play(); ovoz.pause(); ruxsat = true; } catch (e) { ruxsat = true; }
  if (tayyor) { pleyer.mute(); pleyer.playVideo(); }
};
document.getElementById("tovush").oninput = (e) => { ovoz.volume = +e.target.value; };
document.getElementById("asl").onchange = (e) => {
  if (!tayyor) return;
  if (e.target.checked) { pleyer.unMute(); pleyer.setVolume(15); } else pleyer.mute();
};

function subtitr(t) {
  const el = document.getElementById("sub");
  if (!document.getElementById("subkor").checked) { el.textContent = ""; return; }
  const s = M.sub.find((x) => t >= x.b && t <= x.o + 1.0);
  el.textContent = s ? s.m : "";
}

setInterval(() => {
  if (!tayyor || !pleyer.getPlayerState) return;
  const holat = pleyer.getPlayerState();
  const t = pleyer.getCurrentTime() || 0;
  subtitr(t);
  if (!document.getElementById("asl").checked && !pleyer.isMuted()) pleyer.mute();
  if (holat === YT.PlayerState.PLAYING) {
    const tezlik = pleyer.getPlaybackRate() || 1;
    if (ovoz.playbackRate !== tezlik) ovoz.playbackRate = tezlik;
    if (Math.abs(ovoz.currentTime - t) > 0.3) ovoz.currentTime = t;
    if (ovoz.paused && ruxsat) ovoz.play().catch(() => {});
  } else if (!ovoz.paused) {
    ovoz.pause();
  }
}, 200);
</script>
<script src="https://www.youtube.com/iframe_api"></script>
</body></html>
"""
