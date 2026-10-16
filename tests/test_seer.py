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
    assert IYARSEER[(1, 0)] == ("கருவிளம்", "vila")
    assert IYARSEER[(0, 0)] == ("கூவிளம்", "vila")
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
