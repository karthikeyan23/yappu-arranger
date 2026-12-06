"""Seer segmentation: exact dynamic programme over the Asai lattice, once per paa.

The Asai lattice (see asai.py) is nearly deterministic once word gaps are known.
What is left to decide is how Asai group into Seer, and that is what the four
paa disagree about. For every paa we find the grouping with the fewest rule
breaks and report those breaks honestly; the paa that breaks least is the
reading. Nothing is bent to make a verse fit.

Cost model (lower is better)
    HARD (100)  a rule of the paa is broken: reported as an error
    1–3         tolerated or stylistic: reported as a note, or silent
    soft edges  guessed word breaks, full-உகரம் readings, seers that cut a word
                or straddle two words, a seer that crosses a line the poet drew
"""

from __future__ import annotations

from dataclasses import dataclass, field

from yaappu.asai import Edge, Lattice, build_lattice, best_path
from yaappu.models import Asai, Seer, Token, Violation
from yaappu.seer import EETRU_SEER, SEER_NAMES, classify_seer

HARD = 100  # the verse breaks a rule of the paa itself
STRUCT = 30  # shape rules: line lengths, ஈற்றுச்சீர் — the poet may have cut lines elsewhere
COST_MID_WORD = 30  # a seer boundary inside a word: seers follow words unless the grammar forces a cut
COST_GUESS_CUT = 3  # a seer boundary where, in unspaced text, a word could end
COST_STRADDLE = 2  # a seer that spans a word gap (short words must join)
COST_LINE_CUT = 20  # a seer that spans a line the poet drew
COST_NOTE = 1
KANI_GAP = 4  # வஞ்சிப்பா: a run of this many சீர் without a கனி breaks the paa
COST_SHORT_FINAL = 3

NER, NIRAI = "ner", "nirai"
NOTE_CODES = frozenset({"thalai-note", "eetru-ukaram", "short-final", "seer-note"})


@dataclass(frozen=True)
class Profile:
    key: str
    tamil: str
    osai: str
    seer_ok: frozenset[str]
    thalai_ok: frozenset[tuple[str, str]]
    thalai_note: frozenset[tuple[str, str]] = frozenset()
    signature: str | None = None  # "kaai-nirai" | "kani" | None
    note_weight: int = COST_NOTE
    seer_note: frozenset[str] = frozenset()  # tolerated, but rare in this paa
    seer_note_weight: int = 3
    min_seers: int = 0
    min_adi: int = 0


VENPAA = Profile(
    "venpaa", "வெண்பா", "செப்பலோசை",
    frozenset({"maa", "vila", "kaai"}),
    frozenset({("maa", NIRAI), ("vila", NER), ("kaai", NER)}),
    min_seers=7, min_adi=2,
)
ASIRIYAPPAA = Profile(
    "asiriyappaa", "ஆசிரியப்பா", "அகவலோசை",
    frozenset({"maa", "vila"}),
    frozenset({("maa", NER), ("vila", NIRAI)}),
    # Other தளை may mix into an ஆசிரியப்பா (பிற தளை விரவி வரும்), கலித்தளை included.
    frozenset({("maa", NIRAI), ("vila", NER), ("kaai", NER), ("kaai", NIRAI)}),
    seer_note=frozenset({"kaai"}),
    min_seers=9, min_adi=3,
)
KALIPPAA = Profile(
    "kalipaa", "கலிப்பா", "துள்ளலோசை",
    frozenset({"maa", "vila", "kaai"}),
    frozenset({("maa", NIRAI), ("vila", NER), ("kaai", NER), ("kaai", NIRAI)}),
    signature="kaai-nirai", min_seers=11, min_adi=3,
)
VANJIPAA = Profile(
    "vanjipaa", "வஞ்சிப்பா", "தூங்கலோசை",
    frozenset({"maa", "vila", "kani"}),
    frozenset({("kani", NER), ("kani", NIRAI)}),
    frozenset({("maa", NER), ("maa", NIRAI), ("vila", NER), ("vila", NIRAI)}),
    signature="kani", min_seers=4, note_weight=12,
)

# Tie-break order when two paa break the same number of rules: most specific first.
PROFILES: tuple[Profile, ...] = (VENPAA, KALIPPAA, VANJIPAA, ASIRIYAPPAA)

# No paa at all: every சீர் and தளை allowed, no line lengths. Seers then follow
# the words, which is what பாவினம் (counted by சீர் per அடி) is judged on.
_ANY = frozenset({"maa", "vila", "kaai", "kani"})
FREE = Profile(
    "free", "அடி வடிவம்", "",
    _ANY,
    frozenset((c, k) for c in _ANY for k in (NER, NIRAI)),
)

def loc(prof: "Profile") -> str:
    """வெண்பாவில் — the paa name in the locative."""
    return prof.tamil + "வில்"


def dat(prof: "Profile") -> str:
    """வெண்பாவுக்கு."""
    return prof.tamil + "வுக்கு"


KIND_TAMIL = {NER: "நேர்", NIRAI: "நிரை"}
CLASS_TAMIL = {"maa": "மா", "vila": "விளம்", "kaai": "காய்", "kani": "கனி", "eetru": "ஈறு"}
# The class as a kind of சீர், with the sandhi each name takes: விளம் → விளச்சீர்.
SEER_KIND = {"maa": "மாச்சீர்", "vila": "விளச்சீர்", "kaai": "காய்ச்சீர்", "kani": "கனிச்சீர்", "eetru": "ஈற்றுச்சீர்"}


def _are(n: int) -> str:
    """உள்ளது / உள்ளன by number."""
    return "உள்ளது" if n == 1 else "உள்ளன"


@dataclass
class PaaScan:
    profile: Profile
    cost: int
    seers: list[Seer]
    seer_edges: list[tuple[Edge, ...]]
    violations: list[Violation]
    path: list[Edge]

    @property
    def errors(self) -> int:
        return sum(1 for v in self.violations if v.severity == "error")

    @property
    def notes(self) -> int:
        return len(self.violations) - self.errors


# ---------------------------------------------------------------- seer shape

def _class_of(bits: tuple[int, ...]) -> str | None:
    hit = SEER_NAMES.get(bits)
    return hit[1] if hit else None


def _is_eetru(bits: tuple[int, ...]) -> bool:
    return bits in EETRU_SEER


@dataclass(frozen=True)
class _Opt:
    end: int
    edges: tuple[Edge, ...]
    bits: tuple[int, ...]
    cls: str | None
    soft: int


class _Ctx:
    def __init__(self, lattice: Lattice, fragment: bool) -> None:
        self.lat = lattice
        self.S = lattice.syllables
        self.n = len(self.S)
        self.fragment = fragment
        self.line_mode = lattice.lines > 1 and not fragment
        self.last_line = self.S[-1].line if self.S else 0
        self.n_lines = lattice.lines
        self._opts: dict[int, list[_Opt]] = {}
        self._rank = {ln: r for r, ln in enumerate(sorted({s.line for s in self.S}))}

    def line_end(self, node: int) -> bool:
        return node == self.n or self.S[node].line != self.S[node - 1].line

    def line_rank(self, node: int) -> int:
        """0-based rank of the line that ends at `node`."""
        return self._rank[self.S[node - 1].line]

    def options(self, node: int) -> list[_Opt]:
        if node in self._opts:
            return self._opts[node]
        out: list[_Opt] = []

        def rec(at: int, acc: tuple[Edge, ...]) -> None:
            if acc:
                bits = tuple(1 if e.kind == NER else 0 for e in acc)
                out.append(_Opt(at, acc, bits, _class_of(bits), self._soft(node, at, acc)))
            if len(acc) == 3 or at >= self.n:
                return
            for e in self.lat.edges[at]:
                rec(e.end, acc + (e,))

        rec(node, ())
        self._opts[node] = out
        return out

    def _soft(self, start: int, end: int, edges: tuple[Edge, ...]) -> int:
        cost = sum(e.cost for e in edges)
        S = self.S
        if end < self.n and S[end - 1].word == S[end].word:
            guess = S[end].loose and S[end - 1].can_end
            cost += COST_GUESS_CUT if guess else COST_MID_WORD
        for k in range(start, end - 1):
            if S[k].word != S[k + 1].word:
                cost += COST_STRADDLE
            if self.lat.lines > 1 and S[k].line != S[k + 1].line:
                cost += COST_LINE_CUT
        return cost


# ---------------------------------------------------------------- rule checks

def _seer_checks(
    prof: Profile, ctx: _Ctx, opt: _Opt, prev_cls: str | None, is_last: bool
) -> list[tuple[str, int, str]]:
    """(code, weight, scope) for one Seer. scope: "seer" | "link"."""
    out: list[tuple[str, int, str]] = []
    k = len(opt.edges)
    cls = opt.cls

    if k == 1:
        if is_last:
            if prof.key == "venpaa" and not ctx.fragment:
                if not _is_eetru(opt.bits):
                    out.append(("eetru", STRUCT, "seer"))
            else:
                out.append(("short-final", COST_SHORT_FINAL, "seer"))
        else:
            out.append(("seer-short", HARD, "seer"))
        cls = None
    elif is_last and prof.key == "venpaa" and not ctx.fragment:
        if k == 2 and _is_eetru(opt.bits):
            last_syl = ctx.S[opt.end - 1]
            if not (opt.edges[-1].absorbed or last_syl.kutriyal):
                out.append(("eetru-ukaram", COST_NOTE * 2, "seer"))
        else:
            out.append(("eetru", STRUCT, "seer"))
            if cls not in prof.seer_ok:
                cls = None
    elif cls is not None and cls in prof.seer_note:
        out.append(("seer-note", prof.seer_note_weight, "seer"))
    elif cls is not None and cls not in prof.seer_ok:
        out.append(("seer-class", HARD, "seer"))

    if prev_cls is not None and opt.edges:
        key = (prev_cls, opt.edges[0].kind)
        if key in prof.thalai_ok:
            pass
        elif key in prof.thalai_note:
            out.append(("thalai-note", prof.note_weight, "link"))
        else:
            out.append(("thalai", HARD, "link"))
    return out


def _line_checks(prof: Profile, ctx: _Ctx, rank: int, count: int) -> list[tuple[str, int]]:
    L = ctx.n_lines
    last = rank == L - 1
    if prof.key == "free":
        return []
    if prof.key == "venpaa":
        ok = count == (3 if last else 4)
    elif prof.key == "vanjipaa":
        ok = count in (2, 3)
    elif prof.key == "asiriyappaa":
        ok = count in (3, 4)
    else:
        ok = count in (3, 4) if last else count == 4
    return [] if ok else [("adi-count", STRUCT)]


def _count_ok(prof: Profile, n: int) -> bool:
    if prof.key == "free":
        return True
    if prof.key == "venpaa":
        return n % 4 == 3 and n >= 7
    if prof.key == "vanjipaa":
        return (n % 2 == 0 or n % 3 == 0) and n >= 4
    if prof.key == "asiriyappaa":
        return n >= 9
    return n % 4 in (0, 3) and n >= 11


def _bucket(count: int) -> int:
    return count if count <= 24 else 24 + (count - 24) % 12


# ---------------------------------------------------------------- the DP

def _solve(prof: Profile, ctx: _Ctx) -> PaaScan:
    n = ctx.n
    State = tuple[int, str | None, int, bool, int]  # node, prev class, counter, signature seen, kani gap
    best: dict[State, tuple[int, State | None, _Opt | None]] = {}
    start: State = (0, None, 0, False, 0)
    best[start] = (0, None, None)
    by_node: dict[int, list[State]] = {0: [start]}

    for node in range(n):
        for st in by_node.get(node, []):
            base = best[st][0]
            _, prev_cls, c, sig, gap = st
            for opt in ctx.options(node):
                is_last = opt.end == n
                cost = base + opt.soft
                for _code, weight, _scope in _seer_checks(prof, ctx, opt, prev_cls, is_last):
                    cost += weight
                if prof.key == "free":
                    cost += _free_extra(ctx, opt, is_last)
                new_cls = opt.cls if len(opt.edges) > 1 else None
                new_sig = sig or (
                    prof.signature == "kani" and opt.cls == "kani"
                ) or (
                    prof.signature == "kaai-nirai"
                    and prev_cls == "kaai"
                    and opt.edges[0].kind == NIRAI
                )
                gap2 = 0
                if prof.signature == "kani":
                    gap2 = 0 if opt.cls == "kani" else gap + 1
                    if gap2 >= KANI_GAP:
                        cost += HARD
                        gap2 = 0
                if ctx.line_mode:
                    c2 = min(c + 1, 9)
                    if ctx.line_end(opt.end):
                        for _code, weight in _line_checks(prof, ctx, ctx.line_rank(opt.end), c2):
                            cost += weight
                        c2 = 0
                else:
                    c2 = _bucket(c + 1)
                nxt: State = (opt.end, new_cls, c2, new_sig, gap2)
                if nxt not in best or cost < best[nxt][0]:
                    best[nxt] = (cost, st, opt)
                    by_node.setdefault(opt.end, []).append(nxt)

    finals: list[tuple[int, State]] = []
    for st in dict.fromkeys(by_node.get(n, [])):  # ordered: ties must resolve the same way every run
        cost = best[st][0]
        for _code, weight, _msg in _final_checks(prof, ctx, st):
            cost += weight
        finals.append((cost, st))
    cost, st = min(finals, key=lambda x: x[0])

    chain: list[_Opt] = []
    cur: State | None = st
    while cur is not None:
        _, back, opt = best[cur]
        if opt is not None:
            chain.append(opt)
        cur = back
    chain.reverse()
    return _materialise(prof, ctx, chain, cost)


def _final_checks(prof: Profile, ctx: _Ctx, st) -> list[tuple[str, int, str]]:
    _, _, c, sig, _gap = st
    out: list[tuple[str, int, str]] = []
    if ctx.fragment:
        return out
    if ctx.line_mode:
        if ctx.n_lines < prof.min_adi:
            out.append(("adi-few", STRUCT, ""))
    elif not _count_ok(prof, c):
        out.append(("adi-count", STRUCT, ""))
    if prof.signature and not sig:
        out.append(("signature", HARD, ""))
    return out


def _materialise(prof: Profile, ctx: _Ctx, chain: list[_Opt], cost: int) -> PaaScan:
    lat = ctx.lat
    n_seers = len(chain)
    seers: list[Seer] = []
    violations: list[Violation] = []
    prev: Seer | None = None
    prev_cls: str | None = None
    counter = 0
    sig = False
    gap = 0

    for i, opt in enumerate(chain):
        is_last = i == n_seers - 1
        asais = [lat.build_asai(e) for e in opt.edges]
        eetru = is_last and (
            len(opt.edges) == 1
            or (prof.key == "venpaa" and not ctx.fragment and _is_eetru(opt.bits) and len(opt.edges) == 2)
        )
        seer = classify_seer(asais, eetru=eetru)
        seers.append(seer)
        for code, weight, scope in _seer_checks(prof, ctx, opt, prev_cls, is_last):
            violations.append(_violation(prof, code, weight, scope, i, seer, prev))
        if prof.signature == "kani" and opt.cls == "kani":
            sig = True
        if prof.signature == "kaai-nirai" and prev_cls == "kaai" and opt.edges[0].kind == NIRAI:
            sig = True
        if prof.signature == "kani":
            gap = 0 if opt.cls == "kani" else gap + 1
            if gap >= KANI_GAP:
                violations.append(Violation(
                    "signature",
                    f"சீர் {i - KANI_GAP + 2} முதல் {i + 1} வரை கனிச்சீர் ஒன்றும் இல்லை; "
                    "வஞ்சிப்பாவில் அடிதோறும் கனிச்சீர் வர வேண்டும்.",
                    i - KANI_GAP + 1, i,
                ))
                gap = 0
        prev_cls = opt.cls if len(opt.edges) > 1 else None
        prev = seer
        if ctx.line_mode:
            counter = min(counter + 1, 9)
            if ctx.line_end(opt.end):
                rank = ctx.line_rank(opt.end)
                for _code, weight in _line_checks(prof, ctx, rank, counter):
                    violations.append(_line_violation(prof, ctx, rank, counter, i))
                counter = 0
        else:
            counter += 1

    if not ctx.fragment:
        if not ctx.line_mode and not _count_ok(prof, n_seers):
            violations.append(_count_violation(prof, n_seers))
        if ctx.line_mode and ctx.n_lines < prof.min_adi:
            violations.append(Violation(
                "adi-few",
                f"{dat(prof)}க் குறைந்தது {prof.min_adi} அடி வேண்டும்; "
                f"இங்கே {ctx.n_lines} அடி மட்டுமே {_are(ctx.n_lines)}.",
                None,
            ))
        if prof.signature and not sig:
            msg = (
                "கலிப்பாவுக்கு உரிய கலித்தளை (காய் முன் நிரை) ஓரிடத்திலும் இல்லை."
                if prof.signature == "kaai-nirai"
                else "வஞ்சிப்பாவுக்கு உரிய கனிச்சீர் ஒன்றும் இல்லை."
            )
            violations.append(Violation("signature", msg, None))
        if prof.signature == "kani" and sig:
            kanis = sum(1 for sr in seers if sr.seer_class == "kani")
            if kanis * 4 < n_seers:
                violations.append(Violation(
                    "signature",
                    f"{n_seers} சீர்களில் கனிச்சீர் {kanis} மட்டுமே; "
                    "வஞ்சிப்பாவில் கனிச்சீர் மிகுதியாக வர வேண்டும்.",
                    None,
                ))
                cost += HARD

    path = [e for opt in chain for e in opt.edges]
    return PaaScan(prof, cost, seers, [o.edges for o in chain], violations, path)


def _violation(
    prof: Profile, code: str, weight: int, scope: str, i: int, seer: Seer, prev: Seer | None
) -> Violation:
    from yaappu.thalai import classify_link

    sev = "note" if code in NOTE_CODES else "error"
    if code == "thalai" and prev is not None:
        link = classify_link(prev, seer)
        return Violation(
            "thalai",
            f"தளை தட்டுகிறது: {prev.name} → {seer.name} ({link.rule}) {link.label} ஆகிறது; "
            f"{loc(prof)} இத்தளை வராது.",
            i - 1, i, sev,
        )
    if code == "thalai-note" and prev is not None:
        link = classify_link(prev, seer)
        return Violation(
            "thalai-note",
            f"{prev.name} → {seer.name}: {link.label}. {loc(prof)} இது பிற தளையாகக் கலந்து வரலாம்; "
            "முதன்மைத் தளை அன்று.",
            i - 1, i, sev,
        )
    if code == "seer-class":
        return Violation(
            "seer-class",
            f"“{seer.glyphs}” {seer.name}, ஒரு {SEER_KIND.get(seer.seer_class, 'சீர்')}; "
            f"{loc(prof)} {SEER_KIND.get(seer.seer_class, 'இச்சீர்')} வராது.",
            i, None, sev
        )
    if code == "seer-note":
        return Violation(
            "seer-note",
            f"“{seer.glyphs}” {seer.name}, ஒரு {SEER_KIND.get(seer.seer_class, 'சீர்')}; "
            f"{loc(prof)} இது அரிதாகவே வரும்.",
            i, None, sev
        )
    if code == "seer-short":
        return Violation(
            "seer-short",
            f"“{seer.glyphs}” ஓரசை மட்டுமே; அடியின் இடையில் ஓரசை தனிச்சீராக வராது.",
            i, None, sev
        )
    if code == "eetru":
        return Violation(
            "eetru",
            f"ஈற்றுச்சீர் “{seer.glyphs}” வெண்பாவுக்கு ஏற்றதன்று; "
            "நாள், மலர், காசு, பிறப்பு ஆகிய வாய்பாடுகளில் ஒன்றாக வேண்டும்.",
            i, None, sev,
        )
    if code == "eetru-ukaram":
        return Violation(
            "eetru-ukaram",
            f"ஈற்றுச்சீர் “{seer.glyphs}”: காசு, பிறப்பு வாய்பாட்டுச் சீர்கள் "
            "குற்றியலுகரத்தில் முடிவதே மரபு.",
            i, None, sev,
        )
    if code == "short-final":
        return Violation("short-final", f"ஈற்றுச்சீர் “{seer.glyphs}” ஓரசைச் சீர்.", i, None, sev)
    return Violation(code, code, i, None, sev)


def _line_violation(prof: Profile, ctx: _Ctx, rank: int, count: int, i: int) -> Violation:
    last = rank == ctx.n_lines - 1
    if prof.key == "venpaa":
        want = "3" if last else "4"
    elif prof.key == "vanjipaa":
        want = "2 அல்லது 3"
    else:
        want = "3 அல்லது 4" if (prof.key == "asiriyappaa" or last) else "4"
    return Violation(
        "adi-count",
        f"அடி {rank + 1}-இல் {count} சீர் {_are(count)}; {loc(prof)} இந்த அடிக்கு {want} சீர் வேண்டும்.",
        i, None, "error",
    )


def _count_violation(prof: Profile, n: int) -> Violation:
    if prof.key == "venpaa":
        msg = (
            f"மொத்தம் {n} சீர். வெண்பாவில் அடிக்கு நான்கு சீர், ஈற்றடிக்கு மூன்று; "
            "ஆகவே மொத்தம் 7, 11, 15 … என்று வர வேண்டும்."
        )
    elif prof.key == "vanjipaa":
        msg = f"மொத்தம் {n} சீர். வஞ்சிப்பாவின் அடிகள் இரண்டு அல்லது மூன்று சீர் கொண்டவை."
    else:
        msg = (
            f"மொத்தம் {n} சீர். ஆசிரியப்பாவுக்குக் குறைந்தது மூன்று அடி (அடிக்கு 3–4 சீர்) வேண்டும்."
            if prof.key == "asiriyappaa"
            else f"மொத்தம் {n} சீர். {prof.tamil}வின் அடிகள் நான்கு சீர் கொண்டவை; குறைந்தது மூன்று அடி வேண்டும்."
        )
    return Violation("adi-count", msg, None)


# ---------------------------------------------------------------- entry points

FRAGMENT_ASAI = 12


def scan_all(tokens: list[Token]) -> tuple[Lattice, list[PaaScan], bool]:
    """Scan one verse under all four paa. Returns (lattice, scans, fragment?)."""
    lattice = build_lattice(tokens)
    if not lattice.syllables:
        return lattice, [], True
    fragment = len(best_path(lattice)) < FRAGMENT_ASAI
    ctx = _Ctx(lattice, fragment)
    return lattice, [_solve(p, ctx) for p in PROFILES], fragment


def _free_extra(ctx: _Ctx, opt: _Opt, is_last: bool) -> int:
    """The word-following reading: keep words apart unless a one-asai word must join.

    A one-asai last word (நாள், இல) stands alone, and joining two words costs more
    than reading a குற்றியலுகரம் in full.
    """
    extra = 0
    if is_last and len(opt.edges) == 1:
        extra -= COST_SHORT_FINAL
    S = ctx.S
    for k in range(opt.edges[0].start, opt.end - 1):
        if S[k].word != S[k + 1].word:
            extra += COST_STRADDLE * 2
    return extra


def scan_free(lattice: Lattice, fragment: bool) -> PaaScan | None:
    """Seers that follow the words, under no paa's rules (see FREE)."""
    if not lattice.syllables:
        return None
    return _solve(FREE, _Ctx(lattice, fragment))


STRUCTURE_CODES = frozenset({"adi-count", "adi-few", "eetru", "signature"})


def choose(scans: list[PaaScan]) -> PaaScan:
    """The paa the text is most plausibly written in.

    A paa the text satisfies wins outright. When none is satisfied, the poet's
    intent shows in the shape (line lengths, ஈற்றுச்சீர், the paa's signature
    சீர்), so the paa with the fewest *shape* breaks is chosen and its தளை
    breaks are then reported as mistakes, rather than letting a looser paa
    absorb them.
    """
    order = {p.key: i for i, p in enumerate(PROFILES)}

    def shape(scan: PaaScan) -> int:
        return sum(1 for v in scan.violations if v.severity == "error" and v.code in STRUCTURE_CODES)

    def key(scan: PaaScan):
        if scan.errors == 0:
            return (0, 0, scan.cost, order[scan.profile.key])
        return (1, shape(scan), scan.cost, order[scan.profile.key])

    return min(scans, key=key)
