"""Shared dataclasses for the Yaappu pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

Kind = Literal["kural", "nedil", "otru"]
AsaiKind = Literal["ner", "nirai"]
SeerClass = Literal["maa", "vila", "kaai", "kani", "eetru"]


@dataclass(frozen=True)
class Token:
    glyph: str
    kind: Kind
    index: int
    vowel: str | None = None
    consonant: str | None = None
    word: int = 0
    line: int = 0

    @property
    def vocalized(self) -> bool:
        return self.kind in ("kural", "nedil")

    @property
    def pattern_name(self) -> str:
        return {"kural": "Kural", "nedil": "Nedil", "otru": "Otru"}[self.kind]


@dataclass
class Asai:
    tokens: list[Token]
    kind: AsaiKind
    alabedhai: bool = False
    kutriyal: bool = False  # ends in a குற்றியலுகரம் read as ஒற்றுபோல்

    @property
    def bit(self) -> int:
        return 1 if self.kind == "ner" else 0

    @property
    def glyphs(self) -> str:
        return "".join(t.glyph for t in self.tokens)

    @property
    def pattern(self) -> str:
        return "+".join(t.pattern_name for t in self.tokens)

    @property
    def template(self) -> str:
        vocals = [t for t in self.tokens if t.vocalized]
        has_otru = any(t.kind == "otru" for t in self.tokens)
        if self.kind == "ner":
            nedil = bool(vocals and vocals[0].kind == "nedil")
            if nedil:
                return "தனிநெடில் ஒற்று" if has_otru else "தனிநெடில்"
            return "தனிக்குறில் ஒற்று" if has_otru else "தனிக்குறில்"
        if len(vocals) >= 2 and vocals[1].kind == "nedil":
            return "குறில்+நெடில் ஒற்று" if has_otru else "குறில்+நெடில்"
        return "இருக்குறில் ஒற்று" if has_otru else "இருக்குறில்"

    def to_dict(self) -> dict[str, Any]:
        return {
            "glyphs": self.glyphs,
            "kind": self.kind,
            "bit": self.bit,
            "pattern": self.pattern,
            "template": self.template,
            "alabedhai": self.alabedhai,
            "kutriyal": self.kutriyal,
            "token_indices": [t.index for t in self.tokens],
            "tokens": [
                {"glyph": t.glyph, "kind": t.kind, "index": t.index}
                for t in self.tokens
            ],
        }


@dataclass
class Seer:
    asais: list[Asai]
    name: str
    seer_class: SeerClass
    eetru: bool = False

    @property
    def bits(self) -> tuple[int, ...]:
        return tuple(a.bit for a in self.asais)

    @property
    def glyphs(self) -> str:
        return "".join(a.glyphs for a in self.asais)

    @property
    def notation(self) -> str:
        return "|".join(a.glyphs for a in self.asais)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "class": self.seer_class,
            "glyphs": self.glyphs,
            "notation": self.notation,
            "bits": list(self.bits),
            "eetru": self.eetru,
            "asais": [a.to_dict() for a in self.asais],
        }


@dataclass
class ThalaiLink:
    prev_name: str
    next_name: str
    rule: str
    satisfied: bool
    label: str = "வெண்டளை"
    algorithm: str = "Iyarseer Vendhalai"
    meter: str = "venpaa"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Violation:
    code: str
    message: str
    index: int | None = None  # first சீர் (0-based) the problem touches
    end: int | None = None  # last சீர் (inclusive) when it spans two
    severity: Literal["error", "note"] = "error"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Adi:
    seers: list[Seer]
    index: int
    eetradi: bool = False
    name: str = ""

    @property
    def notation(self) -> str:
        return " ".join(s.notation for s in self.seers)

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "name": self.name,
            "eetradi": self.eetradi,
            "notation": self.notation,
            "seers": [s.to_dict() for s in self.seers],
        }


@dataclass
class KutriyalDecision:
    glyph: str
    token_index: int
    reading: Literal["kural", "otru-like"]
    preferred: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Maathirai:
    token_index: int
    glyph: str
    cls: str
    tamil: str
    clock: float
    alabedhai: bool = False  # the extra elongation vowel of ஆஅ, ஓஒ …

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ThodaiHit:
    kind: str
    tamil: str
    value: str
    seer_indices: list[int]
    pattern: str = ""  # இணை / பொழிப்பு / ஒரூஉ / கூழை … for மோனை within an adi

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PaaReport:
    """How well the text fits one of the four paa, with its own best scansion."""

    key: str
    tamil: str
    osai: str
    fits: bool
    errors: int
    notes: int
    cost: int
    seer_count: int
    violations: list[Violation]
    thalai_counts: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "tamil": self.tamil,
            "osai": self.osai,
            "fits": self.fits,
            "errors": self.errors,
            "notes": self.notes,
            "cost": self.cost,
            "seer_count": self.seer_count,
            "violations": [v.to_dict() for v in self.violations],
            "thalai_counts": self.thalai_counts,
        }


@dataclass
class ParseResult:
    text: str
    tokens: list[Token]
    asais: list[Asai]
    seers: list[Seer]
    thalai: list[ThalaiLink]
    adis: list[Adi]
    violations: list[Violation]
    notation: str
    poem: str = ""
    kutriyal: list[KutriyalDecision] = field(default_factory=list)
    maathirai: list[Maathirai] = field(default_factory=list)
    thodai: list[ThodaiHit] = field(default_factory=list)
    paavinam: list[Any] = field(default_factory=list)  # paavinam.PaavinamHit
    paa: dict[str, Any] = field(default_factory=dict)
    reports: list[PaaReport] = field(default_factory=list)
    mode: str = "continuous"  # "spaced" when the input gave word gaps
    line_hints: bool = False  # newlines in the input were used as adi breaks

    def to_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "poem": self.poem,
            "notation": self.notation,
            "tokens": [
                {
                    "glyph": t.glyph,
                    "kind": t.kind,
                    "index": t.index,
                    "vowel": t.vowel,
                    "consonant": t.consonant,
                    "word": t.word,
                    "line": t.line,
                }
                for t in self.tokens
            ],
            "asais": [a.to_dict() for a in self.asais],
            "seers": [s.to_dict() for s in self.seers],
            "thalai": [t.to_dict() for t in self.thalai],
            "adis": [a.to_dict() for a in self.adis],
            "violations": [v.to_dict() for v in self.violations],
            "kutriyal": [k.to_dict() for k in self.kutriyal],
            "maathirai": [m.to_dict() for m in self.maathirai],
            "thodai": [t.to_dict() for t in self.thodai],
            "paavinam": [p.to_dict() for p in self.paavinam],
            "paa": self.paa,
            "reports": [r.to_dict() for r in self.reports],
            "mode": self.mode,
            "line_hints": self.line_hints,
        }
