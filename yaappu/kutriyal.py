"""Kutriyalukaram candidate forks — no dictionary.

A token is a candidate when:

- it is kuril உ or uyirmei with ு
- it sits at a possible Seer edge (last token of an Asai)
- the previous vowel in the Asai is already complete, or ு follows
  vallinam-class mei (க் ச் ட் த் ப் ற்)

Fork full Kural vs Otru-like half-maathirai. If both satisfy Thalai,
prefer the Otru-like reading (classical default).
"""

from __future__ import annotations

from itertools import product

from yaappu.asai import parse_asais
from yaappu.models import Asai, KutriyalDecision, Token
from yaappu.thalai import BeamResult, beam_seers
from yaappu.tokenize import VALLINAM

_U = "உ"


def is_kuril_u(token: Token) -> bool:
    return token.kind == "kural" and token.vowel == _U


def _follows_vallinam(token: Token) -> bool:
    return token.consonant in VALLINAM


def _previous_vowel_complete(asai: Asai, token: Token) -> bool:
    vocals = [t for t in asai.tokens if t.vocalized]
    if not vocals:
        return False
    if vocals[-1].index == token.index and len(vocals) >= 2:
        return True
    if vocals[-1].index != token.index:
        return True
    return False


def find_candidates(tokens: list[Token], asais: list[Asai]) -> list[int]:
    """Return token indices that may be Kutriyalukaram at a Seer edge."""
    found: list[int] = []
    for asai in asais:
        if not asai.tokens:
            continue
        last = asai.tokens[-1]
        if not is_kuril_u(last):
            continue
        if last.index == 0:
            continue
        complete = _previous_vowel_complete(asai, last)
        vallinam = _follows_vallinam(last)
        prev = tokens[last.index - 1] if last.index > 0 else None
        after_vocal = prev is not None and prev.vocalized
        after_vallinam_otru = (
            prev is not None and prev.kind == "otru" and prev.consonant in VALLINAM
        )
        if complete or vallinam or after_vocal or after_vallinam_otru:
            found.append(last.index)
    return found


def best_fork(tokens: list[Token]) -> tuple[BeamResult, list[Asai], list[KutriyalDecision]]:
    """Score Kural vs Otru-like assignments; prefer Otru-like on a Thalai tie."""
    default_asais = parse_asais(tokens)
    candidates = find_candidates(tokens, default_asais)
    if not candidates:
        result = beam_seers(default_asais)
        return result, default_asais, []

    best: tuple[BeamResult, list[Asai], tuple[bool, ...]] | None = None
    # False = full Kural, True = Otru-like. Iterate Otru-heavy first for ties.
    assignments = list(product([False, True], repeat=len(candidates)))
    assignments.sort(key=lambda flags: -sum(flags))

    for flags in assignments:
        otru_like = {idx for idx, flag in zip(candidates, flags) if flag}
        asais = parse_asais(tokens, otru_like=otru_like)
        result = beam_seers(asais)
        if best is None or _better(result, flags, best[0], best[2]):
            best = (result, asais, flags)

    assert best is not None
    result, asais, flags = best
    decisions = [
        KutriyalDecision(
            glyph=tokens[idx].glyph,
            token_index=idx,
            reading="otru-like" if flag else "kural",
            preferred=bool(flag),
        )
        for idx, flag in zip(candidates, flags)
    ]
    return result, asais, decisions


def _better(
    cand: BeamResult,
    cand_flags: tuple[bool, ...],
    champ: BeamResult,
    champ_flags: tuple[bool, ...],
) -> bool:
    cand_v = len(cand.violations)
    champ_v = len(champ.violations)
    if cand.score != champ.score:
        return cand.score < champ.score
    if cand_v != champ_v:
        return cand_v < champ_v
    # Both satisfy Thalai equally: prefer more Otru-like readings.
    return sum(cand_flags) > sum(champ_flags)
