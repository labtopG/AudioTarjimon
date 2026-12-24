"""Koddagi barcha _("...") matnlarini topadi va matnlar.py da tarjimasi yo'qlarini ko'rsatadi.
Ishga tushirish:  python dev/matnlarni_yig.py
Yangi matn qo'shganingizda shuni ishga tushiring — tarjimasi yo'q matnlar chiqadi."""
import ast
import sys
from pathlib import Path

PAPKA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PAPKA))


def kalitlar():
    topilgan = {}
    for fayl in sorted(list(PAPKA.glob("*.py")) + list(PAPKA.glob("*.pyw"))):
        for t in ast.walk(ast.parse(fayl.read_text(encoding="utf-8"))):
            if (isinstance(t, ast.Call) and isinstance(t.func, ast.Name) and t.func.id == "_"
                    and t.args and isinstance(t.args[0], ast.Constant) and isinstance(t.args[0].value, str)):
                topilgan.setdefault(t.args[0].value, f"{fayl.name}:{t.lineno}")
    return topilgan


if __name__ == "__main__":
    from matnlar import TARJIMALAR
    from matnlar_ar import ARABCHA
    hammasi = kalitlar()
    yoq = [k for k in hammasi if k not in TARJIMALAR]
    dinamik = {"Sariq", "Oq", "Kulrang", "Tun"}          # _(nomi) orqali ishlatiladi
    ortiqcha = [k for k in TARJIMALAR if k not in hammasi and k not in dinamik]
    import string
    joylar = lambda m: sorted(f for _, f, _, _ in string.Formatter().parse(m) if f)
    buzuq = [(k, t) for k, ts in TARJIMALAR.items() for t in ts if joylar(k) != joylar(t)]
    yoq += [k for k in TARJIMALAR if k not in ARABCHA and k not in yoq]          # arabchasi yo'q
    ortiqcha += [k for k in ARABCHA if k not in TARJIMALAR]
    buzuq += [(k, t) for k, t in ARABCHA.items() if joylar(k) != joylar(t)]
    print(f"Jami matnlar: {len(hammasi)}, tarjimasi yo'q: {len(yoq)}, ishlatilmayotgan: {len(ortiqcha)}")
    for k in yoq:
        print(f"  YO'Q  {hammasi.get(k, 'matnlar_ar.py')}: {k!r}")
    for k in ortiqcha:
        print(f"  ORTIQCHA: {k!r}")
    for k, t in buzuq:
        print(f"  {{...}} MOS EMAS: {k!r} -> {t!r}")
    sys.exit(1 if yoq or buzuq else 0)
