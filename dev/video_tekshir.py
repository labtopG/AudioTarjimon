"""Tayyor videolar nega qotishini o'lchaydi. Faqat o'qiydi: hech narsani o'zgartirmaydi va hech qayerga yubormaydi."""
import os
import platform
import sys
import time
from pathlib import Path

import av


def oqim_top(k):
    oqimlar = [o for o in k.streams.video if o.codec_context.name not in ("mjpeg", "png", "bmp")]
    return (oqimlar or list(k.streams.video))[0]


def soat(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}"


def tekshir(fayl, nom):
    with av.open(str(fayl)) as k:
        v = oqim_top(k)
        c = v.codec_context
        print(f"[{nom}] {fayl.suffix} {c.name} {c.width}x{c.height} {c.pix_fmt} {fayl.stat().st_size / 1e6:.0f} MB")
        boshi = time.time()
        kadr = sorted((float(p.pts * p.time_base), p.is_keyframe) for p in k.demux(v) if p.size and p.pts is not None)
        oqish = time.time() - boshi
    t = [a for a, _ in kadr]
    if len(t) < 2:
        print("   kadrlar topilmadi")
        return
    tayanch = [a for a, b in kadr if b]
    davom = t[-1] - t[0]
    farq = [(b - a, a) for a, b in zip(t, t[1:])]
    print(f"   davomi {soat(davom)}, o'rtacha {len(t) / max(davom, 1):.1f} kadr/s, o'qish {oqish:.1f} s")
    print(f"   tayanch kadrlar orasi: eng uzuni {max([b - a for a, b in zip(tayanch, tayanch[1:])] or [davom]):.1f} s")
    for chegara in (0.12, 0.25, 0.5, 1.0):
        q = [d for d, _ in farq if d > chegara]
        print(f"   {chegara} s dan uzoq turgan kadrlar: {len(q)} ta, jami {sum(q):.0f} s")
    print("   eng uzun to'xtashlar:", ", ".join(f"{soat(a)} da {d:.1f} s" for d, a in sorted(farq, reverse=True)[:5]))
    with av.open(str(fayl)) as k:                       # o'tkazish va ochish tezligi
        v = oqim_top(k)
        v.thread_type = "AUTO"
        joylar = []
        for ulush in (0.3, 0.6, 0.85):
            nishon = t[0] + davom * ulush
            boshi, n = time.time(), 0
            k.seek(int(nishon / v.time_base), stream=v)
            for kd in k.decode(v):
                n += 1
                if kd.pts is not None and float(kd.pts * kd.time_base) >= nishon or n > 3000:
                    break
            joylar.append(f"{time.time() - boshi:.2f} s ({n} kadr)")
        print("   o'tkazishga ketgan vaqt:", ", ".join(joylar))


def main():
    if len(sys.argv) > 1:
        juftlar = [(Path(a), Path(a).parent) for a in sys.argv[1:]]
    else:
        asos = os.environ.get("APPDATA") if os.name == "nt" else os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share"
        papka = Path(asos) / "AudioTarjimon" / "kutubxona"
        juftlar = [(f, f.parent) for f in sorted(papka.glob("*/dublyaj_??.mp4"), key=lambda f: -f.stat().st_mtime)[:3]]
    print("Tizim:", platform.platform(), "| yadro:", os.cpu_count(), "| PyAV", av.__version__)
    if not juftlar:
        print("Tayyor dublyaj video topilmadi")
    for i, (fayl, papka) in enumerate(juftlar, 1):
        for f, nom in [(fayl, f"{i}-tayyor video")] + [(a, f"{i}-asl video") for a in sorted(papka.glob("video.*"))[:1]
                                                       if len(sys.argv) == 1]:
            try:
                tekshir(f, nom)
            except Exception as xato:
                print(f"[{nom}] xato: {xato!r}")


main()
