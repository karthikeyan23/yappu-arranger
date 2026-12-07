// @ts-check

import { isAlabedhaiPair } from "./maathirai.js";
import { ThodaiHit } from "./models.js";

const VOWEL_FAMILY = Object.freeze({
  அ: "அ", ஆ: "அ", ஐ: "அ", ஔ: "அ",
  இ: "இ", ஈ: "இ", எ: "இ", ஏ: "இ",
  உ: "உ", ஊ: "உ", ஒ: "உ", ஓ: "உ",
});
const CONSONANT_FAMILY = Object.freeze({ வ: "ம", த: "ச", ஞ: "ந" });
export const PATTERNS = new Map([
  ["0,1", "இணை"],
  ["0,2", "பொழிப்பு"],
  ["0,3", "ஒரூஉ"],
  ["0,1,2", "கூழை"],
  ["0,2,3", "மேற்கதுவாய்"],
  ["0,1,3", "கீழ்க்கதுவாய்"],
  ["0,1,2,3", "முற்று"],
]);

const letters = seer => seer.asais.flatMap(a => a.tokens);
const head = seer => letters(seer)[0] ?? null;
const second = seer => letters(seer)[1] ?? null;

export function firstLetter(seer) {
  const token = head(seer);
  if (!token || token.kind === "otru") return null;
  return token.consonant || token.vowel;
}

export function monaiKey(seer) {
  const letter = firstLetter(seer);
  if (letter === null) return null;
  const first = head(seer);
  if (first && first.consonant === null) return "v:" + (VOWEL_FAMILY[letter] ?? letter);
  return "c:" + (CONSONANT_FAMILY[letter] ?? letter);
}

export function letterId(token) {
  if (token.kind === "otru") return "mei:" + (token.consonant || token.glyph);
  if (token.consonant) return `${token.consonant}:${token.vowel || ""}`;
  return "uyir:" + (token.vowel || token.glyph);
}

export function displayLetter(token) {
  return token.kind === "otru" ? token.consonant || token.glyph : token.glyph;
}

export function secondLetter(seer) {
  const token = second(seer);
  return token ? displayLetter(token) : null;
}

export function ethukaiKey(seer) {
  const first = head(seer);
  const next = second(seer);
  if (!first || !next || first.kind === "otru") return null;
  const length = first.kind === "nedil" ? "nedil" : "kural";
  return `${letterId(next)}|${length}`;
}

function buckets(items) {
  const byKey = new Map();
  const shown = new Map();
  for (const [index, key, text] of items) {
    if (!byKey.has(key)) byKey.set(key, []);
    byKey.get(key).push(index);
    if (!shown.has(key)) shown.set(key, text);
  }
  const out = [];
  for (const [key, indices] of byKey) {
    if (indices.length >= 2) out.push([shown.get(key), indices]);
  }
  return out;
}

export function hasAlabedai(seer) {
  if (seer.asais.some(a => a.alabedhai)) return true;
  const tokens = letters(seer);
  return tokens.slice(1).some((b, i) => tokens[i].word === b.word && isAlabedhaiPair(tokens[i], b));
}

function pattern(indices, firstIndex) {
  const relative = indices.map(i => i - firstIndex);
  return relative.length && relative[0] === 0 ? PATTERNS.get(relative.join(",")) || "" : "";
}

function anthaadhi(prev, next) {
  if (prev.glyphs && prev.glyphs === next.glyphs) return ["சீர்", next.glyphs];
  if (prev.asais.length && next.asais.length && prev.asais[prev.asais.length - 1].glyphs === next.asais[0].glyphs) return ["அசை", next.asais[0].glyphs];
  const last = letters(prev);
  const first = letters(next);
  if (last.length && first.length && letterId(last[last.length - 1]) === letterId(first[0])) return ["எழுத்து", displayLetter(first[0])];
  return null;
}

export function findThodai(seers, adis = null) {
  const hits = [];
  const hitsInside = [];
  const groups = [];
  let offset = 0;
  if (adis) {
    for (const adi of adis) {
      groups.push(adi.seers.map((seer, i) => [offset + i, seer]));
      offset += adi.seers.length;
    }
  } else groups.push(seers.map((seer, i) => [i, seer]));

  for (const group of groups) {
    const firstIndex = group.length ? group[0][0] : 0;
    const before = hits.length;
    const monai = [];
    for (const [i, seer] of group) {
      const key = monaiKey(seer);
      if (key) monai.push([i, key, firstLetter(seer) || ""]);
    }
    for (const [text, indices] of buckets(monai)) hits.push(new ThodaiHit({ kind: "monai", tamil: "மோனை", value: text, seerIndices: indices, pattern: pattern(indices, firstIndex) }));

    const ethukai = [];
    for (const [i, seer] of group) {
      const key = ethukaiKey(seer);
      const shown = secondLetter(seer);
      if (key && shown) ethukai.push([i, key, shown]);
    }
    for (const [text, indices] of buckets(ethukai)) hits.push(new ThodaiHit({ kind: "ethukai", tamil: "எதுகை", value: text, seerIndices: indices, pattern: pattern(indices, firstIndex) }));

    const alabedai = group.filter(([, seer]) => hasAlabedai(seer)).map(([i]) => i);
    if (alabedai.length >= 2) {
      const shown = group.filter(([i]) => alabedai.includes(i)).map(([, seer]) => seer.glyphs).join(" ");
      hits.push(new ThodaiHit({ kind: "alabedai", tamil: "அளபெடை", value: shown, seerIndices: alabedai, pattern: pattern(alabedai, firstIndex) }));
    }
    const words = new Set(group.map(([, seer]) => seer.glyphs));
    if (group.length >= 2 && words.size === 1) hits.push(new ThodaiHit({ kind: "irattai", tamil: "இரட்டை", value: group[0][1].glyphs, seerIndices: group.map(([i]) => i) }));
    hitsInside.push(hits.length - before);
  }

  if (adis) {
    offset = 0;
    adis.forEach((adi, i) => {
      if (adi.seers.length && hitsInside[i] === 0) {
        const indices = Array.from({ length: adi.seers.length }, (_, j) => offset + j);
        hits.push(new ThodaiHit({ kind: "senthodai", tamil: "செந்தொடை", value: `அடி ${adi.index + 1}`, seerIndices: indices }));
      }
      offset += adi.seers.length;
    });
  }

  if (adis && adis.length >= 2) {
    let index = 0;
    for (let i = 0; i + 1 < adis.length; i += 1) {
      const adi = adis[i];
      const next = adis[i + 1];
      index += adi.seers.length;
      if (!adi.seers.length || !next.seers.length) continue;
      const found = anthaadhi(adi.seers[adi.seers.length - 1], next.seers[0]);
      if (found) hits.push(new ThodaiHit({ kind: "anthaadhi", tamil: "அந்தாதி", value: found[1], seerIndices: [index - 1, index], pattern: found[0] }));
    }

    const heads = [];
    const ends = [];
    let idx = 0;
    for (const adi of adis) {
      if (adi.seers.length) {
        heads.push([idx, adi.seers[0]]);
        ends.push([idx + adi.seers.length - 1, adi.seers[adi.seers.length - 1]]);
      }
      idx += adi.seers.length;
    }
    const monaiHeads = [];
    for (const [i, seer] of heads) {
      const key = monaiKey(seer);
      if (key) monaiHeads.push([i, key, firstLetter(seer) || ""]);
    }
    for (const [text, indices] of buckets(monaiHeads)) hits.push(new ThodaiHit({ kind: "adi-monai", tamil: "மோனை", value: text, seerIndices: indices }));
    const ethukaiHeads = [];
    for (const [i, seer] of heads) {
      const key = ethukaiKey(seer);
      const shown = secondLetter(seer);
      if (key && shown) ethukaiHeads.push([i, key, shown]);
    }
    for (const [text, indices] of buckets(ethukaiHeads)) hits.push(new ThodaiHit({ kind: "adi-ethukai", tamil: "எதுகை", value: text, seerIndices: indices }));
    const closing = [];
    for (const [i, seer] of ends) {
      const tokens = letters(seer);
      if (tokens.length) {
        const token = tokens[tokens.length - 1];
        closing.push([i, letterId(token), displayLetter(token)]);
      }
    }
    for (const [text, indices] of buckets(closing)) hits.push(new ThodaiHit({ kind: "iyaibu", tamil: "இயைபு", value: text, seerIndices: indices }));
  }
  return hits;
}
