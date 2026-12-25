import re

import pytest

from shribi_tts.langdata import HINDI_0_99, LANGS, SCRIPT_BASE
from shribi_tts.normalize import detect_language, normalize, split_sentences
from shribi_tts.translit import english_word, roman_hindi_word


def test_tables():
    assert len(HINDI_0_99) == 100 and len(set(HINDI_0_99)) == 100
    for lang in LANGS.values():
        assert len(lang.months) == 12 and len(lang.digits) == 10


@pytest.mark.parametrize("text, said", [
    ("0", "शून्य"), ("100", "एक सौ"), ("1,00,00,000", "एक करोड़"), ("99999", "निन्यानवे हज़ार नौ सौ निन्यानवे"),
    ("₹1", "एक रुपया"), ("₹1,25,000.50", "एक लाख पच्चीस हज़ार रुपये और पचास पैसे"), ("₹15,000/-", "पंद्रह हज़ार रुपये"),
    ("Rs. 3.5 crore", "तीन दशमलव पाँच करोड़ रुपये"), ("12.5%", "बारह दशमलव पाँच प्रतिशत"), ("₹१२५", "एक सौ पच्चीस रुपये"),
    ("15/08/2025", "पंद्रह अगस्त दो हज़ार पच्चीस"), ("2025-08-15", "पंद्रह अगस्त दो हज़ार पच्चीस"),
    ("15 Aug 2025", "पंद्रह अगस्त दो हज़ार पच्चीस"), ("सन 1947 में", "सन उन्नीस सौ सैंतालीस में"),
    ("10:30 AM", "सुबह साढ़े दस बजे"), ("5 pm", "शाम पाँच बजे"), ("14:05", "दोपहर दो बजकर पाँच मिनट"),
    ("12:00 am", "रात बारह बजे"), ("OTP 4829", "ओटीपी चार आठ दो नौ"),
    ("9876543210", "नौ आठ सात छह पाँच, चार तीन दो एक शून्य"), ("10-12 दिन", "दस से बारह दिन"), ("10वीं", "दसवीं"),
    ("2BHK", "दो बीएचके"), ("aap kaise hain?", "आप कैसे हैं?"), ("HDFC", "एच डी एफ़ सी"),
    ("main aapki kya madad kar sakta hoon", "मैं आपकी क्या मदद कर सकता हूँ"), ("kal milte hain", "कल मिलते हैं"), ("woh dekhna chahte the", "वह देखना चाहते थे"),
    ("मैं Asha बोल रही हूँ Shribi Technologies से", "मैं आशा बोल रही हूँ श्रीबी टेक्नोलॉजीज़ से"),
    ("Kuldeep Yadav, Vikram", "कुलदीप यादव, विक्रम"), ("VIKRAM ji, Jaipur se", "विक्रम जी, जयपुर से"),
    ("मेरा canal और total", "मेरा कनैल और टोटल"),
    ("99/99/2025", "निन्यानवे निन्यानवे दो हज़ार पच्चीस"),
])
def test_hindi(text, said):
    assert normalize(text, "hi") == said


@pytest.mark.parametrize("lang", LANGS)
def test_only_own_script_left(lang):
    out = normalize("Hello! booking ₹1,25,500.75 on 15/08/2025 at 10:30 AM, 12% off 😀 **OTP** 4821 & नमस्ते வணக்கம்", lang)
    base = SCRIPT_BASE[LANGS[lang].script]
    bad = [c for c in out if c.isalpha() and not base <= ord(c) < base + 0x80]
    assert not bad, out
    if lang == "hi":
        assert not re.search(r"\d", out)


@pytest.mark.parametrize("name, said", [
    ("Kunal", "कुणाल"), ("Kuldeep", "कुलदीप"), ("KUNAL", "कुणाल"), ("Kunalji", "कुणाल जी"), ("Kunal's", "कुणाल्स"),    # listed
    ("Amandeep", "अमनदीप"), ("Mohanlal", "मोहनलाल"), ("Sureshbhai", "सुरेश भाई"),                                  # built from pieces
    ("Tejendra", "तेजेंद्र"), ("Azamgarh", "अज़मगढ़"), ("Faizabad", "फ़ैज़ाबाद"), ("Dhananjay", "धनंजय"),                 # by their shape
    ("Ram", "राम"), ("RAM", "रैम"),
    ("Dorak जी", "दोरक जी"), ("Dorak Sharma", "दोरक शर्मा"), ("Asha booking", "आशा बुकिंग"),                        # by the words around
    ("Jaipur Metro station", "जयपुर मेट्रो स्टेशन"),
])
def test_names(name, said):
    assert normalize(name, "hi") == said


def test_english_words_are_not_names():
    from shribi_tts.translit import name_word
    words = "refresh withdrawal renewal reminder finder hinder program diagram principal municipal want raj_ meeting adhere childhood likelihood"
    assert [w for w in words.split() if name_word(w)] == []


def test_detect_and_split():
    assert [detect_language(t) for t in ("नमस्ते", "வணக்கம்", "hello", "আমি")] == ["hi", "ta", "hi", "bn"]
    parts = split_sentences("एक। दो? " + "शब्द " * 100)
    assert parts[:2] == ["एक।", "दो?"] and all(len(p) <= 180 for p in parts)
    assert "".join(parts[2:]).replace(" ", "") == "शब्द" * 100


def test_translit():
    assert roman_hindi_word("samjhaunga") == "समझाऊँगा" and roman_hindi_word("kamra") == "कमरा"
    assert english_word("computer") == "कंप्यूटर" and english_word("machine") == "मशीन"


def test_join_short():
    from shribi_tts.engine import _join_short
    long = "आपकी बुकिंग कन्फ़र्म हो गई है।"
    assert _join_short(["नमस्ते!", long]) == ["नमस्ते, " + long]
    assert _join_short([long, "ठीक है?"]) == [long[:-1] + ", ठीक है?"]
    assert _join_short(["हाँ।", "जी।"]) == ["हाँ, जी।"] and _join_short(["हाँ।"]) == ["हाँ।"] and _join_short([]) == []
