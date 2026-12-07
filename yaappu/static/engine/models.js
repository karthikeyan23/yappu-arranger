// @ts-check

export class Token {
  constructor({ glyph, kind, index, vowel = null, consonant = null, word = 0, line = 0 }) {
    this.glyph = glyph;
    this.kind = kind;
    this.index = index;
    this.vowel = vowel;
    this.consonant = consonant;
    this.word = word;
    this.line = line;
  }

  get vocalized() {
    return this.kind === "kural" || this.kind === "nedil";
  }

  get patternName() {
    return { kural: "Kural", nedil: "Nedil", otru: "Otru" }[this.kind];
  }
}

export class Asai {
  constructor({ tokens, kind, alabedhai = false, kutriyal = false }) {
    this.tokens = tokens;
    this.kind = kind;
    this.alabedhai = alabedhai;
    this.kutriyal = kutriyal;
  }

  get bit() {
    return this.kind === "ner" ? 1 : 0;
  }

  get glyphs() {
    return this.tokens.map(t => t.glyph).join("");
  }

  get pattern() {
    return this.tokens.map(t => t.patternName).join("+");
  }

  get template() {
    const vocals = this.tokens.filter(t => t.vocalized);
    const hasOtru = this.tokens.some(t => t.kind === "otru");
    if (this.kind === "ner") {
      const nedil = vocals.length > 0 && vocals[0].kind === "nedil";
      if (nedil) return hasOtru ? "தனிநெடில் ஒற்று" : "தனிநெடில்";
      return hasOtru ? "தனிக்குறில் ஒற்று" : "தனிக்குறில்";
    }
    if (vocals.length >= 2 && vocals[1].kind === "nedil") {
      return hasOtru ? "குறில்+நெடில் ஒற்று" : "குறில்+நெடில்";
    }
    return hasOtru ? "இருக்குறில் ஒற்று" : "இருக்குறில்";
  }

  toDict() {
    return {
      glyphs: this.glyphs,
      kind: this.kind,
      bit: this.bit,
      pattern: this.pattern,
      template: this.template,
      alabedhai: this.alabedhai,
      kutriyal: this.kutriyal,
      token_indices: this.tokens.map(t => t.index),
      tokens: this.tokens.map(t => ({ glyph: t.glyph, kind: t.kind, index: t.index })),
    };
  }
}

export class Seer {
  constructor({ asais, name, seerClass, eetru = false }) {
    this.asais = asais;
    this.name = name;
    this.seerClass = seerClass;
    this.eetru = eetru;
  }

  get bits() {
    return this.asais.map(a => a.bit);
  }

  get glyphs() {
    return this.asais.map(a => a.glyphs).join("");
  }

  get notation() {
    return this.asais.map(a => a.glyphs).join("|");
  }

  toDict() {
    return {
      name: this.name,
      class: this.seerClass,
      glyphs: this.glyphs,
      notation: this.notation,
      bits: this.bits,
      eetru: this.eetru,
      asais: this.asais.map(a => a.toDict()),
    };
  }
}

export class ThalaiLink {
  constructor({ prevName, nextName, rule, satisfied, label = "வெண்டளை", algorithm = "Iyarseer Vendhalai", meter = "venpaa" }) {
    this.prevName = prevName;
    this.nextName = nextName;
    this.rule = rule;
    this.satisfied = satisfied;
    this.label = label;
    this.algorithm = algorithm;
    this.meter = meter;
  }

  toDict() {
    return {
      prev_name: this.prevName,
      next_name: this.nextName,
      rule: this.rule,
      satisfied: this.satisfied,
      label: this.label,
      algorithm: this.algorithm,
      meter: this.meter,
    };
  }
}

export class Violation {
  constructor({ code, message, index = null, end = null, severity = "error" }) {
    this.code = code;
    this.message = message;
    this.index = index;
    this.end = end;
    this.severity = severity;
  }

  toDict() {
    return {
      code: this.code,
      message: this.message,
      index: this.index,
      end: this.end,
      severity: this.severity,
    };
  }
}

export class Adi {
  constructor({ seers, index, eetradi = false, name = "" }) {
    this.seers = seers;
    this.index = index;
    this.eetradi = eetradi;
    this.name = name;
  }

  get notation() {
    return this.seers.map(s => s.notation).join(" ");
  }

  toDict() {
    return {
      index: this.index,
      name: this.name,
      eetradi: this.eetradi,
      notation: this.notation,
      seers: this.seers.map(s => s.toDict()),
    };
  }
}

export class KutriyalDecision {
  constructor({ glyph, tokenIndex, reading, preferred }) {
    this.glyph = glyph;
    this.tokenIndex = tokenIndex;
    this.reading = reading;
    this.preferred = preferred;
  }

  toDict() {
    return {
      glyph: this.glyph,
      token_index: this.tokenIndex,
      reading: this.reading,
      preferred: this.preferred,
    };
  }
}

export class Maathirai {
  constructor({ tokenIndex, glyph, cls, tamil, clock, alabedhai = false }) {
    this.tokenIndex = tokenIndex;
    this.glyph = glyph;
    this.cls = cls;
    this.tamil = tamil;
    this.clock = clock;
    this.alabedhai = alabedhai;
  }

  toDict() {
    return {
      token_index: this.tokenIndex,
      glyph: this.glyph,
      cls: this.cls,
      tamil: this.tamil,
      clock: this.clock,
      alabedhai: this.alabedhai,
    };
  }
}

export class ThodaiHit {
  constructor({ kind, tamil, value, seerIndices, pattern = "" }) {
    this.kind = kind;
    this.tamil = tamil;
    this.value = value;
    this.seerIndices = seerIndices;
    this.pattern = pattern;
  }

  toDict() {
    return {
      kind: this.kind,
      tamil: this.tamil,
      value: this.value,
      seer_indices: this.seerIndices,
      pattern: this.pattern,
    };
  }
}

export class PaaReport {
  constructor({ key, tamil, osai, fits, errors, notes, cost, seerCount, violations, thalaiCounts = {} }) {
    this.key = key;
    this.tamil = tamil;
    this.osai = osai;
    this.fits = fits;
    this.errors = errors;
    this.notes = notes;
    this.cost = cost;
    this.seerCount = seerCount;
    this.violations = violations;
    this.thalaiCounts = thalaiCounts;
  }

  toDict() {
    return {
      key: this.key,
      tamil: this.tamil,
      osai: this.osai,
      fits: this.fits,
      errors: this.errors,
      notes: this.notes,
      cost: this.cost,
      seer_count: this.seerCount,
      violations: this.violations.map(v => v.toDict()),
      thalai_counts: this.thalaiCounts,
    };
  }
}

export class ParseResult {
  constructor({ text, tokens, asais, seers, thalai, adis, violations, notation, poem = "", kutriyal = [], maathirai = [], thodai = [], paavinam = [], paa = {}, reports = [], mode = "continuous", lineHints = false }) {
    this.text = text;
    this.tokens = tokens;
    this.asais = asais;
    this.seers = seers;
    this.thalai = thalai;
    this.adis = adis;
    this.violations = violations;
    this.notation = notation;
    this.poem = poem;
    this.kutriyal = kutriyal;
    this.maathirai = maathirai;
    this.thodai = thodai;
    this.paavinam = paavinam;
    this.paa = paa;
    this.reports = reports;
    this.mode = mode;
    this.lineHints = lineHints;
  }

  toDict() {
    return {
      text: this.text,
      poem: this.poem,
      notation: this.notation,
      tokens: this.tokens.map(t => ({
        glyph: t.glyph,
        kind: t.kind,
        index: t.index,
        vowel: t.vowel,
        consonant: t.consonant,
        word: t.word,
        line: t.line,
      })),
      asais: this.asais.map(a => a.toDict()),
      seers: this.seers.map(s => s.toDict()),
      thalai: this.thalai.map(t => t.toDict()),
      adis: this.adis.map(a => a.toDict()),
      violations: this.violations.map(v => v.toDict()),
      kutriyal: this.kutriyal.map(k => k.toDict()),
      maathirai: this.maathirai.map(m => m.toDict()),
      thodai: this.thodai.map(t => t.toDict()),
      paavinam: this.paavinam.map(p => p.toDict()),
      paa: this.paa,
      reports: this.reports.map(r => r.toDict()),
      mode: this.mode,
      line_hints: this.lineHints,
    };
  }
}
