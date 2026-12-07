import assert from "node:assert/strict";
import test from "node:test";

import { findCandidates, isKurilU } from "../../yaappu/static/engine/kutriyal.js";
import { tokenize } from "../../yaappu/static/engine/tokenize.js";
import { parseVenpaa } from "../../yaappu/static/engine/venpaa.js";

const KURAL_1 = "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு";

test("kuril u detection", () => {
  assert.ok(tokenize("குசுடுதுபுறு").every(isKurilU));
  assert.ok(!isKurilU(tokenize("க")[0]));
  assert.ok(isKurilU(tokenize("உ")[0]));
});

test("candidates are word final vallinam ukaram", () => {
  for (const word of ["உலகு", "காடு", "வரகு", "எஃகு", "நாக்கு"]) assert.ok(findCandidates(tokenize(word)).length, word);
});

test("lone kuril plus ukaram is muttriyalukaram", () => {
  for (const word of ["அது", "பசு", "படு", "தொடு"]) assert.equal(findCandidates(tokenize(word)).length, 0, word);
});

test("ukaram inside a word is not a candidate", () => {
  assert.equal(findCandidates(tokenize("முதல")).length, 0);
  assert.equal(findCandidates(tokenize("பகுதி")).length, 0);
});

test("prefers otru-like when both satisfy", () => {
  const result = parseVenpaa(KURAL_1);
  const ku = result.kutriyal.filter(d => d.glyph === "கு");
  assert.ok(ku.length);
  assert.equal(ku[0].reading, "otru-like");
  assert.equal(result.asais[result.asais.length - 1].bit, 0);
  assert.equal(result.asais[result.asais.length - 1].glyphs, "உலகு");
  assert.equal(result.seers[result.seers.length - 1].name, "மலர்");
});

test("eetru kaasu needs closing ukaram", () => {
  const result = parseVenpaa("இருள்சேர் இருவினையும் சேரா இறைவன்\nபொருள்சேர் புகழ்புரிந்தார் மாட்டு");
  assert.ok(result.seers[result.seers.length - 1].eetru);
  assert.ok(result.paa.fits);
});
