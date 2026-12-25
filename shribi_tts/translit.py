"""Roman -> Devanagari (English via IPA, Roman Hindi via rules) and Devanagari -> other Indian scripts."""
from __future__ import annotations

import re
from functools import lru_cache

from .espeak import ipa
from .langdata import AMBIGUOUS_ROMAN, ENGLISH, ROMAN_HINDI, SCRIPT_BASE
from .names import indian_ending, indian_spelling, known_name

VIRAMA = "\u094d"
LETTERS = dict(zip("abcdefghijklmnopqrstuvwxyz",
                   "ए बी सी डी ई एफ़ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी डब्ल्यू एक्स वाई ज़ेड".split()))

# vowel -> (independent letter, sign after a consonant)
V = {"a": ("अ", ""), "aa": ("आ", "ा"), "i": ("इ", "ि"), "ii": ("ई", "ी"), "u": ("उ", "ु"), "uu": ("ऊ", "ू"),
     "e": ("ए", "े"), "ai": ("ऐ", "ै"), "o": ("ओ", "ो"), "au": ("औ", "ौ"), "ao": ("ऑ", "ॉ")}

# IPA symbol -> ("v", vowel keys...) or ("c", consonants). Longest match first.
IPA = {
    "tʃ": ("c", "च"), "dʒ": ("c", "ज"), "aɪ": ("v", "aa", "i"), "aʊ": ("v", "aa", "u"), "ɔɪ": ("v", "ao", "i"),
    "eɪ": ("v", "e"), "oʊ": ("v", "o"), "əʊ": ("v", "o"), "iː": ("v", "ii"), "uː": ("v", "uu"), "ɑː": ("v", "aa"),
    "ɔː": ("v", "ao"), "ɜː": ("vr",), "əl": ("vl",), "ɚ": ("vr",), "ɝ": ("vr",), "oː": ("v", "o"), "aː": ("v", "aa"),
    "ɪ": ("v", "i"), "i": ("v", "ii"), "ᵻ": ("v", "i"), "ʊ": ("v", "u"), "u": ("v", "uu"), "ɛ": ("v", "e"), "e": ("v", "e"),
    "æ": ("v", "ai"), "ʌ": ("v", "a"), "ə": ("v", "a"), "ɐ": ("v", "a"), "a": ("v", "aa"), "ɑ": ("v", "aa"),
    "ɒ": ("v", "ao"), "ɔ": ("v", "ao"), "o": ("v", "o"),
    "p": ("c", "प"), "b": ("c", "ब"), "t": ("c", "ट"), "ɾ": ("c", "ट"), "d": ("c", "ड"), "k": ("c", "क"), "g": ("c", "ग"),
    "ɡ": ("c", "ग"), "f": ("c", "फ़"), "v": ("c", "व"), "θ": ("c", "थ"), "ð": ("c", "द"), "s": ("c", "स"), "z": ("c", "ज़"),
    "ʃ": ("c", "श"), "ʒ": ("c", "ज़"), "h": ("c", "ह"), "m": ("c", "म"), "n": ("c", "न"), "ŋ": ("ng",), "l": ("c", "ल"),
    "ɫ": ("c", "ल"), "ɹ": ("c", "र"), "r": ("c", "र"), "j": ("c", "य"), "w": ("c", "व"), "x": ("c", "ख"), "ʔ": ("c", "ट"),
}
_IPA_RE = re.compile("|".join(sorted(map(re.escape, IPA), key=len, reverse=True)))


class _Writer:
    """Joins consonants and vowels into Devanagari syllables."""

    def __init__(self):
        self.out: list[str] = []
        self.bare = False          # last thing written is a consonant that has no vowel yet

    def cons(self, c: str):
        if self.bare:
            self.out.append(VIRAMA)
        self.out.append(c)
        self.bare = True

    def vowel(self, key: str):
        self.out.append(V[key][1 if self.bare else 0])
        self.bare = False

    def anusvara(self):
        if self.bare:
            self.out.append(VIRAMA + "न")
        else:
            self.out.append("ं")
            self.bare = False


@lru_cache(4096)
def english_word(word: str) -> str:
    """An English word in Devanagari, spelled the way it sounds."""
    w = word.lower().replace("’", "'")
    if w in ENGLISH:
        return ENGLISH[w]
    if w.endswith("s") and w[:-1] in ENGLISH and len(w) > 4:
        return ENGLISH[w[:-1]] + "्स"if ENGLISH[w[:-1]][-1] in "कपटतल" else ENGLISH[w[:-1]] + "ज़"
    sounds = [IPA[m] for m in _IPA_RE.findall(re.sub("[ˈˌ]", "", ipa(w, "en-us")))]
    wr = _Writer()
    for i, s in enumerate(sounds):
        last, nxt = i == len(sounds) - 1, sounds[i + 1] if i + 1 < len(sounds) else None
        if s[0] == "c":
            if s[1] == "न" and nxt and nxt[0] == "c" and nxt[1] in "टडचजकगसफ़" and not wr.bare and wr.out:
                wr.anusvara()
            else:
                wr.cons(s[1])
        elif s[0] == "ng":
            wr.anusvara()
            if last or not (nxt[0] == "c" and nxt[1] in "कग"):
                wr.cons("ग")
        elif s[0] in ("vr", "vl"):
            wr.vowel("a")
            wr.cons("र" if s[0] == "vr" else "ल")
        else:
            keys = s[1:]
            if keys == ("a",) and last and wr.bare:
                keys = ("aa",)             # data, camera
            for k in keys:
                wr.vowel(k)
    return "".join(wr.out) or word


_ROMAN = [("chh", "छ"), ("ksh", "क्ष"), ("gy", "ज्ञ"), ("kh", "ख"), ("gh", "घ"), ("ch", "च"), ("jh", "झ"), ("th", "थ"),
          ("dh", "ध"), ("ph", "फ"), ("bh", "भ"), ("sh", "श"), ("k", "क"), ("g", "ग"), ("c", "क"), ("j", "ज"), ("t", "त"),
          ("d", "द"), ("n", "न"), ("p", "प"), ("f", "फ़"), ("b", "ब"), ("m", "म"), ("y", "य"), ("r", "र"), ("l", "ल"),
          ("v", "व"), ("w", "व"), ("s", "स"), ("h", "ह"), ("z", "ज़"), ("q", "क़"), ("x", "क्स")]
_ROMAN_V = [("aa", "aa"), ("ai", "ai"), ("au", "au"), ("ee", "ii"), ("ii", "ii"), ("oo", "uu"), ("uu", "uu"), ("ei", "e"),
            ("a", "a"), ("i", "i"), ("u", "u"), ("e", "e"), ("o", "o")]


_ENDINGS = [("unga", "ऊँगा"), ("ungi", "ऊँगी"), ("yenge", "एँगे"), ("yengi", "एँगी"), ("yega", "एगा"), ("yegi", "एगी"),
            ("iyega", "इएगा"), ("iye", "इए"), ("ai", "आई")]


_SIGNS = "ािे"
_SIGN = {"ऊ": "ू", "ए": "े", "इ": "ि", "आ": "ा"}


def _conjunct(a: str, b: str) -> bool:
    """True when two consonants typed together are normally written joined in Hindi."""
    if a == b or a + b in ("cch", "chchh", "tth", "ddh", "kkh"):
        return True
    return {"y": a in ("k", "n", "p", "d", "dh", "t", "v"), "r": a in ("p", "k", "t", "d", "g", "b", "sh"),
            "v": a in ("s", "t", "d"), "w": a in ("s", "t", "d"), "t": a in ("s", "sh"), "th": a in ("s", "sh"),
            "k": a in ("s", "sh"), "p": a == "s"}.get(b, False)


def roman_hindi_word(word: str) -> str:
    """Best guess at the Devanagari for a Hindi word typed in Roman letters (e.g. samjhaunga)."""
    w = word.lower()
    if w in ROMAN_HINDI:
        return ROMAN_HINDI[w]
    for end, deva in _ENDINGS:                 # samjha+unga, bata+yenge
        if w.endswith(end) and len(w) > len(end) + 1:
            stem = roman_hindi_word(w[:-len(end)])
            return stem + (_SIGN[deva[0]] + deva[1:] if _CONS.match(stem[-1]) else deva)
    w = re.sub("(?<=[b-df-hj-np-tvwz])y$", "i", w).replace("ck", "k")      # Vicky, Rocky
    wr, i, prev = _Writer(), 0, ""
    while i < len(w):
        for src, key in _ROMAN_V:
            if w.startswith(src, i):
                i += len(src)
                if i == len(w):            # final vowels are long: karta, nadi
                    key = {"a": "aa", "i": "ii", "u": "uu"}.get(key, key)
                wr.vowel(key)
                prev = ""
                break
        else:
            for src, c in _ROMAN:
                if w.startswith(src, i):
                    i += len(src)
                    if not wr.bare and wr.out and i < len(w) and w[i] in {"n": "gkcjtdsz", "m": "bp"}.get(src, ""):
                        wr.anusvara()
                    else:
                        if wr.bare and not _conjunct(prev, src):
                            wr.vowel("a")      # samajhna: the "a" between consonants is often not typed
                        wr.cons(c)
                    prev = src
                    break
            else:
                i += 1
    return "".join(wr.out)


_HINDI_SHAPE = re.compile(r"(unga|ungi|enge|ega|egi|oge|iye|iyega|aana|aata|aati|aate|aiye|aaya|aayi|kar)$|^(bh|dh|jh|chh)|aa|chh")


# only short a/i/u vowels between single consonants, no English-looking spelling: madad, fursat, garam
_PLAIN_HINDI = re.compile(r"(?:(?:[bcdgjkpt]h|sh|[bdfgjklmnprstvz])[aiu]){2,}(?:[bdgkpt]h|sh|[dklmnrtz])?")

# milte, dekhna, sunti, likha
_HINDI_VERB = re.compile(r"[bcdghjklmnprstvu][a-z]*[bdghjklmnrt](?:t[aei]|n[aei]|kar)|(?:likh|dekh|rakh|soch|bech)[aieo]?")


def name_word(word: str) -> str | None:
    """Devanagari for a word that is, or looks like, an Indian name; None when it reads as English."""
    if name := known_name(word):
        return name
    if word.lower() in ENGLISH:
        return None
    if parts := indian_ending(word):
        stem, end = known_name(parts[0]) or roman_hindi_word(parts[0]), parts[1]
        if not _CONS.match(stem.rstrip("़")[-1]) and end[0] in _SIGNS:
            return None
        return stem + end
    return roman_hindi_word(word) if indian_spelling(word) else None


def roman_word(word: str, hindi_context: bool, mostly_hindi: bool = False, is_name: bool = False) -> str:
    """Devanagari for a Roman word, deciding between Hindi and English. `is_name`: the words around it say it is a name."""
    w = word.lower()
    if is_name and w not in ENGLISH and w not in ROMAN_HINDI:
        return name_word(word) or roman_hindi_word(word)
    if w in ROMAN_HINDI and (hindi_context or w not in AMBIGUOUS_ROMAN):
        return ROMAN_HINDI[w]
    if w.endswith("'s") and (name := name_word(word[:-2])):       # Kunal's
        return name + (VIRAMA + "स" if _CONS.match(name[-1]) else "ज़")
    if w not in ENGLISH and (name := name_word(word)):
        return name
    if w not in ENGLISH and hindi_context and len(w) > 3 and _HINDI_SHAPE.search(w):
        return roman_hindi_word(w)
    if w not in ENGLISH and mostly_hindi and (_PLAIN_HINDI.fullmatch(w) or _HINDI_VERB.fullmatch(w)):
        return roman_hindi_word(w)
    return english_word(w)


def is_roman_hindi(words: list[str], share: float = 0.2) -> bool:
    """True when a run of Roman words reads as Hindi rather than English."""
    hits = sum(w.lower() in ROMAN_HINDI and w.lower() not in AMBIGUOUS_ROMAN for w in words)
    return hits >= 1 and hits / len(words) >= share


def spell(letters: str) -> str:
    return " ".join(LETTERS[c] for c in letters.lower() if c in LETTERS)


# letters a script lacks -> the nearest one it has, still in Devanagari
_NEAREST = {
    "Beng": {"ॉ": "\u094b", "ऑ": "अ", "व": "भ", "ळ": "ल"},
    "Gujr": {},
    "Taml": {"ॉ": "ा", "ऑ": "आ", "ख": "क", "ग": "क", "घ": "क", "छ": "च", "झ": "ज", "ठ": "ट", "ड": "ट", "ढ": "ट", "थ": "त",
             "द": "त", "ध": "त", "फ": "प", "ब": "प", "भ": "प", "श": "ष", "ऋ": "रि", "ृ": "्रि", "ँ": "ं"},
    "Telu": {"ॉ": "ा", "ऑ": "आ"}, "Knda": {"ॉ": "ा", "ऑ": "आ", "ँ": "ं"}, "Mlym": {"ॉ": "ो", "ऑ": "ओ", "ँ": "ं"},
}
_CLASS_NASAL = {**dict.fromkeys("कखगघ", "ङ"), **dict.fromkeys("चछजझ", "ञ"), **dict.fromkeys("टठडढ", "ण"),
                **dict.fromkeys("तथदध", "न"), **dict.fromkeys("पफबभ", "म")}
_CONS = re.compile("[क-ह]")


def deva_to(text: str, script: str) -> str:
    """Rewrite one Devanagari word in another script."""
    if script == "Deva":
        return text
    text = text.replace("़", "").replace("ज़", "ज").replace("फ़", "फ").replace("ड़", "ड").replace("ढ़", "ढ")
    if script in ("Taml", "Telu", "Knda", "Mlym") and _CONS.match(text[-1:]):
        text += VIRAMA                       # these scripts do not drop the final vowel by themselves
    if script in ("Taml", "Mlym"):           # a single ट between vowels is read as "d" in these scripts
        text = re.sub("(?<=[अ-औा-ौक-ह])ट(?=[ा-ौक-ह])", "ट्ट", text)
    if script == "Taml":                     # Tamil has no anusvara; it writes the nasal letter
        text = re.sub("[ंँ]([क-ह])", lambda m: _CLASS_NASAL.get(m[1], "म") + VIRAMA + m[1], text)
        text = re.sub("[ंँ]", "म" + VIRAMA, text)
    text = "".join(_NEAREST[script].get(c, c) for c in text)
    shift = SCRIPT_BASE[script] - SCRIPT_BASE["Deva"]
    out = "".join(chr(ord(c) + shift) if 0x0900 <= ord(c) < 0x0964 else c for c in text)
    return re.sub("ந்(?!த)", "ன்", out) if script == "Taml" else out
