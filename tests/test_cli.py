from yaappu.__main__ import main


def test_cli_prints_notation(capsys):
    code = main(["அகரமுதலஎழுத்தெல்லாம்ஆதிபகவன்முதற்றேஉலகு"])
    assert code == 0
    out = capsys.readouterr().out
    assert "அக|ர" in out
    assert "மலர்" in out
    assert "மாத்திரை" in out
    assert "அசை" in out
    assert "இயற்சீர் வெண்டளை" in out
    assert "அளவடி" in out


def test_cli_json(capsys):
    code = main(["--json", "அகர"])
    assert code == 0
    out = capsys.readouterr().out
    assert '"notation"' in out
    assert '"seers"' in out


def test_another_kural_does_not_crash():
    from yaappu import parse_venpaa

    result = parse_venpaa("கற்றதனாலாயபயனென்கொல்வாலறிவன்நற்றாள் தொழாஅரெனின்")
    assert result.asais
    assert result.seers
