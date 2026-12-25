"""Turns written text into the words a person would say: numbers, money, dates, times, phone numbers, English.

normalize("कुल ₹1,25,000 due है", "hi") -> "कुल एक लाख पच्चीस हज़ार रुपये ड्यू है"

Hindi numbers become words here. For the other languages, crore/lakh/thousand become words and the parts
below 1000 stay as digits, because espeak-ng (which reads those voices) already knows them.
"""
from __future__ import annotations

import re
import unicodedata

from .langdata import HINDI_0_99, JOINED, LANGS, ONE, SINGLE, SCRIPT_BASE, SCRIPT_LANG, Lang
from .translit import deva_to, is_roman_hindi, roman_word, spell

_NATIVE_DIGITS = {b + 0x66 + i: str(i) for b in SCRIPT_BASE.values() for i in range(10)}
_CLEAN = {**_NATIVE_DIGITS, 0x200B: None, 0xFEFF: None, 0x00AD: None, 0x00A0: " ", ord("“"): '"', ord("”"): '"',
          ord("‘"): "'", ord("’"): "'", ord("…"): "...", ord("॥"): "।", ord("–"): "-", ord("—"): ","}
NUM = r"\d+(?:,\d+)*(?:\.\d+)?"
_END = r"(?![\d])"


def dominant_script(text: str) -> str | None:
    counts = {s: sum(b <= ord(c) < b + 0x80 and c not in "।॥" for c in text) for s, b in SCRIPT_BASE.items()}
    best = max(counts, key=counts.get)
    return best if counts[best] else None


def detect_language(text: str) -> str:
    """Language by script. Devanagari and Roman text count as Hindi."""
    return SCRIPT_LANG[dominant_script(text) or "Deva"]


# ---------- numbers ----------
def number_words(n: int, lang: Lang) -> str:
    if n < 0:
        return f"{lang.minus} {number_words(-n, lang)}"
    hindi = lang.code == "hi"
    if n < (100 if hindi else 1000):
        return HINDI_0_99[n] if hindi else str(n)
    parts = []
    for size, word in ((10_000_000, lang.crore), (100_000, lang.lakh), (1000, lang.thousand)):
        if n >= size:
            q, n = divmod(n, size)
            if q == 1:
                said = SINGLE.get(lang.code, {}).get(word) or f"{ONE[lang.code]} {word}"
            else:
                said = f"{number_words(q, lang)} {word}"
            if n and word in JOINED.get(lang.code, {}):
                said = said.replace(word, JOINED[lang.code][word])
            parts.append(said)
    if n >= 100 and hindi:
        q, n = divmod(n, 100)
        parts.append(f"{HINDI_0_99[q]} सौ")
    if n:
        parts.append(number_words(n, lang))
    return " ".join(parts)


def say_digits(s: str, lang: Lang) -> str:
    return " ".join(lang.digits[int(c)] for c in s if c.isdigit())


def say_number(s: str, lang: Lang) -> str:
    whole, _, frac = s.replace(",", "").partition(".")
    if len(whole) > 12 or (len(whole) > 1 and whole[0] == "0"):
        words = say_digits(whole, lang)
    else:
        words = number_words(int(whole or 0), lang)
    return f"{words} {lang.point} {say_digits(frac, lang)}" if frac else words


def say_year(y: int, lang: Lang) -> str:
    if lang.code == "hi" and 1100 <= y <= 1999 and y % 1000 >= 100:
        rest = f" {HINDI_0_99[y % 100]}" if y % 100 else ""
        return f"{HINDI_0_99[y // 100]} सौ{rest}"
    return number_words(y, lang)


def _phone(m: re.Match, lang: Lang) -> str:
    d = re.sub(r"\D", "", m[0])
    head = ""
    if m[0].lstrip().startswith("+") or len(d) == 12:
        head, d = f"{lang.plus} {say_digits(d[:-10], lang)}, ", d[-10:]
    return f" {head}{say_digits(d[:5], lang)}, {say_digits(d[5:], lang)} "


def _money(symbol: str, amount: str, scale: str, lang: Lang) -> str:
    dollars = symbol == "$"
    unit = lang.dollars if dollars else lang.rupees
    if scale:
        return f"{say_number(amount, lang)} {scale} {unit}"
    whole, _, frac = amount.replace(",", "").partition(".")
    if frac and not dollars and len(frac) <= 2:
        paise = int(frac.ljust(2, "0"))
        tail = f" {lang.and_} {number_words(paise, lang)} {lang.paise}" if paise else ""
        return f"{number_words(int(whole), lang)} {lang.rupees}{tail}"
    if whole == "1" and not frac and not dollars:
        unit = lang.rupee
    return f"{say_number(amount, lang)} {unit}"


def _date(d: int, m: int, y: str | None, lang: Lang, raw: str) -> str:
    if not (1 <= d <= 31 and 1 <= m <= 12):
        return raw
    year = ""
    if y:
        year = " " + say_year(int(y) + (2000 if len(y) == 2 else 0), lang)
    return f" {number_words(d, lang)} {lang.months[m - 1]}{year} "


def _time(h: int, mi: int, half: str, lang: Lang, raw: str) -> str:
    if h > 23 or mi > 59:
        return raw
    if not half and h >= 12:
        half = "pm"
    prefix = ""
    if half:
        pm = half[0].lower() == "p"
        h24 = h % 12 + (12 if pm else 0) if h <= 12 else h
        prefix = (lang.pm if pm else lang.am) + " "
        if lang.code == "hi":
            prefix = ("रात" if h24 >= 20 or h24 < 4 else "सुबह" if h24 < 12 else "दोपहर" if h24 < 16 else "शाम") + " "
        h = h24 % 12 or 12
    hour = number_words(h, lang)
    if not mi:
        return f" {prefix}{hour} {lang.oclock} "
    if lang.code == "hi" and mi == 30 and h > 2:
        return f" {prefix}साढ़े {hour} बजे "
    return f" {prefix}{hour} {lang.hour} {number_words(mi, lang)} {lang.minute} "


_MONTH_EN = "jan feb mar apr may jun jul aug sep oct nov dec".split()
_ORDINAL_HI = {1: "पहला", 2: "दूसरा", 3: "तीसरा", 4: "चौथा", 6: "छठा"}
_SCALES = {"crore": "crore", "crores": "crore", "cr": "crore", "lakh": "lakh", "lakhs": "lakh", "lac": "lakh",
           "k": "thousand", "thousand": "thousand"}


def _expand_numbers(t: str, lang: Lang) -> str:
    sub = lambda pat, fn, s, flags=re.I: re.sub(pat, fn, s, flags=flags)  # noqa: E731
    scale_word = lambda s: getattr(lang, _SCALES[s.lower()]) if s else ""  # noqa: E731
    scales = "|".join(sorted(_SCALES, key=len, reverse=True))

    # codes are read digit by digit
    t = sub(r"\b(otp|pin|pincode|pin code|cvv|code|ओटीपी|पिन|पिन कोड|कोड)(\W+(?:\w+\W+){0,2}?)(\d{3,8})\b",
            lambda m: f"{m[1]}{m[2]}{say_digits(m[3], lang)}", t)
    # phone numbers
    t = sub(r"(?<![\d.,])(?:\+91[\s-]?|\+?91[\s-]|0)?[6-9]\d{4}[\s-]?\d{5}(?![\d]|[.,]\d)", lambda m: _phone(m, lang), t)
    t = sub(r"(?<!\d)1800[\s-]?\d{3}[\s-]?\d{3,4}(?!\d)", lambda m: say_digits(m[0], lang), t)
    # money
    t = sub(rf"(₹|\$|\brs\.?|\binr)\s*({NUM})(?:\s*({scales})\b)?(?:\s*/-)?(?:\s*(?:रुपये|रुपए|rupees))?",
            lambda m: f" {_money(m[1], m[2], scale_word(m[3]), lang)} ", t)
    t = sub(rf"({NUM})\s*/-", lambda m: _money("₹", m[1], "", lang), t)
    # dates
    t = sub(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", lambda m: _date(int(m[3]), int(m[2]), m[1], lang, m[0]), t)
    t = sub(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})\b", lambda m: _date(int(m[1]), int(m[2]), m[3], lang, m[0]), t)
    t = sub(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({'|'.join(_MONTH_EN)})[a-z]*\.?(?:,?\s+(\d{{4}}))?\b",
            lambda m: _date(int(m[1]), _MONTH_EN.index(m[2].lower()) + 1, m[3], lang, m[0]), t)
    # times
    t = sub(r"\b(\d{1,2}):(\d{2})(?::\d{2})?(?:\s*([ap])\.?m\b\.?)?(?:\s*बजे)?",
            lambda m: _time(int(m[1]), int(m[2]), m[3] or "", lang, m[0]), t)
    t = sub(r"\b(\d{1,2})\s*([ap])\.?m\b\.?(?:\s*बजे)?", lambda m: _time(int(m[1]), 0, m[2], lang, m[0]), t)
    # 12% , 3.5 lakh
    t = sub(rf"({NUM})\s*%", lambda m: (f"{lang.percent} {say_number(m[1], lang)}" if lang.code == "kn"
                                       else f"{say_number(m[1], lang)} {lang.percent}"), t)
    t = sub(rf"({NUM})\s*({scales})\b", lambda m: f"{say_number(m[1], lang)} {scale_word(m[2])}", t)
    if lang.code == "hi":
        t = sub(r"\b(\d+)\s?(?:वां|वाँ|वीं|वें)", lambda m: number_words(int(m[1]), lang) + m[0].lstrip("0123456789 "), t)
        t = sub(r"\b(\d+)(?:st|nd|rd|th)\b",
                lambda m: _ORDINAL_HI.get(int(m[1])) or number_words(int(m[1]), lang) + "वाँ", t)
        t = sub(r"\b(1[1-9]\d\d)(?=\s*(?:में|से|तक|के|की|का|ई)(?:\s|$))|(?<=सन )(\d{4})\b",
                lambda m: say_year(int(m[1] or m[2]), lang), t)
    else:
        t = sub(r"\b(\d+)(?:st|nd|rd|th)\b", r"\1", t)
    # ranges, signs, plain numbers
    t = sub(rf"({NUM})\s*-\s*(?={NUM})", lambda m: f"{m[1]} {lang.to} ", t)
    t = sub(rf"(?<![\w.])-(?={NUM})", f"{lang.minus} ", t)
    # a digit glued to letters ("2BHK", "10वीं") becomes its own word
    t = sub(rf"{NUM}", lambda m: f" {say_number(m[0], lang)} ", t)
    return t


# ---------- Roman words ----------
_ROMAN_RUN = re.compile(r"[A-Za-z][A-Za-z']*(?:[ \t]+[A-Za-z][A-Za-z']*)*")
_VOWEL = re.compile("[aeiouy]", re.I)
_SPOKEN_ACRONYMS = {"PAN", "PIN", "SIM", "NASA", "COVID", "AADHAAR", "RAM", "ROM", "WIFI", "OK", "APP", "SHRIBI"}


def _is_acronym(w: str, shouting: bool) -> bool:
    if w.upper() in _SPOKEN_ACRONYMS:
        return False
    return len(w) == 1 and w not in "aI" or (w.isupper() and 2 <= len(w) <= 5 and not shouting) or (
        len(w) > 1 and w.isalpha() and not _VOWEL.search(w) and len(w) <= 5)


def _romans(t: str, lang: Lang) -> str:
    from .langdata import ENGLISH
    from .names import known_name
    words = re.findall(r"[A-Za-z']+", t)
    long = [w for w in words if len(w) > 1]
    shouting = len(long) > 3 and all(w.isupper() for w in long)
    # in Hindi text an unknown Roman word may be Hindi; elsewhere it is English unless the words say otherwise
    hindi = bool(words) and (is_roman_hindi(words) or (lang.code == "hi" and dominant_script(t) == "Deva"))

    mostly_hindi = bool(words) and is_roman_hindi(words, 0.5)

    def one(w: str, is_name: bool) -> str:
        w = w.strip("'")
        if not w:
            return ""
        if w.lower() not in ENGLISH and not known_name(w) and _is_acronym(w, shouting):
            return spell(w)
        return roman_word(w, hindi, mostly_hindi, is_name)

    def run(m: re.Match) -> str:
        ws = m[0].split()
        ji = re.match(r"[ \t]*जी(?![ऀ-ॿ])", t[m.end():])
        after = ws[1:] + ["ji" if ji else ""]
        # "Udit ji", "Udit Sharma": a capitalised word before "ji" or beside a known name is a name too
        names = [bool(w[:1].isupper() and (nxt.lower() == "ji" or known_name(nxt) or known_name(prev)
                                           or nxt[:1].isupper() and after[i + 1:i + 2] in (["ji"], ["Ji"])))
                 for i, (prev, w, nxt) in enumerate(zip(["", *ws], ws, after))]
        said = " ".join(map(one, ws, names))
        return " ".join(deva_to(w, lang.script) for w in said.split())

    return _ROMAN_RUN.sub(run, t)


def _foreign_scripts(t: str, lang: Lang) -> str:
    """Move letters of another Indian script into the voice's script (the blocks are laid out in parallel)."""
    base = SCRIPT_BASE[lang.script]

    def move(c: str) -> str:
        o = ord(c)
        if c in "।॥" or base <= o < base + 0x80:
            return c
        for b in SCRIPT_BASE.values():
            if b <= o < b + 0x80:
                moved = chr(base + o - b)
                return moved if unicodedata.name(moved, "") else ""
        return c
    return "".join(map(move, t))


def _links(t: str) -> str:
    def say(m: re.Match) -> str:
        s = re.sub(r"^(https?://)?(www\.)?", "", m[0], flags=re.I).rstrip("/")
        return re.sub(r"[/_\-]", " ", s.replace("@", " attherate ").replace(".", " dot "))
    t = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}", say, t, flags=re.I)
    return re.sub(r"(?:https?://|www\.)[^\s,।]+[^\s,।.?!]|\b[a-z0-9-]+\.(?:com|in|org|net|ai|co\.in|gov\.in)\b(?:/\S*)?",
                  say, t, flags=re.I)


def normalize(text: str, language: str = "hi") -> str:
    lang = LANGS[language]
    t = unicodedata.normalize("NFC", text.translate(_CLEAN))
    t = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", " ", t)      # emoji
    t = re.sub(r"[*_#`~|<>\[\]{}\\]+", " ", t)                             # markdown
    for short, full in lang.abbreviations.items():
        t = re.sub(rf"(?<!\w){re.escape(short)}(?=\s|\d|$)", full + " ", t)
    t = _links(t)
    t = _expand_numbers(t, lang)
    t = t.replace("&", f" {lang.and_} ").replace("@", " at ").replace("+", f" {lang.plus} ").replace("%", f" {lang.percent} ")
    if lang.code == "hi":
        t = re.sub(r"बजे\s+पर(?!\w)", "बजे", t)
    t = _romans(t, lang)
    t = _foreign_scripts(t, lang)
    t = re.sub(r"[()\"/=^]+", " ", t)
    t = re.sub(r"\s+([,.;:?!।])", r"\1", re.sub(r"[ \t]+", " ", t))
    return unicodedata.normalize("NFC", t).strip()


_SENTENCE = re.compile(r"[^।.?!\n]+[।.?!]*|[।.?!]+")


def split_sentences(text: str, limit: int = 180) -> list[str]:
    """Sentences, with long ones cut at commas or spaces so audio can start early and stay stable."""
    out = []
    for s in (m[0].strip() for m in _SENTENCE.finditer(text)):
        while len(s) > limit:
            cut = max(s.rfind(c, 40, limit) for c in ",;:")
            cut = cut if cut > 0 else s.rfind(" ", 0, limit)
            cut = cut if cut > 0 else limit - 1
            out.append(s[:cut + 1].strip())
            s = s[cut + 1:].strip()
        if re.search(r"\w", s):
            out.append(s)
    return out
