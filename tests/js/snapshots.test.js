import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

import { parseVenpaa } from "../../yaappu/static/engine/venpaa.js";

const snapshots = JSON.parse(await readFile(new URL("../fixtures/parse-snapshots.json", import.meta.url), "utf8"));

for (const [index, snapshot] of snapshots.entries()) {
  test(`Python snapshot ${index + 1}: ${snapshot.sources[0]}`, () => {
    const actual = parseVenpaa(snapshot.text, {
      ignoreGaps: snapshot.ignore_gaps,
      meter: snapshot.meter,
    }).toDict();
    assert.deepStrictEqual(actual, snapshot.result);
  });
}
