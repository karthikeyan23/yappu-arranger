"""Thalai: the seven links between neighbouring Seer, and Adi grouping.

A link is named by the kind of the previous Seer (மா / விளம் / காய் / கனி) and
the first Asai of the next (நேர் / நிரை). Whether a link is *allowed* depends on
the paa (see scan.py); here we only name it.
"""

from __future__ import annotations

from yaappu.models import Adi, Seer, ThalaiLink
from yaappu.seer import adi_class, classify_seer, is_eetru_shape

THALAI_MAA = "மா முன் நிரை"
THALAI_KAAI = "காய் முன் நேர்"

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
            "நேரொன்றாசிரியத்தளை", "Neronraasiriya", "asiriyappaa",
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


def fill_links(seers: list[Seer]) -> list[ThalaiLink]:
    return [classify_link(prev, cur) for prev, cur in zip(seers, seers[1:])]
