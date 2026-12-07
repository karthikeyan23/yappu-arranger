// @ts-check

import { classifyMaathirai } from "./maathirai.js";
import { Adi, KutriyalDecision, PaaReport, ParseResult } from "./models.js";
import { findPaavinam } from "./paavinam.js";
import { choose, scanAll, scanFree } from "./scan.js";
import { adiClass } from "./seer.js";
import { fillLinks, groupAdis } from "./thalai.js";
import { findThodai } from "./thodai.js";
import { tokenize } from "./tokenize.js";

const WS = /[ \t\r\n ​‌‍﻿]+/g;

export function formatPoem(adis) {
  return adis.map(adi => adi.seers.map(seer => seer.glyphs).join(" ")).join("\n");
}

function groupByLines(seers, lines) {
  const adis = [];
  let current = [];
  let last = null;
  seers.forEach((seer, i) => {
    const line = lines[i];
    if (last !== null && line !== last && current.length) {
      adis.push(new Adi({ seers: current, index: adis.length }));
      current = [];
    }
    current.push(seer);
    last = line;
  });
  if (current.length) adis.push(new Adi({ seers: current, index: adis.length }));
  for (const adi of adis) adi.name = adiClass(adi.seers.length);
  return adis;
}

function thalaiCounts(links) {
  const counts = {};
  for (const link of links) counts[link.meter] = (counts[link.meter] || 0) + 1;
  return counts;
}

function report(scan) {
  const profile = scan.profile;
  return new PaaReport({
    key: profile.key,
    tamil: profile.tamil,
    osai: profile.osai,
    fits: scan.errors === 0,
    errors: scan.errors,
    notes: scan.notes,
    cost: scan.cost,
    seerCount: scan.seers.length,
    violations: scan.violations,
    thalaiCounts: thalaiCounts(fillLinks(scan.seers)),
  });
}

function paavinam(lattice, fragment, fitted) {
  if (fragment || lattice.lines < 2) return { hits: [], free: null };
  const free = scanFree(lattice, fragment);
  if (!free) return { hits: [], free: null };
  const lines = free.seerEdges.map(edges => lattice.syllables[edges[edges.length - 1].end - 1].line);
  const adis = groupByLines(free.seers, lines);
  const hits = findPaavinam(adis, fillLinks(free.seers)).filter(h => h.family !== fitted);
  return { hits, free };
}

function statusOf(scan, fragment) {
  if (fragment) return "fragment";
  if (scan.errors === 0) return "fits";
  if (scan.errors <= Math.max(2, Math.round(0.2 * scan.seers.length))) return "near";
  return "none";
}

function empty(text) {
  return new ParseResult({
    text, tokens: [], asais: [], seers: [], thalai: [], adis: [], violations: [], notation: "",
    paa: { meter: "", tamil: "", osai: "", fits: false, status: "empty", counts: {} },
  });
}

export const METERS = ["venpaa", "asiriyappaa", "kalipaa", "vanjipaa"];

export function parseVenpaa(text, { ignoreGaps = false, meter = null } = {}) {
  if (meter !== null && !METERS.includes(meter)) throw new RangeError(`unknown meter '${meter}'; expected one of ${METERS.join(", ")}`);
  if (ignoreGaps) text = text.replace(WS, "");
  const tokens = tokenize(text);
  const { lattice, scans, fragment } = scanAll(tokens);
  if (!scans.length) return empty(text);

  const best = meter ? scans.find(s => s.profile.key === meter) : choose(scans);
  let status = statusOf(best, fragment);
  const { hits: paavinamHits, free } = paavinam(lattice, fragment, status === "fits" ? best.profile.key : null);
  const inam = paavinamHits.length > 0 && free !== null && status !== "fits" && meter === null;
  let profile;
  let reading;
  if (inam) {
    status = "inam";
    profile = scans.find(s => s.profile.key === paavinamHits[0].family).profile;
    reading = free;
  } else {
    profile = best.profile;
    reading = best;
  }
  const seers = reading.seers;
  const links = fillLinks(seers);
  const allowed = new Set([...profile.thalaiOk, ...profile.thalaiNote]);
  links.forEach((link, i) => {
    const prev = seers[i];
    const next = seers[i + 1];
    const first = next.asais.length ? next.asais[0].kind : "ner";
    link.satisfied = inam || allowed.has(`${prev.seerClass},${first}`);
  });

  const lines = reading.seerEdges.map(edges => lattice.syllables[edges[edges.length - 1].end - 1].line);
  const adis = lattice.lines > 1 ? groupByLines(seers, lines) : groupAdis(seers, { meter: profile.key });
  for (const adi of adis) if (!adi.name) adi.name = adiClass(adi.seers.length);
  if (profile.key === "venpaa" && !inam && !fragment && adis.length && adis[adis.length - 1].seers.length === 3) adis[adis.length - 1].eetradi = true;

  const asais = seers.flatMap(seer => seer.asais);
  const absorbed = new Set(reading.path.flatMap(edge => edge.absorbed.map(k => lattice.syllables[k].head.index)));
  const kutriyal = [];
  for (const syllable of lattice.syllables) {
    if (syllable.kutriyal) {
      const index = syllable.head.index;
      const readingName = absorbed.has(index) ? "otru-like" : "kural";
      kutriyal.push(new KutriyalDecision({ glyph: syllable.head.glyph, tokenIndex: index, reading: readingName, preferred: readingName === "otru-like" }));
    }
  }

  const paa = {
    meter: profile.key,
    tamil: profile.tamil,
    osai: profile.osai,
    fits: status === "fits" || status === "inam",
    status,
    errors: inam ? 0 : best.errors,
    counts: thalaiCounts(links),
    paavinam: inam ? paavinamHits[0].tamil : "",
  };
  return new ParseResult({
    text,
    tokens,
    asais,
    seers,
    thalai: links,
    adis,
    violations: inam ? [] : best.violations,
    notation: adis.map(adi => adi.notation).join("\n"),
    poem: formatPoem(adis),
    kutriyal,
    maathirai: classifyMaathirai(tokens, absorbed),
    thodai: findThodai(seers, adis),
    paavinam: paavinamHits,
    paa,
    reports: scans.map(report).sort((a, b) => a.cost - b.cost),
    mode: lattice.spaced ? "spaced" : "continuous",
    lineHints: lattice.lines > 1,
  });
}
