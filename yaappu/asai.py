"""Asai force-split DFA.

Left-to-right window over vocalized tokens. Trailing Otru always absorb.

- Nedil cannot start or extend a Nirai. A Nedil is நேர் (1); the next
  vocalized token starts a new Asai.
- At most two vocalized sounds. The third starts a new Asai.
- Nirai (0) is only குறில்+குறில் or குறில்+நெடில்.
"""

from __future__ import annotations

from yaappu.models import Asai, Token

NER = "ner"
NIRAI = "nirai"


def parse_asais(
    tokens: list[Token],
    *,
    otru_like: frozenset[int] | set[int] | None = None,
) -> list[Asai]:
    """Compile tokens into Asai. `otru_like` token indices are treated as Otru."""
    overrides = otru_like or frozenset()
    effective = [_effective(token, overrides) for token in tokens]
    asais: list[Asai] = []
    i = 0
    n = len(effective)

    while i < n:
        token, kind = effective[i]
        if kind == "otru":
            if asais:
                asais[-1].tokens.append(token)
            i += 1
            continue

        collected = [token]
        i += 1
        i = _absorb_otru(effective, i, collected)

        if kind == "kural" and i < n and effective[i][1] in ("kural", "nedil"):
            collected.append(effective[i][0])
            i += 1
            i = _absorb_otru(effective, i, collected)
            asais.append(Asai(tokens=collected, kind=NIRAI))
        else:
            asais.append(Asai(tokens=collected, kind=NER))

    return asais


def _effective(
    token: Token, overrides: frozenset[int] | set[int]
) -> tuple[Token, str]:
    if token.index in overrides:
        return token, "otru"
    return token, token.kind


def _absorb_otru(
    effective: list[tuple[Token, str]],
    i: int,
    collected: list[Token],
) -> int:
    n = len(effective)
    while i < n and effective[i][1] == "otru":
        collected.append(effective[i][0])
        i += 1
    return i


def bits_of(asais: list[Asai]) -> tuple[int, ...]:
    return tuple(a.bit for a in asais)
