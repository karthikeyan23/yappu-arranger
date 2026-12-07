// @ts-check

import { VALLINAM } from "./tokenize.js";
import { syllabify } from "./asai.js";

export function isKurilU(token) {
  return token.kind === "kural" && token.vowel === "உ";
}

export function isKutriyalShape(head, prev, wordLetters) {
  if (!isKurilU(head) || !VALLINAM.has(head.consonant) || prev === null) return false;
  if (prev.kind === "nedil" || prev.kind === "otru") return true;
  return wordLetters >= 3;
}

export function findCandidates(tokens) {
  return syllabify(tokens).filter(s => s.kutriyal).map(s => s.head.index);
}
