from yaappu.models import Asai, Token
from yaappu.seer import EETRU_SEER, IYARSEER, VENSEER, classify_seer, is_eetru_shape


def _asais(bits: tuple[int, ...]) -> list[Asai]:
    out = []
    for i, bit in enumerate(bits):
        kind = "ner" if bit else "nirai"
        tok = Token(glyph=str(bit), kind="nedil" if bit else "kural", index=i)
        out.append(Asai(tokens=[tok], kind=kind))
    return out


def test_iyarseer_mnemonics():
    assert IYARSEER[(1, 1)] == ("தேமா", "maa")
    assert IYARSEER[(0, 1)] == ("புளிமா", "maa")
    assert IYARSEER[(1, 0)] == ("கூவிளம்", "vila")
    assert IYARSEER[(0, 0)] == ("கருவிளம்", "vila")
    assert classify_seer(_asais((1, 1))).name == "தேமா"
    assert classify_seer(_asais((0, 1))).seer_class == "maa"


def test_venseer_kaai_kani():
    assert VENSEER[(1, 1, 1)][0] == "தேமாங்காய்"
    assert VENSEER[(0, 1, 1)] == ("புளிமாங்காய்", "kaai")
    assert VENSEER[(1, 0, 1)][1] == "kaai"
    assert VENSEER[(0, 0, 1)][1] == "kaai"
    assert VENSEER[(1, 1, 0)] == ("தேமாங்கனி", "kani")
    assert VENSEER[(0, 0, 0)][1] == "kani"
    assert classify_seer(_asais((0, 1, 1))).name == "புளிமாங்காய்"


def test_eetru_shapes():
    assert EETRU_SEER[(1,)][0] == "நாள்"
    assert EETRU_SEER[(0,)][0] == "மலர்"
    assert EETRU_SEER[(1, 1)][0] == "காசு"
    assert EETRU_SEER[(0, 1)][0] == "பிறப்பு"
    assert is_eetru_shape((0,))
    assert classify_seer(_asais((0,)), eetru=True).name == "மலர்"
    assert classify_seer(_asais((1, 1)), eetru=True).name == "காசு"


def test_vaaippaadu_examples_from_tamilgrammars():
    """Word examples from tamilgrammars.com/yappilakkanam."""
    from yaappu.asai import parse_asais
    from yaappu.seer import classify_seer
    from yaappu.tokenize import tokenize

    expected = {
        "அம்மா": "தேமா",
        "கடலை": "புளிமா",
        "குருவி": "புளிமா",
        "கிளிகள்": "புளிமா",
        "பலகணி": "கருவிளம்",
        "தாமரை": "கூவிளம்",
        "புத்தகம்": "கூவிளம்",
        "வீடுகள்": "கூவிளம்",
        "பூமாலை": "தேமாங்காய்",
        "வாழைப்பழம்": "தேமாங்கனி",
    }
    for word, name in expected.items():
        assert classify_seer(parse_asais(tokenize(word))).name == name, word


def test_seven_thalai_practice_pairs_from_tamilgrammars():
    from yaappu.venpaa import parse_venpaa

    expected = {
        "அம்மா பூனை": "நேரொன்றாசிரியத்தளை",
        "பலகணி கடலை": "நிரையொன்றாசிரியத்தளை",
        "அம்மா மரகதம்": "இயற்சீர் வெண்டளை",
        "பூமாலை பூனை": "வெண்சீர் வெண்டளை",
        "பூமாலை மரகதம்": "கலித்தளை",
        "வாழைப்பழம் மரகதம்": "ஒன்றிய வஞ்சித்தளை",
        "வாழைப்பழம் பூனை": "ஒன்றாத வஞ்சித்தளை",
    }
    for pair, label in expected.items():
        (link,) = parse_venpaa(pair).thalai
        assert link.label == label, pair
