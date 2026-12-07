import assert from "node:assert/strict";
import test from "node:test";

import { parseAsais } from "../../yaappu/static/engine/asai.js";
import { classifySeer } from "../../yaappu/static/engine/seer.js";
import { PATTERNS, ethukaiKey, findThodai, monaiKey } from "../../yaappu/static/engine/thodai.js";
import { tokenize } from "../../yaappu/static/engine/tokenize.js";
import { parseVenpaa } from "../../yaappu/static/engine/venpaa.js";

const KURAL_391 = "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக";
const KURAL_3 = "மலர்மிசை ஏகினான் மாணடி சேர்ந்தார்\nநிலமிசை நீடுவாழ் வார்";
const seer = word => classifySeer(parseAsais(tokenize(word)));
const hits = (text, kind) => parseVenpaa(text).thodai.filter(h => h.kind === kind);
const sameIndices = (a, b) => a.length === b.length && a.every((n, i) => n === b[i]);

test("kural 391 monai and ethukai", () => {
  const result = parseVenpaa(KURAL_391);
  const monai = result.thodai.find(h => h.kind === "monai" && h.value === "க");
  assert.deepStrictEqual(monai.seerIndices, [0, 1, 2, 3]);
  assert.equal(monai.pattern, "முற்று");
  const ethukai = result.thodai.find(h => h.kind === "ethukai" && h.value === "ற");
  const adi = result.thodai.find(h => h.kind === "adi-ethukai" && h.value === "ற");
  assert.deepStrictEqual(ethukai.seerIndices, [0, 2, 3]);
  assert.deepStrictEqual(adi.seerIndices, [0, 4]);
  assert.ok(findThodai(result.seers, result.adis).length);
});

test("mei does not ethukai with uyirmei", () => {
  assert.notEqual(ethukaiKey(seer("கற்க")), ethukaiKey(seer("கறுக்க")));
  assert.equal(ethukaiKey(seer("கற்க")), ethukaiKey(seer("பற்ற")));
});

test("ethukai needs matching first letter length", () => {
  assert.notEqual(ethukaiKey(seer("கற்க")), ethukaiKey(seer("காற்று")));
});

test("monai counts ina ezhuthu as equal", () => {
  assert.equal(monaiKey(seer("அகர")), monaiKey(seer("ஆதி")));
  assert.equal(monaiKey(seer("அகர")), monaiKey(seer("ஐயம்")));
  assert.equal(monaiKey(seer("மலர்")), monaiKey(seer("வாழ்")));
  assert.equal(monaiKey(seer("சேர்ந்")), monaiKey(seer("தாள்")));
  assert.equal(monaiKey(seer("நிலம்")), monaiKey(seer("ஞாலம்")));
  assert.notEqual(monaiKey(seer("இல")), monaiKey(seer("உல")));
  assert.notEqual(monaiKey(seer("கல")), monaiKey(seer("பல")));
});

test("kural 3 monai patterns and adi ethukai", () => {
  const result = parseVenpaa(KURAL_3);
  const first = result.thodai.find(h => h.kind === "monai" && sameIndices(h.seerIndices, [0, 2]));
  assert.equal(first.value, "ம");
  assert.equal(first.pattern, "பொழிப்பு");
  const second = result.thodai.find(h => h.kind === "monai" && sameIndices(h.seerIndices, [4, 5]));
  assert.equal(second.pattern, "இணை");
  assert.ok(result.thodai.some(h => h.kind === "adi-ethukai" && h.value === "ல" && sameIndices(h.seerIndices, [0, 4])));
  assert.ok(!result.thodai.some(h => h.kind === "adi-monai"));
});

test("pattern names", () => {
  assert.equal(PATTERNS.get("0,1"), "இணை");
  assert.equal(PATTERNS.get("0,2"), "பொழிப்பு");
  assert.equal(PATTERNS.get("0,3"), "ஒரூஉ");
  assert.equal(PATTERNS.get("0,1,2,3"), "முற்று");
});

test("asai templates on kural 391", () => {
  const templates = Object.fromEntries(parseVenpaa(KURAL_391).asais.map(a => [a.glyphs, a.template]));
  assert.equal(templates["கற்"], "தனிக்குறில் ஒற்று");
  assert.equal(templates["க"], "தனிக்குறில்");
  assert.equal(templates["பவை"], "குறில்+நெடில்");
});

test("ethukai inside adi gets a pattern name", () => {
  assert.equal(parseVenpaa(KURAL_391).thodai.find(h => h.kind === "ethukai").pattern, "மேற்கதுவாய்");
});

test("alabedai thodai needs two seers in one adi", () => {
  const found = hits("ஓஒதல் தொழாஅர் கெடாஅ\nவேண்டும் உலகு", "alabedai");
  assert.equal(found.length, 1);
  assert.deepStrictEqual(found[0].seerIndices, [0, 1, 2]);
  assert.equal(found[0].pattern, "கூழை");
  assert.equal(hits("தொழாஅர் வேண்டும்\nமாலை உலகு", "alabedai").length, 0);
});

test("anthaadhi names the level that repeats", () => {
  const [asai] = hits("மாலை வருமே\nமேகம் தருமே", "anthaadhi");
  assert.deepStrictEqual([asai.value, asai.seerIndices, asai.pattern], ["மே", [1, 2], "அசை"]);
  const [seerLevel] = hits("மாலை வருமே\nவருமே மேகம்", "anthaadhi");
  assert.deepStrictEqual([seerLevel.value, seerLevel.pattern], ["வருமே", "சீர்"]);
  assert.equal(hits(KURAL_391, "anthaadhi").length, 0);
});

test("irattai is one word filling the adi", () => {
  const [hit] = hits("ஒக்குமே ஒக்குமே ஒக்குமே ஒக்குமே\nமேகம் வருமே", "irattai");
  assert.equal(hit.value, "ஒக்குமே");
  assert.deepStrictEqual(hit.seerIndices, [0, 1, 2, 3]);
});

test("senthodai marks an adi without inner thodai", () => {
  assert.deepStrictEqual(hits(KURAL_391, "senthodai").map(h => h.seerIndices), [[4, 5, 6]]);
});
