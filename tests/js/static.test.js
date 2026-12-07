import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import vm from "node:vm";

const read = name => readFile(new URL(`../../yaappu/static/${name}`, import.meta.url), "utf8");

test("static entry pages exist", async () => {
  for (const [file, text] of [["index.html", "தமிழ்ப் பாடலின்"], ["alavi.html", "யாப்பு அளவி"], ["ilakkanam.html", "யாப்பு இலக்கணம்"], ["urimangal.html", "Apache License 2.0"]]) {
    assert.ok((await read(file)).includes(text), file);
  }
});

test("analyser uses the local module engine without fetch", async () => {
  const page = await read("alavi.html");
  assert.ok(page.includes('import { parseVenpaa } from "./engine/venpaa.js"'));
  assert.ok(page.includes("parseVenpaa(text, { ignoreGaps"));
  assert.ok(!page.includes('fetch("/parse"'));
  assert.ok(!page.includes("/parse"));
});

test("all static assets and internal links are relative", async () => {
  for (const file of ["index.html", "alavi.html", "ilakkanam.html", "urimangal.html"]) {
    const page = await read(file);
    assert.ok(!/(?:href|src)="\/(?!\/)/.test(page), file);
    // Links built in script must be relative too, or they 404 under the GitHub Pages subfolder.
    assert.ok(!/["'`]\/(?:alavi|ilakkanam|urimangal|index|parse|engine|theme|ui|icons)\b/.test(page), file);
  }
  const ui = await read("ui.js");
  assert.ok(ui.includes('const DOCS = "./ilakkanam.html"'));
  assert.ok(ui.includes('href="./urimangal.html"'));
});

test("old landing-page hashes still reach the analyser", async () => {
  const page = await read("index.html");
  assert.ok(page.includes('location.replace("./alavi.html" + location.hash)'));
  assert.ok(page.includes("hashchange"));
});

test("example library contains 33 poems", async () => {
  const page = await read("alavi.html");
  const start = page.indexOf("  const K1 =");
  const end = page.indexOf("  /* ───────── storage", start);
  const samples = vm.runInNewContext(page.slice(start, end) + "\nSAMPLES;");
  assert.equal(samples.flatMap(group => group.items).length, 33);
});

test("grammar, icons and shared UI remain available", async () => {
  assert.ok((await read("ilakkanam.html")).includes('id="twoway"'));
  assert.ok((await read("icons.js")).includes('id="i-scan-search"'));
  assert.ok((await read("theme.css")).includes("--poem"));
  assert.ok((await read("ui.js")).includes("YaappuUI"));
});

test("browser engine modules have no Node-only imports", async () => {
  const engine = new URL("../../yaappu/static/engine/", import.meta.url);
  const { readdir } = await import("node:fs/promises");
  for (const file of await readdir(engine)) {
    if (!file.endsWith(".js")) continue;
    const source = await readFile(new URL(file, engine), "utf8");
    assert.ok(!/from ["']node:/.test(source), file);
  }
});
