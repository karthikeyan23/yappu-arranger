"""குற்றியலுகரம் — no dictionary.

A word-final உகரம் on a வல்லினம் (கு சு டு து பு று) is குற்றியலுகரம் when the
word is more than a lone குறில் plus that உகரம்: it follows a நெடில் (நாடு),
an ஒற்று (நாக்கு, எஃகு), or at least two earlier letters (வரகு, உலகு).
`அது`, `பசு`, `படு` are முற்றியலுகரம் and stay full.

A குற்றியலுகரம் has two readings: a full குறில் உ, or an ஒற்று-like ½ மாத்திரை
that closes the syllable before it. The Asai lattice offers both; the Seer
search picks the one that keeps the verse valid, and prefers the ஒற்று-like
reading when both do.
"""

from __future__ import annotations

from yaappu.models import Token
from yaappu.tokenize import VALLINAM

_U = "உ"


def is_kuril_u(token: Token) -> bool:
    return token.kind == "kural" and token.vowel == _U


def is_kutriyal_shape(head: Token, prev: Token | None, word_letters: int) -> bool:
    """Is this word-final உகரம் of குற்றியலுகரம் shape?"""
    if not is_kuril_u(head) or head.consonant not in VALLINAM or prev is None:
        return False
    if prev.kind in ("nedil", "otru"):
        return True
    return word_letters >= 3


def find_candidates(tokens: list[Token]) -> list[int]:
    """Token indices that may be read as குற்றியலுகரம்."""
    from yaappu.asai import syllabify

    return [s.head.index for s in syllabify(tokens) if s.kutriyal]
