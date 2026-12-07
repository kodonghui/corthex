# REA (Reverse Engineer Anything): can it be used for study and tool analysis?

[한국어](2026-12-07-rea-evaluation.ko.md)

Checked on 2026-12-06 (UTC). Subject: `rea-agents` 7.0.0. No code changes; this document is the only addition. It was written as one row of [External skills and tools: decision table and plan](../external-skills-plan.md).

## Conclusion

- **Decision: (c) rebuild the ideas only.** REA does not become a dependency of CORTHEX and is not forked. What it does well in recording evidence and in designing an installer is rebuilt on the CORTHEX side.
- The official source is confirmed. The repository, the npm package and the domain point at each other, and the npm package carries a provenance attestation saying the repository's release workflow built it.
- No real setting was changed. Installation and trials ran only inside a Docker container with no network and a fake home folder.
- On the targets tried (our own JavaScript source, the scripts of an MIT tool, a local screen of ours) the gain was small. For readable source `grep` was more accurate, and the web tools return no CSS values.
- Native binary decompilation, which REA presents as its main strength, was not tried. No analysis engine (Hopper, Ghidra, IDA, Kuna) is on this computer, and paid decompilers were outside this task.

## 1. Checking the official source

| Checked | Result | Evidence |
| --- | --- | --- |
| Repository | `github.com/morluto/rea`, MIT, created 2026-04-14, homepage field `https://rea.tools` | `gh api repos/morluto/rea` |
| Stars | 491,151 (not the 480 thousand that was passed on). Forks 118,573, watchers 1,825, commits 12,779, open issues 650, open pull requests 628 | `gh api repos/morluto/rea`, `gh api graphql`, the `Link` header of the commit list |
| Sample of starring accounts | Not checked. The list request returned 404 for this repository and for a control (`facebook/react`) | `gh api repos/<owner>/<repo>/stargazers` |
| LICENSE | MIT, the copyright notice names the repository owner's account. One commit touches the file: the first commit `729d3e927c` (2026-04-14) | `gh api 'repos/morluto/rea/commits?path=LICENSE'` |
| npm package | `rea-agents`, latest 7.0.0 (2026-11-30), 37 versions, first published 2026-07-12, `repository` is `git+https://github.com/morluto/rea.git`, one maintainer account | `https://registry.npmjs.org/rea-agents` |
| npm publisher | GitHub Actions trusted publisher (OIDC). SLSA v1 provenance: `.github/workflows/release.yml` of `morluto/rea`, commit `fc6867c5…`, GitHub-hosted runner | `https://registry.npmjs.org/-/npm/v1/attestations/rea-agents@7.0.0` |
| Tag and commit | The tag `rea-agents-7.0.0` points at the same commit `fc6867c514` | `gh api repos/morluto/rea/tags` |
| Downloaded file | 49,411,442 bytes. Its SHA-512 equals the registry's `integrity` and the subject digest of the attestation | `openssl dgst -sha512`, `sha512sum` |
| Domain | `rea.tools` is answered by Cloudflare. Its first page links to `github.com/morluto/rea` (3 places) and npm `rea-agents` (1 place). The repository's `website/wrangler.toml` names `rea.tools` as the production domain | `curl -sI https://rea.tools/`, `gh api …/website/wrangler.toml` |
| Downloads | 1,359,047 in the last month, 286,688 in the last week | `https://api.npmjs.org/downloads/point/last-month/rea-agents` |

**Warning about fake repositories.** No sentence in the README, the Korean README or SECURITY.md speaks of fakes or impersonation directly. What the README has is one sentence naming the three official sources: "Get REA only from this repository, rea.tools or the rea-agents npm package."

**Repositories with similar names.** The top search results are three repositories about REA from other accounts (5,394, 4,602 and 1,143 stars). They were not opened one by one. Installing only from the three sources above is enough.

**How to read the star count.** The number is what the GitHub API returned. Whether 490 thousand stars eight months after creation is organic growth cannot be told from this check. Provenance and the hash comparison, not the star count, are the evidence used for the official source.

## 2. What installation downloads and changes

The package files were unpacked and read before anything ran. Then setup was run in a fake home and the differences were recorded.

**What it downloads**

- One npm package. Unpacked it is 225 MB (`du`) in 11,130 files (the registry's count). Its 44 runtime dependencies are inside the package (`bundleDependencies`).
- The lifecycle scripts in `package.json` are `prepack` and `prepublishOnly` only. There is no `preinstall`, `install` or `postinstall` that runs by itself at install time.
- The optional dependency `frida` 17.23.2 is not in the package. An npm install fetches it separately. This trial unpacked the downloaded file and ran it directly, so `frida` was not fetched.
- It needs Node.js 22.23.4 or later, 24.22.1 or later, or 26.12.1 or later.
- The skill text says setup installs no other program such as Node.js, Ghidra or IDA. Only Hopper can be installed, after a separate approval (installation guide). Hopper is proprietary software, so this trial did not ask for it, and the plan did not include it.

**What it changes** (`rea setup --client claude_code --client codex --yes`, fake home)

| Path | Change |
| --- | --- |
| `~/.claude.json` | Adds `mcpServers.rea` (absolute paths of `node` and `scripts/rea.mjs`, argument `mcp`). Existing entries keep their values, with their line breaks rewritten |
| `~/.codex/config.toml` | Adds `[mcp_servers.rea]`, `startup_timeout_sec = 30`, `tool_timeout_sec = 450` |
| `~/.claude/skills/reverse-engineer-anything/` | 9 skill files |
| `~/.agents/skills/reverse-engineer-anything/` | The same 9 skill files |
| `~/.claude.json.rea.backup`, `~/.codex/config.toml.rea.backup` | Backups with the same bytes as the originals |

- `--dry-run` printed the plan only, and the file hashes in the fake home stayed the same.
- When `CLAUDE_CONFIG_DIR` is set, it writes to that folder's `.claude.json` and `skills` (installation guide).
- Registration is per user. Every project and session that uses the profile then sees REA's tools.
- On Linux, `install.sh` installs with `npm install --global --prefix "$HOME/.local"` and then starts `rea setup` when a terminal is available.

**Removal** (`rea uninstall`, fake home)

- The registrations in both configuration files and the files in both skill folders were removed.
- `config.toml` had the same bytes as the original again. `.claude.json` had the same content as the original, with different line breaks.
- Left behind: 2 `.rea.backup` files, 2 `.rea.backup.<sha256>.recovery` files and 2 empty `skills` folders.

**What was really changed on this computer, and what was undone**

| Done | Undone |
| --- | --- |
| Configuration files of Claude, Codex and other bots | Not changed. Nothing to undo |
| The package, copies of the targets, the fake home and result files in the session's temporary folder (about 0.5 GB in all) | Deleted |
| Docker images `rea-trial:local` (333 MB) and `rea-trial-web:local` (1.48 GB) built | Deleted |
| `node:24.22.3-bookworm-slim` pulled | Kept: it has the same ID as the image that was listed before the trial |

## 3. Trials

Everything ran through the CLI in a container started with `--network none`. Every command finished without a network, which matches the README's statement that analysis runs locally, for this range of commands. The computer has 16 cores and 94 GB of memory.

| Target | Command | Input | Time | Result |
| --- | --- | --- | --- | --- |
| A copy of the NEXUS server source (without `node_modules`) | `analyze-javascript-application` | 213 files, 5,156,011 bytes, 195 JavaScript files | 158 s | Complete evidence 200,390,988 bytes, summary given to the conversation 16,319 bytes, 54,872 unknowns in the semantic graph |
| The same evidence | `inspect-analysis-view` | The 200 MB file above | Failed with the default heap; 33 to 52 s with a 12 GB heap | About 12 KB per page |
| The same evidence, route list | `javascript-routes` view | | 33 s | 2 candidates, both in a test file. `src` holds 44 path templates (`grep`) |
| The same target | `audit-release-exposure` | | 2.9 s | Of 10 checks: `unknown` 7, `not_observed` 2, `not_assessed` 1 |
| `skills/floorplan` of the MIT tool `haydenschmitty/floorplan` (commit `94f81b46`) | `analyze-javascript-application --semantic-analysis structure-only` | 39 files, 2,675,189 bytes | 104 s | Evidence 830,105 bytes. 117 nodes (among them 67 modules, 37 assets, 8 endpoints), 166 edges (among them `imports` 113, `contains` 40, `calls` 9). The evaluation's record does not name the kinds of the other 5 nodes and 4 edges |
| A small private MCP project | `analyze-javascript-application` | 11 files, 67,286 bytes | 11 s | Evidence 15,147,689 bytes. 82 module nodes, 109 `imports` edges |
| A local test screen of ours (headless Chromium, loopback) | `inspect-web-page`, `capture-web-screenshot` | 1 screen | 0.6 s, 0.2 s | 39 DOM nodes (names and attribute names), 17 accessibility nodes, 1 script, a 1440×757 PNG. No CSS values |

The first run failed because the container had no `ps`. The error carried a code (`capability_unavailable`), the cause, how to fix it and where the evidence gathered so far was kept. It passed once `procps` was added.

**Not tried.** Native decompilation, Electron apps and ASAR, Android, Frida, and use through an MCP server attached to an agent session. Nothing was run against other people's sites or apps.

## 4. Evaluation for study

**What it explains.** REA explains nothing by itself. It returns facts taken from the target as evidence records, and the agent does the explaining. So the quality of an explanation depends on the agent and on the question.

**Marking of evidence and limits.** Usable. Every result carries these.

- The SHA-256 of the target, the result's identifier and its parent result's identifier
- `confidence` (such as `derived`, `high`, `medium`) and `authority` (such as `shipped-artifact`, `static-relationship-inference`)
- `coverage`: how many of how many were examined, whether it was cut, whether another page follows
- `limitations` and `unknowns`, for example "static paths do not prove runtime execution" and "do not read what was not found as absent"

Its weak point is volume. The same 19 limitation sentences come back whole with every result, so in a 12 KB response the actual value was one line.

**It does not fit readable source.** Asked for the routes of NEXUS, REA found 2; `grep` over the same folder finds 44. NEXUS uses its own router table. REA's own skill text also says to skip REA for the analysis of a source repository. To understand how an MIT tool is built, reading the source is better.

**It cannot be used for design research.** The descriptions of the 274 tools never say computed style, stylesheet, font or contrast, and the actual results held no font size, colour or spacing value. What the web tools give is DOM structure, the accessibility tree, scripts, network records, captures and the pixel difference between two captures. Measuring the CSS of a public screen belongs to the approach of `corthex-uxui`'s `page-check.js`.

**Speed.** Seconds for a small target, two to three minutes for a few megabytes of JavaScript. In the two runs with default settings the complete evidence grew to 39 times (NEXUS) and 225 times (the small private MCP project) the size of the source, so reading a large evidence file again took over 30 seconds and a large heap. The run with `--semantic-analysis structure-only` (Floorplan's skill folder) gave evidence about 0.31 times the size of its source.

**Cost.** REA itself calls no model. No model API address, API key name or telemetry library name was found in REA's code. What it costs is the agent's tokens.

- All tool definitions together (name, description and input schema; the 71,723 bytes of output schemas are not counted) are 412,392 bytes. At the 3 bytes per token REA uses for its estimates, that is about 137 thousand tokens. A client that reads tool definitions only when needed pays less [estimate].
- One result is limited to 32,768 bytes by default (about 11 thousand tokens); beyond that it gives a summary and how to read the rest.
- Setup can choose tool families (`--tool-families`) or load tools on demand (`--tool-catalog-profile hot-cold`). Neither was tried.
- The cost of using it from an agent session on a subscription was not measured.

**Risks**

| Risk | Detail |
| --- | --- |
| Global settings | Setup registers per user. Where several bots share a profile, every session gains 274 tools |
| Range of tools | 42 of the 274 are marked as possibly destructive (`destructiveHint`). They include tools that install or remove an app on a device and tools that attach to a process |
| Instructions inside a target | Strings in the analysed target can read like instructions to the agent. REA marks content that came from the target and tells the agent not to follow it |
| Law and terms | Reverse engineering someone else's program can be forbidden by its terms or by law. REA's DISCLAIMER also leaves checking the authorization to the user |
| Proprietary engines | Hopper, IDA and JEB are proprietary programs under their own license agreements. REA grants no license for them (REA's THIRD_PARTY_NOTICES) |
| Pace of change | 37 versions in about five months on npm, and 12,779 commits in eight months in the repository. Pin the version when using it |
| Disk and memory | Evidence accumulates in `~/.cache/rea`. One 5 MB target produced 200 MB |
| Popularity figures | Whether the star and download counts are organic was not checked |

## 5. Where it goes in CORTHEX

| Stage or skill | Goes in | Stays out |
| --- | --- | --- |
| `corthex-study` | The evidence record: for each claim, the kind of source, the confidence, the range examined, the limits and the unknowns | Running REA itself |
| 12 QA (`corthex-build`) | An install-and-remove round trip test, a check of what a release exposes, a comparison of screen captures | The REA MCP server |
| `corthex-uxui` reference measurement | A read-only script that measures the type, spacing and colour of a public screen (newly written) | REA's web tools |

The core plugin `corthex` holds skills and standard-library Python scripts only. REA needs Node.js and a 225 MB package, so it does not fit that rule.

## 6. Ideas

| # | What | Where | Difficulty |
| --- | --- | --- | --- |
| 1 | Reference measurement: count the type scale, line heights, spacing units, number of colours, corner radii and shadows of a public screen, read-only. It counts values only and takes none of the screen's copy, images or code | A `corthex-uxui` script (next to `page-check.js`) | Medium |
| 2 | Evidence columns: for each claim, the kind of source, the confidence and the range examined (how many of how many) | `corthex-study` structure reference | Low |
| 3 | A fixed "Unknowns" section at the end of a page, and wording that keeps "not found" apart from "absent" | `corthex-study` writing reference | Low |
| 4 | Install-and-remove round trip test: install in a fake home, record the difference, remove, compare bytes with the original | Tests of `corthex-memory` and `corthex-nexus`, and 12 QA | Medium |
| 5 | A check before adopting an outside tool: cross-check repository, package and domain, provenance, hash comparison, lifecycle scripts | A reference of the shared `corthex` skill; common columns of the decision table for outside skills and tools | Medium |
| 6 | Release exposure check: whether source maps, debug files or credential markers went into a release | 12 QA release gate | Medium |
| 7 | The ratio of changed pixels between two screen captures | `corthex-uxui` or 12 QA | Medium to high |
| 8 | A size budget for results: keep a large result in a file and pass on only a summary and how to read the rest | The `corthex-nexus` hub, the session-start context of `corthex-memory` | Low to medium |
| 9 | A mark and wording that content from a target is data, not instructions | The shared `corthex` principles, `corthex-memory` recall, the `corthex-uxui` interaction check | Low |
| 10 | In a version comparison, never read missing data as "unchanged" | `corthex-build` release comparison | Medium |
| 11 | Checking a reimplementation: rebuild a studied algorithm and compare it with the original on a fixed set of cases, without widening a pass into full equivalence | `corthex-study` experiments reference | Medium |
| 12 | An error output format: code, category, whether a retry is safe, how to fix it | `hub.py` and the memory scripts | Low |
| 13 | Separate commands for diagnosis (read-only) and for setup (plan, approval, apply, backup) | Review of the `corthex-memory` command design | Low |
| 14 | Public case studies (such as the dinosaur game's speed rule) as study topics for a first look at reverse engineering | The study list of the private personal plugin | Low |

In order of value: 1, 2 with 3, 4, 5, 6.

## 7. The decision table row

| Tool | Decision | Reason (with the license basis) | Where | Value | Cost | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| REA (`morluto/rea`, `rea-agents` 7.0.0) | (c) Rebuild the ideas only | It is MIT, so using, changing and redistributing it are all allowed, provided the notice is kept. The license is no obstacle. The reason to keep it out is fit: it does not match the rule that the core plugin holds skills only, setup changes global settings, and the gain on the targets tried was small. A fork is not made because there is no reason to follow 12,779 commits | Ideas go to the shared `corthex` (`corthex-study`, `corthex-build`, `corthex-uxui`). A way to run REA directly goes to the private personal plugin, if it is ever needed | Ideas medium, direct use low | Around half a day per idea [estimate] | Low with ideas only, medium with a global install |

**Counterargument.** REA's strengths, native binaries and Electron apps without source, were not tried. If the goal of the study is binary reverse engineering itself, (a), using it directly at a pinned version inside a container together with the open-source engine Ghidra (Apache-2.0 according to REA's THIRD_PARTY_NOTICES), can be right for personal use. Even then it does not become a dependency of a CORTHEX plugin.

## Unknowns

- Whether the starring accounts are real users
- The quality and speed of native decompilation results
- Token use and the quality of explanations when attached to an agent session
- What each of the similarly named repositories is
- How many tokens the tool family selection and the `hot-cold` setting really save
