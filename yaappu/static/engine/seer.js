// @ts-check

import { Seer } from "./models.js";

export const bitsKey = bits => bits.join(",");
export const IYARSEER = new Map([
  ["1,1", ["தேமா", "maa"]],
  ["0,1", ["புளிமா", "maa"]],
  ["1,0", ["கூவிளம்", "vila"]],
  ["0,0", ["கருவிளம்", "vila"]],
]);
export const VENSEER = new Map([
  ["1,1,1", ["தேமாங்காய்", "kaai"]],
  ["0,1,1", ["புளிமாங்காய்", "kaai"]],
  ["1,0,1", ["கூவிளங்காய்", "kaai"]],
  ["0,0,1", ["கருவிளங்காய்", "kaai"]],
  ["1,1,0", ["தேமாங்கனி", "kani"]],
  ["0,1,0", ["புளிமாங்கனி", "kani"]],
  ["1,0,0", ["கூவிளங்கனி", "kani"]],
  ["0,0,0", ["கருவிளங்கனி", "kani"]],
]);
export const EETRU_SEER = new Map([
  ["1", ["நாள்", "eetru"]],
  ["0", ["மலர்", "eetru"]],
  ["1,1", ["காசு", "eetru"]],
  ["0,1", ["பிறப்பு", "eetru"]],
]);
export const SEER_NAMES = new Map([...IYARSEER, ...VENSEER]);

export function classifySeer(asais, { eetru = false } = {}) {
  const bits = asais.map(a => a.bit);
  const key = bitsKey(bits);
  if (eetru && EETRU_SEER.has(key)) {
    const [name, seerClass] = EETRU_SEER.get(key);
    return new Seer({ asais, name, seerClass, eetru: true });
  }
  if (SEER_NAMES.has(key)) {
    const [name, seerClass] = SEER_NAMES.get(key);
    return new Seer({ asais, name, seerClass, eetru: false });
  }
  return new Seer({ asais, name: bits.join("+") || "?", seerClass: eetru ? "eetru" : "vila", eetru });
}

export const isMaa = bits => IYARSEER.get(bitsKey(bits))?.[1] === "maa";
export const isVila = bits => IYARSEER.get(bitsKey(bits))?.[1] === "vila";
export const isKaai = bits => VENSEER.get(bitsKey(bits))?.[1] === "kaai";
export const isKani = bits => VENSEER.get(bitsKey(bits))?.[1] === "kani";
export const isEetruShape = bits => EETRU_SEER.has(bitsKey(bits));

export function adiClass(nSeers) {
  if (nSeers <= 2) return "குறளடி";
  if (nSeers === 3) return "சிந்தடி";
  if (nSeers === 4) return "அளவடி";
  if (nSeers === 5) return "நெடிலடி";
  return "கழிநெடிலடி";
}
