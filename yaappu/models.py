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

    @property
    def bit(self) -> int:
        return 1 if self.kind == "ner" else 0

    @property
    def glyphs(self) -> str:
        return "".join(t.glyph for t in self.tokens)

    @property
    def pattern(self) -> str:
        return "+".join(t.pattern_name for t in self.tokens)

    def to_dict(self) -> dict[str, Any]:
        return {
            "glyphs": self.glyphs,
            "kind": self.kind,
            "bit": self.bit,
            "pattern": self.pattern,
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

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Violation:
    code: str
    message: str
    index: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Adi:
    seers: list[Seer]
    index: int
    eetradi: bool = False

    @property
    def notation(self) -> str:
        return " ".join(s.notation for s in self.seers)

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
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
class ParseResult:
    text: str
    tokens: list[Token]
    asais: list[Asai]
    seers: list[Seer]
    thalai: list[ThalaiLink]
    adis: list[Adi]
    violations: list[Violation]
    notation: str
    kutriyal: list[KutriyalDecision] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "notation": self.notation,
            "tokens": [
                {
                    "glyph": t.glyph,
                    "kind": t.kind,
                    "index": t.index,
                    "vowel": t.vowel,
                    "consonant": t.consonant,
                }
                for t in self.tokens
            ],
            "asais": [a.to_dict() for a in self.asais],
            "seers": [s.to_dict() for s in self.seers],
            "thalai": [t.to_dict() for t in self.thalai],
            "adis": [a.to_dict() for a in self.adis],
            "violations": [v.to_dict() for v in self.violations],
            "kutriyal": [k.to_dict() for k in self.kutriyal],
        }
