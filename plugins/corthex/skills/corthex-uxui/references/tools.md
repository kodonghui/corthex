# Choosing tools

Tools and their terms change. The tables give the date their published terms were checked (UTC), with the primary sources in [sources.md](sources.md). Recheck the exact version, license and price before installing or using a tool. Prices are in USD, separate from the cost of the host AI agent, local hardware and any cloud compute. The license notes are summaries, not legal advice.

- Select tools within the user's approved scope. Use a fresh tool-only cache directory outside every project, with exact versions and a separate lock. Use verified Node and npm from trusted absolute paths. For npm, start in that cache directory, exclude inherited npm settings, supply empty user and global config files, and name the approved registry. Verify published archive integrity and review the lock, dependencies and any setup before execution. Keep the product manifest and lock separate. Run the verified binary from a trusted working directory and pass authorized inputs by absolute path. Use the corresponding verified binary on Windows.
- "Local" below describes the rendering path, not a blanket privacy guarantee: package downloads, fonts, remote images, analytics, external AI agents and media APIs can still send requests. Keep assets and rendering local, check network behaviour before using private material, and do not transfer project content, enable telemetry or incur charges without the user's permission. If a path requires an unapproved transfer or payment, choose another.
- License gates: no copying from a source with no clear license or AGPL into CORTHEX; no copying of code under a commercial-use restriction. For MIT and Apache-2.0 material that is actually copied, preserve the required copyright and license text, and for Apache-2.0 the relevant notices and change markings. Check the license for every third-party font, photo, icon, clip and catalog block separately.

## 1. Screen (UI) parts

| Tool | What it does | When | License and cost | Data leaving the device | Checked (UTC) |
| --- | --- | --- | --- | --- | --- |
| [shadcn/ui](https://ui.shadcn.com) | Accessible React parts copied into the project and adapted there | The second source of parts after the project's own ([components.md](components.md)); names and combinations of parts ([ui-terms.md](ui-terms.md) section 7) | MIT for repository code; no fee for local code | Local components; CLI downloads from registries, and external components may make further requests | 2026-12-06 |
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

### Where eyes land first (optional)

[HotGaze](https://github.com/suryakosaraju/hotgaze) (MIT, commit `a018fac`) predicts attention on a screenshot without a model download: `hotgaze compare a.png b.png --region approve:x,y,w,h` gives the change in each region's share. Use it when two candidates must both keep one control or warning in view. It is a heuristic, not eye tracking: report it as a reference number, never as a pass, a gate or a ranking of candidates. Run it only from a tool-only environment the user approved.

### Default AI-pattern detector

Use the approved Impeccable `detect` 4.13.16 release. The [manifest](../assets/impeccable/package.json) and [lock](../assets/impeccable/package-lock.json) pin the wrapper and every platform-specific optional package. The wrapper's archive integrity comes from the [official npm registry record for 4.13.16](https://registry.npmjs.org/impeccable/4.13.16).

For POSIX shells, set `skill_dir` to the absolute directory of this installed skill and `tool_path` to a PATH of trusted absolute directories with the approved Node and npm. Choose a user cache outside the project. On Windows do the same setup in a fresh directory under the user's cache and run the verified Windows executable.

```sh
set -eu
mkdir -p "$HOME/.cache/corthex"
tool_dir=$(mktemp -d "$HOME/.cache/corthex/impeccable-4.13.16.XXXXXX")
cd "$tool_dir"
cp "$skill_dir/assets/impeccable/package.json" "$skill_dir/assets/impeccable/package-lock.json" .
touch user.npmrc global.npmrc
tool_npm() {
  env -i PATH="$tool_path" npm --registry=https://registry.npmjs.org/ --strict-ssl=true \
    --userconfig="$tool_dir/user.npmrc" --globalconfig="$tool_dir/global.npmrc" \
    --cache="$tool_dir/npm-cache" "$@"
}
tool_npm pack impeccable@4.13.16 --ignore-scripts
env -i PATH="$tool_path" node -e '
  const {createHash} = require("node:crypto");
  const {readFileSync} = require("node:fs");
  const actual = "sha512-" + createHash("sha512")
    .update(readFileSync("impeccable-4.13.16.tgz")).digest("base64");
  if (actual !== process.argv[1]) throw new Error("Impeccable archive integrity mismatch");
' 'sha512-jD/mdT/Hzchu2KQ3pkK6eRi+qTGVC2NwpgpvlhP9RZe7D4dVRu7IaHVSNewv++y1TgyNG9AuaXfnvv/I+FM2ww=='
tool_npm ci --ignore-scripts --no-audit --no-fund
```

`npm ci` verifies the archives against the reviewed lock, including the native package for the current platform. Stop setup if verification fails or another dependency needs approval. When preparing a new lock, use the version-specific official record and review every package URL, version and integrity before using it.

Run from the tool directory with no network access and with file access limited to the approved input, the tool and temporary storage. A network namespace only restricts network access. For a container run, set `ui_source` to the absolute path of the approved source file or directory and `node_image` to the reviewed local Node image for the installed package’s platform. Set `container_user` to the container UID and GID that map to the owner of the mounts. Mount only those inputs and the tool. The detector receives an absolute source path inside the container.

```sh
docker run --rm --pull never --network none --read-only --tmpfs /tmp \
  --cap-drop ALL --security-opt no-new-privileges --user "$container_user" \
  --mount "type=bind,src=$tool_dir,dst=/tool,readonly" \
  --mount "type=bind,src=$ui_source,dst=/input,readonly" \
  --workdir /tool \
  -e IMPECCABLE_OFFLINE=1 -e IMPECCABLE_NO_UPDATE_CHECK=1 -e DO_NOT_TRACK=1 \
  "$node_image" node /tool/node_modules/impeccable/cli/bin/cli.js detect --json /input
```

Record the version, configuration and findings. Exit code `2` reports findings. If the pinned tool is absent, isolation is unavailable or the scan fails, write "detector not run" with the reason. Inspect the same AI patterns by eye on the actual render. Continue with page-check and the blind comparison where applicable.

When redistributing Impeccable material, include the [Apache-2.0 license](https://github.com/pbakaus/impeccable/blob/46fe6de/LICENSE). Keep applicable copyright, patent, trademark and attribution notices in redistributed source. Reproduce applicable [NOTICE attributions](https://github.com/pbakaus/impeccable/blob/46fe6de/NOTICE.md) for redistributed derivatives when a NOTICE ships with the material. Mark modified files prominently.

Detectors compared on 2026-12-19, on six versions of one dashboard made in six ways ([sources.md](sources.md) section 3):

| Detector | Time per page | Needs | Findings |
| --- | --- | --- | --- |
| Impeccable `detect` 4.13.16 | About 0.3 s | Node. Measured in a network namespace without network access. The evidence covers that isolated run. | 0–1 per version, each specific (such as a flat type scale) |
| Hallmark `sloplint --render` 2.0.0 | About 3 s | Node and Chrome | 0–37 per version, mostly code hygiene: values outside the tokens, a 4 px grid, pure white. The version built under Hallmark had none and ranked last in the blind review |
