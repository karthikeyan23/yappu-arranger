"""Asai force-split DFA.

Left-to-right window over vocalized tokens. Trailing Otru always absorb.

Hard gates:
- Nedil cannot start or extend a Nirai. A leading Nedil is நேர் (1).
- At most two vocalized sounds. The third starts a new Asai.
- Nirai (0) is only குறில்+குறில் or குறில்+நெடில்.

`parse_asais` is the greedy (longest) reading used by unit tests.
`asai_options` yields Ner and optional Nirai so the Seer beam can choose.
"""

from __future__ import annotations

from yaappu.maathirai import is_alabedhai_pair
from yaappu.models import Asai, Token

NER = "ner"
NIRAI = "nirai"


def token_kind(token: Token, otru_like: frozenset[int] | set[int] | None = None) -> str:
    if otru_like and token.index in otru_like:
        return "otru"
    return token.kind


def _skip_otru(
    tokens: list[Token], i: int, otru_like: frozenset[int] | set[int] | None
) -> int:
    n = len(tokens)
    while i < n and token_kind(tokens[i], otru_like) == "otru":
        i += 1
    return i


def _absorb(
    tokens: list[Token],
    i: int,
    collected: list[Token],
    otru_like: frozenset[int] | set[int] | None,
) -> int:
    n = len(tokens)
    while i < n and token_kind(tokens[i], otru_like) == "otru":
        collected.append(tokens[i])
        i += 1
    return i


def asai_options(
    tokens: list[Token],
    start: int,
    otru_like: frozenset[int] | set[int] | None = None,
) -> list[tuple[Asai, int]]:
    """Possible Asai starting at `start`: always Ner; Nirai if the gates allow."""
    i = _skip_otru(tokens, start, otru_like)
    n = len(tokens)
    if i >= n:
        return []
    first = tokens[i]
    fk = token_kind(first, otru_like)
    if fk not in ("kural", "nedil"):
        return []

    packed = [first]
    j = _absorb(tokens, i + 1, packed, otru_like)
    options = [(Asai(tokens=list(packed), kind=NER), j)]

    # Alabedhai (ஓஓதல்): one extra independent uyir of the same family is
    # a single Asai and does not count toward the 2-vowel Nirai cap.
    # Elongation sits on the vowel itself (ஆஅ, ஓஓ, ழாஅ) — not across a packed otru.
    if j == i + 1 and j < n and token_kind(tokens[j], otru_like) in ("kural", "nedil"):
        if is_alabedhai_pair(first, tokens[j]):
            alab = list(packed) + [tokens[j]]
            k = _absorb(tokens, j + 1, alab, otru_like)
            options.append((Asai(tokens=alab, kind=NER, alabedhai=True), k))
            return options

    # நெடில்+குறில் is always கா|டு (1+1); Nedil cannot start Nirai.
    if fk == "kural" and j < n and token_kind(tokens[j], otru_like) in ("kural", "nedil"):
        nirai = packed + [tokens[j]]
        k = _absorb(tokens, j + 1, nirai, otru_like)
        options.append((Asai(tokens=nirai, kind=NIRAI), k))
    return options


def parse_asais(
    tokens: list[Token],
    *,
    otru_like: frozenset[int] | set[int] | None = None,
) -> list[Asai]:
    """Greedy longest Asai stream (prefer Nirai when the gates allow)."""
    asais: list[Asai] = []
    i = 0
    n = len(tokens)
    while i < n:
        options = asai_options(tokens, i, otru_like)
        if not options:
            if token_kind(tokens[i], otru_like) == "otru":
                if asais:
                    asais[-1].tokens.append(tokens[i])
                i += 1
                continue
            break
        asai, nxt = options[-1]
        if nxt <= i:
            break
        asais.append(asai)
        i = nxt
    return asais


def has_intervening_otru(asai: Asai) -> bool:
    """True when a Nirai packs Kural+Otru+Kural (otru between the two vocals).

    Trailing otru after both vocals (அகத், எழுத்) is not intervening.
    That packed reading is ambiguous with நேர்+நேர்; the Seer beam decides.
    """
    if asai.kind != "nirai":
        return False
    seen_vocal = False
    otru_since_vocal = False
    for token in asai.tokens:
        if token.vocalized:
            if seen_vocal and otru_since_vocal:
                return True
            seen_vocal = True
            otru_since_vocal = False
        elif token.kind == "otru" and seen_vocal:
            otru_since_vocal = True
    return False


def bits_of(asais: list[Asai]) -> tuple[int, ...]:
    return tuple(a.bit for a in asais)
