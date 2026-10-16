"""Thodai from letters only: மோனை, எதுகை, இயைபு. No முரண் meanings."""

from __future__ import annotations

from collections import defaultdict

from yaappu.models import Adi, Seer, ThodaiHit, Token


def _letters(seer: Seer) -> list[Token]:
    return [t for a in seer.asais for t in a.tokens]


def first_letter(seer: Seer) -> str | None:
    tokens = _letters(seer)
    if not tokens:
        return None
    t = tokens[0]
    return t.consonant or t.vowel or t.glyph[0]


def second_letter(seer: Seer) -> str | None:
    tokens = _letters(seer)
    if len(tokens) < 2:
        return None
    t = tokens[1]
    return t.consonant or t.vowel or t.glyph[0]


def first_length(seer: Seer) -> str | None:
    for token in _letters(seer):
        if token.vocalized:
            return token.kind
    return None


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
            second = second_letter(seer)
            length = first_length(seer)
            if second and length:
                ethukai_items.append((i, f"{second}:{length}"))
        for hit in _group_hits("ethukai", "எதுகை", ethukai_items):
            hit.value = hit.value.split(":")[0]
            hits.append(hit)

        iyaibu = [(i, last_syllable(s) or "") for i, s in group]
        hits.extend(_group_hits("iyaibu", "இயைபு", [(i, v) for i, v in iyaibu if v]))

    # Line-to-line எதுகை: first seer of each adi.
    if adis and len(adis) >= 2:
        heads: list[tuple[int, Seer]] = []
        idx = 0
        for adi in adis:
            if adi.seers:
                heads.append((idx, adi.seers[0]))
            idx += len(adi.seers)
        items = []
        for i, seer in heads:
            second = second_letter(seer)
            length = first_length(seer)
            if second and length:
                items.append((i, f"{second}:{length}"))
        for hit in _group_hits("ethukai", "எதுகை", items):
            hit.value = hit.value.split(":")[0]
            if hit not in hits and len(hit.seer_indices) >= 2:
                hits.append(hit)

    return hits
