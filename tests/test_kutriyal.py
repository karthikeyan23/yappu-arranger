from yaappu.kutriyal import find_candidates, is_kuril_u
from yaappu.tokenize import tokenize
from yaappu.venpaa import parse_venpaa

KURAL_1 = "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு"


def test_kuril_u_detection():
    tokens = tokenize("குசுடுதுபுறு")
    assert all(is_kuril_u(t) for t in tokens)
    assert not is_kuril_u(tokenize("க")[0])
    assert is_kuril_u(tokenize("உ")[0])


def test_candidates_are_word_final_vallinam_ukaram():
    for word in ("உலகு", "காடு", "வரகு", "எஃகு", "நாக்கு"):
        assert find_candidates(tokenize(word)), word


def test_lone_kuril_plus_ukaram_is_muttriyalukaram():
    for word in ("அது", "பசு", "படு", "தொடு"):
        assert not find_candidates(tokenize(word)), word


def test_ukaram_inside_a_word_is_not_a_candidate():
    assert not find_candidates(tokenize("முதல"))
    assert not find_candidates(tokenize("பகுதி"))


def test_prefer_otru_like_when_both_satisfy():
    result = parse_venpaa(KURAL_1)
    ku = [d for d in result.kutriyal if d.glyph == "கு"]
    assert ku
    assert ku[0].reading == "otru-like"
    assert result.asais[-1].bit == 0
    assert result.asais[-1].glyphs == "உலகு"
    assert result.seers[-1].name == "மலர்"


def test_eetru_kaasu_needs_closing_ukaram():
    """குறள் 5 ends மாட்டு: read as ஒற்று-like it is நாள்; either way it is a valid ஈறு."""
    result = parse_venpaa("இருள்சேர் இருவினையும் சேரா இறைவன்\nபொருள்சேர் புகழ்புரிந்தார் மாட்டு")
    assert result.seers[-1].eetru
    assert result.paa["fits"]
