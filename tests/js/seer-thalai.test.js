import assert from "node:assert/strict";
import test from "node:test";

import { parseAsais } from "../../yaappu/static/engine/asai.js";
import { Asai, Seer, Token } from "../../yaappu/static/engine/models.js";
import { EETRU_SEER, IYARSEER, VENSEER, adiClass, classifySeer, isEetruShape } from "../../yaappu/static/engine/seer.js";
import { THALAI_KAAI, THALAI_MAA, classifyLink } from "../../yaappu/static/engine/thalai.js";
import { tokenize } from "../../yaappu/static/engine/tokenize.js";
import { parseVenpaa } from "../../yaappu/static/engine/venpaa.js";

const KURAL_1 = "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு";
const makeAsais = bits => bits.map((bit, i) => new Asai({ tokens: [new Token({ glyph: String(bit), kind: bit ? "nedil" : "kural", index: i })], kind: bit ? "ner" : "nirai" }));
const makeSeer = (bits, seerClass, name) => new Seer({ asais: makeAsais(bits), name, seerClass });

test("iyarseer mnemonics", () => {
  assert.deepStrictEqual(IYARSEER.get("1,1"), ["தேமா", "maa"]);
  assert.deepStrictEqual(IYARSEER.get("0,1"), ["புளிமா", "maa"]);
  assert.deepStrictEqual(IYARSEER.get("1,0"), ["கூவிளம்", "vila"]);
  assert.deepStrictEqual(IYARSEER.get("0,0"), ["கருவிளம்", "vila"]);
  assert.equal(classifySeer(makeAsais([1, 1])).name, "தேமா");
  assert.equal(classifySeer(makeAsais([0, 1])).seerClass, "maa");
});

test("venseer kaai and kani", () => {
  assert.equal(VENSEER.get("1,1,1")[0], "தேமாங்காய்");
  assert.deepStrictEqual(VENSEER.get("0,1,1"), ["புளிமாங்காய்", "kaai"]);
  assert.equal(VENSEER.get("1,0,1")[1], "kaai");
  assert.equal(VENSEER.get("0,0,1")[1], "kaai");
  assert.deepStrictEqual(VENSEER.get("1,1,0"), ["தேமாங்கனி", "kani"]);
  assert.equal(VENSEER.get("0,0,0")[1], "kani");
  assert.equal(classifySeer(makeAsais([0, 1, 1])).name, "புளிமாங்காய்");
});

test("eetru shapes", () => {
  assert.equal(EETRU_SEER.get("1")[0], "நாள்");
  assert.equal(EETRU_SEER.get("0")[0], "மலர்");
  assert.equal(EETRU_SEER.get("1,1")[0], "காசு");
  assert.equal(EETRU_SEER.get("0,1")[0], "பிறப்பு");
  assert.ok(isEetruShape([0]));
  assert.equal(classifySeer(makeAsais([0]), { eetru: true }).name, "மலர்");
  assert.equal(classifySeer(makeAsais([1, 1]), { eetru: true }).name, "காசு");
});

test("vaaippaadu examples", () => {
  const expected = new Map(Object.entries({ அம்மா: "தேமா", கடலை: "புளிமா", குருவி: "புளிமா", கிளிகள்: "புளிமா", பலகணி: "கருவிளம்", தாமரை: "கூவிளம்", புத்தகம்: "கூவிளம்", வீடுகள்: "கூவிளம்", பூமாலை: "தேமாங்காய்", வாழைப்பழம்: "தேமாங்கனி" }));
  for (const [word, name] of expected) assert.equal(classifySeer(parseAsais(tokenize(word))).name, name, word);
});

test("seven thalai practice pairs", () => {
  const expected = new Map(Object.entries({
    "அம்மா பூனை": "நேரொன்றாசிரியத்தளை",
    "பலகணி கடலை": "நிரையொன்றாசிரியத்தளை",
    "அம்மா மரகதம்": "இயற்சீர் வெண்டளை",
    "பூமாலை பூனை": "வெண்சீர் வெண்டளை",
    "பூமாலை மரகதம்": "கலித்தளை",
    "வாழைப்பழம் மரகதம்": "ஒன்றிய வஞ்சித்தளை",
    "வாழைப்பழம் பூனை": "ஒன்றாத வஞ்சித்தளை",
  }));
  for (const [pair, label] of expected) assert.equal(parseVenpaa(pair).thalai[0].label, label, pair);
});

test("all seven thalai labels", () => {
  const maa = makeSeer([1, 1], "maa", "தேமா");
  const vila = makeSeer([1, 0], "vila", "கூவிளம்");
  const kaai = makeSeer([1, 1, 1], "kaai", "தேமாங்காய்");
  const kani = makeSeer([1, 1, 0], "kani", "தேமாங்கனி");
  const startsNer = makeSeer([1, 1], "maa", "தேமா");
  const startsNirai = makeSeer([0, 1], "maa", "புளிமா");
  const cases = [
    [maa, startsNirai, "Iyarseer Vendhalai", "இயற்சீர் வெண்டளை", true],
    [maa, startsNer, "Neronraasiriya", "நேரொன்றாசிரியத்தளை", false],
    [vila, startsNer, "Iyarseer Vendhalai", "இயற்சீர் வெண்டளை", true],
    [vila, startsNirai, "Niraiyonraasiriya", "நிரையொன்றாசிரியத்தளை", false],
    [kaai, startsNer, "Venseer Vendhalai", "வெண்சீர் வெண்டளை", true],
    [kaai, startsNirai, "Kalidhalai", "கலித்தளை", false],
    [kani, startsNirai, "Ondriya Vanjithalai", "ஒன்றிய வஞ்சித்தளை", false],
    [kani, startsNer, "Ondraadha Vanjithalai", "ஒன்றாத வஞ்சித்தளை", false],
  ];
  for (const [prev, next, algorithm, label, venpaa] of cases) {
    const link = classifyLink(prev, next);
    assert.equal(link.algorithm, algorithm);
    assert.equal(link.label, label);
    assert.equal(link.satisfied, true);
    assert.equal(link.meter === "venpaa", venpaa);
  }
});

test("kural compiles as venpaa", () => {
  const result = parseVenpaa("கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக");
  assert.equal(result.paa.meter, "venpaa");
  assert.equal(result.paa.tamil, "வெண்பா");
  assert.equal(result.paa.osai, "செப்பலோசை");
  assert.equal(result.paa.fits, true);
  assert.deepStrictEqual(Object.keys(result.paa.counts), ["venpaa"]);
});

test("adi class names", () => {
  assert.deepStrictEqual([2, 3, 4, 5, 6, 7].map(adiClass), ["குறளடி", "சிந்தடி", "அளவடி", "நெடிலடி", "கழிநெடிலடி", "கழிநெடிலடி"]);
});

test("maa mun nirai on pulima pair", () => {
  const result = parseVenpaa(KURAL_1);
  assert.equal(result.seers[0].seerClass, "maa");
  assert.ok(result.thalai.some(t => t.rule === THALAI_MAA && t.satisfied));
});

test("kaai mun ner", () => {
  const result = parseVenpaa(KURAL_1);
  assert.ok(result.seers.some(s => s.name === "புளிமாங்காய்"));
  assert.ok(result.thalai.some(t => t.rule === THALAI_KAAI && t.satisfied));
});

test("prefers maa over vila", () => {
  const result = parseVenpaa("அகர");
  assert.equal(result.seers[0].name, "புளிமா");
  assert.equal(result.seers[0].seerClass, "maa");
});

test("tokenizer is used by scan", () => {
  assert.ok(tokenize("ஆஆஆ").length);
});
