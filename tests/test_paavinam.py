"""பாவினம் by the shape of the அடி."""

from yaappu.paavinam import find_paavinam
from yaappu.seer import classify_seer
from yaappu.asai import parse_asais
from yaappu.models import Adi
from yaappu.tokenize import tokenize
from yaappu.venpaa import parse_venpaa

KAMBAN = (
    "தோள்கண்டார் தோளே கண்டார் தொடுகழல் கமலம் அன்ன\n"
    "தாள்கண்டார் தாளே கண்டார் தடக்கை கண்டாரும் அஃதே\n"
    "வாள்கண்ட கண்ணார் யாரே வடிவினை முடியக் கண்டார்\n"
    "ஊழ்கண்ட சமயத் தன்னான் உருவுகண் டாரை ஒத்தார்"
)
KURAL_391 = "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக"


def _adis(lines: list[str]) -> list[Adi]:
    return [
        Adi([classify_seer(parse_asais(tokenize(w))) for w in line.split()], i)
        for i, line in enumerate(lines)
    ]


def _names(lines: list[str]) -> set[str]:
    return {h.key for h in find_paavinam(_adis(lines), [])}


def test_kamban_is_arusir_asiriya_viruttham():
    result = parse_venpaa(KAMBAN)
    assert result.paa["status"] == "inam"
    assert result.paa["paavinam"] == "அறுசீர்க் கழிநெடிலடி ஆசிரிய விருத்தம்"
    assert result.paa["meter"] == "asiriyappaa"
    (hit,) = result.paavinam
    assert hit.shape == [6, 6, 6, 6]
    assert hit.family == "asiriyappaa"
    assert hit.to_dict()["kind"] == "விருத்தம்"
    # Scanned by its words, not bent into the nearest paa's seers.
    assert [len(a.seers) for a in result.adis] == [6, 6, 6, 6]
    assert result.poem == KAMBAN
    assert result.violations == []


def test_forced_meter_keeps_the_strict_reading():
    result = parse_venpaa(KAMBAN, meter="venpaa")
    assert result.paa["status"] in ("near", "none")
    assert result.paa["paavinam"] == ""
    assert result.violations


def test_a_fitting_paa_is_not_renamed():
    result = parse_venpaa(KURAL_391)
    assert result.paa["status"] == "fits"
    assert result.paa["paavinam"] == ""
    assert result.paavinam == []


def test_no_lines_no_paavinam():
    assert parse_venpaa(KAMBAN.replace("\n", " ")).paavinam == []


ENDS = ["வருமே", "தருமே", "மலரே", "கடலே", "அலையே"]


def _shape(*counts: int) -> list[str]:
    """Lines of the given சீர் counts, each closing on a different word."""
    return [" ".join(["மாலை"] * (n - 1) + [ENDS[i]]) for i, n in enumerate(counts)]


def test_shapes_of_the_twelve():
    assert _names(_shape(2, 2, 2, 2)) == {"vanjithurai"}
    assert _names(_shape(3, 3, 3, 3)) == {"vanji-viruttham"}
    assert _names(_shape(4, 4, 4, 4)) == {"kaliviruttham"}
    assert _names(_shape(5, 5, 5, 5)) == {"kalithurai"}
    assert _names(_shape(4, 4, 6)) == {"kali-thaazhisai"}
    assert _names(_shape(4, 4, 4)) == {"asiriya-thaazhisai"}
    assert _names(_shape(4, 2, 3, 4)) == {"asiriya-thurai"}
    assert _names(_shape(6, 6, 6, 6)) == {"asiriya-viruttham"}
    assert _names(_shape(4, 4, 3)) == {"vendaazhisai"}
    assert _names(_shape(4, 4, 4, 2, 2)) == {"vendurai"}


def test_veliviruttham_needs_one_closing_word_on_every_line():
    lines = ["மாலை வருமே மேகம் கண்டாய்", "காலை வருமே காற்று கண்டாய்", "சோலை மலரே சூடும் கண்டாய்"]
    hits = find_paavinam(_adis(lines), [])
    vel = next(h for h in hits if h.key == "veliviruttham")
    assert vel.note.endswith("கண்டாய்")
    lines[2] = "சோலை மலரே சூடும் மலரே"
    assert "veliviruttham" not in {h.key for h in find_paavinam(_adis(lines), [])}


def test_kural_shape_is_no_paavinam():
    assert _names(["கற்க கசடறக் கற்பவை கற்றபின்", "நிற்க அதற்குத் தக"]) == set()


PURAM_192_END = (
    "காட்சியின் தெளிந்தனம் ஆகலின் மாட்சியின்\n"
    "பெரியோரை வியத்தலும் இலமே\n"
    "சிறியோரை இகழ்தல் அதனினும் இலமே"
)


def test_asiriyappa_keeps_the_poets_lines_through_kalithalai():
    """பெரியோரை (காய்) → வியத்தலும் (நிரை) is கலித்தளை: a note in ஆசிரியப்பா, not a reason to cut lines."""
    result = parse_venpaa(PURAM_192_END, meter="asiriyappaa")
    assert [len(a.seers) for a in result.adis] == [4, 3, 4]
    assert not [v for v in result.violations if v.severity == "error"]
