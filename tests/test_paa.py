"""One synthetic verse per paa, built from words whose அசை are known by construction.

கோ = நேர், கல = நிரை, so கலகோகோ is புளிமாங்காய் (0·1·1) and கோகோகல is தேமாங்கனி (1·1·0).
"""

from yaappu import parse_venpaa

KALI = "\n".join(["கலகோகோ கலகோ கலகோ கலகோகோ"] * 3)
VANJI = "\n".join(["கோகோகல கோகோகல"] * 4)
VENPA_SHAPE = "கோகோ கலகோ கோகோகோ கோ கலகோ கோகோ கல"


def test_kalithalai_verse_reads_as_kalippaa():
    result = parse_venpaa(KALI)
    assert result.paa["meter"] == "kalipaa"
    assert result.paa["status"] == "fits"
    assert any(t.algorithm == "Kalidhalai" for t in result.thalai)
    assert [len(a.seers) for a in result.adis] == [4, 4, 4]


def test_kani_verse_reads_as_vanjippaa():
    result = parse_venpaa(VANJI)
    assert result.paa["meter"] == "vanjipaa"
    assert result.paa["status"] == "fits"
    assert {s.seer_class for s in result.seers} == {"kani"}
    assert any(t.algorithm == "Ondraadha Vanjithalai" for t in result.thalai)


def test_kani_verse_is_not_a_venpaa():
    """The scanner may regroup கனி into other சீர் to fit, but it must still pay for it."""
    result = parse_venpaa(VANJI)
    venpaa = next(r for r in result.reports if r.key == "venpaa")
    assert not venpaa.fits or venpaa.cost > 0


def test_venpaa_needs_an_eetru_seer():
    # Same shape as a குறள் but the last சீர் is கூவிளம் (நேர் நிரை), not an ஈறு.
    result = parse_venpaa("கோகோ கலகோ கோகோகோ கோ\nகலகோ கோகோ கோகல")
    venpaa = next(r for r in result.reports if r.key == "venpaa")
    assert any(v.code == "eetru" for v in venpaa.violations)


def test_every_violation_points_at_a_real_seer():
    for text in (KALI, VANJI, "கோகோ கோகோ கோகோ கோ கலகோ கோகோகல"):
        result = parse_venpaa(text)
        n = len(result.seers)
        for rep in result.reports:
            for v in rep.violations:
                for idx in (v.index, v.end):
                    assert idx is None or 0 <= idx < n + 3
