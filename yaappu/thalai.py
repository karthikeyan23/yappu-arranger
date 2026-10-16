"""Venpaa வெண்டளை look-ahead beam (width 2).

Operates on tokens. At each index, try a 2-Asai Maa foot then a 3-Asai
Kaai foot, building the next Asai from the next 1–4 tokens:

1. If 2 Asai form Maa and lookahead is Nirai → Iyarseer
2. If 3 Asai form Kaai and lookahead is Ner → Venseer
3. If both succeed, keep both and score the next foot
4. If both fail, record a Thalai violation and continue with the cheaper split

Vila / Kani are used only when no legal Maa/Kaai path exists.
Kutriyalukaram Otru-like forks are scored here and preferred on a tie.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from yaappu.asai import asai_options, has_intervening_otru
from yaappu.kutriyal import apply_kutriyal
from yaappu.models import Adi, Asai, KutriyalDecision, Seer, ThalaiLink, Token, Violation
from yaappu.seer import (
    adi_class,
    classify_seer,
    is_eetru_shape,
    is_kaai,
    is_kani,
    is_maa,
    is_vila,
)

BEAM_WIDTH = 2
THALAI_MAA = "மா முன் நிரை"
THALAI_KAAI = "காய் முன் நேர்"


@dataclass
class _State:
    index: int
    seers: list[Seer]
    violations: list[Violation]
    thalai: list[ThalaiLink]
    kutriyal: list[KutriyalDecision]
    score: int
    maa_kaai: int = 0
    expect: str | None = None

    def key(self) -> tuple[int, int, int, int]:
        otru_likes = sum(1 for k in self.kutriyal if k.reading == "otru-like")
        return (self.score, -self.maa_kaai, -otru_likes, -len(self.seers))


@dataclass
class BeamResult:
    seers: list[Seer]
    thalai: list[ThalaiLink]
    violations: list[Violation]
    adis: list[Adi]
    kutriyal: list[KutriyalDecision] = field(default_factory=list)
    score: int = 0


def gather_asais(
    tokens: list[Token],
    start: int,
    count: int,
    expect: str | None = None,
) -> list[tuple[list[Asai], int]]:
    found: list[tuple[list[Asai], int]] = []

    def rec(i: int, acc: list[Asai]) -> None:
        if len(acc) == count:
            found.append((list(acc), i))
            return
        opts = asai_options(tokens, i)
        if not acc and expect:
            opts = [(a, n) for a, n in opts if a.kind == expect]
        for asai, nxt in opts:
            if nxt <= i:
                return
            acc.append(asai)
            rec(nxt, acc)
            acc.pop()

    rec(start, [])
    return found


def _lookahead_kinds(tokens: list[Token], start: int) -> set[str]:
    return {asai.kind for asai, _ in asai_options(tokens, start)}


def _legal(bits: tuple[int, ...], kinds: set[str], at_end: bool) -> bool:
    """Prefer a Venpaa link, but every other thalai remains a legal foot."""
    if at_end:
        return (
            is_maa(bits)
            or is_kaai(bits)
            or is_vila(bits)
            or is_kani(bits)
            or is_eetru_shape(bits)
        )
    if is_maa(bits) or is_vila(bits) or is_kaai(bits) or is_kani(bits):
        return bool(kinds & {"ner", "nirai"})
    return False


def _at_eetru_slot(n_seers: int) -> bool:
    return n_seers >= 6 and n_seers % 4 == 2


def _score_foot(
    asais: list[Asai],
    *,
    eetru: bool,
    kinds: set[str],
    at_end: bool,
    prefer: str = "venpaa",
) -> tuple[int, list[Violation], Seer]:
    """Venpaa links are cheaper when that paa is preferred. None of the seven is a violation."""
    seer = classify_seer(asais, eetru=eetru)
    if prefer != "venpaa":
        return 0, [], seer
    if eetru:
        return (0, [], seer) if is_eetru_shape(seer.bits) else (8, [], seer)
    if at_end or not kinds:
        return 0, [], seer
    venpaa = (
        (seer.seer_class == "maa" and "nirai" in kinds)
        or (seer.seer_class == "vila" and "ner" in kinds)
        or (seer.seer_class == "kaai" and "ner" in kinds)
    )
    if venpaa:
        return 0, [], seer
    if seer.seer_class == "kani":
        return 1, [], seer
    return 2, [], seer


def _expect_after(seer: Seer) -> str | None:
    if seer.eetru or seer.seer_class == "eetru":
        return None
    if seer.seer_class == "maa":
        return "nirai"
    if seer.seer_class == "vila":
        return "ner"
    if seer.seer_class == "kaai":
        return "ner"
    if seer.seer_class == "kani":
        return None
    return None


def _candidate_feet(
    tokens: list[Token],
    start: int,
    n_seers: int,
    expect: str | None,
) -> list[tuple[list[Asai], int, bool, KutriyalDecision | None]]:
    eetru_slot = _at_eetru_slot(n_seers)
    remaining_hint = len(tokens) - start
    lengths = [2, 3]
    if eetru_slot or (remaining_hint <= 4 and n_seers >= 4):
        lengths = [1, 2, 3]

    out: list[tuple[list[Asai], int, bool, KutriyalDecision | None]] = []
    for count in lengths:
        eetru = eetru_slot and count <= 2
        for asais, end in gather_asais(tokens, start, count, None):
            out.append((asais, end, eetru, None))
            variant = apply_kutriyal(asais)
            if variant is None:
                continue
            vasais, dec = variant
            if not vasais:
                continue
            v_eetru = eetru_slot and len(vasais) <= 2
            if len(vasais) in lengths or v_eetru:
                out.append((vasais, end, v_eetru, dec))
    del expect
    return out


def _expand(state: _State, tokens: list[Token], prefer: str = "venpaa") -> list[_State]:
    if state.index >= len(tokens):
        return []
    raw = _candidate_feet(tokens, state.index, len(state.seers), state.expect)
    if not raw:
        return []

    scored: list[tuple[int, _State, bool]] = []
    for asais, end, eetru, dec in raw:
        kinds = _lookahead_kinds(tokens, end)
        at_end = end >= len(tokens)
        bits = tuple(a.bit for a in asais)
        legal = _legal(bits, kinds, at_end) if not eetru else is_eetru_shape(bits)
        cost, vios, seer = _score_foot(
            asais, eetru=eetru, kinds=kinds, at_end=at_end, prefer=prefer
        )
        if dec:
            cost -= 3 if len(asais) < 2 or eetru else 1
        if prefer == "venpaa" and state.expect is None and asais and asais[0].kind == "nirai":
            cost -= 3
        elif prefer == "venpaa" and state.expect and asais and asais[0].kind == state.expect:
            cost -= 4
        packed = sum(1 for a in asais if has_intervening_otru(a))
        if packed:
            cost += 5 * packed
        if any(a.alabedhai for a in asais):
            cost -= 2
        seers_after = len(state.seers) + 1
        if at_end and prefer == "venpaa":
            if seers_after % 4 == 3:
                cost -= 20
            elif seers_after % 4 == 0:
                cost -= 8
            else:
                cost += 4
        elif at_end:
            if seers_after % 4 == 0 or seers_after % 3 == 0 or seers_after % 2 == 0:
                cost -= 8
        elif seers_after % 4 == 3:
            cost -= 2
        bonus = 1 if prefer == "venpaa" and seer.seer_class in ("maa", "kaai", "eetru") else 0
        nxt = _State(
            index=end,
            seers=state.seers + [seer],
            violations=state.violations + vios,
            thalai=state.thalai,
            kutriyal=state.kutriyal + ([dec] if dec else []),
            score=state.score + cost,
            maa_kaai=state.maa_kaai + bonus,
            expect=None if eetru or prefer != "venpaa" else _expect_after(seer),
        )
        scored.append((cost, nxt, legal))

    legal_states = [s for _, s, ok in scored if ok]
    chosen = legal_states if legal_states else [s for _, s, _ in scored]
    if not legal_states:
        for s in chosen:
            s.score += 2
    return chosen


def group_adis(seers: list[Seer], *, meter: str = "venpaa") -> list[Adi]:
    """Line breaks follow the paa: Venpaa 4…3, Vanji 2 or 3, others 4."""
    if not seers:
        return []
    if meter == "venpaa":
        adis: list[Adi] = []
        i = 0
        while len(seers) - i > 3:
            adis.append(Adi(seers=seers[i : i + 4], index=len(adis), eetradi=False))
            i += 4
        rest = seers[i:]
        complete = len(seers) >= 3 and len(seers) % 4 == 3
        adis.append(Adi(seers=rest, index=len(adis), eetradi=complete))
        if rest and complete and is_eetru_shape(rest[-1].bits):
            rest[-1].eetru = True
            shaped = classify_seer(rest[-1].asais, eetru=True)
            rest[-1].name = shaped.name
            rest[-1].seer_class = shaped.seer_class
        for adi in adis:
            adi.name = adi_class(len(adi.seers))
        return adis

    if meter == "vanjipaa" and len(seers) % 3 == 0:
        width = 3
    elif meter == "vanjipaa" and len(seers) % 2 == 0:
        width = 2
    else:
        width = 4
    adis = []
    for i in range(0, len(seers), width):
        chunk = seers[i : i + width]
        adis.append(Adi(seers=chunk, index=len(adis), eetradi=False))
    for adi in adis:
        adi.name = adi_class(len(adi.seers))
    return adis


def _body_class(seer: Seer) -> str:
    if seer.seer_class != "eetru":
        return seer.seer_class
    return "maa" if seer.bits and seer.bits[-1] == 1 else "vila"


def classify_link(prev: Seer, nxt: Seer) -> ThalaiLink:
    """Assign one of the seven Thalai labels to a seer junction."""
    first = nxt.asais[0].kind if nxt.asais else "ner"
    cls = _body_class(prev)
    if cls == "maa" and first == "nirai":
        return ThalaiLink(
            prev.name, nxt.name, THALAI_MAA, True,
            "இயற்சீர் வெண்டளை", "Iyarseer Vendhalai", "venpaa",
        )
    if cls == "maa" and first == "ner":
        return ThalaiLink(
            prev.name, nxt.name, "மா முன் நேர்", True,
            "நேரோன்றாசிரியத்தளை", "Neronraasiriya", "asiriyappaa",
        )
    if cls == "vila" and first == "ner":
        return ThalaiLink(
            prev.name, nxt.name, "விளம் முன் நேர்", True,
            "இயற்சீர் வெண்டளை", "Iyarseer Vendhalai", "venpaa",
        )
    if cls == "vila" and first == "nirai":
        return ThalaiLink(
            prev.name, nxt.name, "விளம் முன் நிரை", True,
            "நிரையொன்றாசிரியத்தளை", "Niraiyonraasiriya", "asiriyappaa",
        )
    if cls == "kaai" and first == "ner":
        return ThalaiLink(
            prev.name, nxt.name, THALAI_KAAI, True,
            "வெண்சீர் வெண்டளை", "Venseer Vendhalai", "venpaa",
        )
    if cls == "kaai" and first == "nirai":
        return ThalaiLink(
            prev.name, nxt.name, "காய் முன் நிரை", True,
            "கலித்தளை", "Kalidhalai", "kalipaa",
        )
    if cls == "kani" and first == "nirai":
        return ThalaiLink(
            prev.name, nxt.name, "கனி முன் நிரை", True,
            "ஒன்றிய வஞ்சித்தளை", "Ondriya Vanjithalai", "vanjipaa",
        )
    return ThalaiLink(
        prev.name, nxt.name, "கனி முன் நேர்", True,
        "ஒன்றாத வஞ்சித்தளை", "Ondraadha Vanjithalai", "vanjipaa",
    )


def _fill_thalai(seers: list[Seer]) -> list[ThalaiLink]:
    return [classify_link(prev, cur) for prev, cur in zip(seers, seers[1:])]


PAA_NAME = {
    "venpaa": ("வெண்பா", "செப்பலோசை"),
    "asiriyappaa": ("ஆசிரியப்பா", "அகவலோசை"),
    "kalipaa": ("கலிப்பா", "துள்ளலோசை"),
    "vanjipaa": ("வஞ்சிப்பா", "தூங்கலோசை"),
    "mixed": ("கலப்பு", ""),
}


def classify_paa(
    seers: list[Seer],
    thalai: list[ThalaiLink],
    adis: list[Adi] | None = None,
) -> dict[str, Any]:
    """Which of the four paa families the thalai links and line lengths support."""
    del adis
    counts: dict[str, int] = {}
    for link in thalai:
        counts[link.meter] = counts.get(link.meter, 0) + 1
    if not thalai:
        return {"meter": "", "tamil": "", "osai": "", "fits": False, "counts": {}}
    top = max(counts, key=lambda key: counts[key])
    uniform = len(counts) == 1
    meter = top if uniform else "mixed"
    tamil, osai = PAA_NAME[meter]
    n = len(seers)
    eetru = bool(seers) and is_eetru_shape(seers[-1].bits)
    fits = False
    if uniform and meter == "venpaa":
        fits = n % 4 == 3 and eetru
    elif uniform and meter in ("asiriyappaa", "kalipaa"):
        fits = n > 0 and n % 4 == 0
    elif uniform and meter == "vanjipaa":
        fits = n > 0 and (n % 2 == 0 or n % 3 == 0)
    return {
        "meter": meter,
        "tamil": tamil,
        "osai": osai,
        "fits": fits,
        "counts": counts,
    }


def beam_seers(
    tokens: list[Token],
    *,
    width: int = BEAM_WIDTH,
    prefer: str = "venpaa",
) -> BeamResult:
    if not tokens:
        return BeamResult(seers=[], thalai=[], violations=[], adis=[])

    beam = [_State(index=0, seers=[], violations=[], thalai=[], kutriyal=[], score=0)]
    complete: list[_State] = []

    for _ in range(len(tokens) + 2):
        nxt: list[_State] = []
        for state in beam:
            if state.index >= len(tokens):
                complete.append(state)
                continue
            nxt.extend(_expand(state, tokens, prefer))
        if not nxt:
            break
        nxt.sort(key=lambda s: s.key())
        beam = nxt[:width]
        still: list[_State] = []
        for state in beam:
            if state.index >= len(tokens):
                complete.append(state)
            else:
                still.append(state)
        beam = still
        if not beam:
            break

    if not complete:
        leftovers = beam[:1]
        extra = [
            Violation("incomplete", "Token stream was not fully grouped", None)
        ]
        if leftovers:
            leftovers[0].violations.extend(extra)
            leftovers[0].score += 20
            complete.extend(leftovers)
        else:
            return BeamResult(
                seers=[],
                thalai=[],
                violations=extra,
                adis=[],
                score=99,
            )

    for state in complete:
        n = len(state.seers)
        if prefer == "venpaa" and n % 4 == 3:
            state.score -= 20
        elif n % 4 == 0 and n:
            state.score -= 8
        elif prefer == "venpaa":
            state.score += 4
        if prefer == "venpaa" and state.seers and not is_eetru_shape(state.seers[-1].bits):
            state.score += 4
        state.thalai = _fill_thalai(state.seers)
        meters = {link.meter for link in state.thalai}
        if len(meters) == 1:
            state.score -= 6

    complete.sort(key=lambda s: s.key())
    best = complete[0]
    meter = classify_paa(best.seers, best.thalai)["meter"] or "mixed"
    return BeamResult(
        seers=best.seers,
        thalai=best.thalai,
        violations=best.violations,
        adis=group_adis(best.seers, meter=meter),
        kutriyal=best.kutriyal,
        score=best.score,
    )
