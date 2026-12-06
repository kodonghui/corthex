# External skills and tools: decision table and plan

[한국어](external-skills-plan.ko.md)

A table that decides how each of 33 outside skills and tools comes into CORTHEX, and the pull request plan that follows from it. This is a research record; no code changed.

- **Checked on:** 2026-12-06 (UTC). Each license was read from the repository's LICENSE file through the GitHub API, and the table names the commit that was read.
- **Authority:** the user left the per-tool decisions to this research (an instruction relayed by the coordinating session, 2026-12-07 01:49 Korea time). So the decision column holds decisions, not recommendations. A row that waits for a measurement or for other research says so.
- **Not done:** no candidate was installed or run. Nothing was paid for. No pull request was opened for this document.
- **Marks:** a sentence without [estimate] was confirmed in a source text or in command output. A reading of a legal clause is marked [reading] and is not legal advice.

## 1. Conclusion

- **Nothing is forked and merged (b).** The core plugin holds skill text and Python standard library scripts only, so a tool written for Node cannot be merged into it. A fork also brings the cost of following its origin. What the candidates offered was rules and procedures, and those can be rewritten in our own words.
- **Depend as is (a):** Hallmark's checker (pinned commit, secondary check), Stageshow, Astryx and Montage (npm dependencies of a product), HyperFrames, Remotion (company-size condition), agent-device, mobile-agent-testers, mobile-mcp (after the measurement), agent-desktop (already applied), OpenMontage (only as a tool installed on its own).
- **Rebuild as ours (c):** grill-me's way of asking, four things from the Emil Kowalski skills, Impeccable's check reporting, Taste Skill's check methods and taste axes, Huashu Design's asset rule, the formats and ideas of the four diagram candidates, and the scene patterns of the video prompt list.
- **Do not add (d):** UI UX Pro Max, Open Design, React Bits (for the harness), html-video, openmotion, phone-harness, mcpfs (on hold).
- **Decided by other work:** auto-ontology (the research owner), create-formal-verification-skill (the formal verification work), wireflow-review, floorplan and REA (under separate analysis; placeholder rows only).
- **Stopped at the license gate:** the two repositories with no LICENSE file anywhere (excalidraw-diagram-skill, wireflow-review) have no code or text copied. OpenMontage is AGPL-3.0, so none of its code is mixed in. React Bits and Remotion carry commercial conditions, quoted in section 3.2.
- **There are four new pull request candidates** (section 6). In order of value: a way of asking for stages 0 and 01, the presentation and video routes of stage 13, worst-case screen checks, and a list of outside tools in the personal plugin. The formal verification pull request is separate work.

## 2. Decision table

There are four decision codes.

| Code | Meaning |
|---|---|
| a | Depend as is. Install from a plugin marketplace or npm, and keep no copy in our repository |
| b | Fork and merge. In a private repository only |
| c | Rebuild as ours. Rewrite the rules, procedures and formats in our own words and our own scripts |
| d | Do not add |

Under "Where", public corthex is the public plugin of this repository, and the private personal plugin is a separate private plugin that holds one user's device and account rules. Stages are CORTHEX stages 01 to 13 and skill names (uxui, diagram). The "PR link" column is filled when a pull request opens.

### 2.1 Design

| Candidate | Decision | Why | Where | Stage | Value | Cost | Risk | Which pull request | PR link |
|---|---|---|---|---|---|---|---|---|---|
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | a + c | Its check for the look of AI-made pages (sloplint) is a Node script, so it cannot go into the core plugin, which uses the Python standard library only. Run it from a pinned commit as a secondary check, and rebuild the rules that fit Korean screens in our own checks. | Public corthex (corthex-uxui tool table, corthex-screen 09) | 09, uxui | High. The same check has already run on 13 mockups. | Free. Needs Node and Chromium. It renders 8 widths, so checks take longer. | It reads Latin acronyms inside Korean sentences as overused capitals (5 findings in each of the two Hallmark mockups). Enforcing Hallmark's own format (stamp, token notation) penalises other methods. | In the stage 09 design pull request |  |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | c (+ a personal) | Of its 21 skills, four cover what we lack: switching mockups at real size (prototype), turning only approved taste into rules (learn-taste), injecting worst-case data (break-ui) and reproducing layout shift (fix-layout-shift). Its easing and timing rules overlap or conflict with corthex-uxui, so ours stay. | Public corthex (rules rewritten in our own words); the private personal plugin (an optional install list for skills such as apple-design) | 08, 09, 11, 12, uxui | High. The evaluation mockup exposed 38 breaks at 200% zoom and a 1,000-row list problem. | Free. | One vote can be generalised into a global rule (learn-taste). Its default number of mockups (3 to 5) and deleting them after the choice conflict with our record rules. | In the stage 09 design pull request, New candidate 3 (worst-case screen checks) |  |
| [benjitaylor/skills (Stageshow)](https://github.com/benjitaylor/skills) | a (listed) + c | It is already in the corthex-uxui tool table as an optional tool. Its filming script (film.mjs) captures Stageshow's own stage element only, so it does not work on ordinary screens. The design comparison work is rebuilding the idea in Python as a film-then-review tool. | Public corthex (corthex-uxui) | 09, 13, uxui | Medium. | Free. Needs React 18 or later, Node and a local Chrome. The `skills` CLI sends anonymous usage data unless turned off. | Its description asks to be used for any fake UI, so it can be confused with a stage 09 mockup. | In the stage 09 design pull request |  |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | d | It recommends an industry, style, colours and fonts from tables. In our stage 09 the project tokens and the stage 08 screen definitions come first, so a recommendation table cannot replace them. One comparison mockup is being made; only its result is taken. | Not added (the comparison mockup lives in the design comparison work) | 09 | Low. | Free. | The size of its recommendation tables can read as evidence of quality. | None |  |
| [Leonxlnx/taste-skill (Taste Skill)](https://github.com/Leonxlnx/taste-skill) | c (in part); install: d | The current version (2.5.1) builds company websites only. One section per screen, a hero, and repeated motion conflict with data-dense work screens. Rewrite in our own words only three check methods (waivers recorded with a reason, a one-line verdict, checks for overlap and empty areas) and the three taste axes of its old version. Section 4 has the details. | Public corthex (corthex-uxui check reports; the taste record in corthex-screen 09) | 09, 12, uxui | Medium. | Free. Needs Node 22 or later and a Chrome-family browser. The repository has 1,665 files. | Its frontmatter carries a Stop hook, so once installed its gate script runs each time work ends. Its description asks to be used for every landing page request. The bundled photographs have rights of their own, separate from the skill's license. | In the stage 09 design pull request, New candidate 3 (worst-case screen checks) |  |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | c (+ a personal) | Our checks lack three things it does: keeping each finding with its rule's reason, blocking only new findings, and finding stale waivers. Rebuild only that in our check reports. Adding the whole skill would duplicate corthex-uxui. | Public corthex (corthex-uxui check reports); the private personal plugin (optional install list) | 09, 12, uxui | High. The Hallmark review ranked it first of the eight references. | Free. | Its browser extension holds an MPL-2.0 file and OFL fonts. Copying that part changes the conditions. | In the stage 09 design pull request |  |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) | d | It is a collaborative design workspace (an app), not a skill. The harness adds no service or app of its own. It stays a tool a user may run separately. | Not added | 09 | Low. | Free when run locally. The README advertises a paid cloud plan ($8 for the first month). | The cloud route sends material off the machine. | None |  |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | c | Take two things only: the rule to check the origin and license of assets (logos, photographs) first, and the step that renders design direction candidates for real before comparing them. The skill is written in Chinese, so adding it as is breaks the rule that skill text is English. | Public corthex (corthex-screen 09) | 09, 13 | Medium. | Free. The core route runs locally; cloud features are optional (README). | It fetches photographs from outside sites. Each photograph has its own terms. | In the stage 09 design pull request |  |
| [React Bits (DavidHDev/react-bits)](https://github.com/DavidHDev/react-bits) | d (a in a product only) | Its license forbids redistributing the components themselves, so neither the code nor a ported version can go into a public plugin. Installing a component a product screen needs, in that product, is allowed. | Not added (a product depends on it directly) | 11 | Low. Work screens rarely need decorative motion [estimate]. | Free tier. Pro is paid (one payment, README); its terms were not checked. | Redistributing it in a bundle or as a port breaks the condition. | None |  |
| [meta/astryx](https://github.com/meta/astryx) | a | A design system with more than 150 components and themes. The harness keeps its default base (IBM Carbon); Astryx is only a method candidate to compare in stage 09. A comparison mockup already exists. | Public corthex (method candidates in corthex-screen 09); an npm dependency of a product | 09, 11 | Medium. | Free. Needs React 19 or later. | It is in beta, so its API can change. Its precompiled CSS colour values drew 478 blocking-grade sloplint findings; whether they are false positives still needs checking. | In the stage 09 design pull request |  |
| [Wanted Montage (wanteddev/montage-web)](https://github.com/wanteddev/montage-web) | a | A design system used in Korean services, so it shows working rules for Korean fonts and line breaks. It is a method candidate only. | Public corthex (method candidates in corthex-screen 09); an npm dependency of a product | 09, 11 | Medium. | Free. | The mockup used only the tokens of the theme package, 4.4.0. The component packages were not verified. | In the stage 09 design pull request |  |

### 2.2 Diagrams

| Candidate | Decision | Why | Where | Stage | Value | Cost | Risk | Which pull request | PR link |
|---|---|---|---|---|---|---|---|---|---|
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | c (+ a personal) | Merge its list of 54 diagram types, and the drawing steps of each, into corthex-diagram's format table. Our diagrams are Mermaid first, in one visual grammar, checked by diagram-check. Adding its whole method of one HTML and SVG file would give us two standards. | Public corthex (corthex-diagram); the private personal plugin (optional install list) | diagram | Medium or higher [estimate]. The diagram research is still running. | Free. | Brand logos are trademarks of their owners. No logo file is copied into our repository. | In the new diagram formats pull request |  |
| [caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram) | c (install: d) | Take only the format: a technology stack drawn as logo tiles. The skill fetches official logos over the network and, after drawing, offers once to post the diagram to a public gallery. That runs against the harness rule that nothing leaves the machine unless the user asks. | Public corthex (corthex-diagram, the format only) | diagram | Medium. | Free. | Official logos are trademarks of their owners. Posting to the gallery publishes the picture, the title and the stack. | In the new diagram formats pull request |  |
| [Cocoon-AI/architecture-diagram-generator](https://github.com/Cocoon-AI/architecture-diagram-generator) | c (format only) | One dark-themed HTML file with copy, PNG and PDF buttons. Compare it as a format candidate only; do not install it. Its last commit is from 2026-05-13. | Public corthex (corthex-diagram, the format only) | diagram | Low. | Free. It is used by uploading a zip to the Claude app. | Low. | In the new diagram formats pull request |  |
| [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill) | c (ideas only) | It has no LICENSE file, so neither its code nor its text can be copied. Only two ideas are used: draw a shape that mirrors the concept, and render the result and check it yourself. Our diagram-check already does the second. | Public corthex (corthex-diagram, ideas only) | diagram | Low. | Free. | Without a license the author keeps all rights. No copying, and no distributing a fork. | In the new diagram formats pull request |  |

### 2.3 Presentation and video

| Candidate | Decision | Why | Where | Stage | Value | Cost | Risk | Which pull request | PR link |
|---|---|---|---|---|---|---|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | a (listed) | It is the first choice in the corthex-uxui tool table, but the stage 13 reference does not link to it, so it is hard to find from the presentation route. Connect its slideshow skill and the talk video route to stage 13. | Public corthex (corthex-present, corthex-uxui); the private personal plugin (install list) | 13, uxui | High. | Local rendering is free. Needs Node.js 22.19 or later and FFmpeg. The Studio app's Pro plan is $25 a month (optional, README). | Some catalog blocks carry GSAP (its standard license, not an OSI license) and images whose origin is still being confirmed. It releases often, so pin the version. | New candidate 2 (presentation and video routes), New candidate 4 (tool list in the personal plugin) |  |
| [Remotion (remotion-dev/remotion)](https://github.com/remotion-dev/remotion) | a (conditional, listed) | It is free for individuals and for-profit organisations with up to 3 employees; larger for-profit organisations must buy a company license. The harness holds none of its code and only states the condition (already in the tool table). Choose it only for a React team or for many videos made from data. | Public corthex (the condition wording in the corthex-uxui tool table) | 13, uxui | Low. HyperFrames is the first choice today. | Paid under the condition. The pricing page was not checked. | LICENSE.md announces a license change in 5.0. When a client is a for-profit organisation with 4 or more employees, the client may need its own license [estimate: the FAQ was not read]. | New candidate 2 (presentation and video routes) |  |
| [nexu-io/html-video](https://github.com/nexu-io/html-video) | d | It presents itself as a layer above several render engines, but the only engine implemented today is HyperFrames (README). We use HyperFrames directly, so one more layer adds nothing. | Not added | 13 | Low. | Free. Background music and narration come from an outside service (optional). | Low. | None |  |
| [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) | c (patterns only) | A list of 703 video prompts. The list is MIT, but its README says each prompt and video belongs to its creator. Copy no prompt; analyse the scene patterns only and add them to our scene grammar in our own words. | Public corthex (video.md in corthex-uxui) | 13, uxui | Medium. | Free. | Copying a prompt's text would infringe its creator's copyright. | New candidate 2 (presentation and video routes) |  |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | a (as a separate tool only); d for the harness | It is AGPL-3.0. Merging changed code, or distributing a fork, puts the whole work under the same license, so it cannot go into the Apache-2.0 harness. Use it only as a tool installed and run on its own; when a technique is wanted, rewrite it in our own words without reading its code. | The private personal plugin (one line in the optional tool list; run from its own folder) | 13 | Medium [estimate]. One pipeline runs research, script, assets and editing. | A free route exists (Piper narration, free footage). Generative model APIs are paid (optional). Install Python, Node and FFmpeg. | The scope of the source-disclosure duty is in section 3.3. Each footage site (Pexels, Pixabay, Unsplash and others) has its own terms. | New candidate 4 (tool list in the personal plugin) |  |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | d | Its default connection is the company's cloud MCP (OAuth sign-in), so reference videos and brand material leave the machine. The README calls local running an archived legacy route. Motion.md, a format for shot order, timing and transitions, does the job our scene table already does. | Not added | 13 | Low. | The tool is free. The user pays for generative model keys. | Material is sent out. It is made to recreate other people's videos, which can raise copyright questions about the source video. | None |  |

### 2.4 Mobile QA

| Candidate | Decision | Why | Where | Stage | Value | Cost | Risk | Which pull request | PR link |
|---|---|---|---|---|---|---|---|---|---|
| [callstack/agent-device](https://github.com/callstack/agent-device) | a | A device layer that gives agents screen reading and taps through a CLI and MCP. Version 0.21.46 worked on an Android emulator on the personal server; open, read and press each took 2 to 5 seconds. On a 2017 Mac (Xcode 15.2) the iOS Simulator runner failed to build. A measured comparison with other methods is running, so the tool order is set after it. | Public corthex (tool order in corthex-build's device-agents.md); the private personal plugin (device policy) | 12 | High [estimate: before the comparison]. | Free. Needs Node.js 22.12 or later. | No iOS on the old Mac. It releases often. | In the mobile QA device pull request |  |
| [pierridotite/mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) | a (listed) | It runs exploratory tests by persona on GitHub's public runners. The stage 12 reference already lists it as an option for exploratory testing. It needs a public repository and a subscription token secret, so product code and client material stay out. | Public corthex (12-qa.md in corthex-build) | 12 | Medium. | Runners are free for public repositories. The model is paid through a subscription or an API (README: about $0.15 to $0.55 per phone). | The app build goes to a public repository. Most findings can be false positives (71% in the pilot run our stage 12 reference cites). | In the mobile QA device pull request |  |
| [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) | a, pending measurement | It gives agents accessibility snapshots and coordinate taps through MCP. It joined the measured comparison with the same demo app and test cases; no result yet. The core plugin holds no MCP server, so if it is adopted it is written only as a tool the user installed. | Public corthex (device-agents.md in corthex-build, depending on the measurement) | 12 | Not decided. It needs the measurement. | Free when run locally. Cloud devices are a separate paid service. | No measurement yet. | In the mobile QA device pull request |  |
| [phone-harness/mcp](https://github.com/phone-harness/mcp) | d (paid, reference only) | A connector to a paid service that rents the company's cloud devices. It does not fit the user's decision to test within subscription limits only. | Not added | 12 | Low. | Paid. README: cloud Android emulators are free to start, then 5 cents per phone-minute; a cloud iPhone is $80 a month ($100 with an eSIM), 20% off when billed annually. Reserving an iPhone takes a refundable $20 deposit per phone. | It costs money, and the screen and the actions go to an outside service. | None |  |

### 2.5 Planning and the starting conversation

| Candidate | Decision | Why | Where | Stage | Value | Cost | Risk | Which pull request | PR link |
|---|---|---|---|---|---|---|---|---|---|
| [mattpocock/skills (grill-me)](https://github.com/mattpocock/skills) | c (+ a personal) | A skill that questions a plan until nothing is left assumed. The grill-me file is one line, 'call the grilling skill'; the method is in the grilling skill (1,899 bytes). The method is short, so rewriting it costs less than depending on it. Used as is, three things need changing. It keeps no file, so the user's words are not recorded. It words each question so that 'yes' accepts the recommendation. It hands fact-finding to a sub-agent, and the core plugin holds no agents. So it is rewritten as 'how to ask' in the stage 0 reference. Section 4.2 has the plan. | Public corthex (the starting conversation reference of the corthex skill; corthex-discover 01); the private personal plugin (an optional install list for work outside CORTHEX) | 0 (starting conversation), 01 | High. Stage 0 has no method today for what the AI asks, or in what order. | Free. | More questions can mean more passive approval, the user answering 'yes' to move on (the original's documentation names this failure too). In a voice conversation several questions at once are hard to hear and answer. | New candidate 1 (a way of asking), New candidate 4 (tool list in the personal plugin) |  |

### 2.6 Other

| Candidate | Decision | Why | Where | Stage | Value | Cost | Risk | Which pull request | PR link |
|---|---|---|---|---|---|---|---|---|---|
| [openai/mcpfs](https://github.com/openai/mcpfs) | d (on hold) | Its README calls it a developer demo that is not production ready. It needs a Rust build and Linux FUSE. Turning MCP tools into shell commands connects to our token-saving research, but nothing supports adding it now. Look again when it is production ready or when a token saving is measured. | Not added | Not applicable | Low (for now). | Free. Built by hand with Rust and the OpenSSL headers. | Mounting processes the server's catalog at once. The README says to use it only with MCP servers you trust. | None |  |
| [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) | a (done) | It is already in the public harness's computer-and-web reference, and the private personal plugin 0.2.1 merged it as a per-device rule. Nothing more to do. | Public corthex (computer-and-web.md); the private personal plugin (per-device rule) | 11, 12 | Already applied. | Free. Installed with npm. | Low. | None |  |
| [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) | To the research owner | The owner of the memory and ontology research is studying it and is writing the report. This table does not decide it. | Follows the research | Not applicable (memory research) | Follows the research. | Not checked. | Not checked. | None |  |
| [cursor/plugins (create-formal-verification-skill)](https://github.com/cursor/plugins) | Decided in the formal verification work | A separate worker is preparing the formal verification proposal and its PR. This table records the license only. | Follows the formal verification work | Follows the formal verification work | Follows the formal verification work. | Not checked. | Not checked. | The formal verification PR (separate work) |  |

### 2.7 Added candidates under separate analysis

| Candidate | Decision | Why | Where | Stage | Value | Cost | Risk | Which pull request | PR link |
|---|---|---|---|---|---|---|---|---|---|
| [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review) | Under separate analysis (placeholder) | A skill for reviewing product plans with clickable wireframes (repository description). A separate worker is analysing it in depth; the decision and the ideas to use come from that result. | Follows the analysis | Follows the analysis (07 to 09, it seems [estimate]) | Follows the analysis. | Not checked. | It has no LICENSE file. Until a license is stated, its code and text cannot be copied and a fork cannot be distributed. | Follows the analysis |  |
| [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) | Under separate analysis (placeholder) | A plugin that draws an interactive, plain-English map of how a codebase fits together (repository description). A separate worker is testing and analysing it. | Follows the analysis | Follows the analysis | Follows the analysis. | Not checked. | Not checked. | Follows the analysis |  |
| [morluto/rea (REA)](https://github.com/morluto/rea) | Under separate analysis (placeholder) | A tool for reverse engineering, from an app's behavior down to native binaries (repository description). A separate worker is evaluating it. | Follows the analysis | Follows the analysis | Follows the analysis. | Not checked. | Not checked. | Follows the analysis |  |

## 3. License gate

The gate has four rules.

1. MIT and Apache-2.0 allow copying. A copy keeps the copyright notice and a copy of the license; Apache-2.0 also keeps the NOTICE and marks changes. In this repository they go in the root `NOTICE` and in the skill's sources file.
2. With no license, or an unclear one, there is no fork (b) and no copying of code or text. Only the ideas are used, rebuilt as ours (c).
3. A commercial condition is quoted as written, and none of that code goes into our repository.
4. A fork lives in a private repository only. These decisions include no fork.

### 3.1 License of each candidate

Every row was checked on 2026-12-06 (UTC). The commit is the head of the default branch at that time, and the date is that commit's date.

Two phrases in the "Conditions to keep" column mean the following.

- **MIT notice kept:** a copy keeps the copyright notice and the permission notice. A source link alone does not replace them.
- **Apache-2.0 conditions:** a distribution carries a copy of the LICENSE, marks changed files, and keeps the NOTICE when there is one. It grants no trademark rights.

| Candidate | License (read from the LICENSE file) | Commit read · commit date · file | Conditions to keep | Third-party assets |
|---|---|---|---|---|
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | MIT. Copyright (c) 2026 Hallmark contributors | [`04977e1`](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92) · 2026-11-11 · [license file](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/LICENSE) | MIT notice kept. | It ships theme reference images. The mockups took colour and surface only; no layout or copy was copied. |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT. Copyright (c) 2026 Emil Kowalski | [`f2a50de`](https://github.com/emilkowalski/skills/tree/f2a50de0df80919bea4a498af1c7d2b38bce5ebf) · 2026-12-02 · [license file](https://github.com/emilkowalski/skills/blob/f2a50de0df80919bea4a498af1c7d2b38bce5ebf/LICENSE) | MIT notice kept. When a substantial part goes into our Apache-2.0 documents, the MIT notice is kept separately. | Rights in the WWDC videos, images and fonts the author refers to do not pass with MIT. Apple's terms do not allow SF Pro as a web font. |
| [benjitaylor/skills (Stageshow)](https://github.com/benjitaylor/skills) | No LICENSE at the repository root. `stageshow/LICENSE` is MIT, Copyright (c) 2026 Benji Taylor | [`299140f`](https://github.com/benjitaylor/skills/tree/299140fafd08df55a9c234e610c3f64af3f45531) · 2026-11-05 · [license file](https://github.com/benjitaylor/skills/blob/299140fafd08df55a9c234e610c3f64af3f45531/stageshow/LICENSE) | MIT notice kept. `stageshow/NOTICE.md` lists what MIT does not cover. | App icons, brand SVGs (SVGL MIT, payment-icons Apache-2.0, Cryptocurrency Icons CC0, some official assets) and two photographs (CC0) keep their own terms. No rights in product names or marks. |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | MIT. Copyright (c) 2024 Next Level Builder | [`10c9400`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/10c940056cce709c05df020b40e7113d62b3a30e) · 2026-12-06 · [license file](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/10c940056cce709c05df020b40e7113d62b3a30e/LICENSE) | MIT notice kept. | Font pairings are given as Google Fonts links. Check each font's license when its files are used. |
| [Leonxlnx/taste-skill (Taste Skill)](https://github.com/Leonxlnx/taste-skill) | MIT. Copyright (c) 2026 Leonxlnx | [`952435f`](https://github.com/Leonxlnx/taste-skill/tree/952435f63acece7d2fcb4b4d3c1786c1c43603e0) · 2026-11-26 · [license file](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/LICENSE) | MIT notice kept. | It uses Unsplash and Wikimedia Commons photographs and bundles some as WebP (CHANGELOG 2.5.0). The example pages' photographs are CC BY-SA, CC BY or public domain (examples/v2/CREDITS.md). Fonts are Google Fonts pairings; brand icons come from outside logo collections. |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0. Copyright 2025 Paul Bakaus. Has a NOTICE.md | [`2c8eadf`](https://github.com/pbakaus/impeccable/tree/2c8eadfe116fd49e53ac8bc7e0b90495758335e5) · 2026-12-06 · [license file](https://github.com/pbakaus/impeccable/blob/2c8eadfe116fd49e53ac8bc7e0b90495758335e5/LICENSE) | Apache-2.0 conditions. | NOTICE.md: the iOS and Android references are distilled from an MIT work, the extension's two fonts are SIL OFL 1.1, and its consent rules are MPL-2.0. |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) | Apache-2.0. Copyright 2026 Open Design contributors | [`de4359c`](https://github.com/nexu-io/open-design/tree/de4359c6ee6b4f36f9585b7d6c146e26ccb7f2bf) · 2026-12-03 · [license file](https://github.com/nexu-io/open-design/blob/de4359c6ee6b4f36f9585b7d6c146e26ccb7f2bf/LICENSE) | Apache-2.0 conditions. | It bundles design templates and design systems. The origin of individual assets was not checked. |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | MIT. Copyright (c) 2026 alchaincyf (花叔 · 花生). Default branch master | [`40db379`](https://github.com/alchaincyf/huashu-design/tree/40db3790f842e0cba5898127e7f5b18c558b31aa) · 2026-12-05 · [license file](https://github.com/alchaincyf/huashu-design/blob/40db3790f842e0cba5898127e7f5b18c558b31aa/LICENSE) | MIT notice kept. | README: real photographs come from Wikimedia, the Met and Unsplash. It reads logos and screenshots the user supplies. |
| [React Bits (DavidHDev/react-bits)](https://github.com/DavidHDev/react-bits) | MIT + Commons Clause License Condition v1.0. Copyright (c) 2026 David Haz. GitHub shows no detected license | [`5427a69`](https://github.com/DavidHDev/react-bits/tree/5427a690fb5f489113f83cbfbde0f29e7f345e0c) · 2026-12-03 · [license file](https://github.com/DavidHDev/react-bits/blob/5427a690fb5f489113f83cbfbde0f29e7f345e0c/LICENSE.md) | The condition is quoted in section 3.2. Use as part of a product is allowed; selling or redistributing the components alone is not. | The same restriction covers its tools (such as Background Studio) and its sound library. |
| [meta/astryx](https://github.com/meta/astryx) | MIT. Copyright (c) 2026 Meta Platforms, Inc. | [`d08346f`](https://github.com/meta/astryx/tree/d08346fa909c0a5b6e677eda431c725301a4b9b7) · 2026-12-06 · [license file](https://github.com/meta/astryx/blob/d08346fa909c0a5b6e677eda431c725301a4b9b7/LICENSE) | MIT notice kept. | The mockup embeds Pretendard (SIL OFL 1.1). The terms of Astryx's own fonts and icons were not checked. |
| [Wanted Montage (wanteddev/montage-web)](https://github.com/wanteddev/montage-web) | MIT. Copyright (c) 2026 Wanted Lab, Inc. (the file is LICENSE.md) | [`f36c49f`](https://github.com/wanteddev/montage-web/tree/f36c49f9601c4c7bcf046a7bf6ba40cb87233c5a) · 2026-11-27 · [license file](https://github.com/wanteddev/montage-web/blob/f36c49f9601c4c7bcf046a7bf6ba40cb87233c5a/LICENSE.md) | MIT notice kept. | It has separate icon and Lottie packages. The mockup embeds Pretendard (SIL OFL 1.1). |
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | MIT. Copyright (c) 2025 Cathryn Lavery. Has a THIRD_PARTY_LICENSES.md | [`d493a68`](https://github.com/cathrynlavery/diagram-design/tree/d493a68c765801dc4dd656f023d30534df41f51a) · 2026-12-05 · [license file](https://github.com/cathrynlavery/diagram-design/blob/d493a68c765801dc4dd656f023d30534df41f51a/LICENSE) | MIT notice kept. | It bundles icons from Tabler Icons (MIT), Simple Icons (CC0), log-z/logos (MIT) and Devicon (MIT). Its logo uses a glyph outline of Instrument Serif (OFL). |
| [caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram) | MIT. Copyright (c) 2026 caru-ini | [`1b37594`](https://github.com/caru-ini/stack-diagram/tree/1b375941783ff0b1503b91afa079cdf59a966523) · 2026-11-24 · [license file](https://github.com/caru-ini/stack-diagram/blob/1b375941783ff0b1503b91afa079cdf59a966523/LICENSE) | MIT notice kept. | Logos are fetched at run time from svgl, devicon, gilbarbara/logos or a brand's own repository (README). The output file inlines fonts and logos. |
| [Cocoon-AI/architecture-diagram-generator](https://github.com/Cocoon-AI/architecture-diagram-generator) | MIT. Copyright (c) 2025 Cocoon AI | [`4b9087d`](https://github.com/Cocoon-AI/architecture-diagram-generator/tree/4b9087d55268c79a935105439dbcd37b630fc3f3) · 2026-05-13 · [license file](https://github.com/Cocoon-AI/architecture-diagram-generator/blob/4b9087d55268c79a935105439dbcd37b630fc3f3/LICENSE) | MIT notice kept. | No separate asset notice in what was read. |
| [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill) | No LICENSE file. All 10 files of the repository were listed, and the README names no license | [`8646fcc`](https://github.com/coleam00/excalidraw-diagram-skill/tree/8646fcc9f74f38539c6cdb4c969723336a96ddcd) · 2026-03-01 · no LICENSE file | No permission to copy, change or distribute. Ideas only. | Not applicable. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0. Copyright 2026 HeyGen, Inc. Has a CREDITS.md | [`8e8333e`](https://github.com/heygen-com/hyperframes/tree/8e8333e8b9a30104a4af0efac7178f1766ef3eff) · 2026-12-06 · [license file](https://github.com/heygen-com/hyperframes/blob/8e8333e8b9a30104a4af0efac7178f1766ef3eff/LICENSE) | Apache-2.0 conditions. | CREDITS.md: mediabunny (MPL-2.0), a speech recognition model (CC-BY-4.0), three.js (MIT), GSAP's standard license, three fonts (SIL OFL 1.1), one HDR (CC0), and six images whose origin is to be confirmed. |
| [Remotion (remotion-dev/remotion)](https://github.com/remotion-dev/remotion) | Remotion License (its own): a Free License and a Company License. Copyright © 2026 Remotion. GitHub shows no detected license | [`e23559c`](https://github.com/remotion-dev/remotion/tree/e23559c407c47c3bd79fc147e2ff16d621fad9fb) · 2026-12-05 · [license file](https://github.com/remotion-dev/remotion/blob/e23559c407c47c3bd79fc147e2ff16d621fad9fb/LICENSE.md) | The condition is quoted in section 3.2. Copying or changing Remotion code to sell or relicense a derivative is not allowed. | Not checked. |
| [nexu-io/html-video](https://github.com/nexu-io/html-video) | Apache-2.0. The copyright line is the unfilled template | [`ae9a8cd`](https://github.com/nexu-io/html-video/tree/ae9a8cd3a7ec07daaf36d91e5f8ae020f971b631) · 2026-11-17 · [license file](https://github.com/nexu-io/html-video/blob/ae9a8cd3a7ec07daaf36d91e5f8ae020f971b631/LICENSE) | Apache-2.0 conditions. | 21 templates (the README calls them license-clean; not checked one by one). |
| [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) | MIT. Copyright (c) 2026 yihui-dev (the list itself only) | [`92aee2f`](https://github.com/yihui-dev/awesome-opus5-5-videos/tree/92aee2f586ac0715cb3cbcb6384834f98a33383d) · 2026-10-13 · [license file](https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/LICENSE) | MIT notice kept. MIT does not cover the prompts and videos. | README credits: every video and prompt belongs to its creator. The previews are short clips hosted for the list. |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | AGPL-3.0. LICENSE is the GNU AGPL v3 text, and the README says the same | [`ba0f204`](https://github.com/OpenMontageInc/OpenMontage/tree/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745) · 2026-12-01 · [license file](https://github.com/OpenMontageInc/OpenMontage/blob/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745/LICENSE) | No fork and no copied code. A changed version offered over a network must offer its source. The terms are quoted in section 3.3. | It renders with Remotion (company-size condition) and HyperFrames. Free footage comes from Archive.org, NASA, Wikimedia Commons, Pexels, Unsplash and Pixabay (README). |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | Apache-2.0. The copyright line is the unfilled template | [`c6e3fec`](https://github.com/nexu-io/openmotion/tree/c6e3feca2e6c2bd4a8f940d43b9792cc0c9eaa43) · 2026-12-04 · [license file](https://github.com/nexu-io/openmotion/blob/c6e3feca2e6c2bd4a8f940d43b9792cc0c9eaa43/LICENSE) | Apache-2.0 conditions. | More than 300 Motion.md guides and templates (README). Rights in the videos they refer to stay with their makers. |
| [callstack/agent-device](https://github.com/callstack/agent-device) | MIT. Copyright (c) 2026 Callstack. Has a THIRD_PARTY_NOTICES.md | [`202d135`](https://github.com/callstack/agent-device/tree/202d135063638f128e23cebb018da527110cd6c6) · 2026-12-06 · [license file](https://github.com/callstack/agent-device/blob/202d135063638f128e23cebb018da527110cd6c6/LICENSE) | MIT notice kept. | THIRD_PARTY_NOTICES.md: Maestro fixtures and a TalkBack port (Apache-2.0), code adapted from idb (MIT), jpeg-js (BSD). The npm package ships the notices. |
| [pierridotite/mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) | MIT. Copyright (c) 2026 Pierre Raffalli. Has a NOTICE | [`67d5d60`](https://github.com/pierridotite/mobile-agent-testers/tree/67d5d60fd38543943592c2d45bb9b15c45afb416) · 2026-12-06 · [license file](https://github.com/pierridotite/mobile-agent-testers/blob/67d5d60fd38543943592c2d45bb9b15c45afb416/LICENSE) | MIT notice kept. The NOTICE asks for a link to the repository when it is used in a product, a paper or a talk (not required). | It ships a demo app and persona definitions. |
| [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) | Apache-2.0. The copyright line is the unfilled template | [`d1e9469`](https://github.com/mobile-next/mobile-mcp/tree/d1e946953e533dfa047932b2b1b998fe944323e7) · 2026-11-30 · [license file](https://github.com/mobile-next/mobile-mcp/blob/d1e946953e533dfa047932b2b1b998fe944323e7/LICENSE) | Apache-2.0 conditions. | No separate asset notice in what was read. |
| [phone-harness/mcp](https://github.com/phone-harness/mcp) | MIT. Copyright (c) 2026 Shawn Pana (the connector code only) | [`88eb1cb`](https://github.com/phone-harness/mcp/tree/88eb1cb46bf0f9dcff3e4b031e9b05f2d2b2f49e) · 2026-11-30 · [license file](https://github.com/phone-harness/mcp/blob/88eb1cb46bf0f9dcff3e4b031e9b05f2d2b2f49e/LICENSE) | MIT notice kept. The service has its own terms (not checked). | Not applicable. |
| [mattpocock/skills (grill-me)](https://github.com/mattpocock/skills) | MIT. Copyright (c) 2026 Matt Pocock | [`c31e169`](https://github.com/mattpocock/skills/tree/c31e1691f9d22911b0819d8bf8e4624fdf190a9f) · 2026-12-06 · [license file](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/LICENSE) | MIT notice kept. Only the method is rewritten, no sentence is copied, and the source is named in the reference. | Not applicable. Its documentation links to the glossary of the author's teaching site. |
| [openai/mcpfs](https://github.com/openai/mcpfs) | Apache-2.0. NOTICE: Copyright 2026, OpenAI | [`48b359f`](https://github.com/openai/mcpfs/tree/48b359f59fb58b7d679594d42dadaa205fd2e62c) · 2026-12-01 · [license file](https://github.com/openai/mcpfs/blob/48b359f59fb58b7d679594d42dadaa205fd2e62c/LICENSE) | Apache-2.0 conditions. | Not applicable. |
| [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) | Apache-2.0. The copyright line is the unfilled template | [`0cb38a8`](https://github.com/vercel-labs/agent-desktop/tree/0cb38a8aa9f52837420cd891da51698d7fea81e4) · 2026-12-05 · [license file](https://github.com/vercel-labs/agent-desktop/blob/0cb38a8aa9f52837420cd891da51698d7fea81e4/LICENSE) | Apache-2.0 conditions. | Not applicable. |
| [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) | Apache-2.0. Copyright (c) 2026, NVIDIA CORPORATION & AFFILIATES. Has a THIRD_PARTY_NOTICES.md | [`63383ad`](https://github.com/NVIDIA/auto-ontology/tree/63383ad84f660c3e5ca8bf85d6df22cc46c7312e) · 2026-12-06 · [license file](https://github.com/NVIDIA/auto-ontology/blob/63383ad84f660c3e5ca8bf85d6df22cc46c7312e/LICENSE) | Apache-2.0 conditions. | It has a THIRD_PARTY_NOTICES.md (left for the research owner to read). |
| [cursor/plugins (create-formal-verification-skill)](https://github.com/cursor/plugins) | No LICENSE at the repository root (the README says MIT). `pstack/LICENSE`, where the skill lives, is MIT, Copyright (c) 2026 Lauren Tan | [`ab87fbc`](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053) · 2026-12-05 · [license file](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/LICENSE) | MIT notice kept. | Plugins under `third_party/` carry their own LICENSE files. |
| [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review) | No LICENSE file. The list of all 83 files and both READMEs (English and Korean) were checked; neither names a license | [`094b1c6`](https://github.com/JeongK7998/wireflow-review/tree/094b1c6f12b0368d8e38e511cb66190bc9587eaf) · 2026-11-30 · no LICENSE file | No permission to copy, change or distribute. Ideas only until the author states a license. | It bundles four fonts (Gaegu, Inter, Noto Sans KR, Patrick Hand) with their OFL texts. |
| [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) | MIT. Copyright (c) 2026 Hayden Smith | [`94f81b4`](https://github.com/haydenschmitty/floorplan/tree/94f81b463b7617e06d873ac71323ce71644c8399) · 2026-11-16 · [license file](https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/LICENSE) | MIT notice kept. | Not checked. |
| [morluto/rea (REA)](https://github.com/morluto/rea) | MIT. Copyright (c) 2026 morluto. Has a THIRD_PARTY_NOTICES.md | [`67bc13b`](https://github.com/morluto/rea/tree/67bc13b79f9e3899bb3adcb9aa27a8d6bb835aeb) · 2026-12-06 · [license file](https://github.com/morluto/rea/blob/67bc13b79f9e3899bb3adcb9aa27a8d6bb835aeb/LICENSE) | MIT notice kept. | Two bundles under `third_party/` (evmole, pwndbg) carry their own LICENSE files. Their content was not checked. |

### 3.2 Commercial conditions as written

**React Bits** ([LICENSE.md](https://github.com/DavidHDev/react-bits/blob/5427a690fb5f489113f83cbfbde0f29e7f345e0c/LICENSE.md), "MIT + Commons Clause License Condition v1.0")

> You may use this Software, including for any commercial purpose, so long as you do not sell, sublicense, or redistribute the components themselves-whether alone, in a bundle, or as a ported version.

The same restriction covers its tools and its sound library. Using a component inside a product screen is allowed, but shipping a component or a port of one inside a plugin is redistribution "in a bundle, or as a ported version" [reading].

**Remotion** ([LICENSE.md](https://github.com/remotion-dev/remotion/blob/e23559c407c47c3bd79fc147e2ff16d621fad9fb/LICENSE.md), "Remotion License")

> You are eligible to use Remotion for free if you are: an individual; a for-profit organization with up to 3 employees; a non-profit or not-for-profit organization; evaluating whether Remotion is a good fit, and are not yet using it in a commercial way

> You are required to obtain a Company License to use Remotion if you are not within the group of entities eligible for a Free License.

> It is not allowed to copy or modify Remotion code for the purpose of selling, renting, licensing, relicensing, or sublicensing your own derivate of Remotion.

The file opens with "In Remotion 5.0, the license will slightly change." The first quote joins the four list lines of the source into one line. The pricing page and the FAQ were not read. The README of another repository (html-video) says Remotion is paid from 4 developers, but LICENSE.md draws the line at up to 3 employees. This document follows LICENSE.md.

### 3.3 Scope of the AGPL-3.0 source duty (OpenMontage)

OpenMontage's [LICENSE](https://github.com/OpenMontageInc/OpenMontage/blob/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745/LICENSE) is the text of the GNU AGPL v3. The duty depends on how the tool is used.

| Use | Clause as written | Reading [reading] | Decision |
|---|---|---|---|
| Installed on its own and run unchanged | Section 2: "This License explicitly affirms your unlimited permission to run the unmodified Program. The output from running a covered work is covered by this License only if the output, given its content, constitutes a covered work." | Running it carries no condition. A video it makes is not under this license unless it contains the program itself | Allowed. Install it in its own folder and keep no copy in our repository |
| Code or pipeline files put into our plugin and distributed | Section 5(c): "You must license the entire work, as a whole, under this License to anyone who comes into possession of a copy." | The whole combined work would have to be offered under the AGPL. That does not fit a harness distributed under Apache-2.0 | Not done |
| A changed version run on a server for others to use over a network | Section 13: "if you modify the Program, your modified version must prominently offer all users interacting with it remotely through a computer network (if your version supports such interaction) an opportunity to receive the Corresponding Source of your version" | Those users must be offered the source of the changed version | Not done |
| Kept beside our plugin on one storage medium | Section 5: "Inclusion of a covered work in an aggregate does not cause this License to apply to the other parts of the aggregate." | Keeping the two side by side, uncombined, does not extend the license to our side | Allowed. The folders stay separate all the same |

When a technique is wanted, none of OpenMontage's code or prompt text is copied; the method is read from its public description and rewritten in our own words.

## 4. Candidates read in depth

### 4.1 Taste Skill, and "taste scale"

**Is there a separate tool called "taste scale"?** No tool of that name was found.

- A GitHub repository search for `"taste scale"` (exact phrase) returned 0 results, and `tastescale` returned 0. `taste-scale` matched 53 repositories loosely; the first 8 were read, and none is a design tool of that name.
- Two web searches found no tool of that name either; the nearest result was Taste Skill.
- The old version of Taste Skill (v1) had three dials that set taste on a scale of 1 to 10. This is the text of `skills/taste-skill-v1/SKILL.md` at the commit of 2026-10-18 (`f6831c5`).

> DESIGN_VARIANCE: 8 (1=Perfect Symmetry, 10=Artsy Chaos)
> MOTION_INTENSITY: 6 (1=Static/No movement, 10=Cinematic/Magic Physics)
> VISUAL_DENSITY: 4 (1=Art Gallery/Airy, 10=Pilot Cockpit/Packed Data)

- The v1 folder left the default branch in the commit of 2026-10-19 (`825e306`, "Clean up the repo: one skill"). The SKILL.md and README of the current version (2.5.1) have no dials.
- [estimate] The "taste scale" the user named is Taste Skill itself, or these dials. If it meant something else, a name or a link is needed to search again.

**What the current version (2.5.1) instructs, and how.** The sources are `skills/taste-skill/SKILL.md` at commit `952435f` (skill name `design-taste-frontend`) and the CHANGELOG.

- Its subject is company websites, with figma.com and x.ai as the bar. The route for app screens (dashboards, admin screens) that 2.1.0 had was dropped in 2.5.0.
- Nine rules stand above everything else: no caption under a picture, every visual renders at widths 1440, 1024, 768 and 390, one section per screen, equal left and right edges, hover motion in numbers (a card lifts 2px, a photograph zooms 1.02 to 1.03, loops cycle in 2.5 to 4 s), real photographs, real icons, large moments only for technical trades, and limits on how addresses and contacts are written.
- Six kinds of business (software, gaming, tech, product, service, place) decide the page plan and which effects are allowed.
- It says "Deal, never choose by taste." Scripts, not the model, draw the hero layout, the palette, the type pairing and the moments from lists, and a history file keeps what was drawn so that the next page differs.
- All the copy is written first and checked by a copy linter.
- It has a finish gate. The gate is armed before a page exists, runs the checks at widths 1440 and 390, and walks the page at 320 for overflow, overlap and tap size. It runs three rounds at most and ends on one line such as `GATE: PASS`. A finding judged false is written to a waiver file (`.taste-skill/waivers.json`) with its reason, and the skill forbids passing by gaming a check. When the user says to stop, the gate is closed with those words (`--done "<what they said>"`).
- In Claude Code a Stop hook in the skill's frontmatter runs the gate when work ends.

**Where it overlaps and conflicts with corthex-uxui.** Our side is `page-check.js` and `checklist.md` at 0.18.0.

| Item | Taste Skill 2.5.1 | corthex-uxui 0.18.0 | Judgment |
|---|---|---|---|
| Measured in a browser before it is shown | Yes | Yes | Overlap |
| Widths measured | 1440, 1024, 820, 768, 390, 320 | 320, 390, 768, 1440 | Overlap |
| Target size | 44px; a failure when another target is under 8px away | 24×24px (WCAG 2.5.8) | Ours is the standard's lower bound and stays |
| Contrast, alt text, field names, language | Yes | Yes | Overlap |
| Reduced motion | Everything rests and nothing stays hidden | Checked | Overlap |
| A pause for anything moving past 5 s | Checked automatically (`loop-pause`) | On the checklist; no automatic check | Take the automatic check |
| Elements lying on each other; empty areas | Checked automatically (`collide`; `empty-area` warns over 35% and fails over 50%) | Only where a panel covers content, and with text spacing widened | Take them |
| Waivers for findings judged false | Kept in a file with the reason | None | Take it |
| Verdict | One line (`GATE: PASS` and others), three rounds at most | Pass when there is no error; counts of errors, warnings and notes | Take the one-line verdict |
| One section per screen; a hero | Top rules | None | Conflict. They do not fit data-dense work screens |
| Repeated moments and hover motion | One or two on every page | Motion only where it has a reason | Conflict |
| Stop hook | In the frontmatter | The core plugin holds no hooks | Conflict. It is not a portable frontmatter field either |
| Check tools | The skill's Node scripts only; no browser tool | One JavaScript file run inside the page, and Python scripts | Conflict |

**Where it overlaps with the taste record of the design votes.** Hardly at all, and the direction is the opposite.

- Our taste record keeps one line per vote: date, vote ID, screen, the chosen mockup, the rejected mockups, the reason, tags and the voter. It collects what the user chose and why, and only approved rules reach the design policy. The record holds no vote yet.
- Taste Skill 2.5.1 has nothing that records the user's preference. Its history file lists the palettes and layouts its scripts drew, to prevent repetition.
- The three dials of the old version were its only way to take taste as numbers.

**What is taken (decision).** All of it is rewritten in our own words; no code is copied.

1. Waivers and the one-line verdict go into corthex-uxui's check reports. They belong with "block only new findings" from Impeccable, so they go into the stage 09 design pull request.
2. The three taste axes (symmetric to asymmetric, static to moving, airy to dense) become tags of the taste record. When two mockups differ on one axis only, a vote shows which axis the preference is about [estimate: the effect is known only after votes accumulate]. This goes into the taste record procedure of the stage 09 design pull request.
3. Checks for elements lying on each other, for empty areas, and for a pause on motion past 5 s join the scope of new pull request candidate 3 (worst-case screen checks).
4. The photograph source rule (only CC0, CC BY, CC BY-SA and public domain, no NC or ND, credits in one line) goes into the stage 09 design pull request together with Huashu Design's asset rule.
5. Not taken: one section per screen, the hero, the bundle of effect assets, and the Stop hook. It is not installed either. If a public product page is ever built, installing it inside that project only remains an option.

### 4.2 grill-me, and stages 0 and 01

**What the original does.** The sources are `skills/productivity/grilling/SKILL.md` at commit `c31e169` and its documentation (`docs/productivity/grill-me.md`, `grilling.md`).

- It treats the subject as a design tree: each decision branches into the decisions that hang off it.
- It asks in rounds. One round asks every question that can be asked now because its prerequisites are settled (the frontier), each numbered and each with a recommended answer. A question that depends on another question's answer waits for a later round.
- The AI finds facts and the user makes decisions. What the environment can settle is never asked of the user.
- It ends when nothing is left to ask. Nothing is acted on until the user confirms a shared understanding.
- grill-me runs only when the user calls it, and it keeps no file. Installed alone it does nothing; the grilling skill must be there too.
- Its documentation names three limits. A user who only repeats "agreed" has decided nothing. A question that talking cannot settle, such as how something should look or feel, needs a prototype to react to. Many people find one question at a time easier, so a setting switches to that.

**Our stages 0 and 01 today.**

- Stage 0, the starting conversation, has rules for keeping the whole conversation word for word and writing a summary ([starting-conversation.md](../plugins/corthex/skills/corthex/references/starting-conversation.md)). It does not say what the AI asks, or in what order. It has no required parts and no checkpoint.
- Stage 01 asks, in its preparation step, what the product is for, who it is for and what they want, and keeps what is not settled as hotspots ([01-domain.md](../plugins/corthex/skills/corthex-discover/references/01-domain.md)).

**How it goes in (decision).** The original's method is rewritten as a new section, "How to ask", in the stage 0 reference, and stage 01 refers to that section by name.

| Rule of the original | Its shape under our rules | Where |
|---|---|---|
| Design tree | The summary's guide list (product and users, problem, goals and non-goals, first features, constraints) gives the first branches. There are still no required parts. A branch the user skips stays an open question | Stage 0 reference |
| Rounds | In a written conversation, only questions that do not depend on each other go into one numbered message. In a voice conversation, one question at a time | Stage 0 reference |
| A recommended answer for each question | A recommendation is marked as one. Only an answer that names the number counts as the decision for that question. A short answer such as "all fine" answers one question at most, as the existing checkpoint rule says | Stage 0 reference |
| The AI finds facts | What the repository, the documents and official sources can settle is looked up, not asked, and goes into the summary's "Evidence" with its source. A sub-agent is used only where the host has one | Stage 0 reference |
| Questions that talking cannot settle | Questions about the look and feel of a screen are not pressed in stage 0. They go to the open questions with the stage that will settle them, such as "settled with the stage 09 mockups" | Stage 0 reference |
| When it ends | When nothing is left to ask, the AI says so and shows the open questions that remain. Stage 0 still ends on the user's words to go on | Stage 0 reference |
| Record | The original keeps none. With us every round stays in the transcript as it happened, and the summary's "Decisions" quotes the user's sentences with their turns | Unchanged (existing rule) |
| Use in stage 01 | The same method serves the preparation step of a project that had no stage 0, and the clearing of hotspots. One hotspot is one question | Stage 01 reference |

The variant that also writes a glossary and decision records (grill-with-docs) is not taken. Stage 01's term IDs and the record skill's decision IDs already do that.

For work outside CORTHEX (writing, a business call) the original can be installed on a personal device. The install command is the one in its README, and the grilling skill is installed with it. That option becomes one line in the list of new pull request candidate 4.

## 5. What goes into pull requests already under way

The candidates below get no new pull request; they go into work that is already running.

| Pull request | State (checked 2026-12-06) | Candidates and content |
|---|---|---|
| Stage 09 design pull request | Being prepared; not open yet. Mockups and research are under way in a private design comparison repository | Hallmark: its checker as a report-only secondary check that blocks only reproduced defects. Emil Kowalski skills: the real-size mockup switcher, and turning only approved taste into rules. Stageshow: a film-then-review tool (rewritten in Python). Impeccable: a reason for each rule, blocking only new findings, finding stale waivers. Taste Skill: waivers, the one-line verdict, the three taste axes, the photograph source rule. Huashu Design: checking an asset's origin and license first. Astryx and Montage: method candidates |
| New diagram formats pull request | Research under way; not open yet. The research folder holds samples only, with no written analysis yet | diagram-design: the list of types and the steps of each. stack-diagram: the logo tile format. architecture-diagram-generator: the dark single-file HTML format. excalidraw-diagram-skill: ideas only |
| Mobile QA device pull request | Open: [Start mobile QA device pools on demand](https://github.com/kodonghui/corthex/pull/240) | agent-device: into the tool order after the measured comparison. mobile-agent-testers: already an option. mobile-mcp: depending on the measurement |

## 6. New pull request candidates

In order of value. The formal verification pull request is being made by a separate worker and is not counted here.

### New pull request candidate 1. A way of asking for the stage 0 starting conversation and stage 01

- **Repository:** public corthex
- **Files that change:** `plugins/corthex/skills/corthex/references/starting-conversation.md` (new section "How to ask"), `plugins/corthex/skills/corthex-discover/references/01-domain.md` (the preparation step and hotspots), one pointer line in `corthex/SKILL.md` if needed, the source credit, both manifests and every skill's `metadata.version`, the document pairs that state the version, and the tests that read skill text
- **Stages:** 0 (starting conversation), 01
- **Done when:** the eight rules of the table in section 4.2 are in the references. Stage 0 still has no required parts and no checkpoint. A record exists of one real starting conversation run with the method: the number of rounds, of questions, of open questions left, and of answers that differed from the recommendation. The five repository checks pass.
- **Effort [estimate]:** half a day. The trial conversation is separate.
- **Counterargument:** the strength of stage 0 is talking without a form. A method for asking can turn the conversation into an interrogation, and when the user answers "yes" to move on, recommendations pile up looking like decisions.

### New pull request candidate 2. Connect HTML presentation and video routes to stage 13

- **Repository:** public corthex
- **Files that change:** `plugins/corthex/skills/corthex-present/references/13-presentation.md` (a route table), one pointer line in `corthex-present/SKILL.md`, `plugins/corthex/skills/corthex-uxui/references/tools.md`, `video.md` and `sources.md` (the date checked, and columns for license, cost and whether material leaves the machine), the version and the document pairs
- **Stages:** 13, uxui
- **Done when:** the stage 13 reference has three routes (Marp slides, an HTML presentation, a video) and how to choose. Each tool has its license, its cost and whether material leaves the machine, with the date checked. Remotion carries its company-size condition and OpenMontage carries "only as a tool installed on its own". The scene patterns read from the video prompt list are in our own words, with no copied prompt. The five repository checks pass.
- **Effort [estimate]:** half a day to one day
- **Counterargument:** the tool table already has HyperFrames, Remotion and Stageshow. The presentation study is still running, so writing before it ends means writing twice.

### New pull request candidate 3. Worst-case screen checks

- **Repository:** public corthex
- **Files that change:** `plugins/corthex/skills/corthex-uxui/scripts/page-check.js` and `interaction-check.py`, `references/checklist.md`, `plugins/corthex/skills/corthex-screen/references/08-screen-states.md`, `plugins/corthex/skills/corthex-build/references/12-qa.md`, `tests/test_uxui.py`, the version and the document pairs
- **Stages:** 08, 09, 12, uxui
- **Done when:** a check or a procedure exists for each of these: worst-case data (long text, empty values, a 1,000-row list), 200% zoom, a record of layout shift, elements lying on each other, empty areas, a pause for motion past 5 s, and the reduced-transparency and increased-contrast settings. Each check has a test fixture that reproduces its defect. The rule that `page-check.js` only reads the page still holds. CI passes on the three operating systems.
- **Effort [estimate]:** one to two days
- **Counterargument:** it edits the same files as the stage 09 design pull request and would conflict, so it starts after that one merges. A static check cannot catch the performance problem of a long list, and checks take longer.

### New pull request candidate 4. A list of outside tools and install rules in the personal plugin

- **Repository:** the private personal plugin
- **Files that change:** one new reference in the personal settings skill (the list of outside tools), one pointer line in its SKILL.md, the manifest version and `metadata.version`, and the plugin inventory check file
- **Stages:** not applicable (personal rules)
- **Done when:** a list of optional installs per device exists (Emil Kowalski skills such as apple-design, Impeccable, diagram-design, HyperFrames, grill-me with grilling, OpenMontage). The rules are written: install inside a project only, pin a commit, turn usage statistics off, keep an AGPL tool in its own folder. The paid line that needs asking first is written: HyperFrames Studio Pro, the Open Design cloud, phone-harness, a Remotion company license. That plugin's tests pass.
- **Effort [estimate]:** two to three hours
- **Counterargument:** a list goes stale quickly. That plugin has an open pull request, so the version number must be coordinated.

**Left out.** Keeping this table as a registry, with a test that every outside link in a skill has a registry row, was dropped. A stale date would still read as checked, and each skill's sources file already does that job.

## 7. What was checked and what was not

**Checked**

- For the 33 candidate repositories, the LICENSE file (or its absence) and the head commit of the default branch with its date, read through the GitHub API.
- Asset conditions and cost notes in each README, NOTICE, CREDITS and third-party notice file.
- For Taste Skill: SKILL.md (381 lines), the CHANGELOG, the examples' CREDITS.md and the old version's SKILL.md. For grill-me: three skill files and two documentation pages.
- On our side: the skill text and check scripts of this repository's `main` (commit `cb9b1d1`).
- For the design candidates: three research notes from the private design comparison repository (the Emil Kowalski skills, Hallmark, and the comparison of design skills).

**Not checked**

- No candidate was installed or run. The value and risk columns are judgments from reading.
- The diagram research, the measured comparison of mobile QA tools, the video tool part of the presentation study, the auto-ontology report and the formal verification proposal are still running, so their results are not in this table. Their rows change when the results arrive.
- For wireflow-review, floorplan and REA, only the license and the head commit were checked.
- Remotion's pricing page and FAQ, the terms of React Bits Pro, and phone-harness's terms of service and self-hosting document were not read.
- Whether each npm package states the same license as its repository was not checked separately.
- The terms of Astryx's own fonts and icons, and the origin of each template bundled with Open Design and html-video, were not checked.
- A reading of a legal clause is a reading of the text and is not legal advice.

## 8. Sources

**This repository**

- [Starting conversation reference](../plugins/corthex/skills/corthex/references/starting-conversation.md), [stage 01 reference](../plugins/corthex/skills/corthex-discover/references/01-domain.md)
- [corthex-uxui tool table](../plugins/corthex/skills/corthex-uxui/references/tools.md), [video reference](../plugins/corthex/skills/corthex-uxui/references/video.md), [checklist](../plugins/corthex/skills/corthex-uxui/references/checklist.md), [page check script](../plugins/corthex/skills/corthex-uxui/scripts/page-check.js)
- [Stage 09 mockup reference](../plugins/corthex/skills/corthex-screen/references/09-mockup.md), [stage 08 screen states reference](../plugins/corthex/skills/corthex-screen/references/08-screen-states.md)
- [Stage 12 QA reference](../plugins/corthex/skills/corthex-build/references/12-qa.md), [device agents reference](../plugins/corthex/skills/corthex-build/references/device-agents.md)
- [Diagram targets reference](../plugins/corthex/skills/corthex-diagram/references/targets.md), [stage 13 presentation reference](../plugins/corthex/skills/corthex-present/references/13-presentation.md), [computer and web reference](../plugins/corthex/skills/corthex/references/computer-and-web.md)
- [NOTICE](../NOTICE)

**Source texts read in depth**

- Taste Skill: [SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/skills/taste-skill/SKILL.md), [CHANGELOG.md](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/CHANGELOG.md), [SKILL.md of the old version, v1](https://github.com/Leonxlnx/taste-skill/blob/f6831c5df8ad546c2567535442f1691a823868e3/skills/taste-skill-v1/SKILL.md), [CREDITS.md of the examples](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/examples/v2/CREDITS.md)
- grill-me: [the grilling skill](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/skills/productivity/grilling/SKILL.md), [the grill-me skill](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/skills/productivity/grill-me/SKILL.md), [grill-me documentation](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/docs/productivity/grill-me.md), [grilling documentation](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/docs/productivity/grilling.md)
- Notice files: [Stageshow NOTICE.md](https://github.com/benjitaylor/skills/blob/299140fafd08df55a9c234e610c3f64af3f45531/stageshow/NOTICE.md), [Impeccable NOTICE.md](https://github.com/pbakaus/impeccable/blob/2c8eadfe116fd49e53ac8bc7e0b90495758335e5/NOTICE.md), [HyperFrames CREDITS.md](https://github.com/heygen-com/hyperframes/blob/8e8333e8b9a30104a4af0efac7178f1766ef3eff/CREDITS.md), [diagram-design THIRD_PARTY_LICENSES.md](https://github.com/cathrynlavery/diagram-design/blob/d493a68c765801dc4dd656f023d30534df41f51a/THIRD_PARTY_LICENSES.md), [agent-device THIRD_PARTY_NOTICES.md](https://github.com/callstack/agent-device/blob/202d135063638f128e23cebb018da527110cd6c6/THIRD_PARTY_NOTICES.md)

**Candidate repositories (at the commit that was read)**

- [Nutlope/hallmark](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92)
- [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/f2a50de0df80919bea4a498af1c7d2b38bce5ebf)
- [benjitaylor/skills (Stageshow)](https://github.com/benjitaylor/skills/tree/299140fafd08df55a9c234e610c3f64af3f45531)
- [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/10c940056cce709c05df020b40e7113d62b3a30e)
- [Leonxlnx/taste-skill (Taste Skill)](https://github.com/Leonxlnx/taste-skill/tree/952435f63acece7d2fcb4b4d3c1786c1c43603e0)
- [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/2c8eadfe116fd49e53ac8bc7e0b90495758335e5)
- [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/de4359c6ee6b4f36f9585b7d6c146e26ccb7f2bf)
- [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design/tree/40db3790f842e0cba5898127e7f5b18c558b31aa)
- [React Bits (DavidHDev/react-bits)](https://github.com/DavidHDev/react-bits/tree/5427a690fb5f489113f83cbfbde0f29e7f345e0c)
- [meta/astryx](https://github.com/meta/astryx/tree/d08346fa909c0a5b6e677eda431c725301a4b9b7)
- [Wanted Montage (wanteddev/montage-web)](https://github.com/wanteddev/montage-web/tree/f36c49f9601c4c7bcf046a7bf6ba40cb87233c5a)
- [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design/tree/d493a68c765801dc4dd656f023d30534df41f51a)
- [caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram/tree/1b375941783ff0b1503b91afa079cdf59a966523)
- [Cocoon-AI/architecture-diagram-generator](https://github.com/Cocoon-AI/architecture-diagram-generator/tree/4b9087d55268c79a935105439dbcd37b630fc3f3)
- [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill/tree/8646fcc9f74f38539c6cdb4c969723336a96ddcd)
- [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/8e8333e8b9a30104a4af0efac7178f1766ef3eff)
- [Remotion (remotion-dev/remotion)](https://github.com/remotion-dev/remotion/tree/e23559c407c47c3bd79fc147e2ff16d621fad9fb)
- [nexu-io/html-video](https://github.com/nexu-io/html-video/tree/ae9a8cd3a7ec07daaf36d91e5f8ae020f971b631)
- [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos/tree/92aee2f586ac0715cb3cbcb6384834f98a33383d)
- [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745)
- [nexu-io/openmotion](https://github.com/nexu-io/openmotion/tree/c6e3feca2e6c2bd4a8f940d43b9792cc0c9eaa43)
- [callstack/agent-device](https://github.com/callstack/agent-device/tree/202d135063638f128e23cebb018da527110cd6c6)
- [pierridotite/mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers/tree/67d5d60fd38543943592c2d45bb9b15c45afb416)
- [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp/tree/d1e946953e533dfa047932b2b1b998fe944323e7)
- [phone-harness/mcp](https://github.com/phone-harness/mcp/tree/88eb1cb46bf0f9dcff3e4b031e9b05f2d2b2f49e)
- [mattpocock/skills (grill-me)](https://github.com/mattpocock/skills/tree/c31e1691f9d22911b0819d8bf8e4624fdf190a9f)
- [openai/mcpfs](https://github.com/openai/mcpfs/tree/48b359f59fb58b7d679594d42dadaa205fd2e62c)
- [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop/tree/0cb38a8aa9f52837420cd891da51698d7fea81e4)
- [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology/tree/63383ad84f660c3e5ca8bf85d6df22cc46c7312e)
- [cursor/plugins (create-formal-verification-skill)](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053)
- [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review/tree/094b1c6f12b0368d8e38e511cb66190bc9587eaf)
- [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan/tree/94f81b463b7617e06d873ac71323ce71644c8399)
- [morluto/rea (REA)](https://github.com/morluto/rea/tree/67bc13b79f9e3899bb3adcb9aa27a8d6bb835aeb)
