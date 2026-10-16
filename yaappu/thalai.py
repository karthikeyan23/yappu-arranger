"""Venpaa வெண்டளை look-ahead beam.

Before committing a foot, try length 2 then length 3:

1. If 2 Asai form Maa and lookahead is Nirai → Iyarseer
2. If 3 Asai form Kaai and lookahead is Ner → Venseer
3. If both succeed, keep both and score the next foot (beam width 2)
4. If both fail, record a Thalai violation and continue with the cheaper split

Vila / Kani are used only when no legal Maa/Kaai path exists.
"""

from __future__ import annotations

from dataclasses import dataclass

from yaappu.models import Adi, Asai, Seer, ThalaiLink, Violation
from yaappu.seer import classify_seer, is_eetru_shape, is_kaai, is_maa

BEAM_WIDTH = 2
THALAI_MAA = "மா முன் நிரை"
THALAI_KAAI = "காய் முன் நேர்"


@dataclass
class _State:
    index: int
    seers: list[Seer]
    violations: list[Violation]
    thalai: list[ThalaiLink]
    score: int
    maa_kaai: int = 0

    def key(self) -> tuple[int, int, int]:
        return (self.score, -self.maa_kaai, -len(self.seers))


@dataclass
class BeamResult:
    seers: list[Seer]
    thalai: list[ThalaiLink]
    violations: list[Violation]
    adis: list[Adi]
    score: int = 0


def _lookahead_legal(asais: list[Asai], start: int, length: int) -> bool:
    end = start + length
    bits = tuple(a.bit for a in asais[start:end])
    nxt = asais[end] if end < len(asais) else None
    if is_maa(bits):
        return nxt is None or nxt.kind == "nirai"
    if is_kaai(bits):
        return nxt is None or nxt.kind == "ner"
    return False


def _foot_cost(
    asais: list[Asai],
    start: int,
    length: int,
    *,
    eetru: bool,
) -> tuple[int, list[Violation], ThalaiLink | None, Seer]:
    chunk = asais[start : start + length]
    seer = classify_seer(chunk, eetru=eetru)
    nxt = asais[start + length] if start + length < len(asais) else None
    violations: list[Violation] = []
    link: ThalaiLink | None = None
    cost = 0

    if eetru:
        if not is_eetru_shape(tuple(a.bit for a in chunk)):
            cost += 8
            violations.append(
                Violation(
                    "eetru-shape",
                    f"ஈற்றுச்சீர் {seer.glyphs!r} is not நாள்/மலர்/காசு/பிறப்பு",
                    start,
                )
            )
        return cost, violations, link, seer

    if seer.seer_class in ("vila", "kani"):
        cost += 6
        violations.append(
            Violation(
                "vila-kani",
                f"{seer.name} is not a preferred Venpaa body foot",
                start,
            )
        )

    if nxt is None:
        return cost, violations, link, seer

    if seer.seer_class == "maa":
        ok = nxt.kind == "nirai"
        link = ThalaiLink(seer.name, nxt.kind, THALAI_MAA, ok)
        if not ok:
            cost += 10
            violations.append(
                Violation("thalai", f"{seer.name}: {THALAI_MAA} failed", start)
            )
    elif seer.seer_class == "kaai":
        ok = nxt.kind == "ner"
        link = ThalaiLink(seer.name, nxt.kind, THALAI_KAAI, ok)
        if not ok:
            cost += 10
            violations.append(
                Violation("thalai", f"{seer.name}: {THALAI_KAAI} failed", start)
            )
    return cost, violations, link, seer


def _at_eetru_slot(n_seers: int) -> bool:
    """Third seer of a line after at least one complete 4-seer adi."""
    return n_seers >= 6 and n_seers % 4 == 2


def _expand(state: _State, asais: list[Asai]) -> list[_State]:
    remaining = len(asais) - state.index
    if remaining <= 0:
        return []

    eetru_slot = _at_eetru_slot(len(state.seers))
    options: list[tuple[int, int, bool]] = []

    if eetru_slot and remaining in (1, 2):
        options.append((remaining, 0, True))
    if remaining >= 2:
        options.append((2, 0, eetru_slot and remaining == 2))
    if remaining >= 3:
        options.append((3, 0, False))
    if remaining == 1 and not eetru_slot:
        options.append((1, 4, True))

    legal: list[tuple[int, int, bool]] = []
    for length, _, eetru in options:
        if eetru:
            legal.append((length, 0, True))
        elif _lookahead_legal(asais, state.index, length):
            legal.append((length, 0, False))

    chosen = legal if legal else options
    next_states: list[_State] = []
    for length, extra, eetru in chosen:
        cost, vios, link, seer = _foot_cost(
            asais, state.index, length, eetru=eetru
        )
        cost += extra
        if not legal and not eetru:
            cost += 2
        new_seers = state.seers + [seer]
        new_vios = state.violations + vios
        new_thalai = state.thalai + ([link] if link else [])
        bonus = 1 if seer.seer_class in ("maa", "kaai", "eetru") else 0
        next_states.append(
            _State(
                index=state.index + length,
                seers=new_seers,
                violations=new_vios,
                thalai=new_thalai,
                score=state.score + cost,
                maa_kaai=state.maa_kaai + bonus,
            )
        )
    return next_states


def group_adis(seers: list[Seer]) -> list[Adi]:
    if not seers:
        return []
    adis: list[Adi] = []
    i = 0
    while len(seers) - i > 3:
        adis.append(Adi(seers=seers[i : i + 4], index=len(adis), eetradi=False))
        i += 4
    rest = seers[i:]
    adis.append(Adi(seers=rest, index=len(adis), eetradi=True))
    if rest:
        rest[-1].eetru = True
        if rest[-1].seer_class != "eetru":
            shaped = classify_seer(rest[-1].asais, eetru=True)
            rest[-1].name = shaped.name
            rest[-1].seer_class = shaped.seer_class
    return adis


def beam_seers(asais: list[Asai], *, width: int = BEAM_WIDTH) -> BeamResult:
    if not asais:
        return BeamResult(seers=[], thalai=[], violations=[], adis=[], score=0)

    beam = [_State(index=0, seers=[], violations=[], thalai=[], score=0)]
    complete: list[_State] = []

    while beam:
        nxt: list[_State] = []
        for state in beam:
            if state.index >= len(asais):
                complete.append(state)
                continue
            nxt.extend(_expand(state, asais))
        if not nxt:
            break
        nxt.sort(key=lambda s: s.key())
        beam = nxt[:width]
        for state in list(beam):
            if state.index >= len(asais):
                complete.append(state)
                beam.remove(state)

    if not complete:
        leftover = _State(
            index=len(asais),
            seers=beam[0].seers if beam else [],
            violations=(beam[0].violations if beam else [])
            + [Violation("incomplete", "Asai stream was not fully grouped", None)],
            thalai=beam[0].thalai if beam else [],
            score=(beam[0].score if beam else 99) + 20,
            maa_kaai=beam[0].maa_kaai if beam else 0,
        )
        complete.append(leftover)

    for state in complete:
        n = len(state.seers)
        if n % 4 == 3:
            state.score -= 20
        else:
            state.score += 12
            state.violations.append(
                Violation(
                    "adi-count",
                    f"Seer count {n} is not 4n+3 (Venpaa adi shape)",
                    None,
                )
            )
        if state.seers and not is_eetru_shape(state.seers[-1].bits):
            state.score += 4

    complete.sort(key=lambda s: s.key())
    best = complete[0]
    adis = group_adis(best.seers)
    _fill_seer_thalai(best)
    return BeamResult(
        seers=best.seers,
        thalai=best.thalai,
        violations=best.violations,
        adis=adis,
        score=best.score,
    )


def _fill_seer_thalai(state: _State) -> None:
    """Rebuild Thalai links from committed seers so names stay aligned."""
    links: list[ThalaiLink] = []
    for prev, cur in zip(state.seers, state.seers[1:]):
        first = cur.asais[0] if cur.asais else None
        if first is None:
            continue
        if prev.seer_class == "maa":
            links.append(
                ThalaiLink(prev.name, cur.name, THALAI_MAA, first.kind == "nirai")
            )
        elif prev.seer_class == "kaai":
            links.append(
                ThalaiLink(prev.name, cur.name, THALAI_KAAI, first.kind == "ner")
            )
    state.thalai = links
