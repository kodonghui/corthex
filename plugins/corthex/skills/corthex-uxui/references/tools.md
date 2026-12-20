# Choosing tools

Tools and their terms change. The tables give the date their published terms were checked (UTC), with the primary sources in [sources.md](sources.md). Recheck the exact version, license and price before installing or using a tool. Prices are in USD, separate from the cost of the host AI agent, local hardware and any cloud compute. The license notes are summaries, not legal advice.

- Select tools within the user's approved scope and record why. Get separate approval for installation, sharing, accounts or spending. Pin versions or commits and turn off optional telemetry before the first run. Prefer an already approved, pinned local installation. For a missing npm tool, use a clean tool-only directory you control outside the project checkout, with its own manifest and lock. Keep the install and lock local to the project that approved them. Check the source and exact release, disable install scripts and verify the package and lock before execution. Use the verified binary's absolute path or its local `.cmd` on Windows.
- "Local" below describes the rendering path, not a blanket privacy guarantee: package downloads, fonts, remote images, analytics, external AI agents and media APIs can still send requests. Keep assets and rendering local, check network behaviour before using private material, and do not transfer project content, enable telemetry or incur charges without the user's permission. If a path requires an unapproved transfer or payment, choose another.
- License gates: no copying from a source with no clear license or AGPL into CORTHEX; no copying of code under a commercial-use restriction. For MIT and Apache-2.0 material that is actually copied, preserve the required copyright and license text, and for Apache-2.0 the relevant notices and change markings. Check the license for every third-party font, photo, icon, clip and catalog block separately.

## 1. Screen (UI) parts

| Tool | What it does | When | License and cost | Data leaving the device | Checked (UTC) |
| --- | --- | --- | --- | --- | --- |
| [shadcn/ui](https://ui.shadcn.com) | Accessible React parts copied into the project and adapted there | The second source of parts after the project's own ([components.md](components.md)); names and combinations of parts ([ui-terms.md](ui-terms.md) section 6) | MIT for repository code; no fee for local code | Local components; CLI downloads from registries, and external components may make further requests | 2026-12-06 |
| [beautifului.dev](https://www.beautifului.dev) | React and Tailwind parts for AI products: approval cards, agent questions, thinking, streaming text, task plans, tool chips | The second source of the AI product parts in [components.md](components.md) section 4 | MIT (keep the copyright notice with copied code); no fee and no account. No official registry: copy the code from the site; registries others made are unofficial | Local code once copied; the site serves the code | 2026-12-19 |
| [21st.dev](https://21st.dev) | A searchable library of community React parts, with an MCP server and a CLI | Browse the public site only, with the user's approval, for structural ideas. Do not create an account or install its CLI or MCP server. | Searching is free. Each part has its author's license. | Searches go to its service. | 2026-12-19 |

- The project's own component library and design contract come first. In a CORTHEX project, the tokens of stage `mockup`.
- Use CSS or the Web Animations API with the values in [motion-values.md](motion-values.md) for small interactions and interface transitions.
- Use the project's approved dependency manifest and lock for actual product dependencies. Pin independent tools in their own tool-only manifest. Record source, versions and license; keep tool-only locks local unless sharing or committing them is approved.
- A stage `mockup` mockup draws the real screen with its real copy, not faux UI. Choose the references and components for real screen craft, not a promotional picture. For deck selection and video production use `corthex-present` and `corthex-video`, respectively.

## 2. Optional design and finishing references

Their principles are not optional: [craft-principles.md](craft-principles.md) restates the ones this skill uses, with the commits read, and every design task reads it. Installing or running the tools themselves is optional: they are starting points for a project that chooses them, not bundled or required dependencies. Verify their current license/terms and actual compatibility, and do not install or upload data without authorization. Compare separate methods instead of stacking all their rules.

| Public reference | Where it may help | Boundary |
| --- | --- | --- |
| [Google DESIGN.md](https://github.com/google-labs-code/design.md) | The format of a project's rules file: YAML tokens for colours, type, corners, spacing, motion and parts, with the reasons in prose. Its CLI lints the file (WCAG contrast included), diffs two versions and exports tokens for Tailwind or DTCG | Apache-2.0; the format is alpha. A clean lint does not check what each colour means. Run the CLI only where the project installed and approved it after a first run with the network off |
| [Impeccable](https://github.com/pbakaus/impeccable) | Stage `mockup` working-screen critique, stage `qa` hardening, and the [default detector](#default-ai-pattern-detector) for Look | Inspect the actual render. Apply the project's conventions and motion rules. |
| [Hallmark](https://github.com/Nutlope/hallmark) | Optional visual method and anti-slop reference | Only reproduced common Floor violations block. Review style-specific warnings and Korean abbreviation false positives. Run `sloplint` without network access when approved for a separate comparison. |
| [Prototype and learn-taste](https://github.com/emilkowalski/skills) | Compare real-size alternatives and derive approved durable design rules; motion values and recipes | A vote is not grounds to change frozen tokens or add a hook |
| [taste-skill](https://github.com/Leonxlnx/taste-skill) | Direction for public pages and dashboards; its local browser check | Its hooks and scripts need Node; install only with approval |
| [transitions.dev](https://github.com/Jakubantalik/transitions.dev) | A transition per scene, with reduced-motion guards | Its own license: use in products is free, redistributing the library is not; Pro transitions need an account |
| [giting-skills](https://github.com/hanmariyang/giting-skills) | `hangul-wrap` measurement of Korean line breaks; `design-brief` and its slop check | This skill's narrow-cell choice for `keep-all` stands ([sources.md](sources.md) section 2) |
| [web-quality-skills](https://github.com/addyosmani/web-quality-skills) | Lighthouse, axe and Core Web Vitals measurement | A lab score on a local server is not field performance or a screen-reader walk |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Explore a distinct visual direction when a design is open | Search/recommendation is not verified coverage or user preference |
| [Open Design](https://github.com/nexu-io/open-design) | Optional design workspace for candidate comparison | Retain project source, review and checkpoint authority; no automatic installation or new service |
| [HotGaze](https://github.com/suryakosaraju/hotgaze) | An estimate of where attention falls on a screenshot, per named region; its README says it runs locally. Decide on installing it only after a run with the network off from a scratch install | MIT, Python, alpha. A heuristic that favours large areas: a hint about one region, never a pass or a ranking |

### Default AI-pattern detector

Use Impeccable `detect` 4.13.16 for Look when the project has approved and installed that version. Set up the detector separately with the user's approval. Run setup from a fresh tool-only directory outside the checkout, in a trusted shell. Pin the exact version from the official npm registry over TLS.

```sh
npm install --registry=https://registry.npmjs.org/ --strict-ssl=true \
  --save-exact --ignore-scripts --no-audit --no-fund impeccable@4.13.16
```

Before executing anything from the install, check the `node_modules/impeccable` entry in the tool's `package-lock.json`. Require version `4.13.16`, [the official tarball](https://registry.npmjs.org/impeccable/-/impeccable-4.13.16.tgz) as `resolved`, and this `integrity` value:

```text
sha512-jD/mdT/Hzchu2KQ3pkK6eRi+qTGVC2NwpgpvlhP9RZe7D4dVRu7IaHVSNewv++y1TgyNG9AuaXfnvv/I+FM2ww==
```

Verify that the locked `@impeccable/cli-*` native packages are version `0.1.51` and that their tarball URLs and integrity values match the official npm registry. Keep the verified lock. Reinstall with `npm ci` from the same tool directory, with the same registry, TLS and script flags.

Run the verified binary from the tool directory with no network access. Set `IMPECCABLE_OFFLINE=1`, `IMPECCABLE_NO_UPDATE_CHECK=1` and `DO_NOT_TRACK=1`. On Linux with user namespaces enabled, set `UXUI_SOURCE_PATH` to the absolute path of the local UI source file or directory and run:

```sh
unshare -Urn -- env -u IMPECCABLE_BIN IMPECCABLE_OFFLINE=1 IMPECCABLE_NO_UPDATE_CHECK=1 DO_NOT_TRACK=1 \
  "$(pwd -P)/node_modules/.bin/impeccable" detect --json "$UXUI_SOURCE_PATH"
```

Use a network-disabled container if a network namespace is unavailable. Record the version, configuration and findings. Exit code `2` reports findings. If the pinned tool is absent, verification or isolation is unavailable, or the scan fails, write "detector not run" with the reason. Inspect the same AI patterns by eye on the actual render. Continue with page-check and the blind comparison where applicable.

When redistributing Impeccable material, include the [Apache-2.0 license](https://github.com/pbakaus/impeccable/blob/46fe6de/LICENSE). Keep applicable copyright, patent, trademark and attribution notices in redistributed source. Reproduce applicable [NOTICE attributions](https://github.com/pbakaus/impeccable/blob/46fe6de/NOTICE.md) for redistributed derivatives when a NOTICE ships with the material. Mark modified files prominently.

Detectors compared on 2026-12-19, on six versions of one dashboard made in six ways ([sources.md](sources.md) section 3):

| Detector | Time per page | Needs | Findings |
| --- | --- | --- | --- |
| Impeccable `detect` 4.13.16 | About 0.3 s | Node. Measured in a network namespace without network access. The evidence covers that isolated run. | 0–1 per version, each specific (such as a flat type scale) |
| Hallmark `sloplint --render` 2.0.0 | About 3 s | Node and Chrome | 0–37 per version, mostly code hygiene: values outside the tokens, a 4 px grid, pure white. The version built under Hallmark had none and ranked last in the blind review |
