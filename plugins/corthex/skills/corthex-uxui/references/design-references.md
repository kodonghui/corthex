# Choosing and adapting an original

Start with the approved brief, policy, tokens and accessibility, then the chosen original, [craft principles](craft-principles.md) and defaults. General references supply principles. Chosen originals also supply visual values, even when a session summary gives the general rule. Features, copy and data come from the project.

## Choose a mode

| Mode | When | What to record or check |
| --- | --- | --- |
| `pick` | The look is open (default) | Find, attach a board, then **stop** for the user's choice. |
| `named` | The user names the original | Skip search and the board. Ask for a viewable capture if it cannot be opened. Check fit and record the user's words, place, time and original IDs. |
| `delegated` | The user explicitly delegates the choice | Search and check the images. Record the delegation's words, place and time, the chosen IDs and why. The user still answers after seeing the result. |
| `inherit` | A later screen follows an approved direction or representative screen | Record its decision link and build within that approval. |
| `none` | The user agrees after a retry finds no fit or a required step is unavailable | Record the evidence and the user's words, place and time. Build one candidate with current parts and tokens. |

For a small edit, skip the record and report one line. Silence leaves the choice open. For a direct request with an open look, find and show originals immediately in `pick`, even without a project or brief. Offer originals once only during stage 0 planning in words. If the user declines that offer, draw two or three distinct directions with the same content and keep them with the starting conversation. Skip this originals record for those mockups. Keep that choice for later mockups in the conversation unless the user asks for originals. Once a board is shown, use the `pick` selection and retry rules. For a stage 0 reference mockup using this record, set `stage0` and fill only `actor_task` and `enjoy` in the brief. Stage 0 needs no plan, screen definition, tokens or vote.

## Find and show

If you cannot search, capture or attach images and the mode needs that step, say which, ask for an original or permission to proceed without one, and wait.

1. Start a [local record](#local-record-and-commands) for one representative screen. From the request and any product brief or screen definition, name who does what and add the enjoy line. Outside stage 0, also name what they should read first **and one way to make it stand out**, the main action, data shape and amount, states, mood, assets and widths. Without a product brief, fill those fields from the request and reasonable defaults. Mark assumptions in the working brief and start the search. Look for originals whose layout, order or feedback could support that moment. Leave their features and wording with the originals. Use that same brief to check where the emphasis lands on the render.
2. Use personal references. Search for the task, its equivalent in another industry, and the mood. Keep product, company and internal names out of external queries.
3. Run `sites --kind K --all` for the [site order](reference-sites.csv) and start address. Rank one has 8+ free options for that kind's checked task. If blocked, log it and move to the next site. Find addresses in galleries and capture public originals. Respect terms and capture rights. Open `person` sites by hand and `browser` sites with a read-only browser.
4. Scan about 20 hits from at least two places, open up to 12 images and aim for eight originals. Keep one of any that look alike. Record an image observation and its place, gaps and fit for data shape and amount, assets, states and width. Mark direct competitors in the message for public results. Explain fewer than eight or one place.
5. In `pick`, run `board DIR` and fix failures from `check DIR --step show`. Attach images directly in the conversation. List numbers and one-line descriptions below each PNG page. Send each unnumbered copy one at a time with its number and a one-line description. If embedding fails, attach files and say so. The HTML shows full captures. Record the message and **stop before sketching**. Match replies to it. Ask and wait if unclear. Earlier replies expire on a new round. Prepare content and data while waiting. A delegated shortlist can stay private.

> “Choose one to three original numbers. We'll make one design per number. Say ‘none’ if none fit. Tell us what you liked if you wish.”
>
> “옮겨 만들 원본 번호를 1~3개 골라 주세요. 고르신 수만큼 시안을 만들고, 하나만 고르시면 한 장이에요. 마음에 드는 것이 없으면 ‘없음’이라고 해 주세요. 좋았던 점도 알려 주셔도 돼요.”

### No suitable original

If the user says “none” or nothing fits, revise the search and try other industries once. If still empty, ask whether to use the closest look on our wireframe, use an example they supply, or make one candidate with current parts and tokens. Offer the last two if nothing comes close. The first two go to `named`, the third to `none`. Record the reply.

## Adapt and check

1. Plan one candidate for each chosen original. Set its main source and run `check DIR --step build` before drawing. Fix failures first. Work on one screen at a time, with one candidate per worker.
2. Use one original for the look and up to one helper for missing states or flows. Carry order, proportions, alignment, spacing, row density, type sizes, weights, line heights, colour roles and values, corners, borders, shadows, blur, motion duration and easing. Record original value → our token → applied value and explain changes. Mark values measured (styles) or estimated (capture). Keep candidate and approved tokens separate.
3. Make fresh names, logos, copy, photos and illustrations. Use licensed font files and code. Keep proprietary interfaces visually distinct unless the user has reproduction rights. Keep captures private.
4. Compare the original and candidate at the same CSS width and state. Fix the largest difference first, with up to three passes including the first. If worse, revert, note the rejected change, move the restored version's comparison to the end and rerun checks. Record differences required by content, states or accessibility in `kept`, apart from remaining visual differences.
5. Try the longest actual text, empty state and many items. Use the [render checklist](checklist.md) to locate the enjoy line's moment during the comparison passes. If it is still missing at the limit, leave `enjoy_seen` empty, report the failed check and leave the candidate pending. Run page-check and interaction-check, then `check DIR --step done` before showing the candidate. Fix failures first. Report remaining differences, check results and record ID.
6. For one candidate get a response to the shown version. For multiple candidates ask the user to choose under the applicable blind comparison rules, then ask separately how they rate that candidate. Show the same content and condition at actual size. Keep the choice with the exact revision and use it to decide where to continue.

> “Can we use it as is, would you use it after changes, or is it a poor fit?”
>
> “이대로 써도 돼요 / 고치면 써요 / 별로예요 중 어떤가요?”

For “after changes,” archive `compares` and `answer` in `review_history` and start a new `compares` list. Check the revised render and refresh `enjoy_seen` and `enjoy_seen_version`. Show the revised candidate and wait for “as is” on that revision before extending the direction. Return to Find and show after “poor fit.” For development, obtain the separate mockup checkpoint approval.

## Local record and commands

Run the local [script](../scripts/references.py) by absolute path with Python 3.8+ (`py -3` on Windows). Without a project, use a local task label for `--project`. `DIR` is the printed private record directory outside the product repository.

```text
python3 '<absolute skill directory>/scripts/references.py' sites --kind mobile --all
python3 '<absolute skill directory>/scripts/references.py' new --project example --screen inbox
python3 '<absolute skill directory>/scripts/references.py' board DIR
python3 '<absolute skill directory>/scripts/references.py' check DIR --step show
python3 '<absolute skill directory>/scripts/references.py' check DIR --step build
python3 '<absolute skill directory>/scripts/references.py' compare DIR --candidate draft-a
python3 '<absolute skill directory>/scripts/references.py' check DIR --step done
```

`sites` flags checks older than 90 days and includes person-only entries with `--all`. `new` defaults to `~/.corthex/references/PROJECT/SCREEN/`. Existing destinations get a new child. New records get an ignore-all `.gitignore`. `board` uses Chromium (`--chrome`, `CHROME_PATH`, or PATH) for offline PNG pages or makes numbered copies. Tall previews show the top of the capture. In a container or restricted server, `board DIR --chrome-arg=--no-sandbox` may be needed. `compare` shows both captures and prints the candidate hash. `check` reads only and exits 0 for a pass, 1 for missing or inconsistent evidence and 2 for a bad command. A `done` pass can leave a response pending.

- **Brief and originals.** Set `mode` and fill the brief in `references.json`. Put the enjoy line in `brief.enjoy`, checked at `show` for `pick`, `named` and `delegated`, and at `build` for `inherit` and `none`. For `none`, record `retry.queries` and `retry.reason` for a second search, or `retry.unavailable` with what could not be done and why. Each source has `id, name, url, found_via, file, seen, observed, where, fit, show, reason`. Use a local `file` under the record, `image, text, link` for `seen`, and `fit.data, assets, states, width` for fit. A local `named` source can omit `url`. Set `show: true` for the shortlist and `direct_competitor: true` where applicable. Images need distinct hashes, PNG/JPEG/WebP headers and a shorter side of at least 320 px. Give `shortlist_reason` or `one_place_reason` as needed.
- **Selection.** The board writes `round, made_at, items`. Items fix each `number, source_id, sha256`. The show check matches attachment hashes and verifies that their recorded numbers cover the round. In `pick`, put the sending message's ID in the board's `message` and `pick.reply_to`. Set `pick.round, numbers, source_ids` (in reply order), `words, place, at, by` (`user` or `agent`). Use an ISO timestamp with a timezone. In `named` only IDs and the user's decision evidence apply; in `delegated` use IDs, the delegation evidence and `reason`. Use `pick.decision_link` for `inherit`.
- **Candidates.** Give each candidate a distinct `id`. Record `version`, `enjoy_seen` with the moment's location and state on the current render, and `enjoy_seen_version` for the version you saw. In `none`, record one current candidate. In `inherit`, record each current variant within the approved direction. Leave `look_source` empty in both modes and preserve earlier candidates outside the active list when switching modes. For an adapted candidate, also record `look_source`, optional `helper_source`, `carried` rows (`what, from, kind, token, to, why`) and `compares` rows (`version, file, sha256, source_width, source_state, our_width, our_state, differences, fixed, kept`). Use `measured` or `estimated` for `kind`. Use `none` for `token` when no design token applies. At stage 0, `token` is optional. Use numeric CSS widths and state names, or `unknown` where needed. Record an empty differences list when there are none. Use the last row for the current version and copy in the hash from `compare`. Keep the response for the shown revision in `answer` (`version, value, words, at`) with `accept, revise` or `reject`.
- **Reusing older records.** Add `brief.enjoy` when you next run a command that checks the brief. Before `done`, inspect the current render and add the candidate evidence above. Keep the existing record, captures and decisions.
