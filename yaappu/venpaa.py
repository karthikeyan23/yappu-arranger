"""Venpaa adi compiler.

parse_venpaa(text) -> ParseResult

Tokenize → Asai stream (with Kutriyalukaram forks) → Seer stream with
Thalai links → adis of 4 seers, last adi 3 (eetradi).
"""

from __future__ import annotations

from yaappu.kutriyal import best_fork
from yaappu.models import ParseResult
from yaappu.tokenize import tokenize


def parse_venpaa(text: str) -> ParseResult:
    tokens = tokenize(text)
    beam, asais, kutriyal = best_fork(tokens)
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
        kutriyal=kutriyal,
    )
