import assert from "node:assert/strict";
import test from "node:test";

import { parseAsais } from "../../yaappu/static/engine/asai.js";
import { Adi } from "../../yaappu/static/engine/models.js";
import { findPaavinam } from "../../yaappu/static/engine/paavinam.js";
import { classifySeer } from "../../yaappu/static/engine/seer.js";
import { tokenize } from "../../yaappu/static/engine/tokenize.js";
import { parseVenpaa } from "../../yaappu/static/engine/venpaa.js";

const KAMBAN = "தோள்கண்டார் தோளே கண்டார் தொடுகழல் கமலம் அன்ன\nதாள்கண்டார் தாளே கண்டார் தடக்கை கண்டாரும் அஃதே\nவாள்கண்ட கண்ணார் யாரே வடிவினை முடியக் கண்டார்\nஊழ்கண்ட சமயத் தன்னான் உருவுகண் டாரை ஒத்தார்";
const KURAL_391 = "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக";
const makeAdis = lines => lines.map((line, i) => new Adi({ seers: line.split(" ").map(word => classifySeer(parseAsais(tokenize(word)))), index: i }));
const names = lines => new Set(findPaavinam(makeAdis(lines), []).map(h => h.key));
const ENDS = ["வருமே", "தருமே", "மலரே", "கடலே", "அலையே"];
const shape = (...counts) => counts.map((count, i) => [...Array(count - 1).fill("மாலை"), ENDS[i]].join(" "));

test("Kamban is arusir asiriya viruttham", () => {
  const result = parseVenpaa(KAMBAN);
  assert.equal(result.paa.status, "inam");
  assert.equal(result.paa.paavinam, "அறுசீர்க் கழிநெடிலடி ஆசிரிய விருத்தம்");
  assert.equal(result.paa.meter, "asiriyappaa");
  assert.equal(result.paavinam.length, 1);
  assert.deepStrictEqual(result.paavinam[0].shape, [6, 6, 6, 6]);
  assert.equal(result.paavinam[0].family, "asiriyappaa");
  assert.equal(result.paavinam[0].toDict().kind, "விருத்தம்");
  assert.deepStrictEqual(result.adis.map(a => a.seers.length), [6, 6, 6, 6]);
  assert.equal(result.poem, KAMBAN);
  assert.deepStrictEqual(result.violations, []);
});

test("forced meter keeps the strict reading", () => {
  const result = parseVenpaa(KAMBAN, { meter: "venpaa" });
  assert.ok(["near", "none"].includes(result.paa.status));
  assert.equal(result.paa.paavinam, "");
  assert.ok(result.violations.length);
});

test("a fitting paa is not renamed", () => {
  const result = parseVenpaa(KURAL_391);
  assert.equal(result.paa.status, "fits");
  assert.equal(result.paa.paavinam, "");
  assert.deepStrictEqual(result.paavinam, []);
});

test("no lines means no paavinam", () => {
  assert.deepStrictEqual(parseVenpaa(KAMBAN.replaceAll("\n", " ")).paavinam, []);
});

test("shapes of the twelve", () => {
  const cases = [
    [[2, 2, 2, 2], "vanjithurai"], [[3, 3, 3, 3], "vanji-viruttham"],
    [[4, 4, 4, 4], "kaliviruttham"], [[5, 5, 5, 5], "kalithurai"],
    [[4, 4, 6], "kali-thaazhisai"], [[4, 4, 4], "asiriya-thaazhisai"],
    [[4, 2, 3, 4], "asiriya-thurai"], [[6, 6, 6, 6], "asiriya-viruttham"],
    [[4, 4, 3], "vendaazhisai"], [[4, 4, 4, 2, 2], "vendurai"],
  ];
  for (const [counts, expected] of cases) assert.deepStrictEqual(names(shape(...counts)), new Set([expected]));
});

test("veliviruttham needs one closing word on every line", () => {
  const lines = ["மாலை வருமே மேகம் கண்டாய்", "காலை வருமே காற்று கண்டாய்", "சோலை மலரே சூடும் கண்டாய்"];
  const vel = findPaavinam(makeAdis(lines), []).find(h => h.key === "veliviruttham");
  assert.ok(vel.note.endsWith("கண்டாய்"));
  lines[2] = "சோலை மலரே சூடும் மலரே";
  assert.ok(!names(lines).has("veliviruttham"));
});

test("kural shape is no paavinam", () => {
  assert.deepStrictEqual(names(KURAL_391.split("\n")), new Set());
});

test("asiriyappa keeps the poet's lines through kalithalai", () => {
  const text = "காட்சியின் தெளிந்தனம் ஆகலின் மாட்சியின்\nபெரியோரை வியத்தலும் இலமே\nசிறியோரை இகழ்தல் அதனினும் இலமே";
  const result = parseVenpaa(text, { meter: "asiriyappaa" });
  assert.deepStrictEqual(result.adis.map(a => a.seers.length), [4, 3, 4]);
  assert.equal(result.violations.filter(v => v.severity === "error").length, 0);
});
