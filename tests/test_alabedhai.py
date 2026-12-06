from yaappu.asai import bits_of, parse_asais
from yaappu.maathirai import classify_maathirai
from yaappu.tokenize import tokenize


def test_extra_vowel_is_its_own_syllable():
    """தொழாஅர்: தொழா (நிரை) + அர் (நேர்), the shape that makes குறள் 2 a வெண்பா."""
    asais = parse_asais(tokenize("தொழாஅர்"))
    assert [a.glyphs for a in asais] == ["தொழா", "அர்"]
    assert bits_of(asais) == (0, 1)


def test_elongation_vowel_is_flagged_in_maathirai():
    marks = classify_maathirai(tokenize("ஆஅ"))
    assert [m.alabedhai for m in marks] == [False, True]
    assert sum(m.clock for m in marks) == 3.0


def test_nedil_kural_still_splits_kaadai():
    asais = parse_asais(tokenize("காடை"))
    assert [a.kind for a in asais] == ["ner", "ner"]
    assert [a.glyphs for a in asais] == ["கா", "டை"]
