"""Dasturlash darslarida kod so'zlarini (if, else, bool, true, cout ...) tarjimadan himoyalash.

Muammo: "if" kod so'zi ham, oddiy inglizcha so'z ham. "If you want, ..." — "Agar xohlasangiz, ...", lekin
"the if statement" dagi "if" o'z holida qolishi kerak. Shuning uchun gapdagi o'rniga qaraladi:
  * hech qachon oddiy so'z bo'lmaydiganlar (bool, elif, nullptr, cout) — doim;
  * yonida "statement", "keyword" kabi so'z tursa: "while loop", "the return keyword";
  * juft kelsa: "if else", "true or false", "try and except";
  * qo'shtirnoqda yoki kod ko'rinishida bo'lsa: "if", print(x), std::cout, my_name.
Qoidalar hamma maqsad til uchun bir xil. Butunlay koddan iborat qatorlar umuman tarjima qilinmaydi (kod_qatorimi)."""
import re

_DOIM = """bool boolean int str char void elif nullptr null cout cin cerr endl printf scanf println struct enum typedef
constexpr const namespace stdin stdout stderr args kwargs lambda float tuple dict len std iostream size_t uint
async await sizeof malloc instanceof bools ints chars floats tuples booleans string strings argv argc def unsigned xor bitwise bitmask bitset unordered_map""".split()

# Kod so'zi bo'lishi mumkin bo'lgan oddiy so'zlar: faqat yonidagi so'zga qarab
_KALIT = """if else for while return break continue print input list class try except catch finally import switch
do raise throw assert yield del goto range pass auto double""".split()
_KALIT_OGIR = """and or not in is new with from this static private public protected global default case long short
set delete self super virtual override friend inline extern template operator using as""".split()
_OT = r"(?:statement|keyword|clause|operator)s?"
_OT_KENG = r"(?:statement|keyword|clause|operator|block|function|command|expression|branch|loop|method)s?"

_ORA = r"(?:\s*[,/\-]\s*|\s+)(?:(?:and|or)\s+)?(?:(?:an?|the)\s+)?"
_JUFTLAR = [("if", "else if"), ("if", "else"), ("if", "elif"), ("elif", "else"), ("else", "if"), ("for", "while"),
            ("while", "for"), ("try", "except"), ("try", "catch"), ("except", "finally"), ("catch", "finally"),
            ("switch", "case"), ("break", "continue"), ("true", "false"), ("false", "true"), ("do", "while"),
            ("public", "private"), ("private", "public"), ("private", "protected"), ("new", "delete"),
            ("float", "double"), ("double", "float"), ("int", "double"), ("double", "int"), ("long", "long"), ("long", "double"),
            ("unsigned", "int"), ("unsigned", "long"), ("signed", "unsigned"), ("map", "set"), ("struct", "class"), ("class", "struct")]

_CHAQIRUV = re.compile(r"(?<![\w])(?:[A-Za-z_][\w]*(?:\.|::|->))*[A-Za-z_]\w*\((?!e?s\))[^()\n]{0,80}\);?")
_NOM = re.compile(r"(?<![\w])(?:std::\w+|__\w+__|[a-z]+_\w+|[a-z]+[A-Z][a-z]\w*|#include\s*[<\"][\w./]+[>\"]|&&|\|\|)(?!\w)")
_TIRNOQ = re.compile(r"(?<=[\"'`“‘«])(?:" + "|".join(_DOIM + _KALIT + _KALIT_OGIR + ["true", "false", "none"]) + r")(?=[\"'`”’»])", re.I)
_DOIM_N = re.compile(r"(?<![\w'’.-])(?:" + "|".join(sorted(_DOIM, key=len, reverse=True)) + r")(?![\w'’])", re.I)
_OTLI = re.compile(rf"(?<![\w'’-])(?:(?:{'|'.join(_KALIT)})(?=\s+{_OT_KENG}\b)|(?:{'|'.join(_KALIT_OGIR)})(?=\s+{_OT}\b))", re.I)
_OLDIDA = re.compile(rf"(?:(?<=keyword )|(?<=keywords )|(?<=the word )|(?<=operator )|(?<=keyword called ))"
                     rf"(?:{'|'.join(_KALIT + _KALIT_OGIR)})(?![\w'’])", re.I)
_ARTIKL = re.compile(r"(?:(?<=\ban )|(?<=\bthe ))(?:if|else|elif)(?![\w'’])", re.I)
_JUFT_N = re.compile("|".join(rf"(?<![\w'’-])(?P<a{i}>{a})(?P<o{i}>{_ORA})(?P<b{i}>{b.replace(' ', chr(92) + 's+')})(?![\w'’])"
                              for i, (a, b) in enumerate(_JUFTLAR)), re.I)
# Mantiqiy amallar: "logical and", "bitwise or", "AND gate", "and, or and not". Oddiy "va" ga tegilmaydi
_MANTIQ = re.compile(r"(?<![\w'’-])(?:(?i:(?<=logical )|(?<=bitwise )|(?<=boolean )|(?<=bit wise ))(?i:and|or|not|xor)|"
                     r"(?i:and|or|not|xor)(?=\s+gates?\b)|(?:AND|OR|NOT|XOR))(?![\w'’])")
_MANTIQ_JUFT = re.compile(r"(?<![\w'’-])(?P<a>and|or|not|xor)(?P<o>\s*,\s*(?:and\s+)?|\s+and\s+)(?P<b>and|or|not|xor)(?![\w'’])", re.I)
# "bit": 8-bit, each bit, bit shift — ma'lumot birligi; "a bit", "a little bit" — biroz
_BIT_ANIQ = "each every sign significant per parity leftmost rightmost eight sixteen two highest lowest nth carry overflow".split()
_BIT_SHUBHALI = "single last first next one that this which".split()         # "the last bit of the video" — oddiy so'z
_BIT = re.compile(
    r"(?<![\w'’])(?:(?<=\d-)|(?<!-))(?:bits|bytes?|"
    r"bit(?=\s+(?:shift|mask|field|pattern|position|flag|manipulation|operat|integer|vector|number|value|width|array|"
    r"is\s+(?:set|on|off|one|zero|[01]\b)))|"
    r"(?:(?<=\d-)|(?<=\d )|" + "|".join(f"(?<={x} )" for x in _BIT_ANIQ) + r")bit|"
    r"(?:" + "|".join(f"(?<={x} )" for x in _BIT_SHUBHALI) + r")bit(?!\s+of\b))(?![\w'’])", re.I)
_BITLAR = {"bits": "bitlar", "byte": "bayt", "bytes": "baytlar"}
_ELSE = re.compile(r"(?P<oldi>[\w'’]+)?(?P<ora>\s+|^|[,.;:]\s*)(?P<soz>else)(?![\w'’])", re.I)
_ODDIY_ELSE = set("""someone anyone everyone something anything everything nothing nobody anybody somebody everybody what who
where how or somewhere anywhere nowhere one much little when why whatever""".split())
_ROST = re.compile(r"(?<![\w'’-])(?:true|false)(?![\w'’-])", re.I)
_ODDIY_ROST = re.compile(r"(?:that[’']?s|it[’']?s|that is|it is|this is|so|very|is that|isn[’']t that)(?: also| not| always)? $", re.I)
_SHART = re.compile(r"\b(?:if|when|while|until|whether|return|returns|value|condition)\b", re.I)


def himoyala(matn, belgi, til=None):
    """Kod so'zlarini belgi(asl) bilan almashtiradi."""
    matn = _MANTIQ_JUFT.sub(lambda m: belgi(m.group("a")) + m.group("o") + belgi(m.group("b")), matn)
    matn = _MANTIQ.sub(lambda m: belgi(m.group(0).lower()), matn)
    if til == "uz":
        matn = _BIT.sub(lambda m: belgi(_BITLAR.get(m.group(0).lower(), "bit")), matn)
    matn = _TIRNOQ.sub(lambda m: belgi(m.group(0)), matn)

    def juft(m):
        i = next(i for i in range(len(_JUFTLAR)) if m.group(f"a{i}"))
        if set(_JUFTLAR[i]) == {"for", "while"} and m.group(f"o{i}").isspace():     # "a while for me"
            return m.group(0)
        return belgi(m.group(f"a{i}")) + m.group(f"o{i}") + belgi(m.group(f"b{i}"))
    matn = _JUFT_N.sub(juft, matn)
    for naqsh in (_OTLI, _OLDIDA, _ARTIKL, _DOIM_N):
        matn = naqsh.sub(lambda m: belgi(m.group(0)), matn)

    def else_(m):
        if (m.group("oldi") or "").lower() in _ODDIY_ELSE and m.group("ora").isspace():
            return m.group(0)
        return (m.group("oldi") or "") + m.group("ora") + belgi(m.group("soz"))
    matn = _ELSE.sub(else_, matn)

    def rost(m):
        gap = re.split(r"[.!?\n]", m.string[:m.start()])[-1]
        if _ODDIY_ROST.search(gap) and not _SHART.search(gap):      # "That's true." — oddiy gap
            return m.group(0)
        return belgi(m.group(0))
    return _ROST.sub(rost, matn)


def kodni_himoyala(matn, belgi):
    """print("salom"), std::cout, my_name kabi kod bo'laklari."""
    matn = _CHAQIRUV.sub(lambda m: belgi(m.group(0)), matn)
    return _NOM.sub(lambda m: belgi(m.group(0)), matn)


_KOD_QATORI = re.compile(r"""^\s*(?:
    >>>.*                                                   # Python oynasi
  | \#\s*(?:include|define|ifdef|ifndef|endif|pragma)\b.*
  | (?:else|try|finally|do)\s*:?\s*\{?
  | [{}()\[\];,]+
  | .*[;{]\s*(?://.*)?                                      # C++ qatori: ... ;  yoki ... {
  | \}\s*(?:else|catch|while)\b.*
  | (?:import\s+[\w.]+(?:\s+as\s+\w+)?|from\s+[\w.]+\s+import\s+[\w*, ]+)
  | (?:async\s+)?def\s+\w+\(.*\).*:
  | class\s+\w+(?:\(.*\))?\s*:
  | (?:if|elif|while)\s+(?:not\s+)?[\w.\[\]'"()]+(?:\s*(?:[=!<>]=|[<>%+*/-]|\bin\b|\band\b|\bor\b|\bis\b)\s*[\w.\[\]'"()%-]+)*\s*:
  | for\s+[\w, ]+\s+in\s+[\w.]+(?:\(.*\)|\[.*\])?\s*:
  | (?:with|except)\s+[\w.]+(?:\(.*\))?(?:\s+as\s+\w+)?\s*:
  | return(?:\s+[\w.\[\]'"()+*/%-]+)?
  | [\w.\[\]"']+(?:\s*:\s*\w+)?\s*(?:[-+*/%]?=)\s*\S.*      # x = 5
  | (?:[A-Za-z_]\w*\.)*[A-Za-z_]\w*\(.*\)                   # print("salom")
  | (?:std::)?(?:cout|cin|cerr)\s*(?:<<|>>).*
)\s*(?:\#.*)?$""", re.X)


def kod_qatorimi(qator):
    """Qator butunlay dastur kodimi? Oddiy gap (";" bilan tugasa ham) kod hisoblanmaydi."""
    if not qator.strip() or not _KOD_QATORI.match(qator):
        return False
    sozlar = re.findall(r"[A-Za-z]{2,}", re.sub(r"([\"']).*?\1|//.*|#.*", "", qator))
    belgilar = len(re.findall(r"[=(){}\[\]<>_:;]|\+\+|--", qator))
    return len(sozlar) <= 3 + 2 * belgilar and not (belgilar <= 1 and len(sozlar) > 3)
