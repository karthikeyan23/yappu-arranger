"""Unicode grapheme tokenizer: Kural / Nedil / Otru.

Walks grapheme clusters (base + combining marks), not raw code points,
so கா and க் are one token each. Grantha follows the same rules.
"""

from __future__ import annotations

import unicodedata

from yaappu.models import Kind, Token

UYIR_KURAL = {
    "அ": "அ",
    "இ": "இ",
    "உ": "உ",
    "எ": "எ",
    "ஒ": "ஒ",
}

UYIR_NEDIL = {
    "ஆ": "ஆ",
    "ஈ": "ஈ",
    "ஊ": "ஊ",
    "ஏ": "ஏ",
    "ஐ": "ஐ",
    "ஓ": "ஓ",
    "ஔ": "ஔ",
}

UYIR = {**UYIR_KURAL, **UYIR_NEDIL}

SIGN_KURAL = {
    "ி": "இ",
    "ு": "உ",
    "ெ": "எ",
    "ொ": "ஒ",
}

SIGN_NEDIL = {
    "ா": "ஆ",
    "ீ": "ஈ",
    "ூ": "ஊ",
    "ே": "ஏ",
    "ை": "ஐ",
    "ோ": "ஓ",
    "ௌ": "ஔ",
    "ௗ": "ஔ",
}

ALL_SIGNS = {**SIGN_KURAL, **SIGN_NEDIL}

MEI = frozenset("கஙசஞடணதநபமயரலவழளறனஜஶஷஸஹ")
VALLINAM = frozenset("கசடதபற")
PULLI = "்"
AYTHAM = "ஃ"
ANUSVARA = "ஂ"

_COMBINING = frozenset({"Mn", "Mc", "Me"})


def is_combining(char: str) -> bool:
    return unicodedata.category(char) in _COMBINING


def grapheme_clusters(text: str) -> list[str]:
    """Split NFC Tamil into grapheme clusters (base + Extend/SpacingMark)."""
    text = unicodedata.normalize("NFC", text)
    clusters: list[str] = []
    current = ""
    for char in text:
        if not current:
            current = char
        elif is_combining(char):
            current += char
        else:
            clusters.append(current)
            current = char
    if current:
        clusters.append(current)
    return clusters


def _classify_cluster(cluster: str) -> tuple[Kind, str | None, str | None] | None:
    if cluster in {AYTHAM, ANUSVARA}:
        return "otru", None, None
    if cluster in UYIR_KURAL:
        return "kural", UYIR_KURAL[cluster], None
    if cluster in UYIR_NEDIL:
        return "nedil", UYIR_NEDIL[cluster], None

    base = cluster[0]
    rest = cluster[1:]
    if base not in MEI:
        return None

    vowel: str | None = "அ"
    kind: Kind = "kural"
    has_sign = False
    has_pulli = False
    for mark in rest:
        if mark == PULLI:
            has_pulli = True
        elif mark in SIGN_KURAL:
            vowel = SIGN_KURAL[mark]
            kind = "kural"
            has_sign = True
        elif mark in SIGN_NEDIL:
            vowel = SIGN_NEDIL[mark]
            kind = "nedil"
            has_sign = True

    if has_pulli and not has_sign:
        return "otru", None, base
    return kind, vowel, base


def tokenize(text: str) -> list[Token]:
    """Tokenize Tamil text.

    Whitespace and punctuation are not tokens, but they are remembered: each
    token carries `word` (bumped at any gap) and `line` (bumped at a newline).
    """
    tokens: list[Token] = []
    word = 0
    line = 0
    gap = False
    for cluster in grapheme_clusters(text):
        if cluster.isspace():
            gap = True
            if "\n" in cluster:
                line += 1
            continue
        if len(cluster) == 1 and not cluster.isalpha() and cluster not in {AYTHAM, ANUSVARA}:
            if cluster not in MEI and cluster not in UYIR:
                gap = True
                continue
        classified = _classify_cluster(cluster)
        if classified is None:
            gap = True
            continue
        if gap and tokens:
            word += 1
        gap = False
        kind, vowel, consonant = classified
        tokens.append(
            Token(
                glyph=cluster,
                kind=kind,
                index=len(tokens),
                vowel=vowel,
                consonant=consonant,
                word=word,
                line=line,
            )
        )
    return tokens


def kinds_of(text: str) -> list[Kind]:
    return [t.kind for t in tokenize(text)]
