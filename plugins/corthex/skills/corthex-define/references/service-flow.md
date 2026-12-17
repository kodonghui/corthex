# Service flow (`service-flow`)

| Slot | This stage |
| --- | --- |
| Inputs | User flows (FL), requirements (REQ), policies (POL), contexts and glossary (CTX, TERM) |
| Outputs | One Markdown file per service flow under `docs/service-flow/` by default, each with `Serves:` FL and REQ links at the top and one Mermaid diagram |
| Human view | On a project on NEXUS, by default NEXUS’s list of service flows; otherwise by default a Notion database, one row per flow with its diagram, as set in `human` (see [notion-database.md](notion-database.md)) |
| Sync | Use the same diagram source in every view and apply changes in the direction `truth` gives. In Notion, create the inline database first, put each flow and its diagram in one row keyed by the source path, and keep only the review outline below the database |
| Human checkpoints | Review each flow's handoffs and failure paths with the checkpoint owner named by the profile/project |
| Trace IDs | No new kind; link FL, REQ and POL |

## Steps

1. Follow each FL from the customer's request through the staff and system work that delivers the result. Use a lane for each actual actor (customer, staff/operator, system or external service); name who does what in each box.
2. Label every cross-lane arrow with what is handed over, a short noun phrase. Record the sender, recipient, payload and what happens on failure or no response; mark waits, scheduled work and automatic triggers. For each service boundary, identify the sending and receiving services, the call or event and its failure path. Record delayed work and its trigger. Keep the handoff table aligned with cross-lane arrows and pass this inventory to the API stage.
3. Use the `corthex-diagram` grammar (lanes, role stickers, straight/right-angle connectors, arrow labels); lint the source and check the actual rendered diagram. Do not name screens or SCR IDs yet, and do not draw API or database internals.
4. If there are no staff or external-service actors and the diagram would duplicate user flow, record `skip: true` and the reason in `note` in the stage settings rather than silently omitting it.

## Checks

- Every FL has at least one service flow or a reason why it has none.
- Every staff and system action has a REQ or POL; report any missing requirement or policy instead of inventing it.
- Every external service has a failure path, and every cross-lane arrow has a label.

## Output template

The [fixed rendering](../assets/service-flow-example.svg) shows the same handoffs when the Mermaid target rounds connectors.

````markdown
# Borrow a book

Serves: FL-001, REQ-001, REQ-002

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart LR
  subgraph customer["① Customer"]
    A["Request loan<br/>REQ-001<br/><span style='background-color:rgb(45,91,211);color:rgb(255,255,255) !important;'>Person</span>"]
  end
  subgraph staff["② Library staff"]
    B["Check eligibility<br/>POL-001 · wait for review<br/><span style='background-color:rgb(45,91,211);color:rgb(255,255,255) !important;'>Person</span>"]
  end
  subgraph system["③ Library system"]
    C{"Eligible?<br/>POL-001<br/><span style='background-color:rgb(94,99,107);color:rgb(255,255,255) !important;'>System</span>"}
    D(["Loan receipt issued<br/>REQ-001<br/><span style='background-color:rgb(94,99,107);color:rgb(255,255,255) !important;'>Automatic</span>"])
    E(["Refusal notified<br/>REQ-002<br/><span style='background-color:rgb(94,99,107);color:rgb(255,255,255) !important;'>Automatic</span>"])
  end
  A e1@-->|Loan request| B
  B e2@-->|Eligibility result| C
  C e3@-->|yes| D
  C e4@-->|no / timeout| E
  %% legend: below
  classDef proc fill:#f8f9fa,stroke:#495057,color:#212529
  classDef term fill:#e7f5ff,stroke:#1c7ed6,color:#212529
  classDef decide fill:#f3f0ff,stroke:#7048e8,color:#212529
  classDef pass stroke:#868e96,stroke-width:1.5px
  class A,B proc
  class D,E term
  class C decide
  class e1,e2,e3,e4 pass
```

| Shape or line | Means |
| --- | --- |
| Rectangle | Action |
| Diamond | Decision |
| Stadium | Result / end |
| Grey arrow | Handoff or next action |

| Sender | Recipient | Handoff | Wait / failure |
| --- | --- | --- | --- |
| Customer | Library staff | Loan request | Wait for review; if no review by the deadline, refuse and notify |
| Library staff | Library system | Eligibility result | Automatically issue the receipt or notify refusal; a missing result at the deadline follows refusal |
````
