#!/usr/bin/env node
// motion-scan: static motion check of a project's source files, offline.
//
// Runs only the scan engine of transitions.dev's Motion Agent, copied unchanged in
// ../originals/transitions-dev/agent/lib/ (MIT, Copyright (c) 2026 Jakub Antalik /
// Transitions.dev; see ../originals/transitions-dev/SOURCE.md and LICENSE).
// It never loads the original CLI (agent/bin), whose plain `scan` installs a skill
// into ~/.claude/skills and edits ~/.codex/AGENTS.md, and never loads lib/fix.mjs,
// the paid hosted fix that calls api.transitions.dev. Nothing here opens a socket
// or writes outside --out.
//
// Usage: node motion-scan.mjs <folder> [--json] [--all] [--out <file>]
//   <folder>  the source to scan (HTML, CSS, JS/TS, JSX/TSX, Vue, Svelte files)
//             use a trusted local directory; the upstream scanner follows file symlinks
//   --all     also print the rules that measure against transitions.dev's own
//             catalogue (off-scale, recipe-mismatch, recipe-available)
// Exit code: 0 no findings kept, 1 findings kept, 2 could not run.

import { resolve } from "node:path";
import { statSync, writeFileSync } from "node:fs";
import { parseArgs } from "node:util";

import { scan } from "../originals/transitions-dev/agent/lib/scan.mjs";
import { runRules } from "../originals/transitions-dev/agent/lib/rules.mjs";
import { collectFiles } from "../originals/transitions-dev/agent/lib/walk.mjs";

let args;
try {
  args = parseArgs({
    allowPositionals: true,
    options: { json: { type: "boolean" }, all: { type: "boolean" }, out: { type: "string" } },
  });
  if (args.positionals.length !== 1 || !statSync(args.positionals[0]).isDirectory()) {
    throw new Error("expected one source directory");
  }
} catch (error) {
  console.error("usage: node motion-scan.mjs <folder> [--json] [--all] [--out <new file>]");
  console.error("Use a trusted local source directory without external symlinks.");
  console.error(error.message);
  process.exit(2);
}
const folder = resolve(args.positionals[0]);
const { json, all, out: outputFile } = args.values;

// These rules compare against transitions.dev's token scale and recipe catalogue,
// whose snippets this harness cannot ship. Our values are in references/motion-values.md.
const CATALOGUE_RULES = new Set(["off-scale", "recipe-mismatch", "recipe-available"]);
const DURATION_RULES = new Set(["slow-duration", "hardcoded-duration"]);
// The pinned scanner names standalone recipe tokens in the finding message.
// An explicit transition direction distinguishes them from holds and delays.
const TRANSITION_TOKEN = /\(--[\w-]+-(?:open|close|in|out|enter|exit|expand|collapse|return|uncheck)(?:-dur(?:ation)?)?\):/;

function site({ path, line }) {
  return JSON.stringify([path, line]);
}

function durationFindings(findings, folder) {
  // Upstream suppresses generic duration warnings at sites where it reports a
  // recipe-specific adjustment. Restore them when the adjustment is filtered out.
  const overrides = findings.filter((finding) => finding.rule === "off-scale");
  if (!overrides.length) return [];
  const overriddenSites = new Set(overrides.map(site));
  const restored = runRules(collectFiles(folder)).filter((finding) =>
    overriddenSites.has(site(finding)) && DURATION_RULES.has(finding.rule));
  const slowSites = new Set(restored.filter((finding) => finding.rule === "slow-duration").map(site));
  for (const finding of overrides) {
    const measuredDirection = / (?:open|close)$/.test(finding.usage)
      && finding.message.startsWith(`${finding.usage}:`);
    if (slowSites.has(site(finding)) || !(measuredDirection || TRANSITION_TOKEN.test(finding.message))) continue;
    const duration = /^(\d+(?:\.\d+)?|\.\d+)(ms|s)$/.exec(finding.from);
    if (!duration) continue;
    const milliseconds = Number(duration[1]) * (duration[2] === "s" ? 1000 : 1);
    if (milliseconds <= 1000) continue;
    restored.push({
      rule: "slow-duration", severity: "warn", path: finding.path, line: finding.line,
      message: `Opening or closing takes ${finding.from}. Check it against the project's motion values.`,
    });
    slowSites.add(site(finding));
  }
  return restored;
}

let result;
let kept;
let setAside;
try {
  result = scan(folder);
  kept = result.findings.filter((f) => all || !CATALOGUE_RULES.has(f.rule));
  setAside = result.findings.length - kept.length;
  if (!all) kept.push(...durationFindings(result.findings, folder));
} catch (e) {
  console.error("motion-scan could not run: " + e.message);
  process.exit(2);
}
const counts = {};
for (const f of kept) counts[f.rule] = (counts[f.rule] || 0) + 1;
const out = {
  tool: "motion-scan (transitions-agent 0.12.0 scan engine, offline)",
  folder,
  scannedFiles: result.scannedFiles,
  counts,
  findings: kept.map(({ rule, severity, path, line, message }) => ({ rule, severity, path, line, message })),
  setAside,
};

const text = json
  ? JSON.stringify(out, null, 1)
  : [
      `motion-scan ${out.folder} (${out.scannedFiles} files)`,
      ...out.findings.map((f) => `  [${f.rule}] ${f.path}:${f.line}  ${f.message}`),
      `kept ${out.findings.length}, set aside ${out.setAside} catalogue findings` + (all ? "" : " (--all shows them)"),
    ].join("\n");
try {
  if (outputFile !== undefined) writeFileSync(outputFile, text + "\n", { flag: "wx" });
  else console.log(text);
  process.exitCode = out.findings.length ? 1 : 0;
} catch (error) {
  console.error("motion-scan could not write the report: " + error.message);
  process.exitCode = 2;
}
