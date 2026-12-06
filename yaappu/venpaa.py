"""Yaappu compiler.

parse_venpaa(text) -> ParseResult

The entry name is historical. The text is read as whichever of Venpaa,
Asiriyappaa, Kalippaa or Vanjippaa it breaks the fewest rules of; the other
three are reported alongside, with the rules they would break.
"""

from __future__ import annotations

import re

from yaappu.maathirai import classify_maathirai
from yaappu.models import (
    Adi,
    KutriyalDecision,
    PaaReport,
    ParseResult,
    Seer,
    ThalaiLink,
    Violation,
)
from yaappu.paavinam import find_paavinam
from yaappu.scan import PaaScan, choose, scan_all, scan_free
from yaappu.seer import adi_class
from yaappu.thalai import fill_links, group_adis
from yaappu.thodai import find_thodai
from yaappu.tokenize import tokenize

_WS = re.compile(r"[ \t\r\n ​‌‍﻿]+")


def format_poem(adis: list[Adi]) -> str:
    """Seer spaces and adi newlines only — never insert `|` inside a cluster."""
    return "\n".join(" ".join(seer.glyphs for seer in adi.seers) for adi in adis)


def _group_by_lines(seers: list[Seer], lines: list[int]) -> list[Adi]:
    adis: list[Adi] = []
    current: list[Seer] = []
    last: int | None = None
    for seer, ln in zip(seers, lines):
        if last is not None and ln != last and current:
            adis.append(Adi(seers=current, index=len(adis)))
            current = []
        current.append(seer)
        last = ln
    if current:
        adis.append(Adi(seers=current, index=len(adis)))
    for adi in adis:
        adi.name = adi_class(len(adi.seers))
    return adis


def _thalai_counts(links: list[ThalaiLink]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for link in links:
        counts[link.meter] = counts.get(link.meter, 0) + 1
    return counts


def _report(scan: PaaScan) -> PaaReport:
    prof = scan.profile
    links = fill_links(scan.seers)
    return PaaReport(
        key=prof.key,
        tamil=prof.tamil,
        osai=prof.osai,
        fits=scan.errors == 0,
        errors=scan.errors,
        notes=scan.notes,
        cost=scan.cost,
        seer_count=len(scan.seers),
        violations=scan.violations,
        thalai_counts=_thalai_counts(links),
    )


def _paavinam(lattice, fragment: bool, fitted: str | None):
    """(பாவினம் hits, the word-following scan they were read from).

    Judged by the shape of the lines the poet drew, so nothing without lines.
    When a paa already fits, its own இனம் is not offered (a நேரிசை வெண்பா is not
    a வெண்டுறை); the other families' shapes are still listed.
    """
    if fragment or lattice.lines < 2:
        return [], None
    free = scan_free(lattice, fragment)
    if free is None:
        return [], None
    lines = [lattice.syllables[edges[-1].end - 1].line for edges in free.seer_edges]
    adis = _group_by_lines(free.seers, lines)
    hits = find_paavinam(adis, fill_links(free.seers))
    return [h for h in hits if h.family != fitted], free


def _status(scan: PaaScan, fragment: bool) -> str:
    if fragment:
        return "fragment"
    if scan.errors == 0:
        return "fits"
    if scan.errors <= max(2, round(0.2 * len(scan.seers))):
        return "near"
    return "none"


def _empty(text: str) -> ParseResult:
    return ParseResult(
        text=text, tokens=[], asais=[], seers=[], thalai=[], adis=[],
        violations=[], notation="",
        paa={"meter": "", "tamil": "", "osai": "", "fits": False, "status": "empty", "counts": {}},
    )


METERS = ("venpaa", "asiriyappaa", "kalipaa", "vanjipaa")


def parse_venpaa(
    text: str, *, ignore_gaps: bool = False, meter: str | None = None
) -> ParseResult:
    """Scan one verse. Spaces mark words; newlines mark adi. Both are optional.

    `meter` forces the reading to one paa (see METERS) instead of the best fit,
    so a verse can be checked against the paa the poet meant.
    """
    if meter is not None and meter not in METERS:
        raise ValueError(f"unknown meter {meter!r}; expected one of {METERS}")
    if ignore_gaps:
        text = _WS.sub("", text)
    tokens = tokenize(text)
    lattice, scans, fragment = scan_all(tokens)
    if not scans:
        return _empty(text)

    best = next(s for s in scans if s.profile.key == meter) if meter else choose(scans)
    status = _status(best, fragment)
    paavinam, free = _paavinam(lattice, fragment, best.profile.key if status == "fits" else None)
    # No paa fits, but the lines have the shape of a பாவினம்: that is the verse's
    # form, and it is scanned by its words, not bent to the nearest paa's rules.
    inam = bool(paavinam) and free is not None and status != "fits" and meter is None
    if inam:
        status = "inam"
        prof = next(s.profile for s in scans if s.profile.key == paavinam[0].family)
        reading = free
    else:
        prof = best.profile
        reading = best
    seers = reading.seers
    links = fill_links(seers)
    allowed = prof.thalai_ok | prof.thalai_note
    for link, prev, nxt in zip(links, seers, seers[1:]):
        first = nxt.asais[0].kind if nxt.asais else "ner"
        # A பாவினம் does not bind its parent's தளை; every link stands.
        link.satisfied = inam or (prev.seer_class, first) in allowed

    lines = [lattice.syllables[edges[-1].end - 1].line for edges in reading.seer_edges]
    if lattice.lines > 1:
        adis = _group_by_lines(seers, lines)
    else:
        adis = group_adis(seers, meter=prof.key)
    for adi in adis:
        if not adi.name:
            adi.name = adi_class(len(adi.seers))
    if prof.key == "venpaa" and not inam and not fragment and adis and len(adis[-1].seers) == 3:
        adis[-1].eetradi = True

    asais = [asai for seer in seers for asai in seer.asais]
    absorbed = {
        lattice.syllables[k].head.index
        for e in reading.path
        for k in e.absorbed
    }
    kutriyal: list[KutriyalDecision] = []
    for syl in lattice.syllables:
        if syl.kutriyal:
            idx = syl.head.index
            reading = "otru-like" if idx in absorbed else "kural"
            kutriyal.append(KutriyalDecision(syl.head.glyph, idx, reading, reading == "otru-like"))

    paa = {
        "meter": prof.key,
        "tamil": prof.tamil,
        "osai": prof.osai,
        "fits": status in ("fits", "inam"),
        "status": status,
        "errors": 0 if inam else best.errors,
        "counts": _thalai_counts(links),
        # A பாவினம் names the verse only when no paa fits it outright.
        "paavinam": paavinam[0].tamil if inam else "",
    }
    return ParseResult(
        text=text,
        tokens=tokens,
        asais=asais,
        seers=seers,
        thalai=links,
        adis=adis,
        violations=[] if inam else best.violations,
        notation="\n".join(adi.notation for adi in adis),
        poem=format_poem(adis),
        kutriyal=kutriyal,
        maathirai=classify_maathirai(tokens, absorbed),
        thodai=find_thodai(seers, adis),
        paavinam=paavinam,
        paa=paa,
        reports=sorted([_report(s) for s in scans], key=lambda r: r.cost),
        mode="spaced" if lattice.spaced else "continuous",
        line_hints=lattice.lines > 1,
    )


__all__ = ["parse_venpaa", "format_poem", "Violation"]
