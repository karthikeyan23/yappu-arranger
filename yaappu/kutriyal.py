"""Kutriyalukaram candidate forks — no dictionary.

A token is a candidate when:

- it is kuril உ or uyirmei with ு
- it sits at a possible Seer edge (last token of a prospective Seer)
- the previous vowel in the Asai is already complete, or ு follows
  vallinam-class mei (க் ச் ட் த் ப் ற்)

Fork full Kural vs Otru-like half-maathirai. If both satisfy Thalai,
prefer the Otru-like reading (classical default).
"""

from __future__ import annotations

from yaappu.asai import parse_asais
from yaappu.models import Asai, KutriyalDecision, Token
from yaappu.tokenize import VALLINAM

_U = "உ"


def is_kuril_u(token: Token) -> bool:
    return token.kind == "kural" and token.vowel == _U


def apply_kutriyal(asais: list[Asai]) -> tuple[list[Asai], KutriyalDecision] | None:
    """If the last token of this foot is Kutriyalukaram, return the Otru-like foot."""
    if not asais:
        return None
    last = asais[-1]
    if not last.tokens:
        return None
    tok = last.tokens[-1]
    if not is_kuril_u(tok):
        return None
    # Only a closing Ner (single kuril-u) may be half-maathirai — do not
    # collapse the second vocal of a Nirai (that would turn முதல's மு).
    if last.kind != "ner":
        return None
    vocals = [t for t in last.tokens if t.vocalized]
    if len(vocals) != 1 or vocals[0].index != tok.index:
        return None
    # Classical cue without a dictionary: ு on vallinam (கு சு டு து பு று)
    # at a possible Seer edge after a completed previous Asai.
    if tok.consonant not in VALLINAM:
        return None
    if len(asais) < 2 and tok.index == 0:
        return None

    dec = KutriyalDecision(tok.glyph, tok.index, "otru-like", True)
    if len(asais) >= 2:
        prev = asais[-2]
        merged = Asai(tokens=prev.tokens + [tok], kind=prev.kind)
        return asais[:-2] + [merged], dec
    return None


def find_candidates(tokens: list[Token], asais: list[Asai]) -> list[int]:
    """Token indices that may be Kutriyalukaram at an Asai/Seer edge."""
    found: list[int] = []
    for asai in asais:
        if not asai.tokens:
            continue
        last = asai.tokens[-1]
        if not is_kuril_u(last) or last.index == 0:
            continue
        vocals_before = [t for t in asai.tokens[:-1] if t.vocalized]
        prev = tokens[last.index - 1] if last.index > 0 else None
        after_vocal = prev is not None and prev.vocalized
        after_vallinam_otru = (
            prev is not None and prev.kind == "otru" and prev.consonant in VALLINAM
        )
        if vocals_before or last.consonant in VALLINAM or after_vocal or after_vallinam_otru:
            found.append(last.index)
    return found
