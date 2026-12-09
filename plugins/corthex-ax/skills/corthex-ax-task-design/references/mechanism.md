# Choosing the mechanism per task

The question is who holds the wheel: the model choosing the next step, or code fixing the order.

| Mechanism | The wheel | Fits | First engagement |
| --- | --- | --- | --- |
| Skill + existing connectors (MCP) | the model chooses steps inside the skill's instructions; scripts do calculation and verification | a person starts the work by saying it; output is a draft | stage 1 for all demo tasks |
| Scheduled job + skill | a clock starts it; the skill runs as above | the same report at a fixed time (weekly summary, morning briefing) | executive assistant, weekly summary |
| Own MCP server | the same as the first row, with a new connector | a store with no connector, such as an in-house NAS | stage 2 for the NAS |
| LangGraph (or similar) + MCP | code fixes the order; AI is a node | a start on arrival of mail, approvals that wait days, state several people share | stage-2 candidate for quote arrival |

## Layers, not alternatives

Code, skills and MCP are different layers: MCP connects to a system and lists its tools; a skill is the instructions and files the model reads; code fixes calculations and, in LangGraph, the order. A task usually uses all three. The example engagement's design document opened with this distinction before any task, because the client's staff asked it first.

## Five node kinds

Code; a tool called by code; one AI call; an agent; a stop for a person. Decide each node's kind in the design, and draw it with its chip.
