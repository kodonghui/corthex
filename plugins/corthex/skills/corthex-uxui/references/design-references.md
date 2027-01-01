# Choosing and adapting an original

Before sketching a new look, follow this order: approved brief, policy, tokens and accessibility → chosen original → [craft principles](craft-principles.md) → defaults. General references supply principles. Chosen originals also supply visual values. Features, copy and data come from the project.

## Choose a mode

| Mode | When | What to record or check |
| --- | --- | --- |
| `pick` | The look is open (default) | Find, attach a board, then **stop** for the user's choice. |
| `named` | The user names the original | Skip search and the board. Open the images, check fit and record the user's words, place, time and original IDs. |
| `delegated` | The user explicitly delegates the choice | Search and check the images. Record the delegation's words, place and time, the chosen IDs and why. The user still answers after seeing the result. |
| `inherit` | A later screen follows an approved direction or representative screen | Record its decision link and build within that approval. |
| `none` | A second search found no suitable original and the user opts to proceed without one | Record the search and the user's words, place and time. Build one candidate with the current parts and tokens. |

Report a small edit (one colour or gap) in one line. Silence leaves the choice open. At stage 0, offer originals once. If declined, draw two or three distinct directions on the same content. If accepted, set `stage0` and fill only `actor_task`. Either way, stage 0 needs just who uses the screen and for what, with no plan, screen definition, tokens or formal vote.

## Find and show

1. Start a [local record](#local-record-and-commands) for one representative screen. From the project brief and screen definition, name who does what, what they should read first **and one way to make it stand out**, the main action, data shape and amount, states, mood, assets and widths. Use that same brief to check where the emphasis lands on the render.
2. Read the matching personal references in the profile first. Search for the task, the same task in another industry, and the mood. Use generic terms and keep product, company and internal names out of external queries.
3. Run `sites --kind K --all` for the [site order](reference-sites.csv). Rank one requires eight free options. Find addresses in galleries and prefer public originals for captures. Respect terms and capture rights. Open `person` sites by hand and use the read-only browser for `browser` sites. Record unreadable pages and move on.
4. Start with roughly 20 hits from at least two places, open up to 12 as images and aim to show eight distinct originals. Keep one of any that look alike. For each, record an observation from the image and where it appears. Note gaps and fit for data shape and amount, assets, states and width. Mark direct competitors for a public result. Explain fewer than eight or one place.
5. In `pick`, run `board DIR`. Run `check DIR --step show` and fix failures before presenting. Attach every PNG page or numbered copy directly in the conversation. Put each original's number and a one-line description beneath its image. If the host cannot embed images, give links or files and say so. The HTML is for a closer look. Record the message and **stop before sketching**. Match the reply to its message. Ask and wait if unclear. A new round makes earlier replies stale. Keep preparing content and data. A delegated shortlist can stay private.

> “Choose one to three original numbers. We'll make one design per number. Say ‘none’ if none fit. Tell us what you liked if you wish.”
>
> “옮겨 만들 원본 번호를 1~3개 골라 주세요. 고르신 수만큼 시안을 만들고, 하나만 고르시면 한 장이에요. 마음에 드는 것이 없으면 ‘없음’이라고 해 주세요. 좋았던 점도 알려 주셔도 돼요.”

### No suitable original

If the user says “none” or nothing fits, revise the search and try other industries once. If still empty, ask whether to use the closest look on our wireframe, use an example they supply, or make one candidate with current parts and tokens. Offer the last two if nothing comes close. The first two go to `named`, the third to `none`. Record the reply.

## Adapt and check

1. Plan one candidate for each chosen original. Set its main source and run `check DIR --step build` before drawing. Fix failures first. Work on one screen at a time, with one candidate per worker.
2. Use one original for the look and up to one helper for missing states or flows. Carry order and proportions, alignment, spacing, row density, type sizes, weights and line heights, colour roles and values, corners, borders, shadows, blur, motion duration and easing. Record the original value → our token → applied value, and explain any change. Mark values measured (from inspectable styles) or estimated (from a capture). Keep tokens for each candidate separate from approved tokens.
3. Make fresh names, logos, copy, photos and illustrations. Use licensed font files and code. Keep proprietary interfaces visually distinct unless the user has reproduction rights. Keep captures private.
4. Compare the original and the current candidate at the same CSS width and state. Give the largest difference attention first, with up to three passes including the first. If it gets worse, revert and note the rejected change. Use the restored version's capture in the last comparison and rerun checks. Explain differences required by content, states or accessibility in `kept`, apart from the remaining visual differences.
5. Try the longest actual text, empty state and many items. Run [page-check and interaction-check](checklist.md), then `check DIR --step done` before showing the candidate. Fix failures first. Report remaining differences, check results and record ID.
6. For one candidate get a response to the shown version. For multiple candidates ask the user to choose under the applicable blind comparison rules, then ask separately how they rate that candidate. Show the same content and condition at actual size. Keep the choice with the exact revision and use it to decide where to continue.

> “Can we use it as is, would you use it after changes, or is it a poor fit?”
>
> “이대로 써도 돼요 / 고치면 써요 / 별로예요 중 어떤가요?”

Show a revised candidate after “after changes” and wait for “as is” on that revision before extending the direction to other screens. Keep waiting if the answer is pending. Return to Find and show after “poor fit.” Take real choices from the user. For development, obtain the separate mockup checkpoint approval.

## Local record and commands

Run the local [script](../scripts/references.py) by absolute path with Python 3.8+ (`py -3` on Windows). `DIR` is the printed private record directory outside the product repository.

```text
python3 '<absolute skill directory>/scripts/references.py' sites --kind mobile --all
python3 '<absolute skill directory>/scripts/references.py' new --project example --screen inbox
python3 '<absolute skill directory>/scripts/references.py' board DIR
python3 '<absolute skill directory>/scripts/references.py' check DIR --step show
python3 '<absolute skill directory>/scripts/references.py' check DIR --step build
python3 '<absolute skill directory>/scripts/references.py' compare DIR --candidate draft-a
python3 '<absolute skill directory>/scripts/references.py' check DIR --step done
```

`sites` flags dates older than 90 days and shows each available fallback at most once. `--all` adds person-only entries. `new` defaults to `~/.corthex/references/PROJECT/SCREEN/`. Existing destinations get a new child. Only new record directories get the ignore-all `.gitignore`. `board` uses local Chromium (`--chrome`, `CHROME_PATH`, or PATH) to render `board-<round>.png` pages from local files with network destinations blocked. If Chromium is unavailable it makes numbered copies. `compare` shows both captures and prints the candidate hash. `check` reads only. It exits 0 for a pass, 1 for missing or inconsistent evidence and 2 for a bad command. A `done` pass can still leave a response pending.

Fill `references.json` from the scaffold.

- **Brief and originals.** Set `mode`, fill the brief and, in `none`, `retry.queries` and `retry.reason`. Each `sources` row has `id, name, url, found_via, file, seen, observed, where, fit, show, reason`. Use a local `file` path under the record, `image, text, link` for `seen`, and `fit.data, assets, states, width` for fit. A local `named` original can omit `url`. Set `show: true` for the shortlist and `direct_competitor: true` where applicable. Images need distinct hashes, PNG/JPEG/WebP headers and a shorter side of at least 320 px. Record `shortlist_reason` or `one_place_reason` when needed.
- **Selection.** The board writes `round, made_at, items`. Items fix each `number, source_id, sha256`. The show check matches attachment hashes and verifies that their recorded numbers cover the round. In `pick`, put the sending message's ID in the board's `message` and `pick.reply_to`. Set `pick.round, numbers, source_ids` (in reply order), `words, place, at, by` (`user` or `agent`). Use an ISO timestamp with a timezone. In `named` only IDs and the user's decision evidence apply; in `delegated` use IDs, the delegation evidence and `reason`. Use `pick.decision_link` for `inherit`.
- **Candidates.** Each has `id, version, look_source`, optional `helper_source`, `carried` rows (`what, from, kind, token, to, why`) and `compares` rows (`version, file, sha256, source_width, source_state, our_width, our_state, differences, fixed, kept`). Use `measured` or `estimated` for `kind`. Use numeric CSS widths and state names, or `unknown` where needed. Record an empty differences list when there are none. Use the last row for the current version and copy in the hash from `compare`. Keep the response for the shown revision in `answer` (`version, value, words, at`); use `accept, revise, reject` for the three responses.
