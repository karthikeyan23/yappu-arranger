"""Thodai from letters only: மோனை, எதுகை, இயைபு, அளபெடை, அந்தாதி, இரட்டை,
செந்தொடை. No முரண்: that needs word meanings.

மோனை compares the *first letter* of Seer within an Adi, with the classical
இன எழுத்து families counted as equal (அ ஆ ஐ ஔ · இ ஈ எ ஏ · உ ஊ ஒ ஓ · ம வ ·
ச த · ந ஞ). Which Seer of the Adi agree with the first names the pattern:
இணை (1·2), பொழிப்பு (1·3), ஒரூஉ (1·4), கூழை (1·2·3), மேற்கதுவாய் (1·3·4),
கீழ்க்கதுவாய் (1·2·4), முற்று (1·2·3·4).

எதுகை compares the second letter (and whether the first is குறில் or நெடில்).
இயைபு compares the closing letter of each Adi.
அளபெடைத் தொடை: two or more Seer of one Adi carry an அளபெடை.
அந்தாதி: an Adi ends with the Seer, Asai or letter the next Adi begins with.
இரட்டைத் தொடை: every Seer of an Adi is the same word.
செந்தொடை: an Adi with none of the above inside it.
"""

from __future__ import annotations

from collections import defaultdict

from yaappu.maathirai import is_alabedhai_pair
from yaappu.models import Adi, Seer, ThodaiHit, Token

_VOWEL_FAMILY = {
    "அ": "அ", "ஆ": "அ", "ஐ": "அ", "ஔ": "அ",
    "இ": "இ", "ஈ": "இ", "எ": "இ", "ஏ": "இ",
    "உ": "உ", "ஊ": "உ", "ஒ": "உ", "ஓ": "உ",
}
_CONSONANT_FAMILY = {"வ": "ம", "த": "ச", "ஞ": "ந"}

PATTERNS = {
    (0, 1): "இணை",
    (0, 2): "பொழிப்பு",
    (0, 3): "ஒரூஉ",
    (0, 1, 2): "கூழை",
    (0, 2, 3): "மேற்கதுவாய்",
    (0, 1, 3): "கீழ்க்கதுவாய்",
    (0, 1, 2, 3): "முற்று",
}


def _letters(seer: Seer) -> list[Token]:
    return [t for a in seer.asais for t in a.tokens]


def _head(seer: Seer) -> Token | None:
    tokens = _letters(seer)
    return tokens[0] if tokens else None


def _second(seer: Seer) -> Token | None:
    tokens = _letters(seer)
    return tokens[1] if len(tokens) > 1 else None


def first_letter(seer: Seer) -> str | None:
    """The letter மோனை looks at: the மெய் of an உயிர்மெய், or the உயிர்."""
    token = _head(seer)
    if token is None or token.kind == "otru":
        return None
    return token.consonant or token.vowel


def monai_key(seer: Seer) -> str | None:
    """Family key: equal keys are மோனை."""
    letter = first_letter(seer)
    if letter is None:
        return None
    head = _head(seer)
    if head is not None and head.consonant is None:
        return "v:" + _VOWEL_FAMILY.get(letter, letter)
    return "c:" + _CONSONANT_FAMILY.get(letter, letter)


def letter_id(token: Token) -> str:
    """Full எழுத்து. ஒற்று matches only the same ஒற்று, not உயிர்மெய் of that மெய்."""
    if token.kind == "otru":
        return "mei:" + (token.consonant or token.glyph)
    if token.consonant:
        return f"{token.consonant}:{token.vowel or ''}"
    return "uyir:" + (token.vowel or token.glyph)


def display_letter(token: Token) -> str:
    if token.kind == "otru":
        return token.consonant or token.glyph
    return token.glyph


def second_letter(seer: Seer) -> str | None:
    token = _second(seer)
    if token is None:
        return None
    return display_letter(token)


def ethukai_key(seer: Seer) -> str | None:
    """Second எழுத்து plus the first letter's குறில்/நெடில்."""
    first = _head(seer)
    second = _second(seer)
    if first is None or second is None or first.kind == "otru":
        return None
    length = "nedil" if first.kind == "nedil" else "kural"
    return f"{letter_id(second)}|{length}"


def _buckets(items: list[tuple[int, str, str]]) -> list[tuple[str, list[int]]]:
    """items: (seer index, bucket key, text to show). Returns (shown, indices) for ≥2."""
    by_key: dict[str, list[int]] = defaultdict(list)
    shown: dict[str, str] = {}
    for index, key, text in items:
        by_key[key].append(index)
        shown.setdefault(key, text)
    return [(shown[k], idxs) for k, idxs in by_key.items() if len(idxs) >= 2]


def has_alabedai(seer: Seer) -> bool:
    """A long vowel stretched by its own short vowel inside one word: தொழாஅர், ஓஒதல்."""
    if any(a.alabedhai for a in seer.asais):
        return True
    letters = _letters(seer)
    return any(
        a.word == b.word and is_alabedhai_pair(a, b) for a, b in zip(letters, letters[1:])
    )


def _pattern(idxs: list[int], first_index: int) -> str:
    rel = tuple(i - first_index for i in idxs)
    return PATTERNS.get(rel, "") if rel and rel[0] == 0 else ""


def _anthaadhi(prev: Seer, nxt: Seer) -> tuple[str, str] | None:
    """(level, shown) when the end of one Adi is the start of the next."""
    if prev.glyphs and prev.glyphs == nxt.glyphs:
        return "சீர்", nxt.glyphs
    if prev.asais and nxt.asais and prev.asais[-1].glyphs == nxt.asais[0].glyphs:
        return "அசை", nxt.asais[0].glyphs
    last, first = _letters(prev), _letters(nxt)
    if last and first and letter_id(last[-1]) == letter_id(first[0]):
        return "எழுத்து", display_letter(first[0])
    return None


def find_thodai(seers: list[Seer], adis: list[Adi] | None = None) -> list[ThodaiHit]:
    hits: list[ThodaiHit] = []
    hits_inside: list[int] = []  # how many in-Adi thodai each group got, for செந்தொடை
    groups: list[list[tuple[int, Seer]]] = []
    offset = 0
    if adis:
        for adi in adis:
            groups.append([(offset + i, s) for i, s in enumerate(adi.seers)])
            offset += len(adi.seers)
    else:
        groups.append(list(enumerate(seers)))

    for group in groups:
        first_index = group[0][0] if group else 0
        before = len(hits)

        monai = [
            (i, key, first_letter(s) or "")
            for i, s in group
            if (key := monai_key(s))
        ]
        for text, idxs in _buckets(monai):
            hits.append(ThodaiHit("monai", "மோனை", text, idxs, _pattern(idxs, first_index)))

        ethukai = []
        for i, s in group:
            key, shown = ethukai_key(s), second_letter(s)
            if key and shown:
                ethukai.append((i, key, shown))
        for text, idxs in _buckets(ethukai):
            hits.append(ThodaiHit("ethukai", "எதுகை", text, idxs, _pattern(idxs, first_index)))

        alabedai = [i for i, s in group if has_alabedai(s)]
        if len(alabedai) >= 2:
            shown = " ".join(s.glyphs for i, s in group if i in alabedai)
            hits.append(
                ThodaiHit("alabedai", "அளபெடை", shown, alabedai, _pattern(alabedai, first_index))
            )

        words = {s.glyphs for _, s in group}
        if len(group) >= 2 and len(words) == 1:
            hits.append(ThodaiHit("irattai", "இரட்டை", group[0][1].glyphs, [i for i, _ in group]))

        hits_inside.append(len(hits) - before)

    if adis:
        offset = 0
        for adi, found in zip(adis, hits_inside):
            if adi.seers and found == 0:
                idxs = list(range(offset, offset + len(adi.seers)))
                hits.append(ThodaiHit("senthodai", "செந்தொடை", f"அடி {adi.index + 1}", idxs))
            offset += len(adi.seers)

    if adis and len(adis) >= 2:
        idx = 0
        for adi, nxt in zip(adis, adis[1:]):
            idx += len(adi.seers)
            if not adi.seers or not nxt.seers:
                continue
            found = _anthaadhi(adi.seers[-1], nxt.seers[0])
            if found:
                level, shown = found
                hits.append(ThodaiHit("anthaadhi", "அந்தாதி", shown, [idx - 1, idx], level))

    if adis and len(adis) >= 2:
        heads: list[tuple[int, Seer]] = []
        ends: list[tuple[int, Seer]] = []
        idx = 0
        for adi in adis:
            if adi.seers:
                heads.append((idx, adi.seers[0]))
                ends.append((idx + len(adi.seers) - 1, adi.seers[-1]))
            idx += len(adi.seers)

        monai_heads = [
            (i, key, first_letter(s) or "") for i, s in heads if (key := monai_key(s))
        ]
        for text, idxs in _buckets(monai_heads):
            hits.append(ThodaiHit("adi-monai", "மோனை", text, idxs))

        ethukai_heads = []
        for i, s in heads:
            key, shown = ethukai_key(s), second_letter(s)
            if key and shown:
                ethukai_heads.append((i, key, shown))
        for text, idxs in _buckets(ethukai_heads):
            hits.append(ThodaiHit("adi-ethukai", "எதுகை", text, idxs))

        closing = []
        for i, s in ends:
            toks = _letters(s)
            if toks:
                tok = toks[-1]
                closing.append((i, letter_id(tok), display_letter(tok)))
        for text, idxs in _buckets(closing):
            hits.append(ThodaiHit("iyaibu", "இயைபு", text, idxs))

    return hits
