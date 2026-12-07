// @ts-check

import { bestPath, buildLattice, NER, NIRAI } from "./asai.js";
import { Violation } from "./models.js";
import { bitsKey, EETRU_SEER, SEER_NAMES, classifySeer } from "./seer.js";
import { classifyLink } from "./thalai.js";

export const HARD = 100;
export const STRUCT = 30;
export const COST_MID_WORD = 30;
export const COST_GUESS_CUT = 3;
export const COST_STRADDLE = 2;
export const COST_LINE_CUT = 20;
export const COST_NOTE = 1;
export const KANI_GAP = 4;
export const COST_SHORT_FINAL = 3;
export const NOTE_CODES = new Set(["thalai-note", "eetru-ukaram", "short-final", "seer-note"]);

const pairKey = (cls, kind) => `${cls},${kind}`;
const pairs = values => new Set(values.map(([cls, kind]) => pairKey(cls, kind)));

class Profile {
  constructor({ key, tamil, osai, seerOk, thalaiOk, thalaiNote = new Set(), signature = null, noteWeight = COST_NOTE, seerNote = new Set(), seerNoteWeight = 3, minSeers = 0, minAdi = 0 }) {
    this.key = key;
    this.tamil = tamil;
    this.osai = osai;
    this.seerOk = seerOk;
    this.thalaiOk = thalaiOk;
    this.thalaiNote = thalaiNote;
    this.signature = signature;
    this.noteWeight = noteWeight;
    this.seerNote = seerNote;
    this.seerNoteWeight = seerNoteWeight;
    this.minSeers = minSeers;
    this.minAdi = minAdi;
  }
}

export const VENPAA = new Profile({
  key: "venpaa", tamil: "வெண்பா", osai: "செப்பலோசை",
  seerOk: new Set(["maa", "vila", "kaai"]),
  thalaiOk: pairs([["maa", NIRAI], ["vila", NER], ["kaai", NER]]),
  minSeers: 7, minAdi: 2,
});
export const ASIRIYAPPAA = new Profile({
  key: "asiriyappaa", tamil: "ஆசிரியப்பா", osai: "அகவலோசை",
  seerOk: new Set(["maa", "vila"]),
  thalaiOk: pairs([["maa", NER], ["vila", NIRAI]]),
  thalaiNote: pairs([["maa", NIRAI], ["vila", NER], ["kaai", NER], ["kaai", NIRAI]]),
  seerNote: new Set(["kaai"]), minSeers: 9, minAdi: 3,
});
export const KALIPPAA = new Profile({
  key: "kalipaa", tamil: "கலிப்பா", osai: "துள்ளலோசை",
  seerOk: new Set(["maa", "vila", "kaai"]),
  thalaiOk: pairs([["maa", NIRAI], ["vila", NER], ["kaai", NER], ["kaai", NIRAI]]),
  signature: "kaai-nirai", minSeers: 11, minAdi: 3,
});
export const VANJIPAA = new Profile({
  key: "vanjipaa", tamil: "வஞ்சிப்பா", osai: "தூங்கலோசை",
  seerOk: new Set(["maa", "vila", "kani"]),
  thalaiOk: pairs([["kani", NER], ["kani", NIRAI]]),
  thalaiNote: pairs([["maa", NER], ["maa", NIRAI], ["vila", NER], ["vila", NIRAI]]),
  signature: "kani", minSeers: 4, noteWeight: 12,
});
export const PROFILES = [VENPAA, KALIPPAA, VANJIPAA, ASIRIYAPPAA];
const ANY = new Set(["maa", "vila", "kaai", "kani"]);
const anyPairs = [];
for (const cls of ANY) for (const kind of [NER, NIRAI]) anyPairs.push([cls, kind]);
export const FREE = new Profile({ key: "free", tamil: "அடி வடிவம்", osai: "", seerOk: ANY, thalaiOk: pairs(anyPairs) });

const loc = profile => profile.tamil + "வில்";
const dat = profile => profile.tamil + "வுக்கு";
const are = n => n === 1 ? "உள்ளது" : "உள்ளன";
const SEER_KIND = Object.freeze({ maa: "மாச்சீர்", vila: "விளச்சீர்", kaai: "காய்ச்சீர்", kani: "கனிச்சீர்", eetru: "ஈற்றுச்சீர்" });

export class PaaScan {
  constructor(profile, cost, seers, seerEdges, violations, path) {
    this.profile = profile;
    this.cost = cost;
    this.seers = seers;
    this.seerEdges = seerEdges;
    this.violations = violations;
    this.path = path;
  }

  get errors() {
    return this.violations.filter(v => v.severity === "error").length;
  }

  get notes() {
    return this.violations.length - this.errors;
  }
}

const classOf = bits => SEER_NAMES.get(bitsKey(bits))?.[1] ?? null;
const isEetru = bits => EETRU_SEER.has(bitsKey(bits));

class Opt {
  constructor(end, edges, bits, cls, soft) {
    this.end = end;
    this.edges = edges;
    this.bits = bits;
    this.cls = cls;
    this.soft = soft;
  }
}

class Ctx {
  constructor(lattice, fragment) {
    this.lat = lattice;
    this.S = lattice.syllables;
    this.n = this.S.length;
    this.fragment = fragment;
    this.lineMode = lattice.lines > 1 && !fragment;
    this.lastLine = this.S.length ? this.S[this.S.length - 1].line : 0;
    this.nLines = lattice.lines;
    this.opts = new Map();
    this.rank = new Map([...new Set(this.S.map(s => s.line))].sort((a, b) => a - b).map((line, rank) => [line, rank]));
  }

  lineEnd(node) {
    return node === this.n || this.S[node].line !== this.S[node - 1].line;
  }

  lineRank(node) {
    return this.rank.get(this.S[node - 1].line);
  }

  options(node) {
    if (this.opts.has(node)) return this.opts.get(node);
    const out = [];
    const rec = (at, acc) => {
      if (acc.length) {
        const bits = acc.map(edge => edge.kind === NER ? 1 : 0);
        out.push(new Opt(at, acc, bits, classOf(bits), this.soft(node, at, acc)));
      }
      if (acc.length === 3 || at >= this.n) return;
      for (const edge of this.lat.edges[at]) rec(edge.end, [...acc, edge]);
    };
    rec(node, []);
    this.opts.set(node, out);
    return out;
  }

  soft(start, end, edges) {
    let cost = edges.reduce((sum, edge) => sum + edge.cost, 0);
    const S = this.S;
    if (end < this.n && S[end - 1].word === S[end].word) {
      const guess = S[end].loose && S[end - 1].canEnd;
      cost += guess ? COST_GUESS_CUT : COST_MID_WORD;
    }
    for (let k = start; k < end - 1; k += 1) {
      if (S[k].word !== S[k + 1].word) cost += COST_STRADDLE;
      if (this.lat.lines > 1 && S[k].line !== S[k + 1].line) cost += COST_LINE_CUT;
    }
    return cost;
  }
}

function seerChecks(profile, ctx, opt, prevCls, isLast) {
  const out = [];
  const k = opt.edges.length;
  let cls = opt.cls;
  if (k === 1) {
    if (isLast) {
      if (profile.key === "venpaa" && !ctx.fragment) {
        if (!isEetru(opt.bits)) out.push(["eetru", STRUCT, "seer"]);
      } else out.push(["short-final", COST_SHORT_FINAL, "seer"]);
    } else out.push(["seer-short", HARD, "seer"]);
    cls = null;
  } else if (isLast && profile.key === "venpaa" && !ctx.fragment) {
    if (k === 2 && isEetru(opt.bits)) {
      const lastSyllable = ctx.S[opt.end - 1];
      if (!(opt.edges[opt.edges.length - 1].absorbed.length || lastSyllable.kutriyal)) out.push(["eetru-ukaram", COST_NOTE * 2, "seer"]);
    } else {
      out.push(["eetru", STRUCT, "seer"]);
      if (!profile.seerOk.has(cls)) cls = null;
    }
  } else if (cls !== null && profile.seerNote.has(cls)) out.push(["seer-note", profile.seerNoteWeight, "seer"]);
  else if (cls !== null && !profile.seerOk.has(cls)) out.push(["seer-class", HARD, "seer"]);

  if (prevCls !== null && opt.edges.length) {
    const key = pairKey(prevCls, opt.edges[0].kind);
    if (profile.thalaiOk.has(key)) {}
    else if (profile.thalaiNote.has(key)) out.push(["thalai-note", profile.noteWeight, "link"]);
    else out.push(["thalai", HARD, "link"]);
  }
  return out;
}

function lineChecks(profile, ctx, rank, count) {
  const last = rank === ctx.nLines - 1;
  if (profile.key === "free") return [];
  let ok;
  if (profile.key === "venpaa") ok = count === (last ? 3 : 4);
  else if (profile.key === "vanjipaa") ok = count === 2 || count === 3;
  else if (profile.key === "asiriyappaa") ok = count === 3 || count === 4;
  else ok = last ? count === 3 || count === 4 : count === 4;
  return ok ? [] : [["adi-count", STRUCT]];
}

function countOk(profile, n) {
  if (profile.key === "free") return true;
  if (profile.key === "venpaa") return n % 4 === 3 && n >= 7;
  if (profile.key === "vanjipaa") return (n % 2 === 0 || n % 3 === 0) && n >= 4;
  if (profile.key === "asiriyappaa") return n >= 9;
  return (n % 4 === 0 || n % 4 === 3) && n >= 11;
}

const bucket = count => count <= 24 ? count : 24 + (count - 24) % 12;
const stateKey = state => `${state.node}|${state.prevCls ?? ""}|${state.counter}|${state.sig ? 1 : 0}|${state.gap}`;

function solve(profile, ctx) {
  const n = ctx.n;
  const best = new Map();
  const start = { node: 0, prevCls: null, counter: 0, sig: false, gap: 0 };
  best.set(stateKey(start), { cost: 0, backKey: null, opt: null });
  const byNode = new Map([[0, [start]]]);

  for (let node = 0; node < n; node += 1) {
    for (const state of byNode.get(node) || []) {
      const stateId = stateKey(state);
      const base = best.get(stateId).cost;
      const { prevCls, counter, sig, gap } = state;
      for (const opt of ctx.options(node)) {
        const isLast = opt.end === n;
        let cost = base + opt.soft;
        for (const [, weight] of seerChecks(profile, ctx, opt, prevCls, isLast)) cost += weight;
        if (profile.key === "free") cost += freeExtra(ctx, opt, isLast);
        const newCls = opt.edges.length > 1 ? opt.cls : null;
        const newSig = sig || (profile.signature === "kani" && opt.cls === "kani") || (profile.signature === "kaai-nirai" && prevCls === "kaai" && opt.edges[0].kind === NIRAI);
        let gap2 = 0;
        if (profile.signature === "kani") {
          gap2 = opt.cls === "kani" ? 0 : gap + 1;
          if (gap2 >= KANI_GAP) {
            cost += HARD;
            gap2 = 0;
          }
        }
        let counter2;
        if (ctx.lineMode) {
          counter2 = Math.min(counter + 1, 9);
          if (ctx.lineEnd(opt.end)) {
            for (const [, weight] of lineChecks(profile, ctx, ctx.lineRank(opt.end), counter2)) cost += weight;
            counter2 = 0;
          }
        } else counter2 = bucket(counter + 1);
        const next = { node: opt.end, prevCls: newCls, counter: counter2, sig: newSig, gap: gap2 };
        const key = stateKey(next);
        const seen = best.get(key);
        if (!seen || cost < seen.cost) {
          best.set(key, { cost, backKey: stateId, opt });
          // A key enters `best` and `byNode` together, so a new key is the only one to queue.
          // This keeps first-seen order, which decides ties, without scanning the node's list.
          if (!seen) {
            if (!byNode.has(opt.end)) byNode.set(opt.end, []);
            byNode.get(opt.end).push(next);
          }
        }
      }
    }
  }

  const finals = [];
  for (const state of byNode.get(n) || []) {
    let cost = best.get(stateKey(state)).cost;
    for (const [, weight] of finalChecks(profile, ctx, state)) cost += weight;
    finals.push({ cost, state });
  }
  let final = finals[0];
  for (const candidate of finals.slice(1)) if (candidate.cost < final.cost) final = candidate;

  const chain = [];
  let currentKey = stateKey(final.state);
  while (currentKey !== null) {
    const record = best.get(currentKey);
    if (record.opt !== null) chain.push(record.opt);
    currentKey = record.backKey;
  }
  chain.reverse();
  return materialise(profile, ctx, chain, final.cost);
}

function finalChecks(profile, ctx, state) {
  const out = [];
  if (ctx.fragment) return out;
  if (ctx.lineMode) {
    if (ctx.nLines < profile.minAdi) out.push(["adi-few", STRUCT, ""]);
  } else if (!countOk(profile, state.counter)) out.push(["adi-count", STRUCT, ""]);
  if (profile.signature && !state.sig) out.push(["signature", HARD, ""]);
  return out;
}

function materialise(profile, ctx, chain, cost) {
  const nSeers = chain.length;
  const seers = [];
  const violations = [];
  let prev = null;
  let prevCls = null;
  let counter = 0;
  let sig = false;
  let gap = 0;

  chain.forEach((opt, i) => {
    const isLast = i === nSeers - 1;
    const asais = opt.edges.map(edge => ctx.lat.buildAsai(edge));
    const eetru = isLast && (opt.edges.length === 1 || (profile.key === "venpaa" && !ctx.fragment && isEetru(opt.bits) && opt.edges.length === 2));
    const seer = classifySeer(asais, { eetru });
    seers.push(seer);
    for (const [code, weight, scope] of seerChecks(profile, ctx, opt, prevCls, isLast)) violations.push(violation(profile, code, scope, i, seer, prev));
    if (profile.signature === "kani" && opt.cls === "kani") sig = true;
    if (profile.signature === "kaai-nirai" && prevCls === "kaai" && opt.edges[0].kind === NIRAI) sig = true;
    if (profile.signature === "kani") {
      gap = opt.cls === "kani" ? 0 : gap + 1;
      if (gap >= KANI_GAP) {
        violations.push(new Violation({
          code: "signature",
          message: `சீர் ${i - KANI_GAP + 2} முதல் ${i + 1} வரை கனிச்சீர் ஒன்றும் இல்லை; வஞ்சிப்பாவில் அடிதோறும் கனிச்சீர் வர வேண்டும்.`,
          index: i - KANI_GAP + 1, end: i,
        }));
        gap = 0;
      }
    }
    prevCls = opt.edges.length > 1 ? opt.cls : null;
    prev = seer;
    if (ctx.lineMode) {
      counter = Math.min(counter + 1, 9);
      if (ctx.lineEnd(opt.end)) {
        const rank = ctx.lineRank(opt.end);
        if (lineChecks(profile, ctx, rank, counter).length) violations.push(lineViolation(profile, ctx, rank, counter, i));
        counter = 0;
      }
    } else counter += 1;
  });

  if (!ctx.fragment) {
    if (!ctx.lineMode && !countOk(profile, nSeers)) violations.push(countViolation(profile, nSeers));
    if (ctx.lineMode && ctx.nLines < profile.minAdi) violations.push(new Violation({
      code: "adi-few",
      message: `${dat(profile)}க் குறைந்தது ${profile.minAdi} அடி வேண்டும்; இங்கே ${ctx.nLines} அடி மட்டுமே ${are(ctx.nLines)}.`,
    }));
    if (profile.signature && !sig) {
      const message = profile.signature === "kaai-nirai"
        ? "கலிப்பாவுக்கு உரிய கலித்தளை (காய் முன் நிரை) ஓரிடத்திலும் இல்லை."
        : "வஞ்சிப்பாவுக்கு உரிய கனிச்சீர் ஒன்றும் இல்லை.";
      violations.push(new Violation({ code: "signature", message }));
    }
    if (profile.signature === "kani" && sig) {
      const kanis = seers.filter(seer => seer.seerClass === "kani").length;
      if (kanis * 4 < nSeers) {
        violations.push(new Violation({
          code: "signature",
          message: `${nSeers} சீர்களில் கனிச்சீர் ${kanis} மட்டுமே; வஞ்சிப்பாவில் கனிச்சீர் மிகுதியாக வர வேண்டும்.`,
        }));
        cost += HARD;
      }
    }
  }
  const path = chain.flatMap(opt => opt.edges);
  return new PaaScan(profile, cost, seers, chain.map(opt => opt.edges), violations, path);
}

function violation(profile, code, scope, i, seer, prev) {
  const severity = NOTE_CODES.has(code) ? "note" : "error";
  if (code === "thalai" && prev) {
    const link = classifyLink(prev, seer);
    return new Violation({ code, message: `தளை தட்டுகிறது: ${prev.name} → ${seer.name} (${link.rule}) ${link.label} ஆகிறது; ${loc(profile)} இத்தளை வராது.`, index: i - 1, end: i, severity });
  }
  if (code === "thalai-note" && prev) {
    const link = classifyLink(prev, seer);
    return new Violation({ code, message: `${prev.name} → ${seer.name}: ${link.label}. ${loc(profile)} இது பிற தளையாகக் கலந்து வரலாம்; முதன்மைத் தளை அன்று.`, index: i - 1, end: i, severity });
  }
  if (code === "seer-class") return new Violation({ code, message: `“${seer.glyphs}” ${seer.name}, ஒரு ${SEER_KIND[seer.seerClass] || "சீர்"}; ${loc(profile)} ${SEER_KIND[seer.seerClass] || "இச்சீர்"} வராது.`, index: i, severity });
  if (code === "seer-note") return new Violation({ code, message: `“${seer.glyphs}” ${seer.name}, ஒரு ${SEER_KIND[seer.seerClass] || "சீர்"}; ${loc(profile)} இது அரிதாகவே வரும்.`, index: i, severity });
  if (code === "seer-short") return new Violation({ code, message: `“${seer.glyphs}” ஓரசை மட்டுமே; அடியின் இடையில் ஓரசை தனிச்சீராக வராது.`, index: i, severity });
  if (code === "eetru") return new Violation({ code, message: `ஈற்றுச்சீர் “${seer.glyphs}” வெண்பாவுக்கு ஏற்றதன்று; நாள், மலர், காசு, பிறப்பு ஆகிய வாய்பாடுகளில் ஒன்றாக வேண்டும்.`, index: i, severity });
  if (code === "eetru-ukaram") return new Violation({ code, message: `ஈற்றுச்சீர் “${seer.glyphs}”: காசு, பிறப்பு வாய்பாட்டுச் சீர்கள் குற்றியலுகரத்தில் முடிவதே மரபு.`, index: i, severity });
  if (code === "short-final") return new Violation({ code, message: `ஈற்றுச்சீர் “${seer.glyphs}” ஓரசைச் சீர்.`, index: i, severity });
  return new Violation({ code, message: code, index: i, severity });
}

function lineViolation(profile, ctx, rank, count, i) {
  const last = rank === ctx.nLines - 1;
  let want;
  if (profile.key === "venpaa") want = last ? "3" : "4";
  else if (profile.key === "vanjipaa") want = "2 அல்லது 3";
  else want = profile.key === "asiriyappaa" || last ? "3 அல்லது 4" : "4";
  return new Violation({ code: "adi-count", message: `அடி ${rank + 1}-இல் ${count} சீர் ${are(count)}; ${loc(profile)} இந்த அடிக்கு ${want} சீர் வேண்டும்.`, index: i, severity: "error" });
}

function countViolation(profile, n) {
  let message;
  if (profile.key === "venpaa") message = `மொத்தம் ${n} சீர். வெண்பாவில் அடிக்கு நான்கு சீர், ஈற்றடிக்கு மூன்று; ஆகவே மொத்தம் 7, 11, 15 … என்று வர வேண்டும்.`;
  else if (profile.key === "vanjipaa") message = `மொத்தம் ${n} சீர். வஞ்சிப்பாவின் அடிகள் இரண்டு அல்லது மூன்று சீர் கொண்டவை.`;
  else if (profile.key === "asiriyappaa") message = `மொத்தம் ${n} சீர். ஆசிரியப்பாவுக்குக் குறைந்தது மூன்று அடி (அடிக்கு 3–4 சீர்) வேண்டும்.`;
  else message = `மொத்தம் ${n} சீர். ${profile.tamil}வின் அடிகள் நான்கு சீர் கொண்டவை; குறைந்தது மூன்று அடி வேண்டும்.`;
  return new Violation({ code: "adi-count", message });
}

export const FRAGMENT_ASAI = 12;

export function scanAll(tokens) {
  const lattice = buildLattice(tokens);
  if (!lattice.syllables.length) return { lattice, scans: [], fragment: true };
  const fragment = bestPath(lattice).length < FRAGMENT_ASAI;
  const ctx = new Ctx(lattice, fragment);
  return { lattice, scans: PROFILES.map(profile => solve(profile, ctx)), fragment };
}

function freeExtra(ctx, opt, isLast) {
  let extra = 0;
  if (isLast && opt.edges.length === 1) extra -= COST_SHORT_FINAL;
  const S = ctx.S;
  for (let k = opt.edges[0].start; k < opt.end - 1; k += 1) if (S[k].word !== S[k + 1].word) extra += COST_STRADDLE * 2;
  return extra;
}

export function scanFree(lattice, fragment) {
  return lattice.syllables.length ? solve(FREE, new Ctx(lattice, fragment)) : null;
}

export const STRUCTURE_CODES = new Set(["adi-count", "adi-few", "eetru", "signature"]);

export function choose(scans) {
  const order = new Map(PROFILES.map((profile, i) => [profile.key, i]));
  const shape = scan => scan.violations.filter(v => v.severity === "error" && STRUCTURE_CODES.has(v.code)).length;
  const key = scan => scan.errors === 0
    ? [0, 0, scan.cost, order.get(scan.profile.key)]
    : [1, shape(scan), scan.cost, order.get(scan.profile.key)];
  let best = scans[0];
  let bestKey = key(best);
  for (const scan of scans.slice(1)) {
    const candidate = key(scan);
    let less = false;
    for (let i = 0; i < candidate.length; i += 1) {
      if (candidate[i] < bestKey[i]) { less = true; break; }
      if (candidate[i] > bestKey[i]) break;
    }
    if (less) { best = scan; bestKey = candidate; }
  }
  return best;
}
