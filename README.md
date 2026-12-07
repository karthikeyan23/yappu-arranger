# Yaappu Acoustic Parser

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

Turns a Tamil verse (spaced or continuous) into Yaappu scansion — Venpaa, Asiriyappa, Kalippa, Vanjippa — using only phonetic and metric rules. No dictionary.

```
text → tokens (word, line) → syllables → Asai lattice → Seer DP per paa → verdict
```

Spaces mark words and newlines mark adi. Both are optional: continuous text still parses, but the parser then has to guess where words end.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## CLI

```bash
python -m yaappu "கற்க கசடறக் கற்பவை கற்றபின்
நிற்க அதற்குத் தக"
python -m yaappu --json "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக"
python -m yaappu --continuous "கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக"
```

## Playground

```bash
python -m yaappu --serve
```

Opens the landing page at [http://127.0.0.1:43173](http://127.0.0.1:43173); the analyser is at [/alavi](http://127.0.0.1:43173/alavi) and the grammar notes at [/ilakkanam](http://127.0.0.1:43173/ilakkanam). In the analyser, type or paste a poem, or load a `.txt` file (button or drag and drop). Use spaces between words, a line per adi and a blank line between sections. It is scanned live.

- **பகுப்பாய்வு (analysis).** A long poem gets a section map: every section's verdict at a glance, with totals. One section is shown at a time, as seven numbered steps: எழுத்து → அசை → சீர் → தளை → அடி → தொடை → பா. Each step has a short grammar note and this section's result. The last step lists the mistakes, with the exact சீர் they touch, and compares the section with all four paa.
- **கருவிகள் (tools).** Remove spaces; split a long poem into sections of N lines, or merge it into one; and a structure check. The check reads a section, or all of them, as a chosen paa (or the best fit). It shows whether your own spacing and lines fit that paa, beside the layout grammar alone recovers once every space is removed.

The link button shares the poem in the URL.

## Tests

```bash
pytest
```

## Pipeline

1. **Tokenizer** — Unicode grapheme clusters classified as Kural / Nedil / Otru, each carrying its word and line.
2. **Syllables → Asai** — a syllable is a vowel plus its trailing ஒற்று. நேர் (1): a நெடில், a syllable closed by an ஒற்று (`கற்`), or a lone குறில் ending a word. நிரை (0): an open குறில் followed, in the same word, by any syllable. An Asai never crosses a word gap. Unspaced stretches may guess a word end at a cost.
3. **Kutriyalukaram** — word-final உகரம் on a வல்லினம் (not `அது`, `பசு`) is read full or as a ½-மாத்திரை ஒற்று; both readings are in the lattice.
4. **Seer DP** — for each of Venpaa, Kalippaa, Vanjippaa and Asiriyappaa an exact dynamic programme groups Asai into Seer with the fewest rule breaks (தளை, allowed சீர், line lengths, ஈற்றுச்சீர் நாள் / மலர் / காசு / பிறப்பு, signature கலித்தளை / கனிச்சீர்). Seers follow words unless the grammar forces a cut.
5. **Verdict** — a paa the text satisfies wins. If none does, the one whose *shape* is closest wins and its தளை breaks are reported as mistakes, so a குறள் with one bad தளை is still called a வெண்பா with one error.
6. **Paavinam** — the twelve kin forms (தாழிசை / துறை / விருத்தம் of each paa) by line shape: how many அடி and how many சீர் each holds. That shape is read with seers that follow the words, under no paa's rules. When no paa fits but the lines match a பாவினம், it names the verse (status `inam`), and that word-following reading becomes the scansion, so a கம்பராமாயணம் verse comes out as an அறுசீர்க் கழிநெடிலடி ஆசிரிய விருத்தம் and is not counted as a broken வெண்பா. Needs line breaks.
7. **Thodai** — மோனை with இன எழுத்து, எதுகை and அளபெடை, each with the இணை / பொழிப்பு / ஒரூஉ… patterns; அடி மோனை / எதுகை, இயைபு, அந்தாதி (சீர் / அசை / எழுத்து), இரட்டை and செந்தொடை. Letters only, so no முரண்.

The API is `POST /parse {"text": "...", "ignore_gaps": false, "meter": null}`. `meter` (`venpaa`, `asiriyappaa`, `kalipaa`, `vanjipaa`) reads the text as that paa instead of the best fit.


## Licence

Copyright 2026 Karthikeyan Venkatesan. Licensed under the [Apache License, Version 2.0](LICENSE). See [NOTICE](NOTICE).

The app uses open-source libraries, fonts, icons and freely licensed images. They are listed with their licences in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and on the in-app page `/urimangal`.

Source: https://github.com/karthikeyan23/yappu-arranger
