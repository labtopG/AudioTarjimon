"""Dasturlash darslaridagi atamalar: Google ularni so'zma-so'z tarjima qilib yuboradi
("string" -> "ip", "loop" -> "halqa", "driver" -> "haydovchi", "print" -> "chop etish").

Faqat dars texnik bo'lsa ishlaydi (texnikmi). Atama tarjimadan oldin belgi bilan almashtiriladi (atamalar.himoya),
keyin o'rniga shu yerdagi o'zbekcha atama qo'yiladi. Yangi atama qo'shish: "inglizcha": "o'zbekcha"."""
import re

# Kamida shuncha xil belgi so'z uchrasa, dars texnik hisoblanadi
_BELGILAR = set("""python javascript java linux ubuntu terminal github git variable variables function functions compiler
code coding programming programmer programmers syntax boolean algorithm html css sql api arduino firmware ardupilot
integer integers array arrays database server software debug debugging class import keyword loop loops string strings
backend frontend framework bool int elif cout endl void nullptr pointer pointers compile else std iostream bits bitwise vector struct""".split())
_CHEGARA = 4

ATAMALAR = {
    "for loop": "for sikli", "while loop": "while sikli", "infinite loop": "cheksiz sikl", "nested loop": "ichma-ich sikl",
    "loop": "sikl",
    "if statement": "if operatori", "else statement": "else operatori", "print statement": "print buyrugʻi",
    "return statement": "return operatori", "import statement": "import buyrugʻi",
    "print function": "print funksiyasi", "input function": "input funksiyasi",
    "return value": "qaytariladigan qiymat", "data type": "maʼlumot turi", "thread": "oqim", "multithreading": "koʻp oqimlilik",
    "framework": "freymvork", "device driver": "qurilma drayveri", "motor driver": "motor drayveri",
    "repository": "repozitoriy", "commit": "commit", "pull request": "pull request", "branch": "branch",
    "backend": "backend", "frontend": "frontend", "script": "skript", "shell": "shell",
    "debugger": "debugger", "indentation": "qator boshidagi boʻsh joy", "whitespace": "boʻsh joy",
    "firmware": "proshivka", "breakpoint": "toʻxtash nuqtasi", "source code": "dastur kodi", "command line": "buyruq qatori",
    "stack trace": "xato hisoboti", "traceback": "traceback", "bug": "xato", "runtime": "ishlash vaqti",
    "header file": "header fayl", "header": "header", "stack": "stek", "heap": "heap", "scope": "koʻrinish sohasi",
    "type casting": "turni oʻzgartirish", "typecast": "turni oʻzgartirish", "function overloading": "funksiyani qayta yuklash",
    "operator overloading": "operatorni qayta yuklash", "return type": "qaytariladigan tur", "linker": "linker",
    "constructor": "konstruktor", "destructor": "destruktor", "curly brace": "figurali qavs", "curly bracket": "figurali qavs",
    "smart pointer": "aqlli koʻrsatkich", "unordered map": "unordered map", "hash map": "hash map", "hash table": "xesh jadval",
    "preprocessor": "preprotsessor", "compile time": "kompilyatsiya vaqti", "binary number": "ikkilik son",
    "autopilot": "avtopilot", "waypoint": "marshrut nuqtasi", "throttle": "gaz",
}
_KOPLIK = {"repository": "repositories"}
# Atama bo'lmagan holatlar: "commit to", "branch out", "thread the needle"
_FEL = r"(?!\s+(?:to|out|off|together|up|the|yourself)\b)"
_FELLI = {"commit", "branch", "thread", "loop", "script", "stack", "scope"}


def texnikmi(matn, chegara=_CHEGARA):
    sozlar = set(re.findall(r"[a-z]+", matn.lower()))
    # Til nomi yoki aniq kod so'zi — kuchli belgi: qisqa darsda boshqa atamalar kam bo'ladi
    kuchli = len(re.findall(r"(?i)c\+\+|\bpython\b|\bjavascript\b|std::|\bcout\b|\bnullptr\b|\belif\b|#include", matn))
    return len(sozlar & _BELGILAR) + min(kuchli, 3) >= chegara


def _naqsh():
    shakllar = {}
    for a in ATAMALAR:
        shakllar[a] = (a, False)
        shakllar[_KOPLIK.get(a, a + ("es" if a.endswith(("ch", "sh", "s")) else "s"))] = (a, True)
    tana = "|".join(re.escape(s).replace(r"\ ", r"\s+") + (_FEL if a in _FELLI else "")
                    for s, (a, _k) in sorted(shakllar.items(), key=lambda x: -len(x[0])))
    return re.compile(rf"(?<![\w\-.'\"/])(?:{tana})(?![\w'(\-./]*[(_=])(?![\w'\-])", re.IGNORECASE), shakllar


NAQSH, _SHAKLLAR = _naqsh()


def ozbekchasi(topilgan):
    """"Loops" -> "Sikllar"."""
    atama, koplik = _SHAKLLAR[re.sub(r"\s+", " ", topilgan.lower())]
    natija = ATAMALAR[atama] + ("lar" if koplik else "")
    return natija[:1].upper() + natija[1:] if topilgan[:1].isupper() else natija
