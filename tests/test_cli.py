from yaappu.__main__ import main


def test_cli_prints_notation(capsys):
    code = main(["அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு"])
    assert code == 0
    out = capsys.readouterr().out
    assert "அக|ர" in out
    assert "மலர்" in out
    assert "மாத்திரை" in out
    assert "அசை" in out
    assert "இயற்சீர் வெண்டளை" in out
    assert "அளவடி" in out


def test_cli_reports_a_broken_thalai(capsys):
    code = main(["கசடறக் கற்க கற்பவை கற்றபின் நிற்க அதற்குத் தக"])
    assert code == 0
    out = capsys.readouterr().out
    assert "திருத்தங்கள்" in out
    assert "தளை தட்டுகிறது" in out
    assert "பாக்கள் ஒப்பீடு" in out


def test_cli_continuous_flag(capsys):
    main(["--continuous", "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக"])
    out = capsys.readouterr().out
    assert "வெண்பா" in out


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
