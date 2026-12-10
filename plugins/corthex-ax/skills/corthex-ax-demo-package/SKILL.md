---
name: corthex-ax-demo-package
description: Stage 6 of a CORTHEX AX engagement. Use when building the demo skill packages for a client presentation, one skill folder per demonstrated flow with scripts, templates and virtual data, testing them on normal and exception paths, and packaging them as zips to upload to the assistant app for recording; also when making virtual demo data or checking that demo data carries no real names or addresses.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.2.0"
---

# AX demo packages

Stage 6 of `corthex-ax`. Each demonstrated flow from the task design becomes one skill folder that runs in the real assistant app on virtual data. The skill is the thing the client's staff will later install, so it is built as a product, not as a screen mock.

## Steps

1. From the task design (stage 5), list the flows to demonstrate, their inputs, outputs, scripts, approval point and the exact chat lines the presenter will type. Fix the expected results first (amounts, dates, file names, what stops) in an expected-results file ([assets/expected-results.md](assets/expected-results.md)).
2. Make the virtual data with [scripts/seed_virtual_data.py](scripts/seed_virtual_data.py): one case, virtual company and person names, addresses under the reserved `.invalid` domain, files in the client's real formats ([references/virtual-data.md](references/virtual-data.md)).
3. Start each skill with [scripts/new_demo_skill.py](scripts/new_demo_skill.py). It writes the folder layout and a SKILL.md with the guard sections every demo skill needs ([references/package-rules.md](references/package-rules.md)).
4. Put every number in a script and every file in a template; the skill's instructions tell the model to run the scripts and copy only what they print. A verify script gates each output.
5. Test the normal path and the exceptions ([references/testing.md](references/testing.md)). The example engagement had 22 checks for three skills: 6 normal, 16 exception and regression.
6. Package each skill with [scripts/package_skill.py](scripts/package_skill.py): one zip per skill, its top folder equal to the skill name, no test answers or reference results inside, a SHA-256 manifest for the whole package.
7. Rehearse in the real app on the recording machine before filming: skills on, code execution on, connector tools limited to read and draft, the send tools blocked ([references/testing.md](references/testing.md) section 3).
8. Gate: the user accepts the rehearsal result. Hand the packages and the expected results to stage 8 (`corthex-ax-demo-recording`).

```bash
python3 '<skill>/scripts/seed_virtual_data.py' case.json --out demo-data/
python3 '<skill>/scripts/seed_virtual_data.py' --check demo-data/ --deny-list real-names.txt
python3 '<skill>/scripts/new_demo_skill.py' sales-quote --title '매출 견적서 만들기' --description '...' --out skills/
python3 '<skill>/scripts/package_skill.py' skills/sales-quote --out zips/ --max-description 200
```

## Rules

- Real app, real connectors, virtual data. No screen mock-ups of the app and no results pasted in before recording; each take runs the scripts again.
- The AI never gets a send tool. A demo skill makes drafts; a person sends. Where a connector's send tools cannot be blocked, switch the connector off and attach files by hand, and say so in the narration.
- Cost prices and margins stay in a folder shared only with sales and executives; engineers' files carry no prices. The skill writes priced and unpriced outputs to separate folders.
- Test answers (observations used only by tests, reference results) never go into the app or the demo drive.
- Templates keep their formats, formulas and merged cells; scripts fill value cells only.

## Example

[examples/sales-quote-skill.md](examples/sales-quote-skill.md) is the example engagement's quote-to-order demo skill: its file tree, SKILL.md, expected amounts and test list.

## Hand-off

- To stage 7 (`corthex-ax-deck`): the real SKILL.md and verify script excerpts for the code slide, and each flow's node IDs for the cue table.
- To stage 8 (`corthex-ax-demo-recording`): the per-skill zips, the demo data folders, the exact chat lines, the expected results and the cue table to fill with real seconds.
