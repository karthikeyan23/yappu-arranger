import assert from "node:assert/strict";
import test from "node:test";

import { graphemeClusters, kindsOf, tokenize } from "../../yaappu/static/engine/tokenize.js";

test("clusters uyirmei and otru", () => {
  for (const glyph of ["கா", "க்", "கொ", "ஔ"]) assert.deepStrictEqual(graphemeClusters(glyph), [glyph]);
});

test("kural, nedil and otru tables", () => {
  assert.deepStrictEqual(kindsOf("அஇஉஎஒ"), Array(5).fill("kural"));
  assert.deepStrictEqual(kindsOf("ஆஈஊஏஐஓஔ"), Array(7).fill("nedil"));
  assert.deepStrictEqual(kindsOf("க்ங்ச்ஞ்ட்ண்த்ந்ப்ம்ய்ர்ல்வ்ழ்ள்ற்ன்"), Array(18).fill("otru"));
  assert.deepStrictEqual(kindsOf("ஃ"), ["otru"]);
});

test("uyirmei signs", () => {
  assert.deepStrictEqual(tokenize("ககிகுகெகொ").map(t => t.kind), Array(5).fill("kural"));
  assert.deepStrictEqual(tokenize("காகீகூகேகைகோகௌ").map(t => t.kind), Array(7).fill("nedil"));
  assert.equal(tokenize("க")[0].vowel, "அ");
  assert.equal(tokenize("கு")[0].vowel, "உ");
});

test("grantha follows the same rules", () => {
  assert.deepStrictEqual(kindsOf("ஜா"), ["nedil"]);
  assert.deepStrictEqual(kindsOf("ஷி"), ["kural"]);
  assert.deepStrictEqual(kindsOf("ஸ்"), ["otru"]);
  assert.deepStrictEqual(kindsOf("ஹ"), ["kural"]);
  assert.deepStrictEqual(kindsOf("ஶை"), ["nedil"]);
});

test("skips whitespace and punctuation", () => {
  const a = tokenize("அகர முதல!");
  const b = tokenize("அகரமுதல");
  assert.deepStrictEqual(a.map(t => t.kind), b.map(t => t.kind));
  assert.deepStrictEqual(a.map(t => t.glyph), b.map(t => t.glyph));
});

test("equal weight glyphs have the same kinds", () => {
  assert.deepStrictEqual(kindsOf("கபசட"), kindsOf("அகரம"));
  assert.deepStrictEqual(kindsOf("காரா"), ["nedil", "nedil"]);
});
