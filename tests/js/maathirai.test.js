import assert from "node:assert/strict";
import test from "node:test";

import { bitsOf, parseAsais } from "../../yaappu/static/engine/asai.js";
import { CLOCK, classifyMaathirai, isAlabedhaiPair } from "../../yaappu/static/engine/maathirai.js";
import { tokenize } from "../../yaappu/static/engine/tokenize.js";

test("ten maathirai classes exist", () => {
  assert.deepStrictEqual(CLOCK, {
    "uyir-kural": 1, "uyirmei-kural": 1, "uyir-nedil": 2, "uyirmei-nedil": 2,
    mei: 0.5, aytham: 0.5, kutriyalukaram: 0.5, kutriyaligaram: 0.5,
    "aayutha-kurukkam": 0.25, "makara-kurukkam": 0.25,
  });
});

test("uyir versus uyirmei", () => {
  const kinds = Object.fromEntries(classifyMaathirai(tokenize("அகாக்")).map(m => [m.glyph, m.cls]));
  assert.equal(kinds["அ"], "uyir-kural");
  assert.equal(kinds["கா"], "uyirmei-nedil");
  assert.equal(kinds["க்"], "mei");
});

test("aayutha and makara kurukkam", () => {
  const ay = Object.fromEntries(classifyMaathirai(tokenize("கஃறீது")).map(m => [m.glyph, m.cls]));
  assert.equal(ay["ஃ"], "aayutha-kurukkam");
  assert.ok(classifyMaathirai(tokenize("போன்ம்")).some(m => m.cls === "makara-kurukkam" && m.glyph === "ம்"));
});

test("kutriyaligaram at a join", () => {
  const di = classifyMaathirai(tokenize("நாடியாது")).find(m => m.glyph === "டி");
  assert.equal(di.cls, "kutriyaligaram");
  assert.equal(di.clock, 0.5);
});

test("alabedhai pairs", () => {
  const [o, o2] = tokenize("ஓஓ");
  const [aa, a] = tokenize("ஆஅ");
  const [ka, a2] = tokenize("கஅ");
  assert.ok(isAlabedhaiPair(o, o2));
  assert.ok(isAlabedhaiPair(aa, a));
  assert.ok(!isAlabedhaiPair(ka, a2));
});

test("extra vowel is its own syllable", () => {
  const asais = parseAsais(tokenize("தொழாஅர்"));
  assert.deepStrictEqual(asais.map(a => a.glyphs), ["தொழா", "அர்"]);
  assert.deepStrictEqual(bitsOf(asais), [0, 1]);
});

test("elongation vowel is flagged in maathirai", () => {
  const marks = classifyMaathirai(tokenize("ஆஅ"));
  assert.deepStrictEqual(marks.map(m => m.alabedhai), [false, true]);
  assert.equal(marks.reduce((sum, m) => sum + m.clock, 0), 3);
});

test("nedil and kural still split kaadai", () => {
  const asais = parseAsais(tokenize("காடை"));
  assert.deepStrictEqual(asais.map(a => a.kind), ["ner", "ner"]);
  assert.deepStrictEqual(asais.map(a => a.glyphs), ["கா", "டை"]);
});
