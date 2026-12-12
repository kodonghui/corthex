# Pipeline figures

All 13 figures of the example engagement (tasks ① to ⑫ and the inspection report) and the three mechanism figures of the agent design study (methods A, B and C) were drawn with `corthex-diagram`. Use its grammar and its checks; the AX conventions below sit on top.

## Canvas

- 1920×1080, one figure per task, SVG source and PNG, named `pipeline_01` to `pipeline_NN` in task order.
- Background and colours from the deck: in the example engagement a navy background `#0B1626`, text `#F5F7FA`, secondary text `#9AA8B8`. The same figure goes on the demo slide (left 45%) and the appendix, so it must read at both sizes.
- Pretendard with Noto Sans KR as fallback. Title 44 px, subtitle 23 px, step labels 16.5 to 19 px, chips and cards 13.5 to 15 px in the first figures; nothing smaller than 13 px at 1920 wide (`render_pipelines.py --min-font`), and the small chip text is the first thing to check at 45% width.

## Layout

- Horizontal flow, left to right; right-angle connectors only.
- A dashed frame in the middle is the workflow package (one skill folder). Cards above the frame are the scripts, templates and settings a step uses, each joined to its step.
- Top right of the frame: the stage-1 and stage-2 mechanism in one line.
- A green band below is the MCP connection; cylinders at the bottom are the mail and drive stores. Read arrows in one colour, write arrows in another.
- A dashed loop arrow sends an AI-written sentence back for a rewrite, at most twice; then to a person. Calculation and input errors that stop are in the exceptions table, not drawn.
- Sending appears only once per figure: right after the person's approval node, as "send: code calls the mail tool".

## Role chips

Every step carries a named chip, not colour alone (`corthex-diagram` role stickers). The example engagement's chips and borders:

| Chip | Colour | Node kind | Border |
| --- | --- | --- | --- |
| Code | blue `#60A5FA` | code | solid |
| MCP | green `#34D399` | a tool called by code | solid |
| AI once | the deck's AI colour | one AI call | two inner vertical lines |
| Agent | the deck's AI colour | AI plus tools in a loop | dashed |
| Person | amber `#F5A524` | a stop for a person | solid |
| Automatic | grey | a scheduled start | underline |
| Result | white | an output | rounded |

The AI colour was purple in the first figures and became the deck's sky blue `#4FD1E8` on 9/10 so the deck used one meaning per colour.

These colours were the first deck's own and differ from `corthex-diagram`'s role-sticker palette (person blue, AI orange, automatic and system grey). For a new engagement, start from `corthex-diagram`'s palette; use a deck palette only when the user approves it for the deck, and record that choice. Either way keep `corthex-diagram`'s rule: the chip word carries the role, the colour only repeats it, and every text pair reaches 4.5:1 contrast.

## Checks

- `corthex-diagram`'s checks on each figure.
- `render_pipelines.py` for size, text and rendering.
- Look at each PNG at full size and at 45% width; labels must read at both.
