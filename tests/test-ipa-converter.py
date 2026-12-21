from ipa-converter import IpaConverterEngine


def test_kosovan_turkish_no_chain_bug():
    engine = IpaConverterEngine()
    result = engine.convert("üzlemişım bakam pasta nasıl yapıli", "tr", "kosova")
    assert result == "yzlemiʃɯm bakam pasta nasɯl japɯli"


def test_standard_turkish_dark_l_and_slashes():
    engine = IpaConverterEngine()
    # Single word -> wrapped in /.../
    assert engine.convert("üzür", "tr", "standart") == "/yzyɾ/"
    # Back vowel + l -> dark l (ɫ)
    assert engine.convert("kal", "tr", "standart") == "/kaɫ/"


def test_turkish_uppercase_i_folding():
    engine = IpaConverterEngine()
    assert engine.convert("İstanbul", "tr", "standart") == "/istanbuɫ/"
    assert engine.convert("Işık", "tr", "standart") == "/ɯʃɯk/"


def test_albanian_conversion():
    engine = IpaConverterEngine()
    assert engine.convert("shqip", "sq") == "/ʃcip/"
    assert engine.convert("xhaxha", "sq") == "/d͡ʒad͡ʒa/"


def test_serbian_latin_and_cyrillic():
    engine = IpaConverterEngine()
    assert engine.convert("ljubav", "sr") == "/ʎubav/"
    assert engine.convert("љубав", "sr") == "/ʎubav/"


def test_slash_rule_for_phrases_vs_sentences():
    engine = IpaConverterEngine()
    # 2 words without punctuation -> slashes
    assert engine.convert("iyi günler", "tr", "kosova") == "/iji gynler/"
    # 3+ words -> no slashes
    assert engine.convert("iyi günler arkadaş", "tr", "kosova") == "iji gynler arkadaʃ"
    # Sentence punctuation -> no slashes
    assert engine.convert("Merhaba!", "tr", "kosova") == "merhaba!"