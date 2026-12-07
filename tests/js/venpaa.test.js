import assert from "node:assert/strict";
import test from "node:test";

import { parseVenpaa } from "../../yaappu/static/engine/venpaa.js";

const KURAL_1 = "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு";
const KURAL_391 = "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக";
const KURALS = new Map([
  [1, [KURAL_1, ["புளிமா", "புளிமா", "புளிமாங்காய்", "தேமா", "புளிமா", "புளிமா", "மலர்"]]],
  [2, ["கற்றதனால் ஆய பயனென்கொல் வாலறிவன் நற்றாள் தொழாஅர் எனின்", ["கூவிளங்காய்", "தேமா", "புளிமாங்காய்", "கூவிளங்காய்", "தேமா", "புளிமா", "மலர்"]]],
  [3, ["மலர்மிசை ஏகினான் மாணடி சேர்ந்தார் நிலமிசை நீடுவாழ் வார்", ["கருவிளம்", "கூவிளம்", "கூவிளம்", "தேமா", "கருவிளம்", "கூவிளம்", "நாள்"]]],
  [5, ["இருள்சேர் இருவினையும் சேரா இறைவன் பொருள்சேர் புகழ்புரிந்தார் மாட்டு", ["புளிமா", "கருவிளங்காய்", "தேமா", "புளிமா", "புளிமா", "கருவிளங்காய்", "நாள்"]]],
  [391, [KURAL_391, ["தேமா", "கருவிளம்", "கூவிளம்", "கூவிளம்", "தேமா", "புளிமா", "மலர்"]]],
]);

for (const [number, [text, expected]] of KURALS) test(`kural ${number} scans as venpaa`, () => {
  const result = parseVenpaa(text);
  assert.deepStrictEqual(result.seers.map(s => s.name), expected);
  assert.equal(result.paa.meter, "venpaa");
  assert.equal(result.paa.status, "fits");
  assert.equal(result.violations.filter(v => v.severity === "error").length, 0);
  assert.deepStrictEqual(result.adis.map(a => a.seers.length), [4, 3]);
  assert.ok(result.thalai.every(link => link.satisfied));
});

test("kural 4 straddles word gaps", () => {
  const result = parseVenpaa("வேண்டுதல் வேண்டாமை இலானடி சேர்ந்தார்க்கு யாண்டும் இடும்பை இல");
  assert.equal(result.paa.status, "fits");
  assert.deepStrictEqual(result.seers.map(s => s.glyphs).slice(0, 2), ["வேண்டுதல்வேண்", "டாமை"]);
});

test("thirukkural 1 notation", () => {
  assert.deepStrictEqual(parseVenpaa(KURAL_1).notation.split("\n"), ["அக|ர முத|ல எழுத்|தெல்|லாம் ஆ|தி", "பக|வன் முதற்|றே உலகு"]);
});

test("thirukkural 391", () => {
  const result = parseVenpaa(KURAL_391);
  assert.deepStrictEqual(result.seers.map(s => s.glyphs), ["கற்க", "கசடறக்", "கற்பவை", "கற்றபின்", "நிற்க", "அதற்குத்", "தக"]);
  assert.equal(result.seers[0].notation, "கற்|க");
  assert.equal(result.seers[1].name, "கருவிளம்");
  assert.equal(result.seers.at(-1).name, "மலர்");
  assert.ok(result.adis.at(-1).eetradi);
  assert.deepStrictEqual(result.adis.map(a => a.name), ["அளவடி", "சிந்தடி"]);
  assert.equal(result.poem, "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக");
  assert.ok(!result.poem.includes("|"));
  assert.equal(result.notation.split("\n")[0].replaceAll("|", ""), "கற்க கசடறக் கற்பவை கற்றபின்");
  assert.ok(result.thalai.some(t => t.algorithm === "Iyarseer Vendhalai"));
  assert.ok(result.maathirai.length);
});

test("unspaced text still scans", () => {
  for (const text of [KURAL_1, KURAL_391]) {
    const result = parseVenpaa(text.replaceAll(" ", ""));
    assert.equal(result.mode, "continuous");
    assert.equal(result.paa.status, "fits");
    assert.deepStrictEqual(result.adis.map(a => a.seers.length), [4, 3]);
  }
});

test("ignore gaps equals unspaced", () => {
  const tight = parseVenpaa(KURAL_391.replaceAll(" ", ""));
  const ignored = parseVenpaa(KURAL_391, { ignoreGaps: true });
  assert.deepStrictEqual(tight.seers.map(s => s.name), ignored.seers.map(s => s.name));
  assert.equal(ignored.mode, "continuous");
});

test("spaced mode is reported", () => assert.equal(parseVenpaa(KURAL_391).mode, "spaced"));

test("newlines become adi when given", () => {
  const result = parseVenpaa(KURAL_391.replace(" நிற்க", "\nநிற்க"));
  assert.ok(result.lineHints);
  assert.deepStrictEqual(result.adis.map(a => a.seers.length), [4, 3]);
  assert.equal(result.paa.status, "fits");
});

test("wrong line breaks are reported not hidden", () => {
  const result = parseVenpaa("கற்க கசடறக் கற்பவை கற்றபின் நிற்க\nஅதற்குத் தக");
  assert.notEqual(result.paa.status, "fits");
  assert.ok(result.violations.some(v => v.code === "adi-count"));
  assert.equal(result.reports.find(r => r.key === "venpaa").errors, 2);
});

test("a broken thalai is a violation", () => {
  const result = parseVenpaa("கற்க கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக");
  const venpaa = result.reports.find(r => r.key === "venpaa");
  assert.ok(!venpaa.fits);
  assert.ok(venpaa.violations.some(v => v.code === "thalai"));
});

test("prose is not blessed as verse", () => {
  const result = parseVenpaa("இது ஒரு தவறான வெண்பா அல்ல கொஞ்சம் சோதனை மட்டுமே இல்லை");
  assert.notEqual(result.paa.status, "fits");
  assert.ok(result.violations.length);
});

test("every paa gets a report", () => {
  const result = parseVenpaa(KURAL_391);
  assert.deepStrictEqual(new Set(result.reports.map(r => r.key)), new Set(["venpaa", "kalipaa", "vanjipaa", "asiriyappaa"]));
  assert.equal(result.reports[0].key, "venpaa");
  assert.ok(result.reports[0].fits);
});

test("fragment is labelled as fragment", () => {
  const result = parseVenpaa("கற்க கசடறக்");
  assert.equal(result.paa.status, "fragment");
  assert.deepStrictEqual(result.seers.map(s => s.name), ["தேமா", "கருவிளம்"]);
});

test("aasiriyathalai text reads as asiriyappaa", () => {
  const result = parseVenpaa("யாயும் யாயும் யாரா கியரோ\nஎந்தையும் நுந்தையும் எம்முறைக் கேளிர்\nயானும் நீயும் எவ்வழி யறிதும்\nசெம்புலப் பெயனீர் போல\nஅன்புடை நெஞ்சம் தாம்கலந் தனவே");
  assert.equal(result.paa.meter, "asiriyappaa");
  assert.equal(result.paa.status, "fits");
  assert.deepStrictEqual(result.adis.map(a => a.seers.length), [4, 4, 4, 3, 4]);
});

test("empty input", () => {
  const result = parseVenpaa("  \n ");
  assert.equal(result.paa.status, "empty");
  assert.deepStrictEqual(result.seers, []);
});

test("equal weight streams match", () => {
  const left = parseVenpaa("கபசட");
  const right = parseVenpaa("அகரம");
  assert.deepStrictEqual(left.asais.map(a => a.bit), right.asais.map(a => a.bit));
  assert.deepStrictEqual(left.seers.map(s => s.name), right.seers.map(s => s.name));
  assert.deepStrictEqual(left.tokens.map(t => t.kind), Array(4).fill("kural"));
  assert.deepStrictEqual(right.tokens.map(t => t.kind), Array(4).fill("kural"));
});

test("all ner stream has only ner asai and prefers kaai", () => {
  const result = parseVenpaa("ஆ".repeat(14));
  assert.ok(result.seers.every(s => new Set(s.bits).size === 1 && s.bits[0] === 1));
  assert.ok(result.seers.some(s => s.seerClass === "kaai"));
});

test("parse result fields", () => {
  const payload = parseVenpaa(KURAL_1).toDict();
  for (const key of ["tokens", "asais", "seers", "thalai", "adis", "violations", "notation", "poem", "maathirai", "thodai", "reports", "mode", "line_hints", "kutriyal"]) assert.ok(key in payload);
  assert.equal(payload.tokens[0].word, 0);
  assert.ok(payload.kutriyal.length);
});

for (const number of [1, 2, 3, 391]) test(`continuous text recovers kural ${number}`, () => {
  const [text] = KURALS.get(number);
  const tight = parseVenpaa(text.split(/\s+/).join(""));
  const spaced = parseVenpaa(text);
  assert.equal(tight.mode, "continuous");
  assert.deepStrictEqual(tight.seers.map(s => s.glyphs), spaced.seers.map(s => s.glyphs));
  assert.equal(tight.paa.status, "fits");
});

test("continuous scan is deterministic", () => {
  const tight = KURALS.get(5)[0].split(/\s+/).join("");
  const first = parseVenpaa(tight).seers.map(s => s.glyphs);
  for (let i = 0; i < 5; i += 1) assert.deepStrictEqual(parseVenpaa(tight).seers.map(s => s.glyphs), first);
});
