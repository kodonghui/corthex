# Choosing a diagram

Start from the reader's question. Open the form's reference for a short JSON example and see [forms.md](forms.md) for the generator options.

| Reader's question | Form | When to choose it |
| --- | --- | --- |
| Which records refer to which tables? | [ERD](cards.md#erd) (`erd`) | Use a class diagram for code types. Choose an ERD for keys and cardinalities stored in a database. |
| How do code types relate? | [Class diagram](cards.md#classes) (`class`) | Choose architecture for component responsibilities. Choose a class diagram for members and type relationships. |
| Which components do the work and what do they exchange? | [System architecture](cards.md#system-architecture) (`architecture`) | Choose deployment when the question is where a component runs. Choose architecture for internal responsibilities and exchanges. |
| Where do services run and which volumes do they mount? | [Deployment diagram](cards.md#deployment) (`deployment`) | Choose a layer stack for dependency levels. Choose deployment for hosts, containers and mounts. |
| Who exchanges what with this system? | [System context map](cards.md#system-context) (`context`) | Choose architecture for internals. Choose context for exchanges across the system boundary. |
| How does data move, change and get stored? | [Data flow diagram](cards.md#data-flow) (`data-flow`) | Choose a request route to follow one request. Choose data flow for transformations and stores. |
| When do tasks start, end and overlap? | [Gantt chart](table.md#gantt) (`gantt`) | Choose WBS for the breakdown of work. Choose Gantt for intervals and milestones on a time axis. |
| Who owns each step and where does work change hands? | [Swimlane](table.md#swimlane) (`swimlane`) | Choose sequence for message timing. Choose swimlanes for ownership and handoffs by phase. |
| What work packages, statuses and dependencies are there? | [WBS](table.md#wbs) (`wbs`) | Choose Gantt to show dates. Choose WBS for task groups, status and predecessors. |
| What does a person experience at each stage? | [Journey map](table.md#journey) (`journey`) | Choose user flow for screen actions. Choose a journey map for actions, pain points and opportunities over a longer experience. |
| Who sends each message and when does each participant run? | [Sequence diagram](sequence.md) (`sequence`) | Choose a request route for visited stations. Choose sequence for ordered messages and execution per participant. |
| What happens after each decision? | [Flowchart](flow.md#flowchart) (`flowchart`) | Choose state for changes in one object's lifecycle. Choose a flowchart for steps, branches and decisions. |
| What does the user see and do on each screen? | [User flow](flow.md#user-flow) (`user-flow`) | Choose a sitemap for navigation structure. Choose user flow for the controls and outcomes of a task. |
| What events change this object's state? | [State transition diagram](flow.md#state-transition-diagram) (`state`) | Choose a flowchart for a procedure. Choose state for events and conditions linking lifecycle states. |
| Which stations does a request visit? | [Request route](flow.md#request-route) (`route`) | Choose sequence for the timing of messages. Choose request route for the main path, detours and fallbacks. |
| Which checkpoints and outputs lead to the next phase? | [Project stages](flow.md#project-stages) (`stages`) | Choose WBS for task ownership. Choose a stage diagram for checkpoints and outputs across a project. |
| How are the screens organized? | [Sitemap](tree.md#sitemap) (`sitemap`) | Choose user flow for a screen action. Choose a sitemap for parent and child navigation. |
| Which topics and items belong together? | [Mind map](tree.md#mind-map) (`mindmap`) | Choose a sitemap for navigable screens. Choose a mind map for grouped concepts around one topic. |
| What runs in each layer and what crosses a boundary? | [Layer stack](tree.md#layer-stack) (`layers`) | Choose deployment for physical placement. Choose layers for responsibility and dependency bands. |
| Which commands and policies lead to which events? | [Event storming](board.md#event-storming) (`event-storming`) | Choose state for one entity. Choose event storming for an ordered domain timeline across contexts. |
| Who writes and reads each file or store? | [File-access matrix](board.md#file-access-matrix) (`matrix`) | Choose data flow for how data changes. Choose the matrix for readers and writers grouped around files. |
| What changed between two versions? | [Before and after](board.md#before-and-after) (`before-after`) | Choose stepped figures for several successive changes. Choose before and after for corresponding differences in two states. |
| How does an algorithm or mechanism work inside? | [Concept figure](concept.md) | Choose a structure view to map the parts or frames to follow decisions inside the same example. |
| How does a system appear, grow, change or fail over time? | [Stepped figure](stepped.md) | Choose context focus frames for emphasis on existing exchanges. Choose stepped figures when nodes or their content change. |

Use `corthex-present` to plan a deck, `corthex-uxui` to design screens, and `corthex-video` to produce a video. Choose each diagram here based on the question it answers in that deliverable.
