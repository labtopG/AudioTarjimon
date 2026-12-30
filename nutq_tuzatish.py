"""Nutqni tanish (Whisper) dasturlash darslarida noto'g'ri yozgan kod so'zlarini to'g'rilaydi.

O'qituvchi "S-T-D" desa, model "STV" yoki "S.T.D." deb, "see-out" desa "C out" deb yozadi. Tuzatish tarjimadan
oldin, matnning o'ziga tegmasdan qilinadi: eski darslarda ham "Qayta tarjima" yetadi, qayta tinglash shart emas."""
import re

_CPP = re.compile(r"C\+\+|C\s+plus\s+plus|\bcout\b|\biostream\b|\bstd\b|\bnullptr\b", re.I)
_PYTHON = re.compile(r"\bpython\b", re.I)

_HAMMA = [(r"\b[Cc]\s+[Pp]lus\s+[Pp]lus\b|\b[Ss]ee\s+plus\s+plus\b|\bC\s?\+\s\+", "C++"),
          (r"\b(?:hash|pound|hashtag)\s+include\b", "#include"), (r"\bnull\s?P\s?T\s?R\b", "nullptr")]
_CPP_QOIDALAR = [
    (r"\bS[ .\-]?T[ .\-]?[DVBPT]\b\.?(?=\s*(?:colon|:)|\W|$)", "std"), (r"\b(?:SDD|SCD|ESTD|SDT)\b", "std"),
    (r"\bstd\b", "std"),
    (r"\bC[- ]?[Oo]ut\b|\bsea\s?out\b|\bC-?OUT\b", "cout"), (r"\bC[- ][Ii]n\b(?!\s+(?:the|a|an|general)\b)", "cin"),
    (r"\b(?:end|and|END|And|End)[- ]?L\b|\bN-?DL\b", "endl"), (r"\b(?:I\.?O\.?|iOS)\s?stream\b", "iostream"),
    (r"\bcons(?:t)?\s+(?:car|chart)\b", "const char"),
    (r"\bstd\s*(?:,\s*)?(?:colon,?\s+colon|double\s+colon|::|:)\s*,?\s*(\w+)", r"std::\1"),
    (r"\bstd\s+(cout|cin|endl|vector|string|map|move|array|unique_ptr|shared_ptr)\b", r"std::\1"),
]
_PYTHON_QOIDALAR = [(r"\b(?:el|L|LL)\s+if\b", "elif"), (r"\b(?:Pie|Pi|PI|High)\s?[Cc]harm\b", "PyCharm")]


def _qoidalar(dars):
    qoidalar = list(_HAMMA)
    if _CPP.search(dars):
        qoidalar += _CPP_QOIDALAR
    if _PYTHON.search(dars):
        qoidalar += _PYTHON_QOIDALAR
    return [(re.compile(a, 0), b) for a, b in qoidalar] if len(qoidalar) > len(_HAMMA) else []


def tuzat(qatorlar):
    """Dars gaplari ro'yxati -> tuzatilgan ro'yxat (soni o'zgarmaydi). Dasturlash darsi bo'lmasa — o'sha-o'sha."""
    qoidalar = _qoidalar("\n".join(qatorlar))
    natija = []
    for q in qatorlar:
        for naqsh, yangi in qoidalar:
            q = naqsh.sub(yangi, q)
        natija.append(q)
    return natija
