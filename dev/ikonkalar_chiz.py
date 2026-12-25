"""Ilova ikonkalari va logosini chizadi (rasmlar/ papkasiga PNG).
Faqat dasturchi uchun: ilovani ishlatish uchun kerak emas, tayyor PNG'lar rasmlar/ da bor.
Ishga tushirish:  pip install cairocffi  &&  python dev/ikonkalar_chiz.py
"""
import math
from pathlib import Path

import cairocffi as cairo

PAPKA = Path(__file__).resolve().parent.parent / "rasmlar"
RANGLAR = {"qora": (0.17, 0.18, 0.20), "oq": (0.95, 0.95, 0.96)}


def hex_rang(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def yumaloq_tortburchak(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


# ---------- Chiziqli ikonkalar: 24x24 koordinatalarda ----------
def qidirish(c):
    c.arc(10.5, 10.5, 6, 0, 2 * math.pi); c.stroke()
    c.move_to(15, 15); c.line_to(20.5, 20.5); c.stroke()


def qosh(c):
    c.move_to(12, 5); c.line_to(12, 19); c.move_to(5, 12); c.line_to(19, 12); c.stroke()


def video(c):
    yumaloq_tortburchak(c, 3, 6, 13, 12, 2.5); c.stroke()
    c.move_to(16, 10.5); c.line_to(21, 7.5); c.line_to(21, 16.5); c.line_to(16, 13.5); c.close_path(); c.stroke()


def kitob(c):
    c.move_to(12, 6.5); c.curve_to(9.5, 4.8, 6, 4.8, 3.5, 5.5); c.line_to(3.5, 18.5)
    c.curve_to(6, 17.8, 9.5, 17.8, 12, 19.5); c.curve_to(14.5, 17.8, 18, 17.8, 20.5, 18.5)
    c.line_to(20.5, 5.5); c.curve_to(18, 4.8, 14.5, 4.8, 12, 6.5); c.close_path(); c.stroke()
    c.move_to(12, 6.5); c.line_to(12, 19.5); c.stroke()


def ochirish(c):
    c.move_to(4, 7); c.line_to(20, 7); c.stroke()
    c.move_to(9, 7); c.line_to(9.5, 4.5); c.line_to(14.5, 4.5); c.line_to(15, 7); c.stroke()
    c.move_to(6, 7); c.line_to(7, 19.5); c.line_to(17, 19.5); c.line_to(18, 7); c.stroke()
    c.move_to(10, 10.5); c.line_to(10, 16.5); c.move_to(14, 10.5); c.line_to(14, 16.5); c.stroke()


def sayt(c):           # yer shari
    c.arc(12, 12, 8.5, 0, 2 * math.pi); c.stroke()
    c.move_to(3.5, 12); c.line_to(20.5, 12); c.stroke()
    c.save(); c.translate(12, 12); c.scale(0.45, 1); c.arc(0, 0, 8.5, 0, 2 * math.pi); c.restore(); c.stroke()


def chap(c):
    c.move_to(15, 5); c.line_to(8, 12); c.line_to(15, 19); c.stroke()


def ong(c):
    c.move_to(9, 5); c.line_to(16, 12); c.line_to(9, 19); c.stroke()


def play(c):
    c.move_to(7, 4.5); c.line_to(19.5, 12); c.line_to(7, 19.5); c.close_path(); c.fill_preserve(); c.stroke()


def ovoz(c):
    c.move_to(4, 9.5); c.line_to(7.5, 9.5); c.line_to(12, 5.5); c.line_to(12, 18.5); c.line_to(7.5, 14.5)
    c.line_to(4, 14.5); c.close_path(); c.stroke()
    c.arc(12, 12, 4.5, -0.8, 0.8); c.stroke()
    c.arc(12, 12, 8, -0.85, 0.85); c.stroke()


def yuklash(c):
    c.move_to(12, 4); c.line_to(12, 15); c.stroke()
    c.move_to(7.5, 10.5); c.line_to(12, 15); c.line_to(16.5, 10.5); c.stroke()
    c.move_to(4.5, 16); c.line_to(4.5, 19.5); c.line_to(19.5, 19.5); c.line_to(19.5, 16); c.stroke()


def yangilash(c):
    c.arc(12, 12, 7.5, math.radians(-60), math.radians(200)); c.stroke()
    c.move_to(15.8, 2.8); c.line_to(16.2, 5.6); c.line_to(13.3, 6.4); c.stroke()


def papka(c):
    c.move_to(3.5, 7); c.line_to(3.5, 18.5); c.line_to(20.5, 18.5); c.line_to(20.5, 8.5); c.line_to(11.5, 8.5)
    c.line_to(9.5, 6); c.line_to(4.5, 6); c.close_path(); c.stroke()


def quyosh(c):
    c.arc(12, 12, 4, 0, 2 * math.pi); c.stroke()
    for i in range(8):
        a = i * math.pi / 4
        c.move_to(12 + 6.5 * math.cos(a), 12 + 6.5 * math.sin(a)); c.line_to(12 + 9 * math.cos(a), 12 + 9 * math.sin(a))
    c.stroke()


def oy(c):
    c.move_to(19.5, 14.5)
    c.curve_to(17.5, 20, 10, 21.5, 6, 17.5); c.curve_to(2, 13.5, 3.5, 6, 9.5, 4.5)
    c.curve_to(7.5, 9.5, 11.5, 16.5, 19.5, 14.5); c.close_path(); c.stroke()


def internetsiz(c):   # yuklangan: bulut ichida belgi
    c.move_to(7, 18); c.curve_to(3.5, 18, 2.5, 13.5, 6, 12.5); c.curve_to(6, 8, 11.5, 6, 14, 9.5)
    c.curve_to(17.5, 8.5, 20.5, 11.5, 19, 14); c.curve_to(21.5, 15, 20.5, 18, 18, 18); c.close_path(); c.stroke()
    c.move_to(9, 13.5); c.line_to(11.5, 16); c.line_to(15.5, 11.5); c.stroke()


def hammasi(c):
    for y in (6.5, 12, 17.5):
        c.move_to(8.5, y); c.line_to(20, y)
        c.move_to(4.5, y); c.line_to(5, y)
    c.stroke()


def qoyish(c):
    yumaloq_tortburchak(c, 5, 5, 14, 15.5, 2); c.stroke()
    yumaloq_tortburchak(c, 9, 3, 6, 4, 1); c.stroke()


def tarjima(c):
    c.move_to(3.5, 6); c.line_to(12.5, 6); c.move_to(8, 4); c.line_to(8, 6); c.stroke()
    c.move_to(11, 6); c.curve_to(10, 10.5, 7, 13.5, 4, 15); c.stroke()
    c.move_to(6, 9); c.curve_to(7.5, 11.5, 9.5, 13, 11.5, 14); c.stroke()
    c.move_to(12.5, 20.5); c.line_to(16.5, 10.5); c.line_to(20.5, 20.5); c.move_to(14, 17); c.line_to(19, 17); c.stroke()


def malumot(c):
    c.arc(12, 12, 8.5, 0, 2 * math.pi); c.stroke()
    c.move_to(12, 11); c.line_to(12, 16.5); c.stroke()
    c.arc(12, 7.8, 0.6, 0, 2 * math.pi); c.fill()


def sozlama(c):        # tishli g'ildirak
    tishlar = 8
    c.new_sub_path()
    for i in range(tishlar * 2):
        a = i * math.pi / tishlar
        r = 9.0 if i % 2 == 0 else 6.8
        for da in (-0.17, 0.17):
            x, y = 12 + r * math.cos(a + da), 12 + r * math.sin(a + da)
            if i == 0 and da < 0:
                c.move_to(x, y)
            else:
                c.line_to(x, y)
    c.close_path(); c.stroke()
    c.arc(12, 12, 3, 0, 2 * math.pi); c.stroke()


CHIZIQLI = dict(qidirish=qidirish, qosh=qosh, video=video, kitob=kitob, ochirish=ochirish, chap=chap, ong=ong,
                play=play, ovoz=ovoz, yuklash=yuklash, yangilash=yangilash, papka=papka, quyosh=quyosh, oy=oy,
                internetsiz=internetsiz, hammasi=hammasi, qoyish=qoyish, tarjima=tarjima, malumot=malumot, sozlama=sozlama, sayt=sayt)


def chiziqli(nom, rang, olcham=20, xira=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, olcham, olcham)
    c = cairo.Context(s)
    c.scale(olcham / 24, olcham / 24)
    c.set_source_rgba(*RANGLAR[rang], 0.35 if xira else 1); c.set_line_width(1.9)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    CHIZIQLI[nom](c)
    s.write_to_png(str(PAPKA / f"{nom}_{rang}{'_xira' if xira else ''}.png"))


# ---------- Rangli ikonkalar (kutubxona ro'yxati uchun, ikkala mavzuda ham bir xil) ----------
def rangli(nom, olcham=20):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, olcham, olcham)
    c = cairo.Context(s); c.scale(olcham / 24, olcham / 24)
    asosiy = {"r_youtube": "#e5484d", "r_fayl": "#3e8ef7", "r_kitob": "#f59e0b", "r_sayt": "#12a594"}[nom.replace("_tayyor", "")]
    yumaloq_tortburchak(c, 2, 4, 20, 16, 4.5); c.set_source_rgb(*hex_rang(asosiy)); c.fill()
    c.set_source_rgb(1, 1, 1)
    if "youtube" in nom:
        c.move_to(9.5, 8.5); c.line_to(15.5, 12); c.line_to(9.5, 15.5); c.close_path(); c.fill()
    elif "fayl" in nom:
        for x in (5, 17):
            for y in (7, 11, 15):
                c.rectangle(x, y, 2, 2)
        c.fill(); c.rectangle(9, 7, 6, 10); c.fill()
    elif "sayt" in nom:
        c.set_line_width(1.4)
        c.arc(12, 12, 5.5, 0, 2 * math.pi); c.stroke(); c.move_to(6.5, 12); c.line_to(17.5, 12); c.stroke()
        c.save(); c.translate(12, 12); c.scale(0.45, 1); c.arc(0, 0, 5.5, 0, 2 * math.pi); c.restore(); c.stroke()
    else:
        c.set_line_width(1.6)
        c.move_to(12, 8); c.curve_to(10, 7, 8, 7, 6.5, 7.5); c.line_to(6.5, 16); c.curve_to(8, 15.5, 10, 15.5, 12, 16.5)
        c.curve_to(14, 15.5, 16, 15.5, 17.5, 16); c.line_to(17.5, 7.5); c.curve_to(16, 7, 14, 7, 12, 8); c.close_path(); c.stroke()
    if nom.endswith("_tayyor"):          # internetsiz ko'rsa bo'ladi: yashil belgi
        c.arc(19, 18, 5, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
        c.arc(19, 18, 4, 0, 2 * math.pi); c.set_source_rgb(*hex_rang("#22a06b")); c.fill()
        c.set_source_rgb(1, 1, 1); c.set_line_width(1.4); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(17, 18); c.line_to(18.5, 19.5); c.line_to(21, 16.8); c.stroke()
    s.write_to_png(str(PAPKA / f"{nom}.png"))


# ---------- Logo ----------
def logo(olcham):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, olcham, olcham)
    c = cairo.Context(s); c.scale(olcham / 256, olcham / 256)
    yumaloq_tortburchak(c, 8, 8, 240, 240, 56)
    g = cairo.LinearGradient(8, 8, 248, 248)
    g.add_color_stop_rgb(0, *hex_rang("#5b5bf6")); g.add_color_stop_rgb(1, *hex_rang("#16b4c9"))
    c.set_source(g); c.fill()
    # yorug'lik
    yumaloq_tortburchak(c, 8, 8, 240, 120, 56)
    g2 = cairo.LinearGradient(0, 8, 0, 128); g2.add_color_stop_rgba(0, 1, 1, 1, 0.18); g2.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g2); c.fill()
    # gap pufagi
    c.set_source_rgb(1, 1, 1)
    yumaloq_tortburchak(c, 46, 58, 132, 104, 30); c.fill()
    c.move_to(70, 150); c.line_to(62, 192); c.line_to(104, 158); c.close_path(); c.fill()
    # pufak ichida play
    c.set_source_rgb(*hex_rang("#4f5bf0"))
    c.move_to(96, 86); c.line_to(138, 110); c.line_to(96, 134); c.close_path(); c.fill()
    # ovoz to'lqinlari
    c.set_source_rgb(1, 1, 1); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for r in (28, 54):
        c.arc(176, 110, r, -0.75, 0.75); c.stroke()
    s.write_to_png(str(PAPKA / f"logo_{olcham}.png"))


if __name__ == "__main__":
    PAPKA.mkdir(exist_ok=True)
    for nom in CHIZIQLI:
        for rang in RANGLAR:
            chiziqli(nom, rang)
            chiziqli(nom, rang, xira=True)      # o'chirilgan (disabled) tugma uchun
    for nom in ("r_youtube", "r_fayl", "r_kitob", "r_sayt", "r_youtube_tayyor", "r_fayl_tayyor"):
        rangli(nom)
    for o in (256, 64, 48, 32, 16):
        logo(o)
    try:   # Windows yorlig'i uchun .ico (Pillow kerak: pip install Pillow)
        from PIL import Image
        Image.open(PAPKA / "logo_256.png").save(PAPKA / "logo.ico",
                                                sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    except ImportError:
        print("Pillow yo'q: logo.ico yaratilmadi")
    print(f"Tayyor: {len(list(PAPKA.glob('*.png')))} ta rasm -> {PAPKA}")
