"""Syllables and Asai.

Tamil Asai is decided inside a word, from syllable weight alone:

- நேர் (1): one syllable that is long (நெடில்) or closed (ஒற்றில் முடிவது),
  or a short open (குறில்) syllable that ends its word.
- நிரை (0): a short open syllable followed, in the same word, by any other
  syllable (short or long, open or closed).

So `கற்க` is கற்|க (நேர் நேர்): a குறில் closed by an ஒற்று is already a
நேர், and an ஒற்று never lets the syllable pair forward.

Word gaps in the input are real information and a NIRAI never crosses one.
When the text carries no gaps (or a "word" is too long to be a word) the
parser cannot know where a short syllable stops a word, so it offers the
alternative of a break, at a cost.

A குற்றியலுகரம் at the end of a word may be read in full or as an ஒற்று
(½ மாத்திரை) that closes the syllable before it. Both readings are offered.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from yaappu.kutriyal import is_kutriyal_shape
from yaappu.maathirai import is_alabedhai_pair
from yaappu.models import Asai, Token
from yaappu.tokenize import VALLINAM

NER = "ner"
NIRAI = "nirai"

LOOSE_SYLLABLES = 9  # a "word" longer than this is treated as unspaced text
COST_BREAK = 3  # guessing a word end inside unspaced text
COST_FULL_KUTRIYAL = 2  # reading a குற்றியலுகரம் as a full உகரம்

# மொழி முதல் / இறுதி எழுத்துகள்: which letters a Tamil word may start or end with.
INITIAL_CONSONANTS = frozenset("கசதநபமவயஞங" + "ஜஶஷஸஹ")
FINAL_MEI = frozenset("ஞணநமனயரலவழள")


def forced_break(prev: Token, tok: Token) -> bool:
    """A standalone உயிர் never sits inside a word, so it starts one.

    The one exception is அளபெடை, where the extra vowel follows its நெடில் (ஆஅ, தொழாஅர்).
    """
    if not tok.vocalized or tok.consonant is not None:
        return False
    return not (prev.kind == "nedil" and is_alabedhai_pair(prev, tok))


def boundary_possible(prev: Token, nxt: Token) -> bool:
    """Could a word end after `prev` and a new one start at `nxt`? (மொழி முதல்/இறுதி)

    A word starts only with an உயிர் or க ச த ந ப ம வ ய ஞ ங. It ends with an
    உயிர் or உயிர்மெய், or with ஞ் ண் ந் ம் ன் ய் ர் ல் வ் ழ் ள். A வல்லின ஒற்று
    can close a word only when the next word doubles it (கசடறக் கற்பவை).
    """
    if nxt.consonant is not None and nxt.consonant not in INITIAL_CONSONANTS:
        return False
    if prev.kind == "otru":
        c = prev.consonant
        if c in FINAL_MEI:
            return True
        if c in VALLINAM:
            return nxt.consonant == c
        return False
    return True


@dataclass
class Syllable:
    index: int
    tokens: list[Token]
    word: int
    line: int
    long: bool
    closed: bool
    last_in_word: bool = False
    loose: bool = False
    kutriyal: bool = False
    kut_certain: bool = False  # the உகரம் ends a word we know of, not one we guess
    can_end: bool = False  # phonotactically, a word may end after this syllable

    @property
    def head(self) -> Token:
        return next(t for t in self.tokens if t.vocalized)

    @property
    def glyphs(self) -> str:
        return "".join(t.glyph for t in self.tokens)


@dataclass(frozen=True)
class Edge:
    """One Asai over syllables [start, end). `absorbed` lists ஒற்றுபோல் உகரம்."""

    start: int
    end: int
    kind: str
    cost: int = 0
    absorbed: tuple[int, ...] = ()


@dataclass
class Lattice:
    syllables: list[Syllable]
    edges: list[list[Edge]] = field(default_factory=list)
    spaced: bool = False
    lines: int = 1

    def build_asai(self, edge: Edge) -> Asai:
        toks: list[Token] = []
        for syl in self.syllables[edge.start : edge.end]:
            toks.extend(syl.tokens)
        return Asai(tokens=toks, kind=edge.kind, kutriyal=bool(edge.absorbed))


def syllabify(tokens: list[Token]) -> list[Syllable]:
    """Group tokens into syllables: a vowel-bearing token plus its trailing ஒற்று."""
    # Words: the user's gaps, plus breaks the sound system forces inside a run.
    word_of: dict[int, int] = {}
    w = 0
    prev_tok: Token | None = None
    for tok in tokens:
        if prev_tok is not None and (tok.word != prev_tok.word or forced_break(prev_tok, tok)):
            w += 1
        word_of[tok.index] = w
        prev_tok = tok

    sylls: list[Syllable] = []
    lead: list[Token] = []
    for tok in tokens:
        if tok.vocalized:
            sylls.append(
                Syllable(
                    index=len(sylls),
                    tokens=lead + [tok],
                    word=word_of[tok.index],
                    line=tok.line,
                    long=tok.kind == "nedil",
                    closed=False,
                )
            )
            lead = []
        elif sylls:
            sylls[-1].tokens.append(tok)
            sylls[-1].closed = True
        else:
            lead.append(tok)

    # "Loose" is judged on the user's word: a long unbroken run is unspaced text,
    # even after the sound system has split it at standalone vowels.
    word_syllables: dict[int, int] = {}
    for syl in sylls:
        word_syllables[syl.head.word] = word_syllables.get(syl.head.word, 0) + 1
    for i, syl in enumerate(sylls):
        nxt = sylls[i + 1] if i + 1 < len(sylls) else None
        syl.last_in_word = nxt is None or nxt.word != syl.word
        syl.loose = word_syllables[syl.head.word] > LOOSE_SYLLABLES
        syl.can_end = nxt is not None and boundary_possible(syl.tokens[-1], nxt.tokens[0])

    for i, syl in enumerate(sylls):
        if syl.closed or syl.long:
            continue
        if not (syl.last_in_word or (syl.loose and syl.can_end)):
            continue
        head = syl.head
        word_tokens = [t for t in tokens if word_of[t.index] == syl.word]
        prev = None
        for t in word_tokens:
            if t.index == head.index:
                break
            prev = t
        syl.kutriyal = is_kutriyal_shape(head, prev, len(word_tokens))
        syl.kut_certain = syl.kutriyal and syl.last_in_word
    return sylls


def build_lattice(tokens: list[Token]) -> Lattice:
    sylls = syllabify(tokens)
    n = len(sylls)
    lattice = Lattice(
        syllables=sylls,
        spaced=len({t.word for t in tokens}) > 1,
        lines=len({s.line for s in sylls}) or 1,
    )

    def same_word(a: int, b: int) -> bool:
        return b < n and sylls[a].word == sylls[b].word

    def kut(j: int, host: int) -> bool:
        return j < n and sylls[j].kutriyal and same_word(host, j)

    def full_cost(*idx: int) -> int:
        return COST_FULL_KUTRIYAL if any(sylls[k].kut_certain for k in idx) else 0

    def absorb_cost(j: int) -> int:
        return 0 if sylls[j].kut_certain else COST_BREAK

    for i, syl in enumerate(sylls):
        out: list[Edge] = []
        if syl.long or syl.closed:
            out.append(Edge(i, i + 1, NER, full_cost(i)))
            if kut(i + 1, i):
                out.append(Edge(i, i + 2, NER, absorb_cost(i + 1), (i + 1,)))
        else:
            pairs = same_word(i, i + 1)
            if pairs:
                out.append(Edge(i, i + 2, NIRAI, full_cost(i, i + 1)))
                if kut(i + 2, i):
                    out.append(Edge(i, i + 3, NIRAI, absorb_cost(i + 2), (i + 2,)))
                if kut(i + 1, i):
                    out.append(Edge(i, i + 2, NER, absorb_cost(i + 1), (i + 1,)))
                if syl.loose and syl.can_end:
                    out.append(Edge(i, i + 1, NER, COST_BREAK))
            else:
                out.append(Edge(i, i + 1, NER, full_cost(i)))
        lattice.edges.append(out)
    return lattice


def best_path(lattice: Lattice) -> list[Edge]:
    """Cheapest Asai path through the lattice (ties favour fewer, longer Asai)."""
    n = len(lattice.syllables)
    inf = 10**9
    cost = [inf] * (n + 1)
    back: list[Edge | None] = [None] * (n + 1)
    cost[0] = 0
    for i in range(n):
        if cost[i] >= inf:
            continue
        for e in lattice.edges[i]:
            c = cost[i] + e.cost
            if c < cost[e.end] or (
                c == cost[e.end] and back[e.end] is not None and e.end - e.start > back[e.end].end - back[e.end].start
            ):
                cost[e.end] = c
                back[e.end] = e
    path: list[Edge] = []
    j = n
    while j > 0 and back[j] is not None:
        edge = back[j]
        assert edge is not None
        path.append(edge)
        j = edge.start
    path.reverse()
    return path


def parse_asais(tokens: list[Token]) -> list[Asai]:
    """The most natural Asai reading of a token stream, without any Seer context."""
    lattice = build_lattice(tokens)
    return [lattice.build_asai(e) for e in best_path(lattice)]


def bits_of(asais: list[Asai]) -> tuple[int, ...]:
    return tuple(a.bit for a in asais)
