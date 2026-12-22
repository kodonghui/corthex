# Choosing slide content and visuals

## 1. One slide

Decide what each slide draws before designing it. Use the approved message and visual direction.

- Write each slide's judgement sentence first: "On this slide the audience decides ___". Choose the layout, chart or diagram that helps that judgement, and keep one line on why.
- Choose a chart by what it should say: deviation from a reference (diverging bar), correlation (scatter), ranking (ordered bar, slope), distribution (histogram, box plot), change over time (line), magnitude (column, bar), part-to-whole (stacked bar, treemap, waterfall), spatial (choropleth), flow (Sankey). The categories follow the [FT Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary) (category names only; use neither its pictures nor its text).
- Choose a diagram by the relation: an unordered set is a list; when one step must end before the next, a process; when the end leads back to the start, a cycle; when the top decides the bottom, a hierarchy (up to four levels); four cells from two axes, a matrix (name both axes). More diagrams are in section 2 below.
- Without data behind it, draw no chart; record the missing evidence.
- Use short natural topic titles (in Korean, for example 문제의식 or 진행 상황) and order + topic section labels. Keep the judgement/conclusion in the narration and evidence, not a forced question or translated sentence in the title. Check that the ordered titles show the flow and each slide's point reads within 3 s. Close with the conclusion in one sentence and the next action. Read titles, narration and rendered copy against the natural-writing and content-only checks in the presentation skill; keep needed evidence and number sources.
- One emphasis per slide. On a comparison slide, mark the one option you recommend, and put the meaning beside each result number.
- Avoid: 3D charts, dual Y axes, bars that do not start at zero, pies with more than six slices, rainbow colours for ordered data, heavy grid lines, Venn diagrams for things that do not overlap, titles that only name a framework ("SWOT analysis"), and the same layout on every slide.
- In a CORTHEX project, follow stage `presentation`: the complete approved scene document with its linked five-column scene table before assets, decks or renders, then the chosen deliverables and their fallbacks.

## 2. Choose a diagram for the slide

Write each slide's one-sentence message first, then pick the one diagram that shows it best.

| What you want to say | Diagram | How to choose between them |
| --- | --- | --- |
| Steps follow one another | Process chevrons, flowchart, swimlanes, cycle (such as PDCA) | 3–5 steps without branches / branches on conditions / who does each step matters / the end leads back to the start |
| What happens when | Roadmap timeline, Gantt chart | Major milestones / overlapping work periods |
| What a user goes through | Customer journey map | Actions, thoughts and feelings at each step |
| What belongs to what | Hierarchy, issue tree, pyramid | Organisation or menu / a problem broken into causes / the base carries the top, or there is less towards the top |
| Layers that work together | Layered architecture, house (roof, pillars, foundation) | Technical layers / goal, strategies and foundations |
| One system receives and sends | System context diagram | Aligned senders left, system in the center, receivers right; two separate arrows for a return exchange |
| One centre joins many without an input/output relation | Orthogonal hub and spoke | One centre, many connections; no diagonal or crossing links |
| Value added step by step | Value chain | The order of activities and what each adds |
| Comparing two or more | Comparison table, Harvey balls, radar chart, before and after | Many criteria / degree in each cell / the shape over 5–8 axes / before and after a change |
| What to choose | Decision tree, trade-off, 2×2 matrix | Follow conditions down / what two options trade / four cells from two criteria (name both axes) |
| Something overlaps | Venn diagram | Only when things really overlap |
| Size, change, share | Bar, line, donut, waterfall, funnel, one big number | Comparing sizes / change over time / share of a whole (few slices) / adding and subtracting to a result / shrinking step by step / one number is the point |
| The situation, the business | SWOT, business model canvas | Strengths and weaknesses, inside and out / the business in nine boxes |

- Use a chart only with real data, and give its source. Without data, do not draw the chart; record the missing evidence in the record.
- Instruct like this: "This slide's message is 'only the second of three steps has a person check it'. Three process chevrons, with the accent colour and a 'person checks' mark on the second only."


Draw connector diagrams with `corthex-diagram`: no curves, diagonals or crossings; named role stickers, short labels above the arrows, and fixed SVG focus beats with a full recap. Check every render.

For implementation and screen checks after the script is approved, use `corthex-uxui`. For timed video, hand off the approved scenes to `corthex-video`.
