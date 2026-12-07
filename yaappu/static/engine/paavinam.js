// @ts-check

export const FAMILY_TAMIL = Object.freeze({
  venpaa: "வெண்பா",
  asiriyappaa: "ஆசிரியப்பா",
  kalipaa: "கலிப்பா",
  vanjipaa: "வஞ்சிப்பா",
});
export const THALAI_TAMIL = Object.freeze({
  venpaa: "வெண்டளை",
  asiriyappaa: "ஆசிரியத்தளை",
  kalipaa: "கலித்தளை",
  vanjipaa: "வஞ்சித்தளை",
});
const SEER_COUNT_TAMIL = Object.freeze({ 6: "அறுசீர்", 7: "எழுசீர்", 8: "எண்சீர்", 9: "ஒன்பதின்சீர்", 10: "பதின்சீர்" });

export class PaavinamHit {
  constructor({ key, tamil, family, familyTamil, kind, rule, shape, thalaiShare, thalaiNote, note = "" }) {
    this.key = key;
    this.tamil = tamil;
    this.family = family;
    this.familyTamil = familyTamil;
    this.kind = kind;
    this.rule = rule;
    this.shape = shape;
    this.thalaiShare = thalaiShare;
    this.thalaiNote = thalaiNote;
    this.note = note;
  }

  toDict() {
    return {
      key: this.key,
      tamil: this.tamil,
      family: this.family,
      family_tamil: this.familyTamil,
      kind: this.kind,
      rule: this.rule,
      shape: this.shape,
      thalai_share: this.thalaiShare,
      thalai_note: this.thalaiNote,
      note: this.note,
    };
  }
}

const share = (links, family) => links.length ? links.filter(link => link.meter === family).length / links.length : 0.0;

function hit(key, tamil, family, kind, rule, shape, links, note = "") {
  const thalaiShare = share(links, family);
  const agree = links.filter(link => link.meter === family).length;
  return new PaavinamHit({
    key, tamil, family, familyTamil: FAMILY_TAMIL[family], kind, rule, shape, thalaiShare,
    thalaiNote: links.length ? `${THALAI_TAMIL[family]} ${agree}/${links.length}` : "", note,
  });
}

function refrain(adis) {
  const ends = new Set(adis.filter(adi => adi.seers.length).map(adi => adi.seers[adi.seers.length - 1].glyphs));
  return ends.size === 1 && adis.length === adis.filter(adi => adi.seers.length).length ? [...ends][0] : null;
}

export function findPaavinam(adis, links) {
  const shape = adis.map(adi => adi.seers.length);
  const n = shape.length;
  if (n < 2 || shape.includes(0)) return [];
  const hits = [];
  const equal = new Set(shape).size === 1;
  const m = shape[0];
  const add = (key, tamil, family, kind, rule, note = "") => hits.push(hit(key, tamil, family, kind, rule, shape, links, note));
  const sameShape = expected => shape.length === expected.length && shape.every((count, i) => count === expected[i]);

  const closing = n === 3 || n === 4 ? refrain(adis) : null;
  if (closing) add("veliviruttham", "வெளிவிருத்தம்", "venpaa", "விருத்தம்", "3 அல்லது 4 அடி; ஒவ்வோர் அடியும் ஒரே தனிச்சொல்லால் முடிவது", `தனிச்சொல்: ${closing}`);
  if (sameShape([4, 4, 3])) add("vendaazhisai", "வெண்டாழிசை", "venpaa", "தாழிசை", "மூன்று அடி: இரண்டு அளவடி, ஈற்றடி சிந்தடி");
  else if (n >= 3 && n <= 7) {
    let lead = 1;
    while (lead < n && shape[lead] === m) lead += 1;
    if (lead < n && shape.slice(lead).every(count => count < m)) add("vendurai", "வெண்டுறை", "venpaa", "துறை", "மூன்று முதல் ஏழு அடி; முதல் அடிகள் ஒத்து, ஈற்றில் சில அடி சீர் குறைந்து வருவது");
  }

  if (n === 3 && equal) add("asiriya-thaazhisai", "ஆசிரியத் தாழிசை", "asiriyappaa", "தாழிசை", "மூன்று அடி, அளவொத்து வருவது", "ஒரு பொருள்மேல் மூன்று அடுக்கி வருவது சிறப்பு.");
  if (n === 4 && shape[0] === shape[3] && Math.min(...shape.slice(1, 3)) < shape[0]) add("asiriya-thurai", "ஆசிரியத் துறை", "asiriyappaa", "துறை", "நான்கு அடி; இடையிடை சீர் குறைந்து வருவது");
  if (n === 4 && equal && m >= 6) {
    const name = SEER_COUNT_TAMIL[m] ?? `${m} சீர்`;
    add("asiriya-viruttham", name + "க் கழிநெடிலடி ஆசிரிய விருத்தம்", "asiriyappaa", "விருத்தம்", "நான்கு அடி, ஒவ்வொன்றும் கழிநெடிலடி (ஆறு அல்லது மேற்பட்ட சீர்), அளவொத்து");
  }

  if (n >= 2 && new Set(shape.slice(0, -1)).size === 1 && shape[shape.length - 1] > shape[0]) add("kali-thaazhisai", "கலித்தாழிசை", "kalipaa", "தாழிசை", "இரண்டு அல்லது மேற்பட்ட அடி; ஈற்றடி மிக்கு, மற்றவை அளவொத்து");
  if (n === 4 && equal && m === 5) add("kalithurai", "கலித்துறை", "kalipaa", "துறை", "நான்கு அடி, ஒவ்வொன்றும் நெடிலடி (ஐந்து சீர்)");
  if (n === 4 && equal && m === 4) add("kaliviruttham", "கலிவிருத்தம்", "kalipaa", "விருத்தம்", "நான்கு அடி, ஒவ்வொன்றும் அளவடி (நான்கு சீர்)");

  if (n === 4 && equal && m === 2) add("vanjithurai", "வஞ்சித்துறை", "vanjipaa", "துறை", "நான்கு அடி, ஒவ்வொன்றும் குறளடி (இரண்டு சீர்)", "ஒரு பொருள்மேல் மூன்று அடுக்கி வந்தால் வஞ்சித்தாழிசை.");
  if (n === 4 && equal && m === 3) add("vanji-viruttham", "வஞ்சி விருத்தம்", "vanjipaa", "விருத்தம்", "நான்கு அடி, ஒவ்வொன்றும் சிந்தடி (மூன்று சீர்)");
  hits.sort((a, b) => b.thalaiShare - a.thalaiShare);
  return hits;
}
