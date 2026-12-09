# Four-column task design

## 1. Rules common to every task

Write these once, before the tasks; each task then cites them. The example engagement's set:

| Rule | Why |
| --- | --- |
| Mail to clients or suppliers is first a draft; only a draft a person approved leaves. Sending is a node of code calling the mail tool after the approval, switched on in stage 2. In stage-1 demos the node is off and the person sends from the mail app | reply of 9/1 |
| An approval binds one version (body, recipients, attachments, amounts). An edit after approval goes back to calculation and verification and needs a new approval | design principle |
| Draft saves and final saves are separate. Final values of shared data are written by code after approval | form analysis |
| Permissions follow the signed-in account. Cost prices live in a folder shared only with sales and executives; engineers get a separate item list without prices, a separate file, not a view | meeting of 9/4 |
| On verification failure an AI-written sentence goes back to its AI step at most twice; a wrong calculation or input stops and goes to the person | design principle |
| The AI never gets a sending tool | design principle |
| Each node is one of five kinds: code, a tool (MCP) called by code, one AI call, an agent, a stop for a person. Agent nodes only where the number of steps cannot be known | design principle |
| Amounts, dates and quantities are computed by code; the AI never makes or changes a number | form analysis |
| Template formats, formulas and merged cells stay; only value cells are filled | form analysis |
| Each document records who approved and sent it, and when | meeting of 9/4 |
| Stage 1 is skills plus existing connectors; fixed-time work is a scheduled job; an in-house NAS needs its own MCP server in stage 2; LangGraph only for starts on arrival, approvals that wait days or state shared by several people | design principle |

## 2. Per task

1. **Requirements**: purpose, users, stage-1 scope, what it does not do; inputs (stage-1 demo source, stage-2 real source, fields taken); outputs; rules; exceptions table; completion criteria in EARS form (event, always, exception, forbidden) and how they are tested.
2. **Pipeline**: the figure, then a table of steps with the role of each (code, MCP, AI, agent, person).
3. **Components**: SKILL.md, scripts, config, templates, connectors, with what each does.
4. **Demo and test scenarios**: input, expected output; mark which go into the demo video.
5. **Open questions**: for the client's list.

## 3. Shared data

One case flows through every task. In the example engagement, six kinds of shared data were defined (case information, item list, delivery schedule, equipment register, client contacts, document history), each written by named tasks and read by the rest. A W/R table per task makes the reuse visible and is the evidence for the deck's "a value read once goes all the way" line.

## 4. Labels in the text

- "assumption" (가정) for a value no source gives;
- "proposal" (제안) for a new design;
- a source reference for anything from the request, the meeting or the forms;
- no effect or time-saving numbers in the designs.
