---
name: corthex-video
description: "Use when making or editing a timed video or MP4, including 3D or Blender animation, a product introduction, filmed footage or screen recording, motion graphics, generated clips, or a mix. Covers 3D 영상 만들어 줘, 제품 소개 영상, 홍보 영상, 릴스, 영상 편집해 줘. Not for interactive screens or UI motion (corthex-uxui), the overall talk or live-demo plan (corthex-present), or diagrams for documents (corthex-diagram)."
license: Apache-2.0
compatibility: Any Agent Skills client. Local checks use Python 3.8+ and the user's FFmpeg/ffprobe. The 3D route uses the user's Blender.
metadata:
  author: kodonghui
  version: "0.52.0"
---

# Produce a video

Start by stating the chosen route and why in one sentence, then draft the text-only scene document using [workflow.md](references/workflow.md).

## Choose by shot or layer

For an editing request, start by choosing useful spans of the supplied footage. For new material, identify the evidence and the layer that must show each event. Choose a route for each element. Record a shot that combines routes as **hybrid** and name every layer.

| Need | Route |
| --- | --- |
| Actual software behavior, a real event, or a physical product in use | [Capture](references/route-capture.md) from actual footage or screen recordings |
| Precise contact, repeated motion, physical simulation or a fixed camera path | [3D](references/route-3d.md) in Blender |
| Timed lettering, diagrams or sourced data as the subject | [Motion graphics](references/route-motion-graphics.md) |
| Imagery with room for variation, such as atmosphere or a background | [Generation](references/shots-and-prompts.md) or available footage |
| Several routes in one shot | [Hybrid](references/compose.md), with evidence and exact events on their own layers |

Honor a requested tool or medium. If a product introduction asks for 3D, use it for illustration and actual footage for the product's behavior. Use the user's preferences to break ties.

## Work through four stages

1. **Story.** Draft the scene document with the purpose and destination, promised result, visible evidence, time to see it, routes, look, limits and proposed transfers. Get the user's recorded agreement before making assets, generating video or rendering even a preview.
2. **Rough cut.** Use one [timeline.json](references/timeline.md) to assemble and watch a low-cost version from beginning to end. Verify the ending without sound, obtain any required product capture and update the estimate.
3. **Production.** Replace the riskiest shot the ending depends on first. Check events and adjacent cuts, compose exact overlays and lock the picture. Follow the picture-and-lines checkpoint in the workflow.
4. **Finishing.** Finish voice, sound, color, encoding and any required disclosure. [Check and play the actual file](references/checklist.md) from start to finish and obtain the user's final approval.

## Rules at execution

- Apply the [render agreement check](references/workflow.md#render-agreement) before every render. Check the actual file versions, rights, destination and remaining budget [before any generation call or external transfer](references/rights-and-cost.md#before-calling-or-sending).
- Use actual capture for product evidence. Put exact copy, numbers, logos and captions on the [composition](references/compose.md) as editable overlays.
- When generation is blocked, pause that dependency and continue independent authorized work. Resume or change the affected route only under its [stop rule](references/shots-and-prompts.md#when-blocked).
