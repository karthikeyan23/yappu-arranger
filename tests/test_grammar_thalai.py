from yaappu.models import Asai, Seer, Token
from yaappu.seer import IYARSEER, adi_class
from yaappu.thalai import classify_link


def _seer(bits: tuple[int, ...], cls: str, name: str) -> Seer:
    asais = []
    for i, bit in enumerate(bits):
        kind = "ner" if bit else "nirai"
        tok = Token(glyph=str(bit), kind="nedil" if bit else "kural", index=i)
        asais.append(Asai(tokens=[tok], kind=kind))
    return Seer(asais=asais, name=name, seer_class=cls)


def test_yapparungalam_seers_not_swapped():
    assert IYARSEER[(1, 0)] == ("கருவிளம்", "vila")
    assert IYARSEER[(0, 0)] == ("கூவிளம்", "vila")


def test_all_seven_thalai_labels():
    maa = _seer((1, 1), "maa", "தேமா")
    vila = _seer((1, 0), "vila", "கருவிளம்")
    kaai = _seer((1, 1, 1), "kaai", "தேமாங்காய்")
    kani = _seer((1, 1, 0), "kani", "தேமாங்கனி")
    starts_ner = _seer((1, 1), "maa", "தேமா")
    starts_nirai = _seer((0, 1), "maa", "புளிமா")

    cases = [
        (maa, starts_nirai, "Iyarseer Vendhalai", "இயற்சீர் வெண்டளை", True),
        (maa, starts_ner, "Neronraasiriya", "நேரோன்றாசிரியத்தளை", False),
        (vila, starts_ner, "Iyarseer Vendhalai", "இயற்சீர் வெண்டளை", True),
        (vila, starts_nirai, "Niraiyonraasiriya", "நிரையொன்றாசிரியத்தளை", False),
        (kaai, starts_ner, "Venseer Vendhalai", "வெண்சீர் வெண்டளை", True),
        (kaai, starts_nirai, "Kalidhalai", "கலித்தளை", False),
        (kani, starts_nirai, "Ondriya Vanjithalai", "ஒன்றிய வஞ்சித்தளை", False),
        (kani, starts_ner, "Ondraadha Vanjithalai", "ஒன்றாத வஞ்சித்தளை", False),
    ]
    seen = {c[2] for c in cases}
    assert seen == {
        "Neronraasiriya",
        "Niraiyonraasiriya",
        "Iyarseer Vendhalai",
        "Venseer Vendhalai",
        "Kalidhalai",
        "Ondriya Vanjithalai",
        "Ondraadha Vanjithalai",
    }
    for prev, nxt, algo, label, venpaa in cases:
        link = classify_link(prev, nxt)
        assert link.algorithm == algo
        assert link.label == label
        assert link.satisfied is venpaa


def test_adi_class_names():
    assert adi_class(2) == "குறளடி"
    assert adi_class(3) == "சிந்தடி"
    assert adi_class(4) == "அளவடி"
    assert adi_class(5) == "நெடிலடி"
    assert adi_class(6) == "கழிநெடிலடி"
    assert adi_class(7) == "கழிநெடிலடி"
