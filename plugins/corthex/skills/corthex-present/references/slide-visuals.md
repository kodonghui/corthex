# Choosing slide content and visuals

## 1. One slide

Decide what each slide draws before designing it. Use the approved message and visual direction.

- Write each slide's judgement sentence first: "On this slide the audience decides ___". Choose the layout, chart or diagram that helps that judgement, and keep one line on why.
- Choose a chart by what it should say, from the nine relations and 67 charts in section 3.
- Choose a diagram by the relation: an unordered set is a list; when one step must end before the next, a process; when the end leads back to the start, a cycle; when the top decides the bottom, a hierarchy (up to four levels); four cells from two axes, a matrix (name both axes). More diagrams are in section 2 below.
- Without data behind it, draw no chart; record the missing evidence.
- Before making a deck, send one table for the user to check: each slide's title as its conclusion, the audience's judgement, the evidence and where it sits, and the visual. Mark a slide without evidence "no data" and say where the logic breaks. After making it, check four things: the titles alone read as a story; each slide's point reads within 3 s; no slide overflows; no slide rests on weak evidence. (After the presentation prompt by @juuouse, Threads, 2026.)
- Divider slides carry the section number and name, with the background inverted to mark the rhythm.
- Use short natural topic titles (in Korean, for example 문제의식 or 진행 상황) and order + topic section labels. Keep the judgement/conclusion in the narration and evidence, not a forced question or translated sentence in the title. Check that the ordered titles show the flow and each slide's point reads within 3 s. Close with the conclusion in one sentence and the next action. Read titles, narration and rendered copy against the natural-writing and content-only checks in the presentation skill; keep needed evidence and number sources.
- One emphasis per slide. On a comparison slide, mark the one option you recommend, and put the meaning beside each result number.
- Avoid: 3D charts, dual Y axes, bars that do not start at zero, pies with more than six slices, rainbow colours for ordered data, heavy grid lines, Venn diagrams for things that do not overlap, titles that only name a framework ("SWOT analysis"), and the same layout on every slide.
- In a CORTHEX project, follow stage `presentation`: the complete approved scene document with its linked five-column scene table before assets, decks or renders, then the chosen deliverables and their fallbacks.

## 2. Choose a diagram for the slide

Write each slide's one-sentence message first, then pick the one diagram that shows it best.

| What you want to say | Diagram | How to choose between them |
| --- | --- | --- |
| Steps follow one another | Process chevrons, flowchart, swimlanes, cycle (such as PDCA) | 3–5 steps without branches / branches on conditions / who does each step matters / the end leads back to the start. Draw PDCA always as a circle: in a row it reads as done once |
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

- Name both axes of a 2×2: SWOT (inside and outside × helps and hurts), Eisenhower (urgency × importance), BCG (market share × market growth), Ansoff (existing and new products × existing and new markets), effort and impact, risk (likelihood × impact).
- Use a chart only with real data, and give its source. Without data, do not draw the chart; record the missing evidence in the record.
- Instruct like this: "This slide's message is 'only the second of three steps has a person check it'. Three process chevrons, with the accent colour and a 'person checks' mark on the second only."


Draw connector diagrams with `corthex-diagram`: no curves, diagonals or crossings; named role stickers, short labels above the arrows, and fixed SVG focus beats with a full recap. Check every render.

For implementation and screen checks after the script is approved, use `corthex-uxui`. For timed video, hand off the approved scenes to `corthex-video`.

## 3. Charts by what they say

Nine relations and the charts that show each, after the categories of the [FT Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary) (Financial Times; names only, the descriptions are ours; its poster and text are not copied). Find the relation in the slide's judgement sentence first, then pick the plainest chart in its row that the audience reads without a legend lesson. The same table serves dashboard charts in `corthex-uxui` (components.md "Charts and numbers").

| Relation | Chart | Use it when |
| --- | --- | --- |
| Deviation: above or below a reference (zero, target, average) | Diverging bar | Positive and negative values per item, such as change against target |
| | Diverging stacked bar | Survey answers from disagree to agree, split at neutral |
| | Spine chart | Two opposite groups per item, such as men and women |
| | Surplus/deficit filled line | One series over time, shaded above and below a balance line |
| Correlation: two measures move together | Scatterplot | Two measures per item; say it is not cause unless shown |
| | Line + column | Two measures over time on one axis each; label both axes plainly |
| | Connected scatterplot | How two measures moved together over time; few points |
| | Bubble | Scatter plus a third measure as area; few bubbles |
| | XY heatmap | Two categories crossed, the cell colour a value |
| Ranking: order matters more than size | Ordered bar | Ranks with long labels |
| | Ordered column | Ranks with short labels |
| | Ordered proportional symbol | Ranks where the gap in size is the story |
| | Dot strip plot | Ranks of several items across one scale |
| | Slope | Rank or value change between two moments |
| | Lollipop chart | Ranks with many items; less ink than bars |
| Distribution: how values spread | Histogram | Counts across bins of one measure |
| | Boxplot | Spread and median of several groups side by side |
| | Violin plot | The shape of a spread when it has two humps |
| | Population pyramid | Age and sex of a population |
| | Dot strip plot | Every value of a small set on one line |
| | Dot plot | Values of several groups, compared at points |
| | Barcode plot | Every value as a tick, for many items on one axis |
| | Cumulative curve | Share of items at or below each value |
| Change over time | Line | A trend over many points; the default |
| | Column | Values over a few periods; counts per period |
| | Line + column | A count and a rate over the same time |
| | Stock price | Open, high, low and close per day |
| | Slope | Only the start and end matter |
| | Area chart | A total over time; never several overlapping areas |
| | Fan chart (projection) | A forecast with its uncertainty band |
| | Connected scatterplot | Two measures moving through time |
| | Calendar heatmap | Daily values in a year's pattern |
| | Priestley timeline | Periods with start and end dates |
| | Circle timeline | Events of different size along time |
| | Seismogram | Many sharp events in time, such as earthquakes |
| Part-to-whole: shares of a total | Stacked column | Parts of a total over a few periods |
| | Proportional stacked bar | Shares of 100% across a few groups |
| | Pie | Two or three shares of one total; never to compare |
| | Donut | As a pie, with the total in the middle |
| | Treemap | Many parts in a hierarchy |
| | Voronoi | Parts of a whole shown as areas without a grid |
| | Arc | Seats of a parliament or committee |
| | Gridplot | Shares as 100 squares; reads well for percentages |
| | Venn | Only when groups really overlap |
| | Waterfall | How a start value becomes an end value by additions and subtractions |
| Magnitude: how big | Column | Sizes of a few items with short labels |
| | Bar | Sizes of items with long labels |
| | Paired column | Two series per item, few items |
| | Paired bar | Two series per item, long labels |
| | Proportional stacked bar | Sizes and the shares inside them |
| | Proportional symbol | Very different sizes, as circle areas |
| | Isotype (pictogram) | Counts of things people picture, with whole icons |
| | Lollipop chart | Many sizes with little ink |
| | Radar chart | A profile over 5–8 measures; hard to read exactly |
| | Parallel coordinates | Many items over many measures; for analysts |
| Spatial: where | Basic choropleth (rate or ratio) | A rate per region; never raw counts |
| | Proportional symbol (count or magnitude) | Counts per place, as circles on a map |
| | Flow map | Movement between places |
| | Contour map | A continuous value over an area, such as height |
| | Equalised cartogram | Regions as equal tiles, so small ones count |
| | Scaled cartogram (value) | Regions resized by a value |
| | Dot density | Where individual things are |
| | Heat map | Density of events over an area |
| Flow: how much goes from where to where | Sankey | Quantities splitting and merging through stages |
| | Waterfall | Gains and losses between two totals |
| | Chord | Flows between several groups in both directions |
| | Network | Who connects to whom |

The FT guide also notes uncertainty, animation, interactivity, map projections and colour; the rules for those here are in section 1 and in `corthex-uxui`.
