from yaappu.asai import asai_options, parse_asais
from yaappu.tokenize import tokenize


def test_alabedhai_is_one_asai():
    opts = asai_options(tokenize("ஓஓதல்"), 0)
    alab = [a for a, _ in opts if a.alabedhai]
    assert alab
    assert alab[0].glyphs == "ஓஓ"
    assert alab[0].kind == "ner"


def test_aa_a_elongation():
    asais = parse_asais(tokenize("ஆஅ"))
    assert len(asais) == 1
    assert asais[0].alabedhai
    assert asais[0].kind == "ner"


def test_nedil_kural_still_splits_kaadu():
    asais = parse_asais(tokenize("காடு"))
    assert [a.kind for a in asais] == ["ner", "ner"]
    assert [a.glyphs for a in asais] == ["கா", "டு"]
