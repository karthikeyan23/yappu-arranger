"""Eluttu / Maathirai clock — 10 classes, no dictionary."""

from __future__ import annotations

from yaappu.models import Maathirai, Token
from yaappu.tokenize import AYTHAM, VALLINAM

# Uyir vs Uyirmei × Kural vs Nedil, plus mei/aytham and four kurukkam classes.
CLOCK = {
    "uyir-kural": 1.0,
    "uyirmei-kural": 1.0,
    "uyir-nedil": 2.0,
    "uyirmei-nedil": 2.0,
    "mei": 0.5,
    "aytham": 0.5,
    "kutriyalukaram": 0.5,
    "kutriyaligaram": 0.5,
    "aayutha-kurukkam": 0.25,
    "makara-kurukkam": 0.25,
}

TAMIL = {
    "uyir-kural": "உயிர்க் குறில்",
    "uyirmei-kural": "உயிர்மெய்க் குறில்",
    "uyir-nedil": "உயிர் நெடில்",
    "uyirmei-nedil": "உயிர்மெய் நெடில்",
    "mei": "மெய்",
    "aytham": "ஆய்தம்",
    "kutriyalukaram": "குற்றியலுகரம்",
    "kutriyaligaram": "குற்றியலிகரம்",
    "aayutha-kurukkam": "ஆய்தக்குறுக்கம்",
    "makara-kurukkam": "மகரக்குறுக்கம்",
}

VOWEL_FAMILY = {
    "அ": "அ",
    "ஆ": "அ",
    "இ": "இ",
    "ஈ": "இ",
    "உ": "உ",
    "ஊ": "உ",
    "எ": "எ",
    "ஏ": "எ",
    "ஐ": "ஐ",
    "ஒ": "ஒ",
    "ஓ": "ஒ",
    "ஔ": "ஔ",
}


def vowel_family(token: Token) -> str | None:
    if token.vowel:
        return VOWEL_FAMILY.get(token.vowel)
    return None


def is_independent_uyir(token: Token) -> bool:
    return token.vocalized and token.consonant is None


def is_alabedhai_pair(first: Token, nxt: Token) -> bool:
    """Repeated vowel elongation (ஓஓதல் / ஆஅ): next is independent uyir of the same family."""
    if not nxt.vocalized or nxt.consonant is not None:
        return False
    if vowel_family(first) is None or vowel_family(first) != vowel_family(nxt):
        return False
    return first.kind == "nedil" or first.consonant is None


def _class_of(token: Token, tokens: list[Token], kutriyal: set[int]) -> str:
    prev = tokens[token.index - 1] if token.index > 0 else None
    nxt = tokens[token.index + 1] if token.index + 1 < len(tokens) else None

    if token.glyph == AYTHAM:
        if prev is not None and nxt is not None and (prev.vocalized or nxt.vocalized):
            return "aayutha-kurukkam"
        return "aytham"

    if token.kind == "otru":
        if token.consonant == "ம" and prev is not None and prev.kind == "otru":
            return "makara-kurukkam"
        return "mei"

    if token.index in kutriyal:
        return "kutriyalukaram"

    if (
        token.kind == "kural"
        and token.vowel == "இ"
        and token.consonant in VALLINAM
        and nxt is not None
        and nxt.consonant == "ய"
    ):
        return "kutriyaligaram"

    if token.kind == "kural":
        return "uyir-kural" if token.consonant is None else "uyirmei-kural"
    if token.kind == "nedil":
        return "uyir-nedil" if token.consonant is None else "uyirmei-nedil"
    return "mei"


def classify_maathirai(
    tokens: list[Token],
    kutriyal_indices: set[int] | frozenset[int] | None = None,
) -> list[Maathirai]:
    marked = set(kutriyal_indices or ())
    out: list[Maathirai] = []
    for token in tokens:
        cls = _class_of(token, tokens, marked)
        prev = tokens[token.index - 1] if token.index > 0 else None
        elongation = (
            prev is not None
            and prev.word == token.word
            and prev.kind == "nedil"
            and is_alabedhai_pair(prev, token)
        )
        out.append(
            Maathirai(
                token_index=token.index,
                glyph=token.glyph,
                cls=cls,
                tamil=TAMIL[cls],
                clock=CLOCK[cls],
                alabedhai=elongation,
            )
        )
    return out
