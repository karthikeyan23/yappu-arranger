# Yaappu Acoustic Parser

Turns unspaced Tamil into Yaappu scansion — Venpaa, Asiriyappa, Kalippa, Vanjippa — using only phonetic and metric rules. No dictionary.

```
Unspaced Tamil → grapheme tokens → Asai DFA → Seer look-ahead → Thalai → Paa
```

Kutriyalukaram forks feed Seer choice. Notation: `|` Asai boundary, space Seer boundary, newline Adi (4 seers, last line 3).

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## CLI

```bash
python -m yaappu "அகரமுதலஎழுத்தெல்லாம்ஆதிபகவன்முதற்றேஉலகு"
python -m yaappu --json "அகரமுதலஎழுத்தெல்லாம்ஆதிபகவன்முதற்றேஉலகு"
```

## Playground

```bash
python -m yaappu --serve
```

Opens a FastAPI page on [http://127.0.0.1:43173](http://127.0.0.1:43173). Type spaced Tamil in the first box; the second stays a continuous string. அளவிடு runs `parse_venpaa`.

## Tests

```bash
pytest
```

## Pipeline

1. **Tokenizer** — Unicode grapheme clusters classified as Kural / Nedil / Otru.
2. **Asai DFA** — Ner (`1`) or Nirai (`0`); Nedil cannot start a Nirai; max two vocals; trailing Otru absorb.
3. **Seer** — தேமா / புளிமா (Maa), கருவிளம் / கூவிளம் (Vila), *ங்காய் (Kaai), *ங்கனி (Kani).
4. **Thalai beam** — வெண்டளை: Maa mun Nirai, Kaai mun Ner. Beam width 2.
5. **Kutriyalukaram** — kuril `உ`/`ு` at a possible Seer edge forks full Kural vs Otru-like.
6. **Venpaa** — 4 seers per adi, last adi 3; eetru-seer by நாள் / மலர் / காசு / பிறப்பு shape.
