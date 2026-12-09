# Deliverables

## What the first engagement promised

From the quote, the replies and the client's later requests (the opening video came from the client's mail of 12/4):

| Deliverable | Form |
| --- | --- |
| The presentation | an editable PowerPoint file and the interactive HTML deck, same content |
| Opening video | MP4 |
| Demo videos | one MP4 per demo flow, without sound and with a voice-over |
| Task designs | the twelve tasks in four columns with one pipeline figure each, plus the inspection-report task; also as the deck's appendix |
| Demo skill packages | one zip per skill (and `.skill` where the app takes it), with inputs, expected results and tests |
| Script and narration | the presentation script; narration audio made last, after the lines were final |
| Questions for the client | a separate document (16 questions), not slides |

## Rules

- Compare promise and files line by line; a missing item is reported, not quietly left out.
- Each file in the form the client can open without our tools: PowerPoint for editing, HTML for presenting, MP4 in H.264.
- Raw recordings, test answers, reviewers' reports and anything showing an account stay out of the archive.
- File names in the client's language, with the date, no version words like "final2".

## The deliverables list

`build_delivery_zip.py` reads one JSON list: the archive name, exclude patterns and one entry per promised item, with its folder in the archive and its paths.

```json
{"name": "261214_client_AX_stage1",
 "exclude": ["*.bak*", "raw/*", "*/raw/*", "*for_test_only*"],
 "items": [{"promised": "Interactive HTML deck", "folder": "01_발표 덱", "paths": ["deck/index.html", "deck/video"]},
           {"promised": "Editable PowerPoint", "folder": "01_발표 덱", "paths": ["deck/발표.pptx"]}]}
```

- Every listed path is required. A missing one, or a folder that the exclusions leave empty, is named as `<promised>: <path>` and nothing is written; list alternatives as separate items only when the promise allows either.
- Files keep their layout relative to the common folder of an item's paths: `deck/index.html` and `deck/video` become `01_발표 덱/index.html` and `01_발표 덱/video/…`, so the deck still finds its videos after unpacking. One folder alone puts its contents directly under the item folder; one file alone goes directly in.
- Exclude patterns match the path inside the item, the same path with a leading `./` (so `*/raw/*` also covers a `raw/` folder at the top) and the file name. Check the archive's file list for raw recordings, test answers and evidence before uploading; a matching checksum says the zip is intact, not that it is fit to send.
- The archive name and item folders must be portable relative names: no drive letter, no `..`, no reserved Windows names such as `CON`. Linked files and folders are refused; copy them in.
