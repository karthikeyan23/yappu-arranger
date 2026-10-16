from yaappu.tokenize import grapheme_clusters, kinds_of, tokenize


def test_clusters_uyirmei_and_otru():
    assert grapheme_clusters("கா") == ["கா"]
    assert grapheme_clusters("க்") == ["க்"]
    assert grapheme_clusters("கொ") == ["கொ"]
    assert grapheme_clusters("ஔ") == ["ஔ"]


def test_kural_nedil_otru_tables():
    assert kinds_of("அஇஉஎஒ") == ["kural"] * 5
    assert kinds_of("ஆஈஊஏஐஓஔ") == ["nedil"] * 7
    assert kinds_of("க்ங்ச்ஞ்ட்ண்த்ந்ப்ம்ய்ர்ல்வ்ழ்ள்ற்ன்") == ["otru"] * 18
    assert kinds_of("ஃ") == ["otru"]


def test_uyirmei_signs():
    assert [t.kind for t in tokenize("ககிகுகெகொ")] == ["kural"] * 5
    assert [t.kind for t in tokenize("காகீகூகேகைகோகௌ")] == ["nedil"] * 7
    assert tokenize("க")[0].vowel == "அ"
    assert tokenize("கு")[0].vowel == "உ"


def test_grantha_same_rules():
    assert kinds_of("ஜா") == ["nedil"]
    assert kinds_of("ஷி") == ["kural"]
    assert kinds_of("ஸ்") == ["otru"]
    assert kinds_of("ஹ") == ["kural"]
    assert kinds_of("ஶை") == ["nedil"]


def test_skips_whitespace_and_punctuation():
    a = tokenize("அகர முதல!")
    b = tokenize("அகரமுதல")
    assert [t.kind for t in a] == [t.kind for t in b]
    assert [t.glyph for t in a] == [t.glyph for t in b]


def test_equal_weight_glyphs_same_kinds():
    assert kinds_of("கபசட") == kinds_of("அகரம") == ["kural"] * 4
    assert kinds_of("காரா") == ["nedil", "nedil"]
