from yaappu.asai import bits_of, build_lattice, parse_asais, syllabify
from yaappu.tokenize import tokenize


def bits(text: str) -> tuple[int, ...]:
    return bits_of(parse_asais(tokenize(text)))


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


def test_kural_with_otru_is_already_ner():
    """கற் is a closed short syllable: நேர். It never pairs forward into நிரை."""
    asais = parse_asais(tokenize("கற்க"))
    assert [a.glyphs for a in asais] == ["கற்", "க"]
    assert bits("கற்க") == (1, 1)
    assert bits("கற்பவை") == (1, 0)  # கற்|பவை


def test_nirai_with_closed_second_syllable():
    assert bits("முதற்") == (0,)
    assert bits("எழுத்") == (0,)
    assert bits("கசடறக்") == (0, 0)


def test_nirai_never_crosses_a_word_gap():
    assert bits("அக") == (0,)
    assert bits("அ க") == (1, 1)
    assert bits("அகர முதல") == (0, 1, 0, 1)


def test_syllables_carry_word_and_line():
    sylls = syllabify(tokenize("கற்க கசட\nஅறக்"))
    assert [s.word for s in sylls] == [0, 0, 1, 1, 1, 2, 2]
    assert [s.line for s in sylls] == [0, 0, 0, 0, 0, 1, 1]
    assert sylls[1].last_in_word and not sylls[0].last_in_word


def test_unspaced_text_may_guess_a_word_end():
    """A long unbroken run offers 'short open syllable ends a word' at a cost."""
    tokens = tokenize("கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக")
    lattice = build_lattice(tokens)
    assert not lattice.spaced
    breaks = [e for edges in lattice.edges for e in edges if e.cost and e.kind == "ner"]
    assert breaks


def test_kutriyalukaram_has_two_readings():
    tokens = tokenize("உலகு")
    default = parse_asais(tokens)
    assert bits_of(default) == (0,)
    assert default[0].glyphs == "உலகு"
    assert default[0].kutriyal
    lattice = build_lattice(tokens)
    spans = {(e.start, e.end, e.kind, bool(e.absorbed)) for edges in lattice.edges for e in edges}
    assert (0, 2, "nirai", False) in spans  # உல
    assert (0, 3, "nirai", True) in spans  # உலகு


def test_muttriyalukaram_stays_full():
    for word in ("அது", "பசு", "படு"):
        assert not any(s.kutriyal for s in syllabify(tokenize(word))), word
    assert bits("அது") == (0,)


def test_standalone_uyir_starts_a_word():
    """தனி உயிர் never sits inside a word, so continuous text breaks before it."""
    sylls = syllabify(tokenize("நிற்கஅதற்குத்தக"))
    words = [s.word for s in sylls]
    assert words == [0, 0, 1, 1, 1, 1, 1]
    assert bits_of(parse_asais(tokenize("நிற்கஅதற்குத்தக"))) == (1, 1, 0, 1, 0)


def test_alabedhai_vowel_does_not_start_a_word():
    sylls = syllabify(tokenize("தொழாஅர்"))
    assert len({s.word for s in sylls}) == 1


def test_word_edge_phonotactics():
    from yaappu.asai import boundary_possible

    t = tokenize("கற்ககசடறக்கற்பவைலமன்கு")
    by_glyph = {}
    for tok in t:
        by_glyph.setdefault(tok.glyph, tok)
    # வல்லின ஒற்று ends a word only when the next word doubles it (கசடறக் கற்பவை).
    assert boundary_possible(by_glyph["க்"], by_glyph["க"])
    assert not boundary_possible(by_glyph["ற்"], by_glyph["ப"])
    # ல cannot start a word; ன் can end one.
    assert not boundary_possible(by_glyph["வை"], by_glyph["ல"])
    assert boundary_possible(by_glyph["ன்"], by_glyph["கு"])
