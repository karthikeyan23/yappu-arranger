// @ts-check

import { Adi, ThalaiLink } from "./models.js";
import { adiClass, classifySeer, isEetruShape } from "./seer.js";

export const THALAI_MAA = "மா முன் நிரை";
export const THALAI_KAAI = "காய் முன் நேர்";

export function groupAdis(seers, { meter = "venpaa" } = {}) {
  if (!seers.length) return [];
  if (meter === "venpaa") {
    const adis = [];
    let i = 0;
    while (seers.length - i > 3) {
      adis.push(new Adi({ seers: seers.slice(i, i + 4), index: adis.length, eetradi: false }));
      i += 4;
    }
    const rest = seers.slice(i);
    const complete = seers.length >= 3 && seers.length % 4 === 3;
    adis.push(new Adi({ seers: rest, index: adis.length, eetradi: complete }));
    if (rest.length && complete && isEetruShape(rest[rest.length - 1].bits)) {
      const last = rest[rest.length - 1];
      last.eetru = true;
      const shaped = classifySeer(last.asais, { eetru: true });
      last.name = shaped.name;
      last.seerClass = shaped.seerClass;
    }
    for (const adi of adis) adi.name = adiClass(adi.seers.length);
    return adis;
  }

  let width;
  if (meter === "vanjipaa" && seers.length % 3 === 0) width = 3;
  else if (meter === "vanjipaa" && seers.length % 2 === 0) width = 2;
  else width = 4;
  const adis = [];
  for (let i = 0; i < seers.length; i += width) {
    adis.push(new Adi({ seers: seers.slice(i, i + width), index: adis.length, eetradi: false }));
  }
  for (const adi of adis) adi.name = adiClass(adi.seers.length);
  return adis;
}

function bodyClass(seer) {
  if (seer.seerClass !== "eetru") return seer.seerClass;
  return seer.bits.length && seer.bits[seer.bits.length - 1] === 1 ? "maa" : "vila";
}

export function classifyLink(prev, next) {
  const first = next.asais.length ? next.asais[0].kind : "ner";
  const cls = bodyClass(prev);
  const base = { prevName: prev.name, nextName: next.name, satisfied: true };
  if (cls === "maa" && first === "nirai") return new ThalaiLink({ ...base, rule: THALAI_MAA, label: "இயற்சீர் வெண்டளை", algorithm: "Iyarseer Vendhalai", meter: "venpaa" });
  if (cls === "maa" && first === "ner") return new ThalaiLink({ ...base, rule: "மா முன் நேர்", label: "நேரொன்றாசிரியத்தளை", algorithm: "Neronraasiriya", meter: "asiriyappaa" });
  if (cls === "vila" && first === "ner") return new ThalaiLink({ ...base, rule: "விளம் முன் நேர்", label: "இயற்சீர் வெண்டளை", algorithm: "Iyarseer Vendhalai", meter: "venpaa" });
  if (cls === "vila" && first === "nirai") return new ThalaiLink({ ...base, rule: "விளம் முன் நிரை", label: "நிரையொன்றாசிரியத்தளை", algorithm: "Niraiyonraasiriya", meter: "asiriyappaa" });
  if (cls === "kaai" && first === "ner") return new ThalaiLink({ ...base, rule: THALAI_KAAI, label: "வெண்சீர் வெண்டளை", algorithm: "Venseer Vendhalai", meter: "venpaa" });
  if (cls === "kaai" && first === "nirai") return new ThalaiLink({ ...base, rule: "காய் முன் நிரை", label: "கலித்தளை", algorithm: "Kalidhalai", meter: "kalipaa" });
  if (cls === "kani" && first === "nirai") return new ThalaiLink({ ...base, rule: "கனி முன் நிரை", label: "ஒன்றிய வஞ்சித்தளை", algorithm: "Ondriya Vanjithalai", meter: "vanjipaa" });
  return new ThalaiLink({ ...base, rule: "கனி முன் நேர்", label: "ஒன்றாத வஞ்சித்தளை", algorithm: "Ondraadha Vanjithalai", meter: "vanjipaa" });
}

export function fillLinks(seers) {
  return seers.slice(1).map((seer, i) => classifyLink(seers[i], seer));
}
