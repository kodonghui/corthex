# User flow (`user-flow`)

| Slot | This stage |
| --- | --- |
| Inputs | Requirements (REQ) and policies (POL) from stage `requirements`, contexts and glossary (CTX, TERM) |
| Outputs | One file per flow in the stage's `source` folder, by default `docs/user-flow/`. Add an overall Mermaid map in `map.md` in the same folder (one overview covering all FLs, optional for a single FL), with no new ID. Each individual flow file holds one Mermaid flowchart with an FL ID; each step names the REQ IDs it serves, and the SCR IDs once the wireframe sitemap exists |
| Human view | On a project on NEXUS, by default NEXUS's list of the flows; otherwise by default a Notion database with one row per flow and its diagram, as set in `human`; for a workshop, a board such as Miro. See Diagrams below and [notion-database.md](notion-database.md) |
| Sync | Diagrams are text, so changes show in the repository's history. Apply changes in the direction `truth` gives |
| Human checkpoints | Each flow's main path and its main failure paths are reviewed |
| Trace IDs | FL-001… |

## Steps

1. Pick the goals users come with; each goal is one flow.
2. Draw the main path first, then the failure paths the requirements imply: invalid input, missing permission, network or payment failure.
3. Label each step with the requirements it serves. At a decision point, name the POL IDs that decide the branches.
4. Draw the overall map from entry points to FLs and the transitions between them; use FL IDs as references, never definitions, and list requirements that no flow uses as gaps or out of scope.

## Checks

- Every Must requirement appears in at least one flow. Every FL appears in the overall map and is reachable from an entry point, unless the single-flow map is omitted.
- Every policy-governed decision names the applicable POL IDs.
- Every decision has all of its branches, and every flow has an end.
- Failure paths exist wherever a requirement describes unwanted behaviour.

## Diagrams

Keep the Mermaid flow in the repository as stage source. Generate a board-theme user flow from the same steps for reader-facing documents. For the repository flowchart, use the Mermaid classes from `corthex-diagram` and check the source with its lint. The template uses rectangles for steps, diamonds for labelled decisions, stadiums for endings, an ID and class on every connector, and a legend. A flow that also shows stores or model calls uses those kinds and lines too.

- GitHub and most editors draw a Mermaid block in a Markdown file as a diagram.
- In Notion, create the inline flow database first and keep only the review outline below it. Put each flow's Mermaid code in a code block on its own row, with the language set to Mermaid. Copy the code unchanged from the source and add the generated image for review. Link to the overall map in the review outline when needed.
- For a workshop, draw the flows on the project's Miro board, one frame per flow, the way stage `domain` sets up the board in the `corthex-discover` skill. At the checkpoint, bring what people changed on the board back into the files; the files stay the source.

## Output template

````markdown
# FL-001 Place an order

Serves: REQ-001, REQ-002

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart TD
  A["Open cart<br/><span style='background-color:rgb(45,91,211);color:rgb(255,255,255) !important;'>Person</span>"] e1@--> B["Confirm address<br/>REQ-004<br/><span style='background-color:rgb(45,91,211);color:rgb(255,255,255) !important;'>Person</span>"]
  B e2@--> C{"Payment succeeds?<br/><span style='background-color:rgb(94,99,107);color:rgb(255,255,255) !important;'>System</span>"}
  C e3@-->|yes| D["Show confirmation<br/>REQ-001<br/><span style='background-color:rgb(94,99,107);color:rgb(255,255,255) !important;'>Automatic</span>"]
  C e4@-->|no| E["Cancel order and explain<br/>REQ-002<br/><span style='background-color:rgb(94,99,107);color:rgb(255,255,255) !important;'>Automatic</span>"]
  D e5@--> F([End])
  E e6@--> F
  %% legend: below
  classDef term fill:#e7f5ff,stroke:#1c7ed6,color:#212529
  classDef proc fill:#f8f9fa,stroke:#495057,color:#212529
  classDef decide fill:#f3f0ff,stroke:#7048e8,color:#212529
  classDef pass stroke:#868e96,stroke-width:1.5px
  class F term
  class A,B,D,E proc
  class C decide
  class e1,e2,e3,e4,e5,e6 pass
```

| Shape | Means |
| --- | --- |
| Rectangle | A step |
| Diamond | A decision; each branch is labelled |
| Stadium | Where the flow ends |
````

The optional single-flow or required multi-flow map has no ID of its own (example `map.md`):

````markdown
# User flow map

```mermaid
---
config:
  flowchart:
    curve: linear
---
flowchart LR
  %% grammar: structure
  A["Entry: shop"] --> B["FL-001 Place an order"] --> C["FL-002 Track an order"]
```
````
