# Choosing tools

Tools and their terms change. The tables give the date their published terms were checked (UTC), with the primary sources in [sources.md](sources.md). Recheck the exact version, license and price before installing or using a tool. Prices are in USD, separate from the cost of the host AI agent, local hardware and any cloud compute. The license notes are summaries, not legal advice.

- The agent selects the tools, records why, and stays within the user's approved scope. A tool being listed here is not permission to install it globally, share a project, sign up or spend money. Install only in the working project, pin versions or commits, and turn off optional telemetry before the first run. CORTHEX ships none of these tools.
- "Local" below describes the rendering path, not a blanket privacy guarantee: package downloads, fonts, remote images, analytics, external AI agents and media APIs can still send requests. Keep assets and rendering local, check network behaviour before using private material, and do not transfer project content, enable telemetry or incur charges without the user's permission. If a path requires an unapproved transfer or payment, choose another.
- License gates: no copying from a source with no clear license or AGPL into CORTHEX; no copying of code under a commercial-use restriction. For MIT and Apache-2.0 material that is actually copied, preserve the required copyright and license text, and for Apache-2.0 the relevant notices and change markings. Check the license for every third-party font, photo, icon, clip and catalog block separately.

## 1. The common skeleton

**An AI coding tool writes each scene as HTML → a headless browser captures it frame by frame → FFmpeg joins the frames into an MP4.** In the records behind the first draft of this skill, six of seven motion graphics made for talks used this skeleton, and the differences between results came from the method and the review gates on top of it, not from the engine.

- The video stays as code files, so it is easy to fix, capture again and check.
- When on-screen copy must match the design documents to the letter, use a tool that controls the picture through code. Generative (diffusion) models give different results for the same request and struggle to place exact text.
- To see what one tool does, use only that tool. Do not mix several skills that do the same job.

## 2. Video engines

| Tool | What it does | License and cost | Data leaving the device | When | Checked (UTC) |
| --- | --- | --- | --- | --- | --- |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML scenes to MP4 with headless Chrome and FFmpeg; local CLI and agent skills | Apache-2.0 core; no local render fee or company-size threshold. Node.js 22.19+ and FFmpeg. The separate Studio app has a free plan and Pro at $25/month; hosted rendering and media APIs can consume credits | Local preview/render keeps project files local; the CLI sends usage diagnostics by default. Cloud render/hosted connector sends the project to HeyGen; hosted media generation sends its inputs to the provider | First choice for talk and explainer videos | 2026-12-06 |
| [GSAP](https://gsap.com) | Timelines, easing, morphing | Standard no-charge license (not OSI open source), including formerly paid plugins; excludes no-code animation builders competing with Webflow | Local library with bundled assets does not require uploading scene data; a CDN or external asset URL makes network requests | Motion inside a scene | 2026-12-06 |
| [Playwright](https://playwright.dev) + [FFmpeg](https://ffmpeg.org) | Capture frames at chosen times with a local browser; encode locally | Playwright Apache-2.0; FFmpeg LGPL-2.1-or-later or GPL depending on the build. No tool fee; check build and codec terms | Local capture/encode need no project upload; downloads and pages loading remote assets make requests. Use only the local scene and assets | Small custom captures without a video engine | 2026-12-06 |
| [Remotion](https://www.remotion.dev) | React components to MP4 | Source-available Remotion License, not a general open-source license; see eligibility and pricing below | Local Node/CLI renders keep media local; browser-side rendering sends mandatory telemetry, and server-side telemetry conditions change in 5.0. Own-cloud rendering sends media to that infrastructure | Existing React scenes or many data-driven variants, if eligible/licensed | 2026-12-06 |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | Wider production workflow with research, script, materials, editing and rendering; chooses HyperFrames or Remotion | AGPL-3.0; no purchase required for the unmodified tool; local Piper narration and local rendering are available, but providers, the agent and the selected engine can have costs | Local asset processing is possible; stock searches send queries, cloud agents/media APIs receive script, prompts or assets, even on free tiers. Zero paid API keys does not mean offline | Separately installed tool only, for a production pipeline that needs those extra steps | 2026-12-06 |

- **HyperFrames:** for setup and every CLI invocation, including presenter mode, set `HYPERFRAMES_NO_TELEMETRY=1`, `HYPERFRAMES_NO_UPDATE_CHECK=1` and `HYPERFRAMES_SKIP_SKILLS=1` in its environment first (these are the checked CLI's settings; recheck the pinned version). If the CLI is missing, install the checked version in the working project with `npm install --save-dev hyperframes@<exact-version>` (replace the placeholder). Run the project-local binary with `npx --no-install hyperframes <subcommand>`; check `telemetry status` before handling project material. Do not run an unpinned npx command, or turn on automatic updates or global skill installation. Keep these settings even if an external skill suggests a different invocation. Avoid cloud, share, reverse-video upload and feedback/issue publication commands without explicit authorization. Its catalog has separate GSAP terms and assets whose provenance is not yet confirmed: inspect its CREDITS and each asset before use. Do not import a block whose rights are unclear. The local presenter mode is also an option for a live deck, but a slideshow is not a timed video composition.
- **Remotion:** the [4.x LICENSE.md](https://github.com/remotion-dev/remotion/blob/e23559c407c47c3bd79fc147e2ff16d621fad9fb/LICENSE.md) names the free for-profit case as "a for-profit organization with up to 3 employees". Individuals, non-profit organisations and evaluation that has not become commercial also qualify. Outside those exemptions a Company License is required at 4 or more personnel, not 4 or more developers using the tool. The [current FAQ](https://www.remotion.dev/docs/license/faq) counts the combined personnel of parties jointly owning, controlling or using the project code, including contractors; a client receiving only the finished MP4 does not count. The project owner is responsible for the license. Do not redistribute Remotion derivatives as software. As checked on 2026-12-06, [pricing](https://www.remotion.dev/docs/license/pricing) is Creators $25 per active seat/month for manual creation, Automators $0.01 per render with a $100/month minimum for automation, Enterprise from $500/month. Recheck the installed version's terms: 5.0 announces changes, including mandatory server-side telemetry for Automators (or agreed alternative reporting). The telemetry docs say it includes IP address, license key if set, render status/type and, for browser rendering, origin, not video content. Use the local Node/CLI path with no unapproved telemetry, and decline a route that requires it or an unapproved paid license; never evade a license or reporting obligation.
- **OpenMontage:** use the unmodified program in a separate folder, outside the CORTHEX plugin; keep only the needed, licensed outputs. Do not vendor, fork into CORTHEX, copy its pipeline files, code or prompt text, or offer a modified instance over a network. AGPL-3.0 §2 permits running an unmodified program; output is not automatically covered unless it contains a covered work. Distribution of a combined derivative triggers §5's whole-work licensing terms; §13 requires a modified network-interactive version to offer its corresponding source to remote users. Merely keeping separate programs alongside one another does not make them one work (§5). This is why it is a separate tool, not an integration. Check the Remotion license even when OpenMontage chooses it for you. The tool's default $10 budget and $0.50 action approval threshold do not grant spend permission: configure only approved providers and costs, and use local assets and narration first.
- Pin the engine's version within one piece of work; engines such as HyperFrames release often. Generative models only for abstract background textures. Each set of model weights has its own license and use restrictions; read them for the version you use.

## 3. Screen (UI) parts

| Tool | What it does | When | License and cost | Data leaving the device | Checked (UTC) |
| --- | --- | --- | --- | --- | --- |
| [shadcn/ui](https://ui.shadcn.com) | Accessible React parts copied into the project and adapted there | Names and combinations of parts as a starting point ([ui-terms.md](ui-terms.md) section 6) | MIT for repository code; no fee for local code | Local components; CLI downloads from registries, and external components may make further requests | 2026-12-06 |
| [Stageshow](https://github.com/benjitaylor/skills/tree/main/stageshow) | An agent skill with a small React kit for promotional "faux UI": product windows, phones and cursor walkthroughs with most text cut to grey bars, filmed frame by frame for review | Optional, for a looping product demo on a landing page, in a README or in a talk; never for stage 09 mockups or for building the product's own screens | MIT for its code, no fee for the kit; its app icons, product names and marks are not covered | Local React and filming; installer fetches code and the skills CLI sends usage data unless opted out | 2026-12-06 |

- The project's own component library and design contract come first. In a CORTHEX project, the tokens of stage 09.
- Stageshow is a skill, not a library. Install it only in the project that makes the demo, with the `skills add` project-local option (without `-g`). Set `DISABLE_TELEMETRY=1` in the command's environment before running it. Use a pinned skills CLI version that supports Git refs, for example `npx skills@<exact-version> add benjitaylor/skills@299140fafd08df55a9c234e610c3f64af3f45531 --skill stageshow` (replace the placeholder after checking the CLI release and upstream commit). The kit needs React 18 or later; filming its frames needs Node.js and a local Chrome.
- Its description asks to be used for any fake or mock UI, so where it is installed, say which skill you mean. A stage 09 mockup draws the real screen with its real copy, never faux UI.
- Stageshow's rules that hold for real screens are already in this skill: continuity in [motion-values.md](motion-values.md) section 5, alignment by eye in [ui-terms.md](ui-terms.md) section 2, icons and marks in its section 4, and the poster frame in [video.md](video.md) section 7.

## 4. Choosing by situation

| Situation | Choose | Why |
| --- | --- | --- |
| A talk video whose copy must match the design exactly | HyperFrames (or your own capture) + GSAP + a scene table + the two human gates | Deterministic renders are easy to fix, and the gates keep the quality |
| Out of ideas for scenes | The seven scenes in [video.md](video.md) section 4 and the names in [motion-terms.md](motion-terms.md) | Borrow proven scene grammar and change only the content |
| The video needs emotion and a story | Write the script first ([video.md](video.md) section 4) | A payoff works only when it is planned |
| Many Korean captions or large Korean text | `scripts/page-check.js` at the video's size | It checks Korean line breaks automatically |
| A photo-real image seems necessary | Generative images only for abstract textures | They hurt trust, are slow, and their weights' licenses need checking for each version |
| A React team, or many videos from data | Remotion if its license permits it | Components are reused; check the combined headcount and the paid/telemetry conditions in section 2 |
| UI transitions and small interactions | CSS, or the Web Animations API, with the values in [motion-values.md](motion-values.md) | Fixed values, reduced motion handled in one place |
| A live talk with a static deck or click-controlled reveals | See section 7 | The stage 13 scene table remains the source, whichever tool is used |
| A wider production workflow beyond timed HTML scenes | OpenMontage only as a separate tool, if local/provider and license requirements fit | Its workflow adds research and material selection; avoid it if a direct render suffices |
| A looping product demo for a landing page, a README or a talk | Stageshow (optional, installed in that project), with this skill's checks | Promotional faux UI, built and reviewed frame by frame; it is not a mockup |

## 5. Pinning versions and reproducing a render

- Pin the engine and GSAP versions in `package.json`, and keep the render command, the seed and how the sound was made in the README. A fix made just before the talk then gives the same result.
- Do not mix versions within one piece of work.
- HyperFrames can render in a container (`render --docker --strict`), so different machines give the same result.
- Check first that installing and the network work where you build. Font CDNs, music sites and model stores can be blocked; keep fonts as files inside the project.

## 6. Licenses at a glance

| Group | Terms | What the result needs |
| --- | --- | --- |
| MIT tools (such as shadcn/ui and Stageshow's code) | MIT | Nothing when used only as tools. When their code goes into the product, keep the copyright notice and license with it |
| Apache-2.0 tools (such as HyperFrames, Playwright) | Apache-2.0 | When redistributing code, include the license and relevant notices; mark changes |
| GSAP | Standard no-charge license | Permitted video and web use; keep notices and respect the competitive-builder restriction |
| Remotion | Free for the eligible cases; otherwise Company License | Check the exact version, combined personnel, use case and telemetry (section 2) |
| OpenMontage | AGPL-3.0 | Use unmodified separately; do not combine its code or prompts with CORTHEX (section 2) |
| Model weights | Differ by version (such as the OpenRAIL-M family) | Check the list of use restrictions |
| Fonts (such as Pretendard) | SIL Open Font License 1.1 | Fine to use in videos. When distributing the font files, include the license; never sell the files on their own |
| Icons | Each set's own license; for example, CC BY 4.0 requires credit | Give the credit the license asks for |
| Captures from design galleries | Belong to each site and the products shown | Take the structure only |
| FT Visual Vocabulary | © The Financial Times, all rights reserved | Use its category names only; never copy its pictures or text |

## 7. Presentation tools

Use stage 13's path selection: static deck for content and easy edits, interactive HTML for presenter-controlled visual explanation, or a separately rendered video for fixed timing. None of the optional deck engines is installed by CORTHEX.

| Tool | License and cost | Data leaving the device | When | Checked (UTC) |
| --- | --- | --- | --- | --- |
| [Marp CLI](https://github.com/marp-team/marp-cli) | MIT; free local conversion | Converts local Markdown/assets to HTML, PDF or PPTX locally; remote images/fonts or package downloads make requests | Default static deck; PDF/PPTX fallback | 2026-12-06 |
| [reveal.js](https://revealjs.com/) or [Slidev](https://sli.dev/) | MIT for both engines; free local use (themes/addons separately licensed) | Local browser deck; hosting, plugins, fonts or remote assets may send data. Use local fonts and no remote services | Click reveals, notes and keyboard navigation; reveal.js provides PDF export, Slidev also supports PPTX export | 2026-12-06 |
| Custom HTML/CSS/JS, optionally [three.js](https://github.com/mrdoob/three.js) | Web platform; three.js MIT, no library fee | Local browser with bundled assets needs no upload; a CDN, external texture or service makes requests | A spatial visual metaphor or custom scene transitions where simpler deck engines fall short; provide a non-WebGL fallback | 2026-12-06 |
| HyperFrames presenter mode | Same HyperFrames terms as section 2 | Same local/telemetry and hosted-service boundaries as section 2 | Click-controlled slideshow with notes, reveals and optional branches; do not run the timed video render command on a deck | 2026-12-06 |
| [Claude Slides and Claude Design](https://claude.com/product/design) (where available in the host) | Proprietary service under the host's terms, included in Claude plans including Free subject to usage limits | Hosted agent and artifacts receive the supplied brief/materials; export may be local but generation is not | An existing approved hosted human view, not the local default | 2026-12-06 |

## 8. Not adopted as dependencies

| Candidate | License and cost | Data leaving the device | Decision | Checked (UTC) |
| --- | --- | --- | --- | --- |
| [html-video](https://github.com/nexu-io/html-video) | Apache-2.0; local tooling has no per-render fee, optional MiniMax sound/narration requires its own provider terms | Local render; optional soundtrack requests send script or description to MiniMax, URL imports fetch sources | Do not add another engine layer: HyperFrames is its implemented renderer | 2026-12-06 |
| [openmotion](https://github.com/nexu-io/openmotion) | Apache-2.0 source; archived local workflow has no software or render fee, media providers bill separately | Default cloud MCP uses OAuth; supplied project/reference media goes to the hosted workflow or selected model. Local setup is a separate legacy path | Do not adopt; use the local engines and the existing scene table | 2026-12-06 |
| [awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) | MIT for the catalog itself; third-party prompts and videos retain their own rights. Free to read | Reading public material only; following gallery or creator links sends web requests, but no private scene is needed | Study scene patterns only; do not install, paste prompts, or copy media or scene source. See [video.md](video.md) section 4 | 2026-12-06 |
