import pytest

from yaappu import parse_venpaa

KURAL_1 = "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு"
KURAL_1_TIGHT = "அகரமுதலஎழுத்தெல்லாம்ஆதிபகவன்முதற்றேஉலகு"
KURAL_391 = "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக"
KURAL_391_TIGHT = "கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக"

# Hand-checked scansions: (verse, seer names)
KURALS = {
    1: (KURAL_1, ["புளிமா", "புளிமா", "புளிமாங்காய்", "தேமா", "புளிமா", "புளிமா", "மலர்"]),
    2: (
        "கற்றதனால் ஆய பயனென்கொல் வாலறிவன் நற்றாள் தொழாஅர் எனின்",
        ["கூவிளங்காய்", "தேமா", "புளிமாங்காய்", "கூவிளங்காய்", "தேமா", "புளிமா", "மலர்"],
    ),
    3: (
        "மலர்மிசை ஏகினான் மாணடி சேர்ந்தார் நிலமிசை நீடுவாழ் வார்",
        ["கருவிளம்", "கூவிளம்", "கூவிளம்", "தேமா", "கருவிளம்", "கூவிளம்", "நாள்"],
    ),
    5: (
        "இருள்சேர் இருவினையும் சேரா இறைவன் பொருள்சேர் புகழ்புரிந்தார் மாட்டு",
        ["புளிமா", "கருவிளங்காய்", "தேமா", "புளிமா", "புளிமா", "கருவிளங்காய்", "நாள்"],
    ),
    391: (KURAL_391, ["தேமா", "கருவிளம்", "கூவிளம்", "கூவிளம்", "தேமா", "புளிமா", "மலர்"]),
}


@pytest.mark.parametrize("number", KURALS)
def test_kural_scans_as_venpaa(number):
    text, names = KURALS[number]
    result = parse_venpaa(text)
    assert [s.name for s in result.seers] == names
    assert result.paa["meter"] == "venpaa"
    assert result.paa["status"] == "fits"
    assert not [v for v in result.violations if v.severity == "error"]
    assert [len(a.seers) for a in result.adis] == [4, 3]
    assert all(link.satisfied for link in result.thalai)


def test_kural_4_straddles_word_gaps():
    """வேண்டுதல் வேண்டாமை: the first சீர் runs on into the next word, and that is correct."""
    result = parse_venpaa("வேண்டுதல் வேண்டாமை இலானடி சேர்ந்தார்க்கு யாண்டும் இடும்பை இல")
    assert result.paa["status"] == "fits"
    assert [s.glyphs for s in result.seers][:2] == ["வேண்டுதல்வேண்", "டாமை"]


def test_thirukkural_1_notation():
    lines = parse_venpaa(KURAL_1).notation.splitlines()
    assert lines[0] == "அக|ர முத|ல எழுத்|தெல்|லாம் ஆ|தி"
    assert lines[1] == "பக|வன் முதற்|றே உலகு"


def test_thirukkural_391():
    result = parse_venpaa(KURAL_391)
    assert [s.glyphs for s in result.seers] == [
        "கற்க", "கசடறக்", "கற்பவை", "கற்றபின்", "நிற்க", "அதற்குத்", "தக",
    ]
    assert result.seers[0].notation == "கற்|க"
    assert result.seers[1].name == "கருவிளம்"
    assert result.seers[-1].name == "மலர்"
    assert result.adis[-1].eetradi
    assert [adi.name for adi in result.adis] == ["அளவடி", "சிந்தடி"]
    assert result.poem == "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக"
    assert "|" not in result.poem
    assert result.notation.splitlines()[0].replace("|", "") == "கற்க கசடறக் கற்பவை கற்றபின்"
    assert any(t.algorithm == "Iyarseer Vendhalai" for t in result.thalai)
    assert result.maathirai


def test_unspaced_text_still_scans():
    for tight in (KURAL_1_TIGHT, KURAL_391_TIGHT):
        result = parse_venpaa(tight)
        assert result.mode == "continuous"
        assert result.paa["status"] == "fits"
        assert [len(a.seers) for a in result.adis] == [4, 3]


def test_ignore_gaps_equals_unspaced():
    a = parse_venpaa(KURAL_391_TIGHT)
    b = parse_venpaa(KURAL_391, ignore_gaps=True)
    assert [s.name for s in a.seers] == [s.name for s in b.seers]
    assert b.mode == "continuous"


def test_spaced_mode_is_reported():
    assert parse_venpaa(KURAL_391).mode == "spaced"


def test_newlines_become_adi_when_given():
    result = parse_venpaa("கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக")
    assert result.line_hints
    assert [len(a.seers) for a in result.adis] == [4, 3]
    assert result.paa["status"] == "fits"


def test_wrong_line_breaks_are_reported_not_hidden():
    result = parse_venpaa("கற்க கசடறக் கற்பவை கற்றபின் நிற்க\nஅதற்குத் தக")
    assert result.paa["status"] != "fits"
    assert any(v.code == "adi-count" for v in result.violations)
    venpaa = next(r for r in result.reports if r.key == "venpaa")
    assert venpaa.errors == 2


def test_a_broken_thalai_is_a_violation_not_silently_fitted():
    # மா முன் நேர் in the middle of a குறள்: தேமா then தேமா.
    result = parse_venpaa("கற்க கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக")
    venpaa = next(r for r in result.reports if r.key == "venpaa")
    assert not venpaa.fits
    assert any(v.code == "thalai" for v in venpaa.violations)


def test_prose_is_not_blessed_as_a_verse():
    result = parse_venpaa("இது ஒரு தவறான வெண்பா அல்ல கொஞ்சம் சோதனை மட்டுமே இல்லை")
    assert result.paa["status"] != "fits"
    assert result.violations


def test_every_paa_gets_a_report():
    result = parse_venpaa(KURAL_391)
    assert {r.key for r in result.reports} == {"venpaa", "kalipaa", "vanjipaa", "asiriyappaa"}
    assert result.reports[0].key == "venpaa" and result.reports[0].fits


def test_fragment_is_labelled_as_fragment():
    result = parse_venpaa("கற்க கசடறக்")
    assert result.paa["status"] == "fragment"
    assert [s.name for s in result.seers] == ["தேமா", "கருவிளம்"]


def test_aasiriyathalai_text_reads_as_asiriyappaa():
    text = (
        "யாயும் யாயும் யாரா கியரோ\n"
        "எந்தையும் நுந்தையும் எம்முறைக் கேளிர்\n"
        "யானும் நீயும் எவ்வழி யறிதும்\n"
        "செம்புலப் பெயனீர் போல\n"
        "அன்புடை நெஞ்சம் தாம்கலந் தனவே"
    )
    result = parse_venpaa(text)
    assert result.paa["meter"] == "asiriyappaa"
    assert result.paa["status"] == "fits"
    assert [len(a.seers) for a in result.adis] == [4, 4, 4, 3, 4]


def test_empty_input():
    result = parse_venpaa("  \n ")
    assert result.paa["status"] == "empty"
    assert result.seers == []


def test_equal_weight_streams_match():
    left = parse_venpaa("கபசட")
    right = parse_venpaa("அகரம")
    assert [a.bit for a in left.asais] == [a.bit for a in right.asais]
    assert [s.name for s in left.seers] == [s.name for s in right.seers]
    assert [t.kind for t in left.tokens] == [t.kind for t in right.tokens] == ["kural"] * 4


def test_all_ner_stream_has_only_ner_asai_and_prefers_kaai():
    result = parse_venpaa("ஆ" * 14)
    assert all(set(s.bits) == {1} for s in result.seers)
    # மா முன் நிரை is impossible with no நிரை, so காய் முன் நேர் carries the verse.
    assert any(s.seer_class == "kaai" for s in result.seers)


def test_parse_result_fields():
    payload = parse_venpaa(KURAL_1).to_dict()
    for key in (
        "tokens", "asais", "seers", "thalai", "adis", "violations", "notation",
        "poem", "maathirai", "thodai", "reports", "mode", "line_hints", "kutriyal",
    ):
        assert key in payload
    assert payload["tokens"][0]["word"] == 0
    assert payload["kutriyal"]


@pytest.mark.parametrize("number", [1, 2, 3, 391])
def test_continuous_text_recovers_the_true_spacing_from_grammar_alone(number):
    text, names = KURALS[number]
    tight = parse_venpaa("".join(text.split()))
    spaced = parse_venpaa(text)
    assert tight.mode == "continuous"
    assert [s.glyphs for s in tight.seers] == [s.glyphs for s in spaced.seers]
    assert tight.paa["status"] == "fits"


def test_continuous_scan_is_deterministic():
    tight = "".join(KURALS[5][0].split())
    first = [s.glyphs for s in parse_venpaa(tight).seers]
    for _ in range(5):
        assert [s.glyphs for s in parse_venpaa(tight).seers] == first
