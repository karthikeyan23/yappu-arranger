// Expected results taken from Tamil grammar and the literature, not from the engine.
// These check correctness; the snapshots only check that nothing changed.
import assert from "node:assert/strict";
import test from "node:test";

import { parseAsais } from "../../yaappu/static/engine/asai.js";
import { classifySeer } from "../../yaappu/static/engine/seer.js";
import { tokenize } from "../../yaappu/static/engine/tokenize.js";
import { parseVenpaa } from "../../yaappu/static/engine/venpaa.js";
import { examplePoems } from "../../scripts/export-snapshots.js";

const seerOf = (word, eetru = false) => classifySeer(parseAsais(tokenize(word)), { eetru }).name;

// Each வாய்பாடு name is itself a word of its own pattern: தே|மா is நேர் நேர், புளி|மா is நிரை நேர் …
test("every வாய்பாடு name scans as itself", () => {
  for (const name of [
    "தேமா", "புளிமா", "கருவிளம்", "கூவிளம்",
    "தேமாங்காய்", "புளிமாங்காய்", "கருவிளங்காய்", "கூவிளங்காய்",
    "தேமாங்கனி", "புளிமாங்கனி", "கருவிளங்கனி", "கூவிளங்கனி",
  ]) assert.equal(seerOf(name), name, name);
});

test("ஈற்றுச்சீர் நாள் and மலர் scan as themselves", () => {
  assert.equal(seerOf("நாள்", true), "நாள்");
  assert.equal(seerOf("மலர்", true), "மலர்");
});

// Open question, kept visible as a todo rather than hidden. The grammar page defines
// காசு (நேர் நேர்) and பிறப்பு (நிரை நேர்) as the ஈற்றுச்சீர் ending in குற்றியலுகரம்,
// and grammar books scan குறள் 1's உலகு as பிறப்பு. The engine reads that உ like an ஒற்று,
// so காசு, பிறப்பு and உலகு come out as நாள் and மலர்.
test("ஈற்றுச்சீர் ending in குற்றியலுகரம் is named காசு / பிறப்பு", { todo: "engine names these நாள் / மலர்; see the comment above" }, () => {
  assert.equal(seerOf("காசு", true), "காசு");
  assert.equal(seerOf("பிறப்பு", true), "பிறப்பு");
  assert.equal(parseVenpaa("அகர முதல எழுத்தெல்லாம் ஆதி\nபகவன் முதற்றே உலகு").seers.at(-1).name, "பிறப்பு");
});

// The meters of these works are not in dispute.
const EXPECTED_PAA = [
  [/^குறள் \d+$/, "venpaa"],
  [/^மூதுரை/, "venpaa"],
  [/^குறுந்தொகை/, "asiriyappaa"],
  [/^புறநானூறு/, "asiriyappaa"],
  [/^மலைபடுகடாம்/, "asiriyappaa"],
];

test("classic examples get the meter the literature gives them", async () => {
  const examples = await examplePoems();
  let checked = 0;
  for (const { label, text } of examples) {
    const rule = EXPECTED_PAA.find(([re]) => re.test(label));
    if (!rule) continue;
    const result = parseVenpaa(text);
    assert.equal(result.paa.meter, rule[1], label);
    assert.equal(result.paa.status, "fits", label);
    checked += 1;
  }
  assert.ok(checked >= 15, `only ${checked} examples matched`);
});

test("every குறள் example is two அடி of four and three சீர்", async () => {
  for (const { label, text } of await examplePoems()) {
    if (!/^குறள் \d+$/.test(label)) continue;
    const result = parseVenpaa(text);
    assert.deepStrictEqual(result.adis.map(a => a.seers.length), [4, 3], label);
    assert.ok(result.thalai.every(link => link.satisfied), label);
  }
});
