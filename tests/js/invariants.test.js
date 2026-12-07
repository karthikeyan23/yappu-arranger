// Rule checks on generated poems. Each rule is restated here from the grammar,
// independently of the engine's own tables, and checked on every poem.
import assert from "node:assert/strict";
import test from "node:test";

import { parseVenpaa } from "../../yaappu/static/engine/venpaa.js";

// A fixed seed keeps failures reproducible.
function rng(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const CONSONANTS = [..."கசடதபறஙஞணநமனயரலவழள"];
const KURIL_SIGNS = ["", "ி", "ு", "ெ", "ொ"];
const NEDIL_SIGNS = ["ா", "ீ", "ூ", "ே", "ை", "ோ"];
const PULLI = "்";

function makePoem(random) {
  const pick = list => list[Math.floor(random() * list.length)];
  const word = () => {
    let out = "";
    const letters = 1 + Math.floor(random() * 5);
    for (let i = 0; i < letters; i++) {
      out += pick(CONSONANTS) + (random() < 0.35 ? pick(NEDIL_SIGNS) : pick(KURIL_SIGNS));
      if (random() < 0.3) out += pick(CONSONANTS) + PULLI;
    }
    return out;
  };
  const lines = 2 + Math.floor(random() * 3);
  return Array.from({ length: lines }, (_, i) =>
    Array.from({ length: i === lines - 1 ? 3 : 4 }, word).join(" ")).join("\n");
}

// Letter weight read straight from the glyph.
function letterKind(glyph) {
  if (glyph.endsWith(PULLI)) return "otru";
  if (NEDIL_SIGNS.some(s => glyph.endsWith(s)) || /^[ஆஈஊஏஐஓஔ]$/.test(glyph)) return "nedil";
  return "kural";
}

// நேர்: one letter (குறில் or நெடில்), with or without ஒற்று.
// நிரை: குறில் followed by குறில் or நெடில், with or without ஒற்று.
function asaiKind(glyphs) {
  const kinds = glyphs.map(letterKind);
  while (kinds.at(-1) === "otru") kinds.pop();
  assert.ok(!kinds.includes("otru"), `ஒற்று inside an அசை: ${glyphs.join("")}`);
  if (kinds.length === 1) return "ner";
  if (kinds.length === 2 && kinds[0] === "kural") return "nirai";
  return `invalid ${kinds.join("+")}`;
}

const CLOCK = { kural: 1, nedil: 2, otru: 0.5 };

// Bits: நேர் 1, நிரை 0.
const SEER_NAMES = {
  "1": "நாள்", "0": "மலர்",
  "1,1": "தேமா", "0,1": "புளிமா", "0,0": "கருவிளம்", "1,0": "கூவிளம்",
  "1,1,1": "தேமாங்காய்", "0,1,1": "புளிமாங்காய்", "0,0,1": "கருவிளங்காய்", "1,0,1": "கூவிளங்காய்",
  "1,1,0": "தேமாங்கனி", "0,1,0": "புளிமாங்கனி", "0,0,0": "கருவிளங்கனி", "1,0,0": "கூவிளங்கனி",
};
const SEER_CLASS = { "2,1": "maa", "2,0": "vila", "3,1": "kaai", "3,0": "kani" };

// The தளை between two சீர் follows from the first one's class and the next one's first அசை.
const THALAI = {
  "maa nirai": "இயற்சீர் வெண்டளை",
  "vila ner": "இயற்சீர் வெண்டளை",
  "kaai ner": "வெண்சீர் வெண்டளை",
  "maa ner": "நேரொன்றாசிரியத்தளை",
  "vila nirai": "நிரையொன்றாசிரியத்தளை",
  "kaai nirai": "கலித்தளை",
  "kani nirai": "ஒன்றிய வஞ்சித்தளை",
  "kani ner": "ஒன்றாத வஞ்சித்தளை",
};

const random = rng(20261207);
const POEMS = Array.from({ length: 250 }, () => makePoem(random));

test("generated poems obey the அசை, மாத்திரை, சீர் and தளை rules", () => {
  const counts = { asai: 0, letter: 0, seer: 0, thalai: 0 };
  for (const poem of POEMS) {
    const result = parseVenpaa(poem).toDict();
    const glyphOf = new Map(result.tokens.map(t => [t.index, t.glyph]));

    for (const asai of result.asais) {
      if (asai.alabedhai || asai.kutriyal) continue;
      const expected = asaiKind(asai.token_indices.map(i => glyphOf.get(i)));
      assert.equal(asai.kind, expected, `${asai.glyphs} in\n${poem}`);
      assert.equal(asai.bit, asai.kind === "ner" ? 1 : 0, asai.glyphs);
      counts.asai += 1;
    }

    for (const m of result.maathirai) {
      // அளபெடை, குற்றியலுகரம் and குற்றியலிகரம் have lengths of their own.
      if (m.alabedhai || m.cls.startsWith("kutriy") || result.kutriyal.some(k => k.token_index === m.token_index)) continue;
      assert.equal(m.clock, CLOCK[letterKind(m.glyph)], `${m.glyph} in\n${poem}`);
      counts.letter += 1;
    }

    for (const seer of result.seers) {
      assert.deepStrictEqual(seer.bits, seer.asais.map(a => a.bit), seer.glyphs);
      const name = SEER_NAMES[seer.bits.join()];
      if (name && seer.bits.length >= 2 === !seer.eetru) {
        assert.equal(seer.name, name, `${seer.notation} in\n${poem}`);
        counts.seer += 1;
      }
      const cls = SEER_CLASS[`${seer.bits.length},${seer.bits.at(-1)}`];
      if (cls && !seer.eetru) assert.equal(seer.class, cls, seer.notation);
    }

    result.thalai.forEach((link, i) => {
      const prev = result.seers[i];
      const next = result.seers[i + 1];
      const label = THALAI[`${prev.class} ${next.asais[0].kind}`];
      if (!label || prev.bits.length < 2) return;
      assert.equal(link.label, label, `${prev.notation} → ${next.notation}`);
      counts.thalai += 1;
    });

    assert.equal(result.seers.map(s => s.glyphs).join(""), poem.replace(/\s+/g, ""), poem);
    assert.equal(result.adis.reduce((n, a) => n + a.seers.length, 0), result.seers.length, poem);
    assert.equal(result.thalai.length, Math.max(result.seers.length - 1, 0), poem);
  }
  // Guard against the filters above quietly skipping everything.
  assert.ok(counts.asai > 5000 && counts.letter > 10000 && counts.seer > 2000 && counts.thalai > 2000, JSON.stringify(counts));
});

test("the same poem always gives the same result", () => {
  for (const poem of POEMS.slice(0, 40)) {
    assert.deepStrictEqual(parseVenpaa(poem).toDict(), parseVenpaa(poem).toDict(), poem);
  }
});
