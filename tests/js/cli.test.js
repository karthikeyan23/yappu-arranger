import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import test from "node:test";

const exec = promisify(execFile);
const CLI = fileURLToPath(new URL("../../yaappu/static/cli.js", import.meta.url));
const run = (args, input) => exec(process.execPath, [CLI, ...args], { encoding: "utf8", input });

test("CLI prints notation and grammar details", async () => {
  const { stdout } = await run(["அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு"]);
  for (const text of ["அக|ர", "மலர்", "மாத்திரை", "அசை", "இயற்சீர் வெண்டளை", "அளவடி"]) assert.ok(stdout.includes(text));
});

test("CLI reports a broken thalai", async () => {
  const { stdout } = await run(["கசடறக் கற்க கற்பவை கற்றபின் நிற்க அதற்குத் தக"]);
  assert.ok(stdout.includes("திருத்தங்கள்"));
  assert.ok(stdout.includes("தளை தட்டுகிறது"));
  assert.ok(stdout.includes("பாக்கள் ஒப்பீடு"));
});

test("CLI continuous flag", async () => {
  const { stdout } = await run(["--continuous", "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக"]);
  assert.ok(stdout.includes("வெண்பா"));
});

test("CLI JSON", async () => {
  const { stdout } = await run(["--json", "அகர"]);
  const result = JSON.parse(stdout);
  assert.ok("notation" in result);
  assert.ok("seers" in result);
});

test("CLI reads standard input", async () => {
  const child = execFile(process.execPath, [CLI], { encoding: "utf8" }, (error, stdout) => {
    assert.ifError(error);
    assert.ok(stdout.includes("வெண்பா"));
  });
  child.stdin.end("கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக");
  await new Promise((resolve, reject) => child.on("close", code => code === 0 ? resolve() : reject(new Error(`exit ${code}`))));
});

test("CLI rejects empty input", async () => {
  await assert.rejects(run(["  "]), error => error.code === 2 && error.stderr.includes("empty input"));
});

test("CLI help", async () => {
  const { stdout } = await run(["--help"]);
  assert.ok(stdout.includes("Usage: yaappu"));
  assert.ok(!stdout.includes("--serve"));
});
