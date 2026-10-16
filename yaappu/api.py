"""FastAPI playground on port 43173."""

from __future__ import annotations

import json

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from yaappu.venpaa import parse_venpaa

app = FastAPI(title="Yaappu Acoustic Parser", version="0.1.0")

SAMPLE = "அகரமுதலஎழுத்தெல்லாம்ஆதிபகவன்முதற்றேஉலகு"
SAMPLE_JS = json.dumps(SAMPLE, ensure_ascii=False)


class ParseRequest(BaseModel):
    text: str = Field(..., min_length=1)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse")
def parse(req: ParseRequest) -> dict:
    return parse_venpaa(req.text).to_dict()


@app.get("/", response_class=HTMLResponse)
def playground() -> str:
    return PLAYGROUND_HTML


PLAYGROUND_HTML = """<!DOCTYPE html>
<html lang="ta">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Yaappu Acoustic Parser</title>
  <style>
    :root {
      --bg: #14120f;
      --panel: #1e1b16;
      --ink: #f4efe6;
      --muted: #b7ad9e;
      --accent: #e8b86d;
      --good: #8fbf8f;
      --bad: #d98989;
      --line: #3a342c;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Noto Serif Tamil", "Tamil MN", Palatino, serif;
      background: var(--bg);
      color: var(--ink);
    }
    header, main { max-width: 920px; margin: 0 auto; padding: 1.25rem; }
    header h1 { font-size: 1.4rem; font-weight: 600; margin: 0 0 .25rem; }
    header p { margin: 0; color: var(--muted); font-size: .95rem; }
    textarea {
      width: 100%;
      min-height: 8rem;
      background: var(--panel);
      color: var(--ink);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: .8rem;
      font: inherit;
      font-size: 1.25rem;
      line-height: 1.7;
    }
    .row { display: flex; gap: .6rem; margin: .8rem 0 1.2rem; align-items: center; }
    button {
      background: var(--accent);
      color: #1a140c;
      border: 0;
      border-radius: 6px;
      padding: .45rem 1rem;
      font: inherit;
      font-weight: 600;
      cursor: pointer;
    }
    button.ghost {
      background: transparent;
      color: var(--muted);
      border: 1px solid var(--line);
    }
    .notation {
      font-size: 1.45rem;
      line-height: 2;
      white-space: pre-wrap;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 1rem;
      margin-bottom: 1rem;
    }
    table { width: 100%; border-collapse: collapse; font-size: .95rem; }
    th, td { border-bottom: 1px solid var(--line); padding: .4rem .35rem; text-align: left; }
    th { color: var(--muted); font-weight: 500; }
    .ok { color: var(--good); }
    .bad { color: var(--bad); }
    .err { color: var(--bad); margin: .5rem 0; }
    footer { color: var(--muted); font-size: .8rem; padding: 0 1.25rem 2rem; max-width: 920px; margin: 0 auto; }
  </style>
</head>
<body>
  <header>
    <h1>யாப்பு ஒலிப்புப் பாகுபாடு</h1>
    <p>Unspaced Tamil → Asai · Seer · வெண்டளை · அடி. No dictionary.</p>
  </header>
  <main>
    <textarea id="text" spellcheck="false">""" + SAMPLE + """</textarea>
    <div class="row">
      <button onclick="runParse()">Parse</button>
      <button class="ghost" onclick="loadSample()">Thirukkural 1</button>
      <span id="status" class="muted"></span>
    </div>
    <div id="out"></div>
  </main>
  <footer>| Asai &nbsp; space Seer &nbsp; newline Adi (4, last 3) &nbsp; · &nbsp; port 43173</footer>
  <script>
    const SAMPLE = """ + SAMPLE_JS + """;
    function loadSample() { document.getElementById('text').value = SAMPLE; }
    async function runParse() {
      const text = document.getElementById('text').value.trim();
      const out = document.getElementById('out');
      const status = document.getElementById('status');
      status.textContent = '…';
      try {
        const res = await fetch('/parse', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({text})
        });
        if (!res.ok) throw new Error(await res.text());
        const data = await res.json();
        status.textContent = '';
        out.innerHTML = render(data);
      } catch (e) {
        status.textContent = '';
        out.innerHTML = '<p class="err">' + e + '</p>';
      }
    }
    function render(d) {
      const seers = (d.seers || []).map((s, i) =>
        '<tr><td>' + (i+1) + '</td><td>' + s.notation + '</td><td>' + s.name +
        '</td><td>' + s.class + '</td></tr>').join('');
      const thalai = (d.thalai || []).map(t =>
        '<tr><td class="' + (t.satisfied ? 'ok' : 'bad') + '">' +
        (t.satisfied ? '✓' : '·') + '</td><td>' + t.label +
        ' <small>(' + (t.algorithm || '') + ')</small></td><td>' +
        t.prev_name + ' → ' + t.rule + ' → ' + t.next_name + '</td></tr>').join('');
      const adis = (d.adis || []).map(a =>
        (a.index+1) + '. ' + (a.name || '') + ' (' + (a.seers||[]).length + ')').join(' · ');
      const thodai = (d.thodai || []).map(t =>
        t.tamil + ': ' + t.value).join(' · ');
      const asais = (d.asais || []).map(a => a.glyphs + ' ' + a.template).join(' · ');
      const vios = (d.violations || []).map(v =>
        '<li class="bad">' + v.code + ': ' + v.message + '</li>').join('');
      const kut = (d.kutriyal || []).map(k =>
        k.glyph + ' @' + k.token_index + ' = ' + k.reading).join(' · ');
      return '<div class="notation">' + escapeHtml(d.notation) + '</div>' +
        (asais ? '<p>அசை: ' + asais + '</p>' : '') +
        '<table><thead><tr><th>#</th><th>சீர்</th><th>பெயர்</th><th>வகை</th></tr></thead><tbody>' +
        seers + '</tbody></table>' +
        (thalai ? '<h3>தளை</h3><table><tbody>' + thalai + '</tbody></table>' : '') +
        (adis ? '<p>அடி: ' + adis + '</p>' : '') +
        (thodai ? '<p>தொடை: ' + thodai + '</p>' : '') +
        (kut ? '<p>குற்றியலுகரம்: ' + kut + '</p>' : '') +
        (vios ? '<h3>Violations</h3><ul>' + vios + '</ul>' : '');
    }
    function escapeHtml(s) {
      return (s || '').replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
    }
    runParse();
  </script>
</body>
</html>
"""

