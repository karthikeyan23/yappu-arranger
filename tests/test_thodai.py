from yaappu.asai import parse_asais
from yaappu.seer import classify_seer
from yaappu.thodai import PATTERNS, ethukai_key, find_thodai, monai_key
from yaappu.tokenize import tokenize
from yaappu.venpaa import parse_venpaa

KURAL_391 = "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக"
KURAL_3 = "மலர்மிசை ஏகினான் மாணடி சேர்ந்தார்\nநிலமிசை நீடுவாழ் வார்"


def seer(word):
    return classify_seer(parse_asais(tokenize(word)))


def test_kural_391_monai_and_ethukai():
    result = parse_venpaa(KURAL_391)
    monai = next(h for h in result.thodai if h.kind == "monai" and h.value == "க")
    assert monai.seer_indices == [0, 1, 2, 3]
    assert monai.pattern == "முற்று"
    ethukai = next(h for h in result.thodai if h.kind == "ethukai" and h.value == "ற")
    adi = next(h for h in result.thodai if h.kind == "adi-ethukai" and h.value == "ற")
    assert ethukai.seer_indices == [0, 2, 3]
    assert adi.seer_indices == [0, 4]
    assert find_thodai(result.seers, result.adis)


def test_mei_does_not_ethukai_with_uyirmei():
    """ற் and று share a மெய், but they are not the same எழுத்து."""
    assert ethukai_key(seer("கற்க")) != ethukai_key(seer("கறுக்க"))
    assert ethukai_key(seer("கற்க")) == ethukai_key(seer("பற்ற"))


def test_ethukai_needs_matching_first_letter_length():
    assert ethukai_key(seer("கற்க")) != ethukai_key(seer("காற்று"))


def test_monai_counts_ina_ezhuthu_as_equal():
    assert monai_key(seer("அகர")) == monai_key(seer("ஆதி")) == monai_key(seer("ஐயம்"))
    assert monai_key(seer("மலர்")) == monai_key(seer("வாழ்"))
    assert monai_key(seer("சேர்ந்")) == monai_key(seer("தாள்"))
    assert monai_key(seer("நிலம்")) == monai_key(seer("ஞாலம்"))
    assert monai_key(seer("இல")) != monai_key(seer("உல"))
    assert monai_key(seer("கல")) != monai_key(seer("பல"))


def test_kural_3_monai_patterns_and_adi_ethukai():
    result = parse_venpaa(KURAL_3)
    first = next(h for h in result.thodai if h.kind == "monai" and h.seer_indices == [0, 2])
    assert first.value == "ம"
    assert first.pattern == "பொழிப்பு"
    second = next(h for h in result.thodai if h.kind == "monai" and h.seer_indices == [4, 5])
    assert second.pattern == "இணை"
    assert any(
        h.kind == "adi-ethukai" and h.value == "ல" and h.seer_indices == [0, 4]
        for h in result.thodai
    )
    assert not any(h.kind == "adi-monai" for h in result.thodai)


def test_pattern_names():
    assert PATTERNS[(0, 1)] == "இணை"
    assert PATTERNS[(0, 2)] == "பொழிப்பு"
    assert PATTERNS[(0, 3)] == "ஒரூஉ"
    assert PATTERNS[(0, 1, 2, 3)] == "முற்று"


def test_asai_templates_on_kural_391():
    result = parse_venpaa(KURAL_391)
    templates = {a.glyphs: a.template for a in result.asais}
    assert templates["கற்"] == "தனிக்குறில் ஒற்று"
    assert templates["க"] == "தனிக்குறில்"
    assert templates["பவை"] == "குறில்+நெடில்"


def _hits(text, kind):
    return [h for h in parse_venpaa(text).thodai if h.kind == kind]


def test_ethukai_inside_adi_gets_a_pattern_name():
    ethukai = next(h for h in parse_venpaa(KURAL_391).thodai if h.kind == "ethukai")
    assert ethukai.pattern == "மேற்கதுவாய்"


def test_alabedai_thodai_needs_two_seers_in_one_adi():
    (hit,) = _hits("ஓஒதல் தொழாஅர் கெடாஅ\nவேண்டும் உலகு", "alabedai")
    assert hit.seer_indices == [0, 1, 2]
    assert hit.pattern == "கூழை"
    assert not _hits("தொழாஅர் வேண்டும்\nமாலை உலகு", "alabedai")


def test_anthaadhi_names_the_level_that_repeats():
    (asai,) = _hits("மாலை வருமே\nமேகம் தருமே", "anthaadhi")
    assert (asai.value, asai.seer_indices, asai.pattern) == ("மே", [1, 2], "அசை")
    (seer_level,) = _hits("மாலை வருமே\nவருமே மேகம்", "anthaadhi")
    assert (seer_level.value, seer_level.pattern) == ("வருமே", "சீர்")
    assert not _hits(KURAL_391, "anthaadhi")


def test_irattai_is_one_word_filling_the_adi():
    (hit,) = _hits("ஒக்குமே ஒக்குமே ஒக்குமே ஒக்குமே\nமேகம் வருமே", "irattai")
    assert hit.value == "ஒக்குமே"
    assert hit.seer_indices == [0, 1, 2, 3]


def test_senthodai_marks_an_adi_without_inner_thodai():
    hits = _hits(KURAL_391, "senthodai")
    assert [h.seer_indices for h in hits] == [[4, 5, 6]]
