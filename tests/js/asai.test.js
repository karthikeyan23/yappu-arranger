import assert from "node:assert/strict";
import test from "node:test";

import { bitsOf, boundaryPossible, buildLattice, parseAsais, syllabify } from "../../yaappu/static/engine/asai.js";
import { tokenize } from "../../yaappu/static/engine/tokenize.js";

const bits = text => bitsOf(parseAsais(tokenize(text)));

test("ner is a single kural or nedil", () => {
  for (const text of ["ஆ", "க", "கா"]) assert.deepStrictEqual(bits(text), [1]);
});

test("nirai is kural-kural or kural-nedil", () => {
  assert.deepStrictEqual(bits("அக"), [0]);
  assert.deepStrictEqual(bits("அகா"), [0]);
  assert.equal(parseAsais(tokenize("அக"))[0].kind, "nirai");
  assert.equal(parseAsais(tokenize("அகா"))[0].pattern, "Kural+Nedil");
});

test("nedil cannot start nirai", () => {
  assert.deepStrictEqual(bits("ஆக"), [1, 1]);
  assert.deepStrictEqual(bits("ஆகா"), [1, 1]);
});

test("third vowel starts a new asai", () => {
  assert.deepStrictEqual(bits("அகர"), [0, 1]);
  assert.deepStrictEqual(bits("கபச"), bits("அகர"));
  assert.deepStrictEqual(bits("கபசட"), [0, 0]);
  assert.deepStrictEqual(bits("அகரம"), [0, 0]);
});

test("trailing otru is absorbed", () => {
  const asais = parseAsais(tokenize("அக்"));
  assert.equal(asais.length, 1);
  assert.equal(asais[0].kind, "ner");
  assert.equal(asais[0].pattern, "Kural+Otru");
  assert.deepStrictEqual(bits("அகத்"), [0]);
  assert.equal(parseAsais(tokenize("அகத்"))[0].pattern, "Kural+Kural+Otru");
});

test("aytham is otru", () => {
  const asais = parseAsais(tokenize("அஃ"));
  assert.equal(asais[0].kind, "ner");
  assert.ok(asais[0].pattern.includes("Otru"));
});

test("kural with otru is already ner", () => {
  const asais = parseAsais(tokenize("கற்க"));
  assert.deepStrictEqual(asais.map(a => a.glyphs), ["கற்", "க"]);
  assert.deepStrictEqual(bits("கற்க"), [1, 1]);
  assert.deepStrictEqual(bits("கற்பவை"), [1, 0]);
});

test("nirai with a closed second syllable", () => {
  assert.deepStrictEqual(bits("முதற்"), [0]);
  assert.deepStrictEqual(bits("எழுத்"), [0]);
  assert.deepStrictEqual(bits("கசடறக்"), [0, 0]);
});

test("nirai never crosses a word gap", () => {
  assert.deepStrictEqual(bits("அக"), [0]);
  assert.deepStrictEqual(bits("அ க"), [1, 1]);
  assert.deepStrictEqual(bits("அகர முதல"), [0, 1, 0, 1]);
});

test("syllables carry word and line", () => {
  const syllables = syllabify(tokenize("கற்க கசட\nஅறக்"));
  assert.deepStrictEqual(syllables.map(s => s.word), [0, 0, 1, 1, 1, 2, 2]);
  assert.deepStrictEqual(syllables.map(s => s.line), [0, 0, 0, 0, 0, 1, 1]);
  assert.ok(syllables[1].lastInWord && !syllables[0].lastInWord);
});

test("unspaced text may guess a word end", () => {
  const tokens = tokenize("கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக");
  const lattice = buildLattice(tokens);
  assert.ok(!lattice.spaced);
  assert.ok(lattice.edges.flat().some(e => e.cost && e.kind === "ner"));
});

test("kutriyalukaram has two readings", () => {
  const tokens = tokenize("உலகு");
  const natural = parseAsais(tokens);
  assert.deepStrictEqual(bitsOf(natural), [0]);
  assert.equal(natural[0].glyphs, "உலகு");
  assert.ok(natural[0].kutriyal);
  const spans = new Set(buildLattice(tokens).edges.flat().map(e => `${e.start},${e.end},${e.kind},${e.absorbed.length > 0}`));
  assert.ok(spans.has("0,2,nirai,false"));
  assert.ok(spans.has("0,3,nirai,true"));
});

test("muttriyalukaram stays full", () => {
  for (const word of ["அது", "பசு", "படு"]) assert.ok(!syllabify(tokenize(word)).some(s => s.kutriyal));
  assert.deepStrictEqual(bits("அது"), [0]);
});

test("standalone uyir starts a word", () => {
  const syllables = syllabify(tokenize("நிற்கஅதற்குத்தக"));
  assert.deepStrictEqual(syllables.map(s => s.word), [0, 0, 1, 1, 1, 1, 1]);
  assert.deepStrictEqual(bits("நிற்கஅதற்குத்தக"), [1, 1, 0, 1, 0]);
});

test("alabedhai vowel does not start a word", () => {
  assert.equal(new Set(syllabify(tokenize("தொழாஅர்")).map(s => s.word)).size, 1);
});

test("word edge phonotactics", () => {
  const byGlyph = new Map();
  for (const token of tokenize("கற்ககசடறக்கற்பவைலமன்கு")) if (!byGlyph.has(token.glyph)) byGlyph.set(token.glyph, token);
  assert.ok(boundaryPossible(byGlyph.get("க்"), byGlyph.get("க")));
  assert.ok(!boundaryPossible(byGlyph.get("ற்"), byGlyph.get("ப")));
  assert.ok(!boundaryPossible(byGlyph.get("வை"), byGlyph.get("ல")));
  assert.ok(boundaryPossible(byGlyph.get("ன்"), byGlyph.get("கு")));
});
