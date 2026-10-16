"""Venpaa adi compiler.

parse_venpaa(text) -> ParseResult

Tokenize → Seer look-ahead beam (Asai options + Kutriyalukaram forks +
வெண்டளை) → adis of 4 seers, last adi 3 (eetradi).
"""

from __future__ import annotations

from yaappu.models import ParseResult
from yaappu.thalai import beam_seers
from yaappu.tokenize import tokenize


def parse_venpaa(text: str) -> ParseResult:
    tokens = tokenize(text)
    beam = beam_seers(tokens)
    asais = [asai for seer in beam.seers for asai in seer.asais]
    notation = "\n".join(adi.notation for adi in beam.adis)
    return ParseResult(
        text=text,
        tokens=tokens,
        asais=asais,
        seers=beam.seers,
        thalai=beam.thalai,
        adis=beam.adis,
        violations=beam.violations,
        notation=notation,
        kutriyal=beam.kutriyal,
    )
