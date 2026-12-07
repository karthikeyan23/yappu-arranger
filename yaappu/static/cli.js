#!/usr/bin/env node

import { readFileSync, realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { parseVenpaa } from "./engine/venpaa.js";

const HELP = `Usage: yaappu [--json] [--continuous] [text]

Tamil Yaappu acoustic parser (Venpaa, Asiriyappa, Kalippa, Vanjippa).
Spaces mark words and newlines mark adi. Reads standard input when text is omitted.

Options:
  --json        Print ParseResult JSON
  --continuous  Ignore spaces and newlines in the input
  -h, --help    Show this help
`;

export async function main(argv = process.argv.slice(2)) {
  let json = false;
  let continuous = false;
  let text = null;
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--json") json = true;
    else if (arg === "--continuous") continuous = true;
    else if (arg === "--help" || arg === "-h") {
      process.stdout.write(HELP);
      return 0;
    } else if (arg === "--") {
      if (i + 1 < argv.length) text = argv.slice(i + 1).join(" ");
      break;
    } else if (arg.startsWith("-")) {
      process.stderr.write(`unknown option: ${arg}\n${HELP}`);
      return 2;
    } else if (text === null) text = arg;
    else {
      process.stderr.write("yaappu accepts one text argument; quote the verse\n");
      return 2;
    }
  }

  if (text === null) {
    if (process.stdin.isTTY) {
      process.stdout.write(HELP);
      return 2;
    }
    text = readFileSync(0, "utf8");
  }
  text = text.trim();
  if (!text) {
    process.stderr.write("empty input\n");
    return 2;
  }

  const result = parseVenpaa(text, { ignoreGaps: continuous });
  if (json) {
    console.log(JSON.stringify(result.toDict(), null, 2));
    return 0;
  }

  console.log(result.notation);
  if (result.paa.tamil) {
    const mark = { fits: "✓", near: "≈", none: "✗", fragment: "…" }[result.paa.status] || "·";
    console.log(`${mark} ${result.paa.tamil}` + (result.paa.osai ? ` · ${result.paa.osai}` : ""));
  }
  if (result.paavinam.length) {
    console.log("\nபாவினம் (அடி வடிவம்):");
    for (const hit of result.paavinam) {
      const extra = hit.thalaiNote ? ` · ${hit.thalaiNote}` : "";
      console.log(`  ${hit.tamil} — ${hit.familyTamil} இனம் · ${hit.shape.join("+")} சீர்${extra}`);
    }
  }
  if (result.violations.length) {
    console.log("\nதிருத்தங்கள்:");
    for (const violation of result.violations) console.log(`  ${violation.severity === "error" ? "●" : "○"} ${violation.message}`);
  }
  if (result.reports.length > 1) {
    console.log("\nபாக்கள் ஒப்பீடு:");
    for (const report of result.reports) {
      const verdict = report.fits ? "பொருந்தும்" : `${report.errors} மீறல்`;
      console.log(`  ${report.tamil}: ${verdict}` + (report.notes ? ` (குறிப்பு ${report.notes})` : ""));
    }
  }
  if (result.maathirai.length) {
    console.log("\nமாத்திரை:");
    console.log("  " + result.maathirai.map(m => `${m.glyph} ${m.tamil}(${Number.isInteger(m.clock) ? m.clock.toFixed(1) : m.clock})`).join(" · "));
  }
  if (result.asais.length) console.log("\nஅசை:\n  " + result.asais.map(a => `${a.glyphs} ${a.template}`).join(" · "));
  if (result.seers.length) console.log("\nசீர்கள்: " + result.seers.map(s => s.name).join(" · "));
  if (result.thalai.length) {
    console.log("\nதளை:");
    for (const link of result.thalai) console.log(`  ${link.satisfied ? "✓" : "·"} ${link.label} (${link.algorithm}): ${link.prevName} → ${link.rule} → ${link.nextName}`);
  }
  if (result.adis.length) {
    console.log("\nஅடி:");
    for (const adi of result.adis) console.log(`  ${adi.index + 1} ${adi.name} (${adi.seers.length} சீர்)`);
  }
  if (result.thodai.length) {
    console.log("\nதொடை:");
    for (const hit of result.thodai) {
      const indices = hit.seerIndices.map(i => i + 1).join(",");
      console.log(`  ${hit.tamil}: ${hit.value} (சீர் ${indices})` + (hit.pattern ? ` · ${hit.pattern}` : ""));
    }
  }
  if (result.kutriyal.length) {
    console.log("\nகுற்றியலுகரம்:");
    for (const decision of result.kutriyal) console.log(`  ${decision.glyph} @ ${decision.tokenIndex}: ${decision.reading}`);
  }
  return 0;
}

if (process.argv[1] && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = await main();
}
