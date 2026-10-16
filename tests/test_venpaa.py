from yaappu import parse_venpaa

KURAL_1 = "அகரமுதலஎழுத்தெல்லாம்ஆதிபகவன்முதற்றேஉலகு"
KURAL_1_SPACED = "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு"


def test_thirukkural_1_adis_and_seers():
    result = parse_venpaa(KURAL_1)
    assert [len(adi.seers) for adi in result.adis] == [4, 3]
    names = [s.name for s in result.seers]
    assert names == [
        "புளிமா",
        "புளிமா",
        "புளிமாங்காய்",
        "தேமா",
        "புளிமா",
        "புளிமா",
        "மலர்",
    ]
    assert result.adis[-1].eetradi
    assert result.seers[-1].eetru
    assert result.seers[-1].name == "மலர்"


def test_thirukkural_1_notation():
    result = parse_venpaa(KURAL_1)
    lines = result.notation.splitlines()
    assert len(lines) == 2
    assert "அக|ர" in lines[0]
    assert "முத|ல" in lines[0] or "மு|தல" in lines[0]
    assert "எழுத்|தெல்|லாம்" in lines[0]
    assert "ஆ|தி" in lines[0]
    assert "பக|வன்" in lines[1]
    assert "முதற்|றே" in lines[1]
    assert "உலகு" in lines[1]


def test_thirukkural_1_thalai_ventalai():
    result = parse_venpaa(KURAL_1)
    assert result.thalai
    assert all(link.satisfied for link in result.thalai)
    assert any(link.rule == "மா முன் நிரை" for link in result.thalai)
    assert any(link.rule == "காய் முன் நேர்" for link in result.thalai)


def test_spaces_do_not_change_structure():
    a = parse_venpaa(KURAL_1)
    b = parse_venpaa(KURAL_1_SPACED)
    assert [s.name for s in a.seers] == [s.name for s in b.seers]
    assert [x.bit for x in a.asais] == [x.bit for x in b.asais]


def test_equal_weight_streams_match():
    left = parse_venpaa("கபசட")
    right = parse_venpaa("அகரம")
    assert [a.bit for a in left.asais] == [a.bit for a in right.asais]
    assert [s.name for s in left.seers] == [s.name for s in right.seers]
    assert [t.kind for t in left.tokens] == [t.kind for t in right.tokens] == ["kural"] * 4


def test_all_ner_stream_prefers_kaai():
    # ஆ repeated: all Nedil → all Ner. Kaai (last Ner) satisfies Kaai mun Ner.
    result = parse_venpaa("ஆஆஆஆஆஆஆஆஆஆஆஆஆஆ")
    assert any(s.seer_class == "kaai" for s in result.seers)


KURAL_391 = "கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக"


def test_thirukkural_391_seven_seers():
    result = parse_venpaa(KURAL_391)
    assert [len(adi.seers) for adi in result.adis] == [4, 3]
    assert len(result.seers) == 7
    assert len(result.seers) % 4 == 3
    assert not any(v.code == "adi-count" for v in result.violations)
    assert [s.glyphs for s in result.seers] == [
        "கற்க",
        "கசடறக்",
        "கற்பவை",
        "கற்றபின்",
        "நிற்க",
        "அதற்குத்",
        "தக",
    ]
    assert result.seers[0].name == "தேமா"
    assert result.seers[0].notation == "கற்|க"
    assert result.seers[-1].name == "மலர்"
    assert result.adis[-1].eetradi
    assert [adi.name for adi in result.adis] == ["அளவடி", "சிந்தடி"]
    lines = result.notation.splitlines()
    assert len(lines) == 2
    assert result.poem == "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக"
    assert "|" not in result.poem
    assert lines[0].replace("|", "") == "கற்க கசடறக் கற்பவை கற்றபின்"
    assert lines[1].replace("|", "") == "நிற்க அதற்குத் தக"
    first = result.seers[0].asais[0]
    assert first.glyphs == "கற்"
    assert first.to_dict()["token_indices"] == [0, 1]
    assert any(t.algorithm == "Iyarseer Vendhalai" for t in result.thalai)
    assert any(t.algorithm == "Venseer Vendhalai" for t in result.thalai)
    assert result.maathirai
    assert {m.cls for m in result.maathirai}


def test_parse_result_fields():
    result = parse_venpaa(KURAL_1)
    payload = result.to_dict()
    for key in (
        "tokens",
        "asais",
        "seers",
        "thalai",
        "adis",
        "violations",
        "notation",
        "poem",
        "maathirai",
        "thodai",
    ):
        assert key in payload
    assert result.tokens
    assert result.asais
    assert result.kutriyal
