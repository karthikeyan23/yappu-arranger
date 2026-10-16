"""Yaappu adi compiler.

parse_venpaa(text) -> ParseResult

The entry name is historical. The reading is Venpaa when that meter fits,
and Asiriyappa, Kalippa, or Vanjippa when one of those fits instead.
"""

from __future__ import annotations

from yaappu.maathirai import classify_maathirai
from yaappu.models import Adi, ParseResult
from yaappu.thalai import beam_seers, classify_paa
from yaappu.thodai import find_thodai
from yaappu.tokenize import tokenize


def format_poem(adis: list[Adi]) -> str:
    """Seer spaces and adi newlines only — never insert `|` inside a cluster."""
    return "\n".join(" ".join(seer.glyphs for seer in adi.seers) for adi in adis)


def _compile(text: str, prefer: str) -> ParseResult:
    tokens = tokenize(text)
    beam = beam_seers(tokens, prefer=prefer)
    paa = classify_paa(beam.seers, beam.thalai, beam.adis)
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
        paa=paa,
    )


def _usable(result: ParseResult) -> bool:
    meter = result.paa.get("meter") or ""
    return bool(result.paa.get("fits") and meter not in ("", "mixed"))


def parse_venpaa(text: str) -> ParseResult:
    """Venpaa reading when that meter fits a full verse. Otherwise the paa that fits."""
    venpaa = _compile(text, "venpaa")
    if _usable(venpaa) and len(venpaa.seers) >= 7:
        return venpaa
    other = _compile(text, "any")
    if _usable(other) and not _usable(venpaa):
        return other
    if _usable(other) and _usable(venpaa) and len(venpaa.seers) < 7:
        return other
    if _usable(venpaa):
        return venpaa
    return other if _usable(other) else venpaa
