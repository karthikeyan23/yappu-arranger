// @ts-check

import { Token } from "./models.js";

export const UYIR_KURAL = Object.freeze({ அ: "அ", இ: "இ", உ: "உ", எ: "எ", ஒ: "ஒ" });
export const UYIR_NEDIL = Object.freeze({ ஆ: "ஆ", ஈ: "ஈ", ஊ: "ஊ", ஏ: "ஏ", ஐ: "ஐ", ஓ: "ஓ", ஔ: "ஔ" });
export const UYIR = Object.freeze({ ...UYIR_KURAL, ...UYIR_NEDIL });
export const SIGN_KURAL = Object.freeze({ "ி": "இ", "ு": "உ", "ெ": "எ", "ொ": "ஒ" });
export const SIGN_NEDIL = Object.freeze({ "ா": "ஆ", "ீ": "ஈ", "ூ": "ஊ", "ே": "ஏ", "ை": "ஐ", "ோ": "ஓ", "ௌ": "ஔ", "ௗ": "ஔ" });
export const ALL_SIGNS = Object.freeze({ ...SIGN_KURAL, ...SIGN_NEDIL });
export const MEI = new Set([..."கஙசஞடணதநபமயரலவழளறனஜஶஷஸஹ"]);
export const VALLINAM = new Set([..."கசடதபற"]);
export const PULLI = "்";
export const AYTHAM = "ஃ";
export const ANUSVARA = "ஂ";

export function isCombining(char) {
  return /\p{M}/u.test(char);
}

export function graphemeClusters(text) {
  const clusters = [];
  let current = "";
  for (const char of text.normalize("NFC")) {
    if (!current) current = char;
    else if (isCombining(char)) current += char;
    else {
      clusters.push(current);
      current = char;
    }
  }
  if (current) clusters.push(current);
  return clusters;
}

function classifyCluster(cluster) {
  if (cluster === AYTHAM || cluster === ANUSVARA) {
    return { kind: "otru", vowel: null, consonant: null };
  }
  if (Object.hasOwn(UYIR_KURAL, cluster)) {
    return { kind: "kural", vowel: UYIR_KURAL[cluster], consonant: null };
  }
  if (Object.hasOwn(UYIR_NEDIL, cluster)) {
    return { kind: "nedil", vowel: UYIR_NEDIL[cluster], consonant: null };
  }

  const [base, ...marks] = cluster;
  if (!MEI.has(base)) return null;
  let vowel = "அ";
  let kind = "kural";
  let hasSign = false;
  let hasPulli = false;
  for (const mark of marks) {
    if (mark === PULLI) hasPulli = true;
    else if (Object.hasOwn(SIGN_KURAL, mark)) {
      vowel = SIGN_KURAL[mark];
      kind = "kural";
      hasSign = true;
    } else if (Object.hasOwn(SIGN_NEDIL, mark)) {
      vowel = SIGN_NEDIL[mark];
      kind = "nedil";
      hasSign = true;
    }
  }
  if (hasPulli && !hasSign) return { kind: "otru", vowel: null, consonant: base };
  return { kind, vowel, consonant: base };
}

export function tokenize(text) {
  const tokens = [];
  let word = 0;
  let line = 0;
  let gap = false;
  for (const cluster of graphemeClusters(text)) {
    if (/^\s+$/u.test(cluster)) {
      gap = true;
      if (cluster.includes("\n")) line += 1;
      continue;
    }
    if ([...cluster].length === 1 && !/\p{L}/u.test(cluster) && cluster !== AYTHAM && cluster !== ANUSVARA) {
      if (!MEI.has(cluster) && !Object.hasOwn(UYIR, cluster)) {
        gap = true;
        continue;
      }
    }
    const classified = classifyCluster(cluster);
    if (!classified) {
      gap = true;
      continue;
    }
    if (gap && tokens.length) word += 1;
    gap = false;
    tokens.push(new Token({
      glyph: cluster,
      kind: classified.kind,
      index: tokens.length,
      vowel: classified.vowel,
      consonant: classified.consonant,
      word,
      line,
    }));
  }
  return tokens;
}

export function kindsOf(text) {
  return tokenize(text).map(t => t.kind);
}
