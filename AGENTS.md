# Working on this repository

This repository is a plugin marketplace for Claude Code and Codex. Read [docs/architecture.md](docs/architecture.md) for the design.

## Rules

- The core plugin, `plugins/corthex`, holds skills only: no hooks, commands, agents, MCP servers or user settings. Anything that needs them is a separate plugin.
- A plugin with hooks has `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` and no root `plugin.json`, because Codex skips a plugin's hooks when a root `plugin.json` exists.
- Scripts use the Python standard library only, run on Python 3.8 or later on Windows, macOS and Linux, and write only under `~/.corthex/` or where the user says. A script may call a program the user installed, such as Git or FFmpeg; it takes the program from a path the user gave or from an absolute folder on PATH, never from the current folder, and says what is missing when it cannot run without it. Hook scripts also keep their output under the hosts' limits, and add nothing and exit 0 when they fail.
- The repository-root `dev`, `dev-network`, `dev-host-mounts`, and `dev-mount-guard` are exceptions to the preceding script rule: they are development tools for the Seoul server, run on Linux, and use host tools. Project state uses `${XDG_STATE_HOME:-~/.local/state}/seoul-dev/`; the shared network lock uses `~/.local/state/seoul-dev/`.
- A check that runs inside a web page, such as `corthex-uxui`'s `page-check.js`, is one plain JavaScript file with no dependencies. It reads the page and sends and changes nothing, and `tests/test_uxui.py` keeps it that way. A check that uses a page, such as `interaction-check.py`, drives a browser the user installed: it opens only the address the user gives, lets that browser reach no other host, talks to it over the loopback interface alone, and is for a local or staging copy, never production.
- `corthex-uxui/scripts/motion-scan.mjs` uses the Node.js standard library and the pinned offline scanner in `originals/transitions-dev/`. Run it on an approved, trusted local source directory without external symlinks. It uses no network and writes a report file only to a new path chosen by the user. Use an absolute path to the installed script.
- Nothing leaves the user's machine unless they ask: a script uses the network only in a command made for sending, to an address the user set, for projects the user listed.
- Skills follow the Agent Skills format: only the portable frontmatter fields, the name equal to the folder name, a body under 500 lines, and links that stay inside the skill's folder.
- Skill text is English. README and docs come in pairs, `<name>.md` and `<name>.ko.md`, and a change to one is made to both.
- How to address the user, their language and where records go come from the profile. Never write a person's name, title, email or home path into a skill, doc or example.
- The two manifests of a plugin agree on their shared fields. A version change updates both manifests and every skill's `metadata.version` together.
- A change to the stage contract updates the stage's reference file, `plugins/corthex/skills/corthex/references/stage-contract.md` when IDs or slots change, the stage table in `corthex-nexus`'s `hub.py`, and the tests. `tests/test_hub.py` reads the stage skills' output templates, so a template change must stay readable by the hub.
- The NEXUS server, browser views, design and stage sources live in `kodonghui/corthex-nexus`; this repository owns the `corthex-nexus` hub plugin and its tests. A PR that changes the hub snapshot format or page template must link a product PR updating `hub-ref.json` to that exact commit and include its compatibility-check results.
- Never commit secrets. Keys belong in the host's secret store or environment variables.

## Checks

Run before every commit:

```bash
python -m unittest discover -s tests -v
claude plugin validate --strict .
claude plugin validate --strict plugins/corthex
claude plugin validate --strict plugins/corthex-memory
claude plugin validate --strict plugins/corthex-nexus
```

In CI, a draft pull request runs only the Linux jobs, and its gate reports as `linux-checks`: Linux evidence only. A pull request that is ready for review, a push to `main` and a run of `check` started by hand cover Linux, Windows and macOS, and only these report `all-checks`, the check that `main` requires. Merge a pull request only after `all-checks` has passed on its head. Mark a draft ready once its last run has passed, since a full run does not cancel a draft's run. Review each pull request as [CONTRIBUTING.md's "Pull requests and merges"](CONTRIBUTING.md#pull-requests-and-merges) says, and write `@codex` only in the comment that requests the Codex review.

## Releases

A release is a tag named `<plugin>--v<version>`. After the checks pass on `main`, create it with `claude plugin tag plugins/<plugin>`, which also checks that the manifest and the marketplace entry agree.

## Development environment

On the Seoul server, run project code, tests, and project package installation in the development container with `./dev run <command>`; prepare it with `./dev setup`. Add system packages to `Dockerfile.dev`. The checks above still apply: run unittest through `./dev run`, and run Git, gh, Orca, and Claude plugin validation on the host. Plugin hooks and their scripts continue to run on the host Python as required by their host applications. Do not put secrets in the image or repository.

This container separates development environments and reduces accidents; it does not fully isolate malicious code.

- Inspect any new or changed top-level settings and instruction paths before starting host tools.
- A container can change tracked executables and launcher files; review `git diff` before running them on the host.
- Do not run host Git inside a nested repository in a workspace subdirectory; run it at the workspace root.
