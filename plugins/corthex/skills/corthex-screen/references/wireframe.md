# Wireframe (`wireframe`)

| Slot | This stage |
| --- | --- |
| Inputs | User flows (FL), service flows (or their recorded skip), requirements (REQ), policies (POL), domain contexts, glossary and read models (CTX, TERM) |
| Outputs | `sitemap.yaml`, by default `docs/screens/sitemap.yaml`: the screen tree, one SCR ID per screen with its parent, path, who can see it and the flows that pass through it; screen specification drafts in `screens` (default `docs/screens/`), grayscale frames and wireflows linking each action to its destination |
| Human view | On a project on NEXUS, by default the sitemap drawn from the YAML together with screen specifications and wireframe pages when supported; otherwise a board, a list and slides drawn from the YAML and the grayscale frames, as set in `human`. See Views below |
| Sync | The YAML is the data and the views are drawn from it, so the default `truth` is `source`. Draw the views again after every change. In a Notion view, create the inline database first. Use one row per SCR including the screen definition, states and frame, and keep only the review outline below it. |
| Human checkpoints | The screen structure, interactions, draft copy, states and navigation are agreed |
| Trace IDs | SCR-001…, SCR-001#state |

## Steps

1. Collect every flow step that shows the user something; each distinct view is a screen candidate.
2. Merge candidates that show the same screen with different data or states. An API operation is not a screen; shared controls and the common shell are not pages. Draft their states as part of this stage.
3. Arrange the screens in a tree with paths and access rules.
4. Add the SCR IDs back to the user flows.
5. For each screen, name the context and glossary terms of the aggregates/read models it represents in `terms: [CTX-001, TERM-001]`, or `terms: none`. List the part's terms without a screen in `# without a screen: TERM-002`. Keep an intentionally absent screen explicit rather than adding one to clear a check.
6. Preserve each screen's source lifecycle status, such as `active` or `removed`. A removed screen keeps its ID/history; it is not an active route. This status is separate from the loading/error states of the screen specification and from a stage checkpoint.
7. Name the shell, the parts that every screen shares, in a comment at the top of the YAML: the header, the navigation and where the content starts. List each screen that stands outside it with the reason, such as a sign-in page or a full-screen view.
8. Under a screen, list in a comment each address besides its `path` that opens it in another form: a view in a new tab, a comparison, a thread, a query that changes what is shown. These are routes too, and they are built, checked and walked like any path.

9. Draft each screen specification by [screen-spec.md](screen-spec.md), with purpose, regions, components, actions, state list and draft copy. Do not guess API properties or responses. Mark those cells pending integration. Draw the grayscale frames and a wireflow over the frames for the user paths, then ask for the structure checkpoint.
   For an iPhone or iPad app, read the current guidance for each bar, sheet and control you use. Draw how each screen opens from a link, notification or widget where it applies, including the way back. [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/)

## Checks

- Every flow step that shows something maps to a screen; check the service flows for missing staff/operator screens.
- Every screen is reachable from the root, and no two screens share a path.
- Every screen states who can see it.
- Every screen in the YAML appears once in each view. Each applicable state has a frame; every wireflow action reaches its intended destination.
- The shell is named, and every active screen wears it or is listed outside it with a reason.
- Every route the product answers belongs to a screen: once the product is built, compare the YAML's paths and other addresses with the router's own list, and open each one. A route that still wears an older layout is found by opening every route, never by looking at the screens that were just changed. The `corthex-uxui` skill's `scripts/interaction-check.py` compares the shell across the routes of its plan.
- Count active screen types (SCR), routes, applicable states and distinct API operations separately. Count draft states now, mark API coverage not yet defined; report response and coverage totals at integration and mockup, never a count of operations as a count of screens.

## Views

People change the sitemap only in the YAML, by asking the AI or in a pull request. Draw the three views from it, never by hand, in the same change as the YAML and again before the checkpoint.

- **Board**: the screen tree as a diagram, one box per screen with its ID, name, path and who can see it, and an arrow from each parent to each child.
- **List**: one row per screen in tree order, with its ID, name, path, access and flows.
- **Slides**: one slide per branch under the root, with its screens and the flows that pass through them, for a review meeting.

Put the three views on one page, by default `docs/screens/sitemap.html`, with the time you drew it at the top. Where the host can publish a page, such as an artifact in Claude Code, publish it and put its link in `link`.

A Mermaid flowchart draws the board in GitHub, Notion and most editors:

```mermaid
---
config:
  flowchart:
    curve: linear
---
flowchart TD
  %% grammar: structure
  SCR001["SCR-001 Home<br/>/ · everyone"] --> SCR002["SCR-002 Order detail<br/>/orders/:id · signed-in customer"]
```

## Output template

```yaml
# shell: header, side navigation, content beside the navigation
# outside the shell: none
- id: SCR-001
  name: Home
  path: /
  access: everyone
  status: active
  flows: [FL-001, FL-002]
  terms: none
  children:
    - id: SCR-002
      name: Order detail
      path: /orders/:id
      # also opens at: /orders/:id?view=print (a new tab)
      access: signed-in customer
      status: active
      flows: [FL-002]
      terms: [CTX-001, TERM-001]
```
