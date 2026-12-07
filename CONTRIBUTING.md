# Contributing to யாப்பு அளவி

வணக்கம்! Thank you for helping. யாப்பு அளவி (live at [asaialavi.org](https://asaialavi.org)) reads Tamil verse the way a student of யாப்பிலக்கணம் would: எழுத்து → அசை → சீர் → தளை → அடி → தொடை → பா. You don't need to be a programmer to help. Some of the most useful contributions come from people who know the grammar well.

தமிழிலோ ஆங்கிலத்திலோ எழுதலாம். You are welcome to write issues and pull requests in Tamil, English or both.

## Ways to help

| You know… | You can… |
|---|---|
| யாப்பிலக்கணம் | Report a poem the app scans wrongly, with the reading a grammar book gives. Review the rules on the [grammar page](https://asaialavi.org/ilakkanam.html). Weigh in on open grammar questions. |
| Tamil literature | Suggest well-known example poems, with their source and meter. |
| Tamil writing | Improve the wording of the app, so it reads naturally and respectfully. |
| JavaScript, HTML or CSS | Fix bugs, improve the engine, the pages, accessibility or performance. |

Not sure where to start? Look for issues labelled [`good first issue`](https://github.com/karthikeyan23/yappu-arranger/labels/good%20first%20issue), or open an issue and ask.

## Reporting a wrong scansion

This is the most valuable kind of report. Use the **"Scansion looks wrong"** issue form and include:

1. The poem, exactly as you typed it.
2. What the app said, and what you expected (the அசை, சீர் or பா).
3. Where your reading comes from: a grammar book, a commentary or a teacher. A citation helps us fix the rule rather than one poem.

## Working on the code

The app is plain JavaScript with no dependencies and no build step. You need [Node.js](https://nodejs.org) 20 or newer.

```bash
git clone https://github.com/karthikeyan23/yappu-arranger.git
cd yappu-arranger
npm start     # the app at http://127.0.0.1:43174
npm test      # all tests, about two seconds
```

Where things are:

| Path | What it holds |
|---|---|
| `yaappu/static/engine/` | The grammar engine, one module per layer (`tokenize`, `asai`, `seer`, `thalai`, `scan`, `thodai`, `paavinam` …) |
| `yaappu/static/*.html` | The pages: landing, analyser (`alavi.html`), grammar notes (`ilakkanam.html`) and licences |
| `yaappu/static/cli.js` | The command-line tool |
| `tests/js/` | Tests, run by Node's built-in test runner |
| `tests/fixtures/parse-snapshots.json` | Full engine output for 74 poems |

### The three kinds of test

- **Grammar-book tests** (`tests/js/grammar-book.test.js`) hold answers taken from grammar and the literature. If you fix a rule, add the case here with a comment saying where the answer comes from.
- **Rule checks** (`tests/js/invariants.test.js`) scan generated poems and check the அசை, மாத்திரை, சீர் and தளை rules.
- **Snapshots** pin the engine's whole output, so any change in behaviour shows up. If you change the grammar on purpose, refresh them and check that only the poems you meant to affect moved:

  ```bash
  npm run snapshots -- --check   # list what would change
  npm run snapshots              # rewrite the file
  ```

  Mention the moved poems in your pull request.

### Style

- ES modules, two-space indentation, double quotes, no dependencies.
- Keep pages working when served from a subfolder: links and assets stay relative (`./alavi.html`).
- User-facing Tamil addresses the reader respectfully (நீங்கள்), and says what to do next when something goes wrong.

## Pull requests

1. Fork the repository and create a branch from `main`.
2. Keep each pull request to one change, and describe what it does and why.
3. Make sure `npm test` passes. CI runs it on every pull request.
4. For grammar changes, cite your source and list any snapshots that moved.

A maintainer will review it. Questions and drafts are welcome: open a draft pull request early if you'd like feedback.

## Licence

By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE), the same licence as the project.

## Code of conduct

Everyone taking part is expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md). Be kind: people come here from very different backgrounds in Tamil, grammar and code.
