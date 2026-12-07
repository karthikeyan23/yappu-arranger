# Yaappu Acoustic Parser

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

Turns a Tamil verse (spaced or continuous) into Yaappu scansion — Venpaa, Asiriyappa, Kalippa, Vanjippa — using only phonetic and metric rules. No dictionary.

```
text → tokens (word, line) → syllables → Asai lattice → Seer DP per paa → verdict
```

The engine is plain JavaScript ES modules. The browser app is entirely static: scans run on the visitor's device, with no server, runtime package, Python download or build step. Spaces mark words and newlines mark adi; both are optional, though continuous text makes the parser guess word boundaries.

## Run the static app

Serve `yaappu/static` with any static web server, for example:

```bash
python3 -m http.server 43173 --directory yaappu/static
```

Open [http://127.0.0.1:43173](http://127.0.0.1:43173). The analyser is at `/alavi.html`, grammar notes at `/ilakkanam.html`, and licence notices at `/urimangal.html`. ES modules require HTTP; opening the HTML through `file://` is not supported.

In the analyser, type or paste a poem, or load a `.txt` file (button or drag and drop). Use spaces between words, a line per adi and a blank line between sections. The link button shares the poem in the URL.

- **பகுப்பாய்வு (analysis).** A long poem gets a section map with every section's verdict and totals. Each section has seven numbered steps: எழுத்து → அசை → சீர் → தளை → அடி → தொடை → பா. The last step lists mistakes with the exact சீர் they touch and compares all four paa.
- **கருவிகள் (tools).** Remove spaces; split a long poem into sections of N lines, or merge it into one; and check its structure as a chosen paa or the best fit.

## JavaScript API

No dependencies or installation are needed. Node.js 20 or newer is supported.

```js
import { parseVenpaa } from "./yaappu/static/engine/index.js";

const result = parseVenpaa("கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக", {
  ignoreGaps: false,
  meter: null,
});
console.log(result.toDict());
```

`meter` may be `venpaa`, `asiriyappaa`, `kalipaa`, or `vanjipaa` to force that reading instead of choosing the best fit. `toDict()` returns the same JSON shape as the original Python engine.

## CLI

```bash
node yaappu/static/cli.js "கற்க கசடறக் கற்பவை கற்றபின்
நிற்க அதற்குத் தக"
node yaappu/static/cli.js --json "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக"
node yaappu/static/cli.js --continuous "கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக"
```

With no text argument, the CLI reads standard input. Run `npm link` if you want to invoke it as `yaappu`.

## Tests and Python parity

```bash
npm test
```

The Node built-in test runner covers the grammar modules, CLI and static pages. It also checks full JSON results against `tests/fixtures/parse-snapshots.json`: 74 unique requests covering all 33 example poems and the Python test inputs.

Python is retained as the reference implementation. To regenerate the snapshots after an intentional reference change:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
python tests/export_snapshots.py
```

The old playground and HTTP API remain available during the parity period with `python -m yaappu --serve`. The static app itself never calls that API.

## Deploy to GitHub Pages

`.github/workflows/pages.yml` runs `npm test` and publishes `yaappu/static` on pushes to `main`. In the repository settings, choose **GitHub Actions** as the Pages source. All app links and assets are relative, so project sites under `https://<user>.github.io/<repository>/` work without rewriting URLs. The same directory can be deployed directly to Firebase Hosting or any other static host.

## Pipeline

1. **Tokenizer** — Unicode grapheme clusters classified as Kural / Nedil / Otru, each carrying its word and line.
2. **Syllables → Asai** — a syllable is a vowel plus its trailing ஒற்று. நேர் (1): a நெடில், a syllable closed by an ஒற்று (`கற்`), or a lone குறில் ending a word. நிரை (0): an open குறில் followed, in the same word, by any syllable. An Asai never crosses a word gap. Unspaced stretches may guess a word end at a cost.
3. **Kutriyalukaram** — word-final உகரம் on a வல்லினம் is read full or as a ½-மாத்திரை ஒற்று; both readings are in the lattice.
4. **Seer DP** — for each paa an exact dynamic programme groups Asai into Seer with the fewest rule breaks (தளை, allowed சீர், line lengths, ஈற்றுச்சீர் and signature தளை). Seers follow words unless the grammar forces a cut.
5. **Verdict** — a paa the text satisfies wins. If none does, the closest shape wins and its தளை breaks are reported as mistakes.
6. **Paavinam** — the twelve kin forms by line shape. When no paa fits but the lines match a பாவினம், the word-following reading becomes the scansion. This needs line breaks.
7. **Thodai** — மோனை with இன எழுத்து, எதுகை and அளபெடை, plus அடி மோனை / எதுகை, இயைபு, அந்தாதி, இரட்டை and செந்தொடை. Letters only, so no முரண்.

## Licence

Copyright 2026 Karthikeyan Venkatesan. Licensed under the [Apache License, Version 2.0](LICENSE). See [NOTICE](NOTICE).

Open-source libraries, fonts, icons and freely licensed images are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and on the in-app licence page.

Source: https://github.com/karthikeyan23/yappu-arranger
