#!/usr/bin/env node
// Rebuild tests/fixtures/parse-snapshots.json from the engine.
//
//   npm run snapshots            write the file and list what changed
//   npm run snapshots -- --check list what would change; exit 1 if anything would
//
// The snapshots pin the engine's full JSON output, so an accidental change fails
// `npm test`. After an intentional grammar change, run this and read the list of
// changed requests before committing: only the poems you meant to affect should move.
//
// Requests come from two places: the ones already in the file (the original set was
// collected from the old Python test suite) and every example poem on the analyser page.
import { readFile, writeFile } from "node:fs/promises";
import { isDeepStrictEqual } from "node:util";
import { pathToFileURL } from "node:url";
import vm from "node:vm";

import { parseVenpaa } from "../yaappu/static/engine/venpaa.js";

const FIXTURE = new URL("../tests/fixtures/parse-snapshots.json", import.meta.url);
const PAGE = new URL("../yaappu/static/alavi.html", import.meta.url);

export async function examplePoems() {
  const page = await readFile(PAGE, "utf8");
  const start = page.indexOf("  const K1 =");
  const end = page.indexOf("  /* ───────── storage", start);
  if (start < 0 || end < 0) throw new Error("example poems not found in alavi.html");
  const groups = vm.runInNewContext(page.slice(start, end) + "\nSAMPLES;");
  return groups.flatMap(g => g.items.map(x => ({ group: g.title, label: x.label, text: x.text })));
}

const key = r => JSON.stringify([r.text, r.ignore_gaps, r.meter]);

// Run only as a script, so tests can import examplePoems() without rewriting the fixture.
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await main();

async function main() {
  const check = process.argv.includes("--check");
  const old = JSON.parse(await readFile(FIXTURE, "utf8"));
  const requests = new Map();
  for (const r of old) {
    const sources = r.sources.filter(s => !s.startsWith("example: "));
    if (sources.length) requests.set(key(r), { text: r.text, ignore_gaps: r.ignore_gaps, meter: r.meter, sources });
  }
  for (const e of await examplePoems()) {
    const r = { text: e.text, ignore_gaps: false, meter: null, sources: [] };
    const k = key(r);
    if (!requests.has(k)) requests.set(k, r);
    requests.get(k).sources.push(`example: ${e.group} / ${e.label}`);
  }

  const oldByKey = new Map(old.map(r => [key(r), r]));
  const next = [...requests.values()]
    .map(r => ({ ...r, result: parseVenpaa(r.text, { ignoreGaps: r.ignore_gaps, meter: r.meter }).toDict() }))
    .sort((a, b) => (a.text < b.text ? -1 : a.text > b.text ? 1 : 0) || a.ignore_gaps - b.ignore_gaps || (a.meter ?? "").localeCompare(b.meter ?? ""));

  const changed = next.filter(r => !isDeepStrictEqual(oldByKey.get(key(r))?.result, r.result));
  const removed = old.filter(r => !requests.has(key(r)));
  for (const r of changed) console.log(`${oldByKey.has(key(r)) ? "changed" : "added  "}  ${r.sources[0]}`);
  for (const r of removed) console.log(`removed  ${r.sources[0]}`);
  console.log(`${next.length} snapshots: ${changed.length} changed or added, ${removed.length} removed.`);

  if (check) process.exit(changed.length || removed.length ? 1 : 0);
  await writeFile(FIXTURE, JSON.stringify(next, null, 2) + "\n");
  console.log(`Wrote ${FIXTURE.pathname}`);
}
