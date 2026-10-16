"""Seer mnemonics: Iyarseer (2 asai) and Venseer (3 asai).

தேமா 1+1, புளிமா 0+1 (Maa, end Ner)
கருவிளம் 1+0, கூவிளம் 0+0 (Vila, end Nirai)
*ங்காய் last Ner (Kaai); *ங்கனி last Nirai (Kani)

Eetru-seer shapes (no lexicon): நாள், மலர், காசு, பிறப்பு.
"""

from __future__ import annotations

from yaappu.models import Asai, Seer, SeerClass

IYARSEER: dict[tuple[int, ...], tuple[str, SeerClass]] = {
    (1, 1): ("தேமா", "maa"),
    (0, 1): ("புளிமா", "maa"),
    (1, 0): ("கருவிளம்", "vila"),
    (0, 0): ("கூவிளம்", "vila"),
}

VENSEER: dict[tuple[int, ...], tuple[str, SeerClass]] = {
    (1, 1, 1): ("தேமாங்காய்", "kaai"),
    (0, 1, 1): ("புளிமாங்காய்", "kaai"),
    (1, 0, 1): ("கருவிளங்காய்", "kaai"),
    (0, 0, 1): ("கூவிளங்காய்", "kaai"),
    (1, 1, 0): ("தேமாங்கனி", "kani"),
    (0, 1, 0): ("புளிமாங்கனி", "kani"),
    (1, 0, 0): ("கருவிளங்கனி", "kani"),
    (0, 0, 0): ("கூவிளங்கனி", "kani"),
}

EETRU_SEER: dict[tuple[int, ...], tuple[str, SeerClass]] = {
    (1,): ("நாள்", "eetru"),
    (0,): ("மலர்", "eetru"),
    (1, 1): ("காசு", "eetru"),
    (0, 1): ("பிறப்பு", "eetru"),
}

SEER_NAMES = {**IYARSEER, **VENSEER}


def classify_seer(asais: list[Asai], *, eetru: bool = False) -> Seer:
    bits = tuple(a.bit for a in asais)
    if eetru and bits in EETRU_SEER:
        name, cls = EETRU_SEER[bits]
        return Seer(asais=asais, name=name, seer_class=cls, eetru=True)
    if bits in SEER_NAMES:
        name, cls = SEER_NAMES[bits]
        return Seer(asais=asais, name=name, seer_class=cls, eetru=False)
    name = "+".join(str(b) for b in bits) or "?"
    return Seer(asais=asais, name=name, seer_class="eetru" if eetru else "vila", eetru=eetru)


def is_maa(bits: tuple[int, ...]) -> bool:
    return IYARSEER.get(bits, (None, None))[1] == "maa"


def is_vila(bits: tuple[int, ...]) -> bool:
    return IYARSEER.get(bits, (None, None))[1] == "vila"


def is_kaai(bits: tuple[int, ...]) -> bool:
    return VENSEER.get(bits, (None, None))[1] == "kaai"


def is_kani(bits: tuple[int, ...]) -> bool:
    return VENSEER.get(bits, (None, None))[1] == "kani"


def is_eetru_shape(bits: tuple[int, ...]) -> bool:
    return bits in EETRU_SEER


def adi_class(n_seers: int) -> str:
    """குறளடி / சிந்தடி / அளவடி / நெடிலடி / கழிநெடிலடி."""
    if n_seers <= 2:
        return "குறளடி"
    if n_seers == 3:
        return "சிந்தடி"
    if n_seers == 4:
        return "அளவடி"
    if n_seers == 5:
        return "நெடிலடி"
    return "கழிநெடிலடி"
