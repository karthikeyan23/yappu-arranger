from yaappu.asai import asai_options, bits_of, has_intervening_otru, parse_asais
from yaappu.tokenize import tokenize


def bits(text: str) -> tuple[int, ...]:
    return bits_of(parse_asais(tokenize(text)))


def patterns(text: str) -> list[str]:
    return [a.pattern for a in parse_asais(tokenize(text))]


def test_ner_single_kural_or_nedil():
    assert bits("ஆ") == (1,)
    assert bits("க") == (1,)
    assert bits("கா") == (1,)


def test_nirai_kural_kural_or_kural_nedil():
    assert bits("அக") == (0,)
    assert bits("அகா") == (0,)
    assert parse_asais(tokenize("அக"))[0].kind == "nirai"
    assert parse_asais(tokenize("அகா"))[0].pattern == "Kural+Nedil"


def test_nedil_cannot_start_nirai():
    assert bits("ஆக") == (1, 1)
    assert bits("ஆகா") == (1, 1)


def test_third_vowel_starts_new_asai():
    assert bits("அகர") == (0, 1)
    assert bits("கபச") == bits("அகர")
    assert bits("கபசட") == bits("அகரம") == (0, 0)


def test_trailing_otru_absorbs():
    asais = parse_asais(tokenize("அக்"))
    assert len(asais) == 1
    assert asais[0].kind == "ner"
    assert asais[0].pattern == "Kural+Otru"
    assert bits("அகத்") == (0,)
    assert parse_asais(tokenize("அகத்"))[0].pattern == "Kural+Kural+Otru"


def test_aytham_is_otru():
    asais = parse_asais(tokenize("அஃ"))
    assert asais[0].kind == "ner"
    assert "Otru" in asais[0].pattern


def test_kural_otru_kural_is_ambiguous():
    opts = asai_options(tokenize("கற்க"), 0)
    kinds = {asai.glyphs: asai.kind for asai, _ in opts}
    assert kinds["கற்"] == "ner"
    assert kinds["கற்க"] == "nirai"
    packed = next(asai for asai, _ in opts if asai.glyphs == "கற்க")
    split = next(asai for asai, _ in opts if asai.glyphs == "கற்")
    assert has_intervening_otru(packed)
    assert not has_intervening_otru(split)
    trailing = parse_asais(tokenize("அகத்"))[0]
    assert trailing.kind == "nirai"
    assert not has_intervening_otru(trailing)


def test_otru_like_override_merges():
    tokens = tokenize("உலகு")
    default = parse_asais(tokens)
    assert bits_of(default) == (0, 1)
    ku = next(t for t in tokens if t.glyph == "கு")
    merged = parse_asais(tokens, otru_like={ku.index})
    assert bits_of(merged) == (0,)
    assert merged[0].glyphs == "உலகு"
