"""பாவினம்: the three kin forms of each paa, judged by the shape of the அடி.

Every paa has a தாழிசை, a துறை and a விருத்தம் (யாப்பருங்கலக்காரிகை). They are
told apart by how many அடி there are and how many சீர் each holds, not by
strict தளை, so the shape comes from a reading whose சீர் follow the words
(scan.FREE). The தளை share of the parent paa is reported as support only.

வெண்பா     வெண்டாழிசை     3 அடி: இரண்டு அளவடி, ஈற்றடி சிந்தடி
           வெண்டுறை       3–7 அடி; முதல் அடிகள் ஒத்து, ஈற்றில் ஓரடியோ சில அடியோ சீர் குறைந்து
           வெளிவிருத்தம்  3 அல்லது 4 அடி; ஒவ்வோர் அடியும் ஒரே தனிச்சொல்லால் முடிவது
ஆசிரியப்பா ஆசிரியத் தாழிசை 3 அடி, அளவொத்து
           ஆசிரியத் துறை   4 அடி; முதலும் ஈறும் ஒத்து, இடையடி சீர் குறைந்து
           ஆசிரிய விருத்தம் 4 அடி, ஒவ்வொன்றும் கழிநெடிலடி (6+ சீர்), அளவொத்து
கலிப்பா    கலித்தாழிசை     2+ அடி; ஈற்றடி மிக்கு, மற்றவை ஒத்து
           கலித்துறை       4 அடி, ஒவ்வொன்றும் நெடிலடி (5 சீர்)
           கலிவிருத்தம்    4 அடி, ஒவ்வொன்றும் அளவடி (4 சீர்)
வஞ்சிப்பா  வஞ்சித்துறை     4 அடி, ஒவ்வொன்றும் குறளடி (2 சீர்); மூன்று ஒத்து வந்தால் வஞ்சித்தாழிசை
           வஞ்சி விருத்தம்  4 அடி, ஒவ்வொன்றும் சிந்தடி (3 சீர்)
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from yaappu.models import Adi, ThalaiLink

FAMILY_TAMIL = {
    "venpaa": "வெண்பா",
    "asiriyappaa": "ஆசிரியப்பா",
    "kalipaa": "கலிப்பா",
    "vanjipaa": "வஞ்சிப்பா",
}
THALAI_TAMIL = {
    "venpaa": "வெண்டளை",
    "asiriyappaa": "ஆசிரியத்தளை",
    "kalipaa": "கலித்தளை",
    "vanjipaa": "வஞ்சித்தளை",
}
_SEER_COUNT_TAMIL = {6: "அறுசீர்", 7: "எழுசீர்", 8: "எண்சீர்", 9: "ஒன்பதின்சீர்", 10: "பதின்சீர்"}


@dataclass
class PaavinamHit:
    key: str
    tamil: str
    family: str  # the parent paa's key
    family_tamil: str
    kind: str  # தாழிசை | துறை | விருத்தம்
    rule: str  # the shape rule, in Tamil
    shape: list[int]  # சீர் per அடி, as read
    thalai_share: float  # links of the parent paa's தளை, 0–1
    thalai_note: str
    note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _share(links: list[ThalaiLink], family: str) -> float:
    if not links:
        return 0.0
    return sum(1 for link in links if link.meter == family) / len(links)


def _hit(key, tamil, family, kind, rule, shape, links, note="") -> PaavinamHit:
    share = _share(links, family)
    agree = sum(1 for link in links if link.meter == family)
    thalai_note = f"{THALAI_TAMIL[family]} {agree}/{len(links)}" if links else ""
    return PaavinamHit(
        key, tamil, family, FAMILY_TAMIL[family], kind, rule, shape, share, thalai_note, note
    )


def _refrain(adis: list[Adi]) -> str | None:
    """The தனிச்சொல் every அடி ends with, if there is one."""
    ends = {adi.seers[-1].glyphs for adi in adis if adi.seers}
    return ends.pop() if len(ends) == 1 and len(adis) == len([a for a in adis if a.seers]) else None


def find_paavinam(adis: list[Adi], links: list[ThalaiLink]) -> list[PaavinamHit]:
    """Every பாவினம் whose shape the அடி match, closest family first."""
    shape = [len(adi.seers) for adi in adis]
    n = len(shape)
    if n < 2 or 0 in shape:
        return []
    hits: list[PaavinamHit] = []
    equal = len(set(shape)) == 1
    m = shape[0]

    def add(*args, **kw) -> None:
        hits.append(_hit(*args, shape=shape, links=links, **kw))

    # வெண்பா இனம்
    refrain = _refrain(adis) if n in (3, 4) else None
    if refrain:
        add("veliviruttham", "வெளிவிருத்தம்", "venpaa", "விருத்தம்",
            "3 அல்லது 4 அடி; ஒவ்வோர் அடியும் ஒரே தனிச்சொல்லால் முடிவது",
            note=f"தனிச்சொல்: {refrain}")
    if shape == [4, 4, 3]:
        add("vendaazhisai", "வெண்டாழிசை", "venpaa", "தாழிசை",
            "மூன்று அடி: இரண்டு அளவடி, ஈற்றடி சிந்தடி")
    elif 3 <= n <= 7:
        lead = 1
        while lead < n and shape[lead] == m:
            lead += 1
        if lead < n and all(c < m for c in shape[lead:]):
            add("vendurai", "வெண்டுறை", "venpaa", "துறை",
                "மூன்று முதல் ஏழு அடி; முதல் அடிகள் ஒத்து, ஈற்றில் சில அடி சீர் குறைந்து வருவது")

    # ஆசிரியப்பா இனம்
    if n == 3 and equal:
        add("asiriya-thaazhisai", "ஆசிரியத் தாழிசை", "asiriyappaa", "தாழிசை",
            "மூன்று அடி, அளவொத்து வருவது",
            note="ஒரு பொருள்மேல் மூன்று அடுக்கி வருவது சிறப்பு.")
    if n == 4 and shape[0] == shape[3] and min(shape[1:3]) < shape[0]:
        add("asiriya-thurai", "ஆசிரியத் துறை", "asiriyappaa", "துறை",
            "நான்கு அடி; இடையிடை சீர் குறைந்து வருவது")
    if n == 4 and equal and m >= 6:
        name = _SEER_COUNT_TAMIL.get(m, f"{m} சீர்")
        title = name + "க் கழிநெடிலடி ஆசிரிய விருத்தம்"
        add("asiriya-viruttham", title, "asiriyappaa", "விருத்தம்", "நான்கு அடி, ஒவ்வொன்றும் கழிநெடிலடி (ஆறு அல்லது மேற்பட்ட சீர்), அளவொத்து")

    # கலிப்பா இனம்
    if n >= 2 and len(set(shape[:-1])) == 1 and shape[-1] > shape[0]:
        add("kali-thaazhisai", "கலித்தாழிசை", "kalipaa", "தாழிசை",
            "இரண்டு அல்லது மேற்பட்ட அடி; ஈற்றடி மிக்கு, மற்றவை அளவொத்து")
    if n == 4 and equal and m == 5:
        add("kalithurai", "கலித்துறை", "kalipaa", "துறை", "நான்கு அடி, ஒவ்வொன்றும் நெடிலடி (ஐந்து சீர்)")
    if n == 4 and equal and m == 4:
        add("kaliviruttham", "கலிவிருத்தம்", "kalipaa", "விருத்தம்", "நான்கு அடி, ஒவ்வொன்றும் அளவடி (நான்கு சீர்)")

    # வஞ்சிப்பா இனம்
    if n == 4 and equal and m == 2:
        add("vanjithurai", "வஞ்சித்துறை", "vanjipaa", "துறை",
            "நான்கு அடி, ஒவ்வொன்றும் குறளடி (இரண்டு சீர்)",
            note="ஒரு பொருள்மேல் மூன்று அடுக்கி வந்தால் வஞ்சித்தாழிசை.")
    if n == 4 and equal and m == 3:
        add("vanji-viruttham", "வஞ்சி விருத்தம்", "vanjipaa", "விருத்தம்",
            "நான்கு அடி, ஒவ்வொன்றும் சிந்தடி (மூன்று சீர்)")

    hits.sort(key=lambda h: -h.thalai_share)
    return hits
