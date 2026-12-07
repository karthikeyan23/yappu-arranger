// @ts-check

import { Maathirai } from "./models.js";
import { AYTHAM, VALLINAM } from "./tokenize.js";

export const CLOCK = Object.freeze({
  "uyir-kural": 1.0,
  "uyirmei-kural": 1.0,
  "uyir-nedil": 2.0,
  "uyirmei-nedil": 2.0,
  mei: 0.5,
  aytham: 0.5,
  kutriyalukaram: 0.5,
  kutriyaligaram: 0.5,
  "aayutha-kurukkam": 0.25,
  "makara-kurukkam": 0.25,
});

export const TAMIL = Object.freeze({
  "uyir-kural": "உயிர்க் குறில்",
  "uyirmei-kural": "உயிர்மெய்க் குறில்",
  "uyir-nedil": "உயிர் நெடில்",
  "uyirmei-nedil": "உயிர்மெய் நெடில்",
  mei: "மெய்",
  aytham: "ஆய்தம்",
  kutriyalukaram: "குற்றியலுகரம்",
  kutriyaligaram: "குற்றியலிகரம்",
  "aayutha-kurukkam": "ஆய்தக்குறுக்கம்",
  "makara-kurukkam": "மகரக்குறுக்கம்",
});

export const VOWEL_FAMILY = Object.freeze({
  அ: "அ", ஆ: "அ", இ: "இ", ஈ: "இ", உ: "உ", ஊ: "உ",
  எ: "எ", ஏ: "எ", ஐ: "ஐ", ஒ: "ஒ", ஓ: "ஒ", ஔ: "ஔ",
});

export function vowelFamily(token) {
  return token.vowel ? VOWEL_FAMILY[token.vowel] ?? null : null;
}

export function isIndependentUyir(token) {
  return token.vocalized && token.consonant === null;
}

export function isAlabedhaiPair(first, next) {
  if (!next.vocalized || next.consonant !== null) return false;
  if (vowelFamily(first) === null || vowelFamily(first) !== vowelFamily(next)) return false;
  return first.kind === "nedil" || first.consonant === null;
}

function classOf(token, tokens, kutriyal) {
  const prev = token.index > 0 ? tokens[token.index - 1] : null;
  const next = token.index + 1 < tokens.length ? tokens[token.index + 1] : null;
  if (token.glyph === AYTHAM) {
    if (prev && next && (prev.vocalized || next.vocalized)) return "aayutha-kurukkam";
    return "aytham";
  }
  if (token.kind === "otru") {
    if (token.consonant === "ம" && prev && prev.kind === "otru") return "makara-kurukkam";
    return "mei";
  }
  if (kutriyal.has(token.index)) return "kutriyalukaram";
  if (token.kind === "kural" && token.vowel === "இ" && VALLINAM.has(token.consonant) && next && next.consonant === "ய") {
    return "kutriyaligaram";
  }
  if (token.kind === "kural") return token.consonant === null ? "uyir-kural" : "uyirmei-kural";
  if (token.kind === "nedil") return token.consonant === null ? "uyir-nedil" : "uyirmei-nedil";
  return "mei";
}

export function classifyMaathirai(tokens, kutriyalIndices = null) {
  const marked = new Set(kutriyalIndices || []);
  return tokens.map(token => {
    const cls = classOf(token, tokens, marked);
    const prev = token.index > 0 ? tokens[token.index - 1] : null;
    const elongation = Boolean(prev && prev.word === token.word && prev.kind === "nedil" && isAlabedhaiPair(prev, token));
    return new Maathirai({
      tokenIndex: token.index,
      glyph: token.glyph,
      cls,
      tamil: TAMIL[cls],
      clock: CLOCK[cls],
      alabedhai: elongation,
    });
  });
}
