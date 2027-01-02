# Generation

## When to choose it

Use generation for images, backgrounds, texture references or motion whose details can vary while preserving the story. Use footage when you have suitable rights-cleared originals. In a hybrid shot, generation can supply a background that does not perform the exact event. Keep exact action in the designated layer and actual evidence in its recording. [Runway image-to-video prompting](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide) · [BytePlus Seedance input modes](https://docs.byteplus.com/en/docs/modelark/seedance-2-6)

## Sequence and deliverables

1. Check the actual model, endpoint, input mode, account, region and price through [providers.md](providers.md). Check [rights, transfer scope and cost](rights-and-cost.md) before each request. Use the storyboard's agreed look and shot-specific attempt limits.
2. Develop or select the references and keyframes first. Use a character or object sheet, palette, reference background and needed start/end poses as appropriate. Give each reference one defined role. Check similar shapes, clothing, proportions and light across the selected references before motion. Check texture tiling in both axes, proposed transparent details on light and dark backgrounds, and the consistency of parts in different views. Mark unseen sides as unverified.
3. Use a short request describing subject action, camera movement, speed or order and the desired ending state. Name the input's role and the parts to retain. Choose first-frame, first-and-last, reference video, or editing mode by the shot's need. A guide clip, depth or pose control can help align the result. Verify it in the edit. Keep source frames and descriptions for the selected shot. One example is “A clay sphere rolls down the short ramp into a shallow wooden tray. The camera stays fixed. End with the sphere resting in the tray.”
4. Compare a small set within the shot's limits. Keep selected bytes, hashes, references, model settings, non-secret task IDs, estimated and actual charges, and why candidates were selected or rejected. Link the trimmed source span in [the timeline](timeline.md). [Veo generation best practices](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/video/best-practice) · [Runway video editing guide](https://dev.runwayml.com/learn/edit-and-finish-video-api)

## Pass criteria

Check the candidate at the beginning, middle, key actions and end, as well as at cut boundaries. Compare identity, eye lines, hands, props, object count, camera, visible contact, end state and continuity with the neighboring shots. Check ordered events in context. Retain a selected file as the source for editing. A seed or prompt alone cannot guarantee identical generated frames. Leave exact labels, numbers, logos and captions to [composition](compose.md#exact-overlays).

## Cost and time

Estimate input media or tokens, minimum charge, generated duration, multiple candidates, retries, sound, upscaling and delivery charges. Count rejected candidates and use an existing job's status before deciding whether a retry is needed. Measure actual elapsed queue, generation, download and selection separately. Do not use a partner's price or mode to estimate the directly hosted model. [Runway API pricing](https://docs.dev.runwayml.com/guides/pricing/) · [BytePlus ModelArk pricing](https://docs.byteplus.com/es/docs/modelark/model-pricing)

## Common defects and fixes

Fix identity, composition or incompatible end poses at the anchor stage first. For drifting props, broken contact, wind-up or unplanned cuts, change one variable and compare the same span. Use an authorized source and mask for a local edit when it preserves the agreed shot. Keep a clean accepted shot when a label alone needs correction. For timing that must be exact, use the qualifying input in the event layer under the agreed route. [Image-to-video prompting](https://help.runwayml.com/hc/en-us/articles/48324313115155-Image-to-Video-Prompting-Guide)

## When blocked

If access, quotas, payment, rights, safety policy, region or an outage blocks generation, pause the dependent shot or layer and name the cause, current cost and known resume conditions. Continue already authorized independent work. Do not switch to another provider, an alternative route or a code-drawn substitute without approval. Never work around safety, access or regional restrictions. Present allowed choices, such as reuse of authorized footage or waiting. Resume only on the approved choice.
