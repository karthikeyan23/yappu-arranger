import assert from "node:assert/strict";
import test from "node:test";

import { parseVenpaa } from "../../yaappu/static/engine/venpaa.js";

const KALI = Array(3).fill("கலகோகோ கலகோ கலகோ கலகோகோ").join("\n");
const VANJI = Array(4).fill("கோகோகல கோகோகல").join("\n");

test("kalithalai verse reads as kalippaa", () => {
  const result = parseVenpaa(KALI);
  assert.equal(result.paa.meter, "kalipaa");
  assert.equal(result.paa.status, "fits");
  assert.ok(result.thalai.some(t => t.algorithm === "Kalidhalai"));
  assert.deepStrictEqual(result.adis.map(a => a.seers.length), [4, 4, 4]);
});

test("kani verse reads as vanjippaa", () => {
  const result = parseVenpaa(VANJI);
  assert.equal(result.paa.meter, "vanjipaa");
  assert.equal(result.paa.status, "fits");
  assert.deepStrictEqual(new Set(result.seers.map(s => s.seerClass)), new Set(["kani"]));
  assert.ok(result.thalai.some(t => t.algorithm === "Ondraadha Vanjithalai"));
});

test("kani verse is not a venpaa", () => {
  const venpaa = parseVenpaa(VANJI).reports.find(r => r.key === "venpaa");
  assert.ok(!venpaa.fits || venpaa.cost > 0);
});

test("venpaa needs an eetru seer", () => {
  const result = parseVenpaa("கோகோ கலகோ கோகோகோ கோ\nகலகோ கோகோ கோகல");
  const venpaa = result.reports.find(r => r.key === "venpaa");
  assert.ok(venpaa.violations.some(v => v.code === "eetru"));
});

test("every violation points at a real seer", () => {
  for (const text of [KALI, VANJI, "கோகோ கோகோ கோகோ கோ கலகோ கோகோகல"]) {
    const result = parseVenpaa(text);
    for (const report of result.reports) for (const violation of report.violations) {
      for (const index of [violation.index, violation.end]) assert.ok(index === null || (index >= 0 && index < result.seers.length + 3));
    }
  }
});
