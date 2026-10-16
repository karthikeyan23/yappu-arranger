from yaappu.asai import bits_of, parse_asais
from yaappu.kutriyal import best_fork, find_candidates, is_kuril_u
from yaappu.tokenize import tokenize


def test_kuril_u_detection():
    tokens = tokenize("குசுடுதுபுறு")
    assert all(is_kuril_u(t) for t in tokens)
    assert not is_kuril_u(tokenize("க")[0])
    assert is_kuril_u(tokenize("உ")[0])


def test_candidate_at_seer_edge_after_vallinam():
    tokens = tokenize("உலகு")
    asais = parse_asais(tokens)
    idxs = find_candidates(tokens, asais)
    assert idxs
    assert tokens[idxs[-1]].glyph == "கு"


def test_mu_in_muthala_is_not_edge_candidate():
    tokens = tokenize("முதல")
    asais = parse_asais(tokens)
    glyphs = {tokens[i].glyph for i in find_candidates(tokens, asais)}
    assert "மு" not in glyphs


def test_prefer_otru_like_when_both_satisfy():
    tokens = tokenize("அகரமுதலஎழுத்தெல்லாம்ஆதிபகவன்முதற்றேஉலகு")
    result, asais, decisions = best_fork(tokens)
    ku = [d for d in decisions if d.glyph == "கு"]
    assert ku
    assert ku[0].reading == "otru-like"
    assert bits_of(asais)[-1] == 0
    assert asais[-1].glyphs.endswith("கு")
