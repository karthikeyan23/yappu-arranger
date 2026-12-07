// @ts-check

import { Asai } from "./models.js";
import { isKutriyalShape } from "./kutriyal.js";
import { isAlabedhaiPair } from "./maathirai.js";
import { VALLINAM } from "./tokenize.js";

export const NER = "ner";
export const NIRAI = "nirai";
export const LOOSE_SYLLABLES = 9;
export const COST_BREAK = 3;
export const COST_FULL_KUTRIYAL = 2;
export const INITIAL_CONSONANTS = new Set([..."கசதநபமவயஞஙஜஶஷஸஹ"]);
export const FINAL_MEI = new Set([..."ஞணநமனயரலவழள"]);

export function forcedBreak(prev, token) {
  if (!token.vocalized || token.consonant !== null) return false;
  return !(prev.kind === "nedil" && isAlabedhaiPair(prev, token));
}

export function boundaryPossible(prev, next) {
  if (next.consonant !== null && !INITIAL_CONSONANTS.has(next.consonant)) return false;
  if (prev.kind === "otru") {
    const consonant = prev.consonant;
    if (FINAL_MEI.has(consonant)) return true;
    if (VALLINAM.has(consonant)) return next.consonant === consonant;
    return false;
  }
  return true;
}

export class Syllable {
  constructor({ index, tokens, word, line, long, closed, lastInWord = false, loose = false, kutriyal = false, kutCertain = false, canEnd = false }) {
    this.index = index;
    this.tokens = tokens;
    this.word = word;
    this.line = line;
    this.long = long;
    this.closed = closed;
    this.lastInWord = lastInWord;
    this.loose = loose;
    this.kutriyal = kutriyal;
    this.kutCertain = kutCertain;
    this.canEnd = canEnd;
  }

  get head() {
    return this.tokens.find(t => t.vocalized);
  }

  get glyphs() {
    return this.tokens.map(t => t.glyph).join("");
  }
}

export class Edge {
  constructor(start, end, kind, cost = 0, absorbed = []) {
    this.start = start;
    this.end = end;
    this.kind = kind;
    this.cost = cost;
    this.absorbed = absorbed;
  }
}

export class Lattice {
  constructor({ syllables, edges = [], spaced = false, lines = 1 }) {
    this.syllables = syllables;
    this.edges = edges;
    this.spaced = spaced;
    this.lines = lines;
  }

  buildAsai(edge) {
    const tokens = [];
    for (const syllable of this.syllables.slice(edge.start, edge.end)) tokens.push(...syllable.tokens);
    return new Asai({ tokens, kind: edge.kind, kutriyal: edge.absorbed.length > 0 });
  }
}

export function syllabify(tokens) {
  const wordOf = new Map();
  let word = 0;
  let previousToken = null;
  for (const token of tokens) {
    if (previousToken && (token.word !== previousToken.word || forcedBreak(previousToken, token))) word += 1;
    wordOf.set(token.index, word);
    previousToken = token;
  }

  const syllables = [];
  let lead = [];
  for (const token of tokens) {
    if (token.vocalized) {
      syllables.push(new Syllable({
        index: syllables.length,
        tokens: [...lead, token],
        word: wordOf.get(token.index),
        line: token.line,
        long: token.kind === "nedil",
        closed: false,
      }));
      lead = [];
    } else if (syllables.length) {
      syllables[syllables.length - 1].tokens.push(token);
      syllables[syllables.length - 1].closed = true;
    } else lead.push(token);
  }

  const wordSyllables = new Map();
  for (const syllable of syllables) {
    wordSyllables.set(syllable.head.word, (wordSyllables.get(syllable.head.word) || 0) + 1);
  }
  syllables.forEach((syllable, index) => {
    const next = index + 1 < syllables.length ? syllables[index + 1] : null;
    syllable.lastInWord = next === null || next.word !== syllable.word;
    syllable.loose = wordSyllables.get(syllable.head.word) > LOOSE_SYLLABLES;
    syllable.canEnd = next !== null && boundaryPossible(syllable.tokens[syllable.tokens.length - 1], next.tokens[0]);
  });

  for (const syllable of syllables) {
    if (syllable.closed || syllable.long) continue;
    if (!(syllable.lastInWord || (syllable.loose && syllable.canEnd))) continue;
    const head = syllable.head;
    const wordTokens = tokens.filter(t => wordOf.get(t.index) === syllable.word);
    let prev = null;
    for (const token of wordTokens) {
      if (token.index === head.index) break;
      prev = token;
    }
    syllable.kutriyal = isKutriyalShape(head, prev, wordTokens.length);
    syllable.kutCertain = syllable.kutriyal && syllable.lastInWord;
  }
  return syllables;
}

export function buildLattice(tokens) {
  const syllables = syllabify(tokens);
  const n = syllables.length;
  const lattice = new Lattice({
    syllables,
    spaced: new Set(tokens.map(t => t.word)).size > 1,
    lines: new Set(syllables.map(s => s.line)).size || 1,
  });
  const sameWord = (a, b) => b < n && syllables[a].word === syllables[b].word;
  const kut = (j, host) => j < n && syllables[j].kutriyal && sameWord(host, j);
  const fullCost = (...indices) => indices.some(k => syllables[k].kutCertain) ? COST_FULL_KUTRIYAL : 0;
  const absorbCost = j => syllables[j].kutCertain ? 0 : COST_BREAK;

  syllables.forEach((syllable, i) => {
    const out = [];
    if (syllable.long || syllable.closed) {
      out.push(new Edge(i, i + 1, NER, fullCost(i)));
      if (kut(i + 1, i)) out.push(new Edge(i, i + 2, NER, absorbCost(i + 1), [i + 1]));
    } else {
      const pairs = sameWord(i, i + 1);
      if (pairs) {
        out.push(new Edge(i, i + 2, NIRAI, fullCost(i, i + 1)));
        if (kut(i + 2, i)) out.push(new Edge(i, i + 3, NIRAI, absorbCost(i + 2), [i + 2]));
        if (kut(i + 1, i)) out.push(new Edge(i, i + 2, NER, absorbCost(i + 1), [i + 1]));
        if (syllable.loose && syllable.canEnd) out.push(new Edge(i, i + 1, NER, COST_BREAK));
      } else out.push(new Edge(i, i + 1, NER, fullCost(i)));
    }
    lattice.edges.push(out);
  });
  return lattice;
}

export function bestPath(lattice) {
  const n = lattice.syllables.length;
  const inf = 1e9;
  const cost = Array(n + 1).fill(inf);
  const back = Array(n + 1).fill(null);
  cost[0] = 0;
  for (let i = 0; i < n; i += 1) {
    if (cost[i] >= inf) continue;
    for (const edge of lattice.edges[i]) {
      const nextCost = cost[i] + edge.cost;
      const previous = back[edge.end];
      if (nextCost < cost[edge.end] || (nextCost === cost[edge.end] && previous !== null && edge.end - edge.start > previous.end - previous.start)) {
        cost[edge.end] = nextCost;
        back[edge.end] = edge;
      }
    }
  }
  const path = [];
  let j = n;
  while (j > 0 && back[j] !== null) {
    const edge = back[j];
    path.push(edge);
    j = edge.start;
  }
  return path.reverse();
}

export function parseAsais(tokens) {
  const lattice = buildLattice(tokens);
  return bestPath(lattice).map(edge => lattice.buildAsai(edge));
}

export function bitsOf(asais) {
  return asais.map(a => a.bit);
}
