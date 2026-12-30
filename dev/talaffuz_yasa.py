"""CMU talaffuz lug'atidan (cmudict.dict) malumot/ingliz_talaffuz.txt.gz ni yasaydi.

Ishga tushirish (faqat dasturchi uchun): python dev/talaffuz_yasa.py cmudict.dict
Har qatorda: inglizcha so'z, TAB, o'zbekcha aytilishi ("while<TAB>vayl")."""
import gzip
import re
import sys
from pathlib import Path

TOVUSH = {"AA": "o", "AE": "e", "AO": "o", "AW": "au", "AY": "ay", "EH": "e", "ER": "er", "EY": "ey", "IH": "i",
          "IY": "i", "OW": "ou", "OY": "oy", "UH": "u", "UW": "u", "B": "b", "CH": "ch", "D": "d", "DH": "z",
          "F": "f", "G": "g", "HH": "h", "JH": "j", "K": "k", "L": "l", "M": "m", "N": "n", "NG": "ng", "P": "p",
          "R": "r", "S": "s", "SH": "sh", "T": "t", "TH": "t", "V": "v", "W": "v", "Y": "y", "Z": "z", "ZH": "j"}
UNLI = {"AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY", "IH", "IY", "OW", "OY", "UH", "UW"}


def uzbekcha(soz, tovushlar):
    f = [t.rstrip("012") for t in tovushlar]
    urgu = [t[-1] if t[-1].isdigit() else "" for t in tovushlar]
    # Urg'usiz tovush (schwa) yozuvdagi harfi bilan: commit -> komit, method -> metod
    harflar = re.findall(r"[aeiouy]+", re.sub(r"(?<=[^aeiou])e$", "", soz))
    unlilar = [i for i, t in enumerate(f) if t in UNLI]
    harfi = dict(zip(unlilar, harflar)) if len(harflar) == len(unlilar) else {}
    natija = ""
    for i, t in enumerate(f):
        oldingi, keyingi = f[i - 1] if i else "", f[i + 1] if i + 1 < len(f) else ""
        if t == "AH":
            if urgu[i] != "0":
                q = "a"
            elif harfi.get(i) in ("a", "o", "e", "u") and keyingi and not (
                    keyingi == "L" and i + 2 == len(f) and oldingi not in ("L", "R", "Y", "W", "N", "M")) and not (
                    harfi[i] == "o" and keyingi == "N" and i + 2 == len(f)):
                q = harfi[i]
            elif i == 0 or not keyingi:                         # about, data
                q = "a" if soz[0] == "a" or soz[-1] == "a" else "e"
            elif oldingi in ("IY", "UW"):                       # area, usual
                q = "a"
            elif keyingi == "L" and i + 2 == len(f) and oldingi not in UNLI and oldingi not in ("L", "R", "Y", "W"):
                q = ""                                          # table -> teybl
            else:
                q = "e"
        elif t == "AA" and keyingi == "R":                      # hardware -> hardver
            q = "a"
        elif t == "NG" and keyingi in ("K", "G"):
            q = "n"
        elif t == "Y" and i and oldingi not in UNLI and keyingi == "UW":
            q = "y"
        else:
            q = TOVUSH[t]
        natija += q
    natija = re.sub(r"([bcdfghjklmnpqrstvxyz])\1", r"\1", natija)
    return natija.replace("iy", "i") if natija.endswith("iy") else natija


def main():
    natija = {}
    for qator in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        qismlar = qator.split("#")[0].split()
        if len(qismlar) < 2 or not re.fullmatch(r"[a-z]+(?:'s)?", qismlar[0]) or qismlar[0].endswith("'s"):
            continue                                            # "word(2)" muqobillari ham tashlanadi
        natija[qismlar[0]] = uzbekcha(qismlar[0], qismlar[1:])
    joy = Path(__file__).resolve().parent.parent / "malumot" / "ingliz_talaffuz.txt.gz"
    with open(joy, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as z:
        z.write("".join(f"{a}\t{b}\n" for a, b in sorted(natija.items()) if len(a) > 1).encode())
    print(len(natija), "so'z,", joy.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
