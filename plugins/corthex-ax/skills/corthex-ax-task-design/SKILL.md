---
name: corthex-ax-task-design
description: Stage 5 of a CORTHEX AX engagement. Use when designing how AI takes over each requested business task in four columns (current flow, how AI applies, human approval checkpoints, data and connections), choosing skill plus MCP, LangGraph or a scheduled job per task, and drawing one pipeline figure per task with corthex-diagram at 1920x1080 in the deck's colours.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.2.1"
---

# AX task design

Stage 5 of `corthex-ax`. Draw every figure with `corthex-diagram`, in its grammar, and run its checks; this skill adds the AX conventions on top.

## Steps

1. Read the client requirement table, the reply as sent and the client's forms. Values not in a source are marked "assumption" (가정) and go to the question list.
2. Write the common rules once for all tasks ([references/four-columns.md](references/four-columns.md) section 1): shared data, values read once, who sends, what code calculates.
3. For each task, fill [assets/task-design-4col.md](assets/task-design-4col.md): requirements (input, output, rules, exceptions, completion criteria in EARS form), pipeline, components, demo and test scenarios, open questions.
4. Choose the mechanism per task by who should hold the wheel ([references/mechanism.md](references/mechanism.md)).
5. Draw the pipeline figure from [assets/pipeline-spec.md](assets/pipeline-spec.md) with `corthex-diagram` ([references/pipelines.md](references/pipelines.md)). Render every figure at 1920×1080 with [scripts/render_pipelines.py](scripts/render_pipelines.py) and look at each PNG.
6. Collect the questions for the client in a separate list, not on slides (16 in the example engagement).
7. Delegate the remaining tasks once the first three are agreed, with the whole working document as context; independent review with a reflection table (`corthex-ax` delegation).
8. Gate: the user approves the designs.

```bash
python3 '<skill>/scripts/render_pipelines.py' figures/ --out rendered/ --browser '/absolute/path/to/chrome'
python3 '<skill>/scripts/render_pipelines.py' figures/ --check-only
```

The script checks each SVG's size, its text sizes after `pt` units, transforms and the viewBox (other units are reported as unchecked), meta text and any web resource, and refuses a `.svg` and a `.mmd` with one name. It renders Mermaid sources with the `mmdc` you name, whose browser gets the offline flags through a Puppeteer configuration (the Mermaid CLI's own Node process is not isolated), and SVG to PNG with a Chromium-based browser you name, with name resolution and the proxy blocked, and checks the PNG size. Without a browser it checks and reports the PNGs as not rendered.

## Example

[examples/sales-quote-design.md](examples/sales-quote-design.md) is the example engagement's task ② (distributor quote to sales quote) in four columns, and [examples/pipeline-sales-quote.svg](examples/pipeline-sales-quote.svg) its figure, anonymized.

## Hand-off

- To stage 6 (`corthex-ax-demo-package`): the flows to demonstrate, their inputs, outputs, scripts and approval points, and the demo scenarios.
- To stage 7 (`corthex-ax-deck`): the figures for the demo slides (left 45% of the slide) and the appendix, one per task.
