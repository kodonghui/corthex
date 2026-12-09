# Stage contract: event dictionary and trace check

Record actual workflow events at their boundaries, in addition to the existing stage sources and DEC, TASK, TC and other trace IDs. The event names below are activity types, not new trace IDs. This is a local audit of recorded work; it neither changes the six stage slots nor replaces checkpoints, approval, live checks or access controls.

## Event dictionary

| Activity | Boundary | Korean description | Result |
| --- | --- | --- | --- |
| `stage_started` | Start any stage (including stage 0; name the feature in its target when repeated) | 프로젝트 또는 기능의 단계 착수(0단계 포함) | `started` |
| `checkpoint_requested` | Send a stage checkpoint request for a specific version | 특정 버전의 체크포인트 요청 | `requested` |
| `checkpoint_passed` | Record the checkpoint owner's pass | 담당자의 체크포인트 통과 기록 | `passed` |
| `checkpoint_withdrawn` | Record a withdrawn pass | 체크포인트 통과 철회 | `withdrawn` |
| `progress_recorded` | Record completed work or a blocker, including stage outputs and PR/QA progress | 단계 산출물, PR·QA 진행 및 차단 사유 기록 | summary |
| `decision_recorded` | Record an actual decision not represented by a more specific approval event | 별도 승인 이벤트에 속하지 않는 결정 기록 | summary |
| `handoff_recorded` | Record the transfer of work | 업무 인수인계 기록 | summary |
| `question_created` | Make a question available to the user on a work item | 사용자에게 항목의 질문 제시 | `opened` |
| `question_answered` | Receive an answer that resolves that exact question | 해당 질문을 해결한 답변 수신 | `answered` |
| `question_withdrawn` | Actually withdraw a question, with the reason | 질문 철회 및 사유 기록 | `withdrawn` |
| `question_log_recorded` | Confirm the question is in the designated human question log | 덕스 등 지정된 질문 탭에 기록 확인 | `recorded` |
| `item_closed` | Close a work item | 작업 항목 종료 | `closed` |
| `item_reopened` | Reopen a work item | 닫힌 작업 항목 재개 | `reopened` |
| `approval_recorded` | Record an approval, denial or withdrawal for an upload, deploy or merge | 업로드·배포·병합의 승인, 거절 또는 철회 기록 | `approved`, `denied`, `withdrawn` |
| `storyboard_agreed` | Record agreement on a specific storyboard version before production; `target_id` is the video ID to render, not the storyboard document ID | 렌더링할 영상 ID를 대상으로 특정 콘티 버전에 합의 | `approved` |
| `storyboard_agreement_withdrawn` | Record withdrawal of that agreement; use the same video ID as `target_id` | 해당 영상 ID의 콘티 버전 합의 철회 | `withdrawn` |
| `render_started` | Start rendering even a preview; use the same video ID as `target_id` | 해당 영상 ID의 렌더링 시작(미리보기 포함) | `started` |
| `document_check_run` | Record the outcome of one term, writing style or meta-text review | 용어·말투·메타 문구 중 한 가지 점검 결과 기록 | `passed`, `failed`, `error` |
| `document_published` | Actually publish the reviewed document version | 점검한 문서 버전의 발행 | `published` |
| `upload_started` | Initiate an upload | 산출물 업로드 시작 | `started` |
| `deployment_started` | Initiate a deployment | 대상 버전의 배포 시작 | `started` |
| `ci_checks_run` | Observe a PR gate's run state, including a pending check or its outcome | PR 검사 대기 상태 또는 결과 확인 | `pending`, `passed`, `failed`, `cancelled`, `error` |
| `pr_merged` | Confirm a PR merge | PR 병합 확인 | `merged` |

## Record format

The bot or worker fills the event fields from the actual source; the user never has to fill a new form. Keep one event per boundary in the designated project records, and export one UTF-8 JSON Lines (JSONL) log for checking: one JSON object per physical line. A table in the records tool can use the same field names. Retain the existing human-readable records. Do not copy the same event from each view into the export.

Every event has these six fields (nonempty strings):

| Field | Korean label | Meaning |
| --- | --- | --- |
| `timestamp` | 시각 | Actual event time in KST: ISO 8601 to the minute, for example `2026-01-05T14:20+09:00`; include seconds when known (`2026-01-05T14:20:35+09:00`) |
| `activity` | 활동 | Exact name from the event dictionary |
| `actor` | 누가 | Actual actor: `user`, `coordinator`, `bot`, `worker` or another authorized `delegate`; not the agent copying their words |
| `target_id` | 대상 ID | Stable ID for the work item, question attempt, PR, document tab, video, scene, stage/feature or decision |
| `evidence` | 근거 | Titled source link, precise record or original words from the source |
| `result` | 결과 | Exact result from the dictionary, or a short description of the actual result where it says summary |

Use IDs unique within the log, including the repository/project when needed (for example `pr:example/shop#12` rather than just `12`). Use nonempty IDs and version identifiers without whitespace. Keep the same ID across events for the same object. A new question, including a repeated question after an answer or withdrawal, gets a new question attempt ID; link it to its work item. Do not substitute a DEC or SCENE ID for the video, document or PR ID a gate matches.

Additional fields become required for these events:

| Events | Fields |
| --- | --- |
| `checkpoint_requested`, `checkpoint_passed`, `checkpoint_withdrawn` | `version`: commit or immutable export under review |
| `approval_recorded`, `storyboard_agreed`, `storyboard_agreement_withdrawn`, `render_started`, `document_check_run`, `document_published`, `upload_started`, `deployment_started`, `ci_checks_run`, `pr_merged` | `version`: exact revision; for storyboard agreement, withdrawal and render events this is the *storyboard* version, for documents the reader-facing document version, and for PRs the full Git head commit SHA (40 or 64 lowercase hex digits, not the merge commit) |
| `decision_recorded`, `checkpoint_passed`, `checkpoint_withdrawn`, `approval_recorded`, `storyboard_agreed`, `storyboard_agreement_withdrawn` | `quote`: decider's own words; `where`: precise original place; `decision_at`: time of those words in the same KST format, no later than the record's `timestamp`. These are separate from the time the agent actually records the decision. For an approval, pass, agreement or withdrawal by someone other than the user also require `delegation`: evidence of the user's specific delegation. |
| `question_created` | `item_id`: stable ID of the work item. Answer, withdrawal and question-log entry use the question's `target_id`, not the item ID. |
| `approval_recorded` | `operation`: `upload`, `deploy` or `merge`, matching the exact action (include its destination/environment in the target ID when relevant) |
| `document_check_run` | `check`: `term_check`, `writing_style` or `meta_text`; `checker_version`: version of the check or review checklist; `candidate_count`: nonnegative integer (null only for an error with no count) |
| `ci_checks_run` | `scope`: `full` for the project's entire required gate, `partial` for anything less (in this repository, the draft's `linux-checks` is partial; the required `all-checks` is full) |
| `pr_merged` | `merge_mode`: `automatic` for an agent or system acting under an automatic merge rule, otherwise `manual` |

`version` may also be supplied for other activities; include it whenever a decision approves a versioned artifact. All extra fields are text except `candidate_count`. A version identifies immutable content: any edit to the storyboard, document or commit that the gate covers gets a different version. Use the actual approved scope; a stage delegate has no authority over an upload, deployment or merge just because they pass a stage. Do not ask again if the user's earlier exact authorization covers the action: record that authorization against the actual target and version, retaining its original words, place, time and conditions. Do not invent or backdate a record.

For example, the following records an upload approval (the first time is the time of recording):

```jsonl
{"timestamp":"2026-01-05T14:20+09:00","activity":"approval_recorded","actor":"user","target_id":"doc:guide:release-folder","version":"v3","evidence":"https://example.com/decisions/DEC-012","result":"approved","operation":"upload","quote":"Upload guide version 3 to the release folder.","where":"Release review call","decision_at":"2026-01-05T14:18+09:00"}
{"timestamp":"2026-01-05T14:21+09:00","activity":"upload_started","actor":"worker","target_id":"doc:guide:release-folder","version":"v3","evidence":"https://example.com/records/upload-3","result":"started"}
```

Never record secrets or credentials. Keep private source text and personal details out of public repositories and reports. Where the records must contain the private decision quote, use the already authorized private records location; if the proof cannot be recorded safely, report that blocker. The checker does not fetch links or print the quotes or evidence. Keep the event stream separate from conversation memory and from NEXUS source or snapshot files.

## Before publication

Run the entry skill's pre-delivery term check on the exact reader-facing document version, and review the writing and meta-text on that version. Record the outcome of each check as its own `document_check_run`, including failures and errors:

- `term_check`: record the term check script's version and candidate count. A candidate is not a verdict. A pass needs either no candidates or a documented reason for retaining every candidate; a read error cannot pass.
- `writing_style`: review titles, prose and labels for natural language in the user's language, not translationese or stock AI phrases. Record the version of the checklist used and the number of issues found.
- `meta_text`: review the actual human view. Keep content, necessary evidence and number sources there; leave incidental production history, fictional-story notices and extraneous operation instructions in records or speaker notes. Record the review checklist version and issue count.

If a check fails, fix the content and give the changed document a new version; repeat the checks on that version. If it cannot be checked, stop and report the blocker. Before publishing, confirm the latest recorded result of **each** check is `passed` for that same document ID and immutable version. Stop if any is missing, failed or in error. Record `document_published` only when the publication occurred. This gate does not grant authority to publish.

## Check the recorded workflow

Use [trace-check.py](../scripts/trace-check.py) from the installed `corthex` skill. Run it by its absolute path, with every path in single quotes, as in the entry skill's term check command. For example:

```sh
python3 '<absolute skill directory>/scripts/trace-check.py' --question-deadline-minutes 60 -- 'events.jsonl'
```

On Windows use `py -3`. The required deadline is in elapsed minutes, including nights and holidays; the example is not a default or an agreed policy. Set it to the project's actual agreed deadline. `--as-of` takes a KST timestamp (default now), for a repeatable report; the exported log must end at or before that time. A cutoff given without seconds means the start of that minute. The script rejects malformed rows, missing required fields, unknown activities and question answers/log entries without their preceding creation event.

The checker orders events by time, using the file order for equal timestamps. If any timestamp in a minute has only minute precision, the file order of that whole minute must be the actual recorded sequence (known seconds must not contradict it). A minute-only timestamp is not evidence of the event happening at second zero. Export in actual occurrence order within such minutes, not the reverse order of a newest-first display. For durations, compare recorded minutes if either event has minute precision; otherwise use seconds. If the evidence does not establish the order or the history, report the incomplete coverage; do not invent a sequence. Include preceding approvals/checks and question/item histories that the events depend on, not just the day's last rows.

| Rule | Applicable case and what passes |
| --- | --- |
| `storyboard_before_render` | Each render start; preceding agreement for the same video and storyboard version, not withdrawn |
| `checks_before_publication` | Each publication; latest preceding result passes for all three checks of the same document and version |
| `approval_before_action` | Each upload or deployment start and PR merge; latest preceding approval with original words, time and place, for the same operation, target and version |
| `closed_item_no_open_questions` | Each close of an item with at least one preceding question and each question created while its item is closed; no unresolved question at closure, none created until reopening. A close with no preceding question is not applicable but still establishes the closed state. Later answers/reopening do not erase a past violation. |
| `full_checks_before_auto_merge` | Each automatic PR merge; latest preceding full-gate result passes for the same PR and head commit; partial checks do not count |
| `question_recording_deadline` | Each question creation; first entry in the designated human question log is no later than the deadline. A late entry or no entry at/after the deadline violates it. Before the deadline a missing entry is pending, even if the question has already been answered. |

The report shows applicable, passed, failed and pending counts for each rule. Pass rate divides passed by decided (passed + failed) cases. Zero applicable cases are N/A (해당 없음), never 100%; if all applicable cases are pending, there is no rate yet. The violation list gives the original row number and target. The open questions list is oldest first, with elapsed age in minutes and question-log status (`on_time`, `late`, `pending`, `overdue`). An answer or a withdrawal closes that question, not other questions on its item.

Exit code 0 means no *observed* violations in a nonempty valid log (pending cases may remain); 1 means at least one violation; 2 means an empty, invalid or unreadable log or invalid arguments. An empty log has no coverage. The audit checks the shape and order of supplied evidence, not its authenticity, the completeness of collection, the document content itself or whether real authorization exists. Keep the actual approval and live stage/CI gates in force even when this check finds no violations.
