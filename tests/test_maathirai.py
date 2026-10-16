from yaappu.maathirai import CLOCK, classify_maathirai, is_alabedhai_pair
from yaappu.tokenize import tokenize


def test_ten_maathirai_classes_exist():
    assert len(CLOCK) == 10
    assert CLOCK["uyir-kural"] == 1.0
    assert CLOCK["uyirmei-kural"] == 1.0
    assert CLOCK["uyir-nedil"] == 2.0
    assert CLOCK["uyirmei-nedil"] == 2.0
    assert CLOCK["mei"] == 0.5
    assert CLOCK["aytham"] == 0.5
    assert CLOCK["kutriyalukaram"] == 0.5
    assert CLOCK["kutriyaligaram"] == 0.5
    assert CLOCK["aayutha-kurukkam"] == 0.25
    assert CLOCK["makara-kurukkam"] == 0.25


def test_uyir_vs_uyirmei():
    kinds = {m.glyph: m.cls for m in classify_maathirai(tokenize("அகாக்"))}
    assert kinds["அ"] == "uyir-kural"
    assert kinds["கா"] == "uyirmei-nedil"
    assert kinds["க்"] == "mei"


def test_aayutha_and_makara_kurukkam():
    ay = {m.glyph: m.cls for m in classify_maathirai(tokenize("கஃறீது"))}
    assert ay["ஃ"] == "aayutha-kurukkam"
    mk = classify_maathirai(tokenize("போன்ம்"))
    assert any(m.cls == "makara-kurukkam" and m.glyph == "ம்" for m in mk)


def test_kutriyaligaram_at_join():
    hits = classify_maathirai(tokenize("நாடியாது"))
    di = next(m for m in hits if m.glyph == "டி")
    assert di.cls == "kutriyaligaram"
    assert di.clock == 0.5


def test_alabedhai_pair():
    o, o2 = tokenize("ஓஓ")
    assert is_alabedhai_pair(o, o2)
    aa, a = tokenize("ஆஅ")
    assert is_alabedhai_pair(aa, a)
    ka, a2 = tokenize("கஅ")
    assert not is_alabedhai_pair(ka, a2)
