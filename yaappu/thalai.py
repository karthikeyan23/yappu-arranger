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

from yaappu.asai import asai_options, has_intervening_otru
from yaappu.kutriyal import apply_kutriyal
from yaappu.models import Adi, Asai, KutriyalDecision, Seer, ThalaiLink, Token, Violation
from yaappu.seer import adi_class, classify_seer, is_eetru_shape, is_kaai, is_maa, is_vila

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
    if at_end:
        return (
            is_maa(bits)
            or is_kaai(bits)
            or is_vila(bits)
            or is_eetru_shape(bits)
        )
    if is_maa(bits):
        return "nirai" in kinds
    if is_vila(bits):
        return "ner" in kinds
    if is_kaai(bits):
        return "ner" in kinds
    return False


def _at_eetru_slot(n_seers: int) -> bool:
    return n_seers >= 6 and n_seers % 4 == 2


def _score_foot(
    asais: list[Asai],
    *,
    eetru: bool,
    kinds: set[str],
    at_end: bool,
) -> tuple[int, list[Violation], Seer]:
    seer = classify_seer(asais, eetru=eetru)
    bits = seer.bits
    violations: list[Violation] = []
    cost = 0
    if eetru:
        if not is_eetru_shape(bits):
            cost += 8
            violations.append(
                Violation(
                    "eetru-shape",
                    f"ஈற்றுச்சீர் {seer.glyphs!r} is not நாள்/மலர்/காசு/பிறப்பு",
                    None,
                )
            )
        return cost, violations, seer

    if seer.seer_class == "kani":
        cost += 6
        violations.append(
            Violation("kani", f"{seer.name} is Vanjipaa (ஒன்றிய/ஒன்றாத வஞ்சித்தளை)", None)
        )
    elif seer.seer_class == "vila" and not at_end and "ner" not in kinds:
        cost += 6
        violations.append(
            Violation(
                "vila-kani",
                f"{seer.name} needs விளம் முன் நேர் for இயற்சீர் வெண்டளை",
                None,
            )
        )
    if at_end:
        return cost, violations, seer
    if seer.seer_class == "maa" and "nirai" not in kinds:
        cost += 10
        violations.append(Violation("thalai", f"{seer.name}: {THALAI_MAA} failed", None))
    elif seer.seer_class == "vila" and "ner" not in kinds:
        cost += 10
        violations.append(Violation("thalai", f"{seer.name}: விளம் முன் நேர் failed", None))
    elif seer.seer_class == "kaai" and "ner" not in kinds:
        cost += 10
        violations.append(Violation("thalai", f"{seer.name}: {THALAI_KAAI} failed", None))
    return cost, violations, seer


def _expect_after(seer: Seer) -> str | None:
    if seer.seer_class == "maa":
        return "nirai"
    if seer.seer_class in ("kaai", "vila"):
        return "ner"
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
    if eetru_slot:
        lengths = [1, 2, 3]
    elif remaining_hint <= 4 and n_seers >= 4:
        lengths = [1, 2, 3]

    out: list[tuple[list[Asai], int, bool, KutriyalDecision | None]] = []
    for count in lengths:
        eetru = eetru_slot and count <= 2
        for asais, end in gather_asais(tokens, start, count, expect):
            out.append((asais, end, eetru, None))
            variant = apply_kutriyal(asais)
            if variant is None:
                continue
            vasais, dec = variant
            if not vasais:
                continue
            if expect and vasais[0].kind != expect:
                continue
            v_eetru = eetru_slot and len(vasais) <= 2
            if len(vasais) in lengths or v_eetru:
                out.append((vasais, end, v_eetru, dec))
    return out


def _expand(state: _State, tokens: list[Token]) -> list[_State]:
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
        cost, vios, seer = _score_foot(asais, eetru=eetru, kinds=kinds, at_end=at_end)
        if dec:
            cost -= 3 if len(asais) < 2 or eetru else 1
        if state.expect is None and asais and asais[0].kind == "nirai":
            cost -= 3
        packed = sum(1 for a in asais if has_intervening_otru(a))
        if packed:
            cost += 5 * packed
        if any(a.alabedhai for a in asais):
            cost -= 2
        seers_after = len(state.seers) + 1
        if at_end:
            if seers_after % 4 == 3:
                cost -= 20
            else:
                cost += 12
        elif seers_after % 4 == 3:
            cost -= 2
        bonus = 1 if seer.seer_class in ("maa", "kaai", "eetru") else 0
        nxt = _State(
            index=end,
            seers=state.seers + [seer],
            violations=state.violations + vios,
            thalai=state.thalai,
            kutriyal=state.kutriyal + ([dec] if dec else []),
            score=state.score + cost,
            maa_kaai=state.maa_kaai + bonus,
            expect=None if eetru else _expect_after(seer),
        )
        scored.append((cost, nxt, legal))

    legal_states = [s for _, s, ok in scored if ok]
    chosen = legal_states if legal_states else [s for _, s, _ in scored]
    if not legal_states:
        for s in chosen:
            s.score += 2
    return chosen


def group_adis(seers: list[Seer]) -> list[Adi]:
    if not seers:
        return []
    adis: list[Adi] = []
    i = 0
    while len(seers) - i > 3:
        adis.append(Adi(seers=seers[i : i + 4], index=len(adis), eetradi=False))
        i += 4
    rest = seers[i:]
    complete = len(seers) >= 3 and len(seers) % 4 == 3
    adis.append(Adi(seers=rest, index=len(adis), eetradi=complete))
    if rest and complete:
        rest[-1].eetru = True
        shaped = classify_seer(rest[-1].asais, eetru=True)
        rest[-1].name = shaped.name
        rest[-1].seer_class = shaped.seer_class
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
            prev.name, nxt.name, "மா முன் நேர்", False,
            "நேரோன்றாசிரியத்தளை", "Neronraasiriya", "asiriyappaa",
        )
    if cls == "vila" and first == "ner":
        return ThalaiLink(
            prev.name, nxt.name, "விளம் முன் நேர்", True,
            "இயற்சீர் வெண்டளை", "Iyarseer Vendhalai", "venpaa",
        )
    if cls == "vila" and first == "nirai":
        return ThalaiLink(
            prev.name, nxt.name, "விளம் முன் நிரை", False,
            "நிரையொன்றாசிரியத்தளை", "Niraiyonraasiriya", "asiriyappaa",
        )
    if cls == "kaai" and first == "ner":
        return ThalaiLink(
            prev.name, nxt.name, THALAI_KAAI, True,
            "வெண்சீர் வெண்டளை", "Venseer Vendhalai", "venpaa",
        )
    if cls == "kaai" and first == "nirai":
        return ThalaiLink(
            prev.name, nxt.name, "காய் முன் நிரை", False,
            "கலித்தளை", "Kalidhalai", "kalipaa",
        )
    if cls == "kani" and first == "nirai":
        return ThalaiLink(
            prev.name, nxt.name, "கனி முன் நிரை", False,
            "ஒன்றிய வஞ்சித்தளை", "Ondriya Vanjithalai", "vanjipaa",
        )
    return ThalaiLink(
        prev.name, nxt.name, "கனி முன் நேர்", False,
        "ஒன்றாத வஞ்சித்தளை", "Ondraadha Vanjithalai", "vanjipaa",
    )


def _fill_thalai(seers: list[Seer]) -> list[ThalaiLink]:
    return [classify_link(prev, cur) for prev, cur in zip(seers, seers[1:])]


def beam_seers(tokens: list[Token], *, width: int = BEAM_WIDTH) -> BeamResult:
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
            nxt.extend(_expand(state, tokens))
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
        state.thalai = _fill_thalai(state.seers)

    complete.sort(key=lambda s: s.key())
    best = complete[0]
    return BeamResult(
        seers=best.seers,
        thalai=best.thalai,
        violations=best.violations,
        adis=group_adis(best.seers),
        kutriyal=best.kutriyal,
        score=best.score,
    )
