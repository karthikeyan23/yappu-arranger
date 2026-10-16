"""Thodai from letters only: மோனை, எதுகை, இயைபு. No முரண் meanings."""

from __future__ import annotations

from collections import defaultdict

from yaappu.models import Adi, Seer, ThodaiHit, Token


def _letters(seer: Seer) -> list[Token]:
    return [t for a in seer.asais for t in a.tokens]


def _head(seer: Seer) -> Token | None:
    tokens = _letters(seer)
    return tokens[0] if tokens else None


def _second(seer: Seer) -> Token | None:
    tokens = _letters(seer)
    return tokens[1] if len(tokens) > 1 else None


def first_letter(seer: Seer) -> str | None:
    """Monai letter: the மெய், or the உயிர் when the foot starts with a vowel."""
    token = _head(seer)
    if token is None or token.kind == "otru":
        return None
    return token.consonant or token.vowel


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


def last_syllable(seer: Seer) -> str | None:
    if not seer.asais:
        return None
    return seer.asais[-1].glyphs


def _group_hits(
    kind: str,
    tamil: str,
    items: list[tuple[int, str]],
    *,
    extra_key: str | None = None,
) -> list[ThodaiHit]:
    buckets: dict[str, list[int]] = defaultdict(list)
    for index, value in items:
        key = value if extra_key is None else f"{value}|{extra_key}"
        buckets[key].append(index)
    hits = []
    for key, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        value = key.split("|", 1)[0]
        hits.append(ThodaiHit(kind=kind, tamil=tamil, value=value, seer_indices=idxs))
    return hits


def find_thodai(seers: list[Seer], adis: list[Adi] | None = None) -> list[ThodaiHit]:
    hits: list[ThodaiHit] = []
    groups: list[list[tuple[int, Seer]]] = []
    offset = 0
    if adis:
        for adi in adis:
            groups.append([(offset + i, s) for i, s in enumerate(adi.seers)])
            offset += len(adi.seers)
    else:
        groups.append(list(enumerate(seers)))

    for group in groups:
        monai = [(i, first_letter(s) or "") for i, s in group]
        hits.extend(_group_hits("monai", "மோனை", [(i, v) for i, v in monai if v]))

        ethukai_items = []
        for i, seer in group:
            key = ethukai_key(seer)
            shown = second_letter(seer)
            if key and shown:
                ethukai_items.append((i, f"{shown}|{key}"))
        for hit in _group_hits("ethukai", "எதுகை", ethukai_items):
            hit.value = hit.value.split("|", 1)[0]
            hits.append(hit)

        iyaibu = [(i, last_syllable(s) or "") for i, s in group]
        hits.extend(_group_hits("iyaibu", "இயைபு", [(i, v) for i, v in iyaibu if v]))

    # அடி மோனை / அடி எதுகை: first seer of each adi only.
    if adis and len(adis) >= 2:
        heads: list[tuple[int, Seer]] = []
        idx = 0
        for adi in adis:
            if adi.seers:
                heads.append((idx, adi.seers[0]))
            idx += len(adi.seers)
        seen = {(hit.kind, hit.value, tuple(hit.seer_indices)) for hit in hits}
        monai_heads = [(i, first_letter(s) or "") for i, s in heads]
        for hit in _group_hits("adi-monai", "மோனை", [(i, v) for i, v in monai_heads if v]):
            mark = (hit.kind, hit.value, tuple(hit.seer_indices))
            if mark not in seen:
                hits.append(hit)
                seen.add(mark)
        ethukai_heads = []
        for i, seer in heads:
            key = ethukai_key(seer)
            shown = second_letter(seer)
            if key and shown:
                ethukai_heads.append((i, f"{shown}|{key}"))
        for hit in _group_hits("adi-ethukai", "எதுகை", ethukai_heads):
            hit.value = hit.value.split("|", 1)[0]
            mark = (hit.kind, hit.value, tuple(hit.seer_indices))
            if mark not in seen and len(hit.seer_indices) >= 2:
                hits.append(hit)
                seen.add(mark)

    return hits
