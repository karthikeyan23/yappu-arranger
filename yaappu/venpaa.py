"""Venpaa adi compiler.

parse_venpaa(text) -> ParseResult
"""

from __future__ import annotations

from yaappu.maathirai import classify_maathirai
from yaappu.models import Adi, ParseResult
from yaappu.thalai import beam_seers
from yaappu.thodai import find_thodai
from yaappu.tokenize import tokenize


def format_poem(adis: list[Adi]) -> str:
    """Seer spaces and adi newlines only — never insert `|` inside a cluster."""
    return "\n".join(" ".join(seer.glyphs for seer in adi.seers) for adi in adis)


def parse_venpaa(text: str) -> ParseResult:
    tokens = tokenize(text)
    beam = beam_seers(tokens)
    asais = [asai for seer in beam.seers for asai in seer.asais]
    notation = "\n".join(adi.notation for adi in beam.adis)
    kutriyal_idx = {k.token_index for k in beam.kutriyal if k.reading == "otru-like"}
    return ParseResult(
        text=text,
        tokens=tokens,
        asais=asais,
        seers=beam.seers,
        thalai=beam.thalai,
        adis=beam.adis,
        violations=beam.violations,
        notation=notation,
        poem=format_poem(beam.adis),
        kutriyal=beam.kutriyal,
        maathirai=classify_maathirai(tokens, kutriyal_idx),
        thodai=find_thodai(beam.seers, beam.adis),
    )
