# Writing procedures and instructions

Use this pilot for HOWTOs, verification runbooks, next actions in handoffs, commands given to the user and Orca task instructions. Apply it to procedure and instruction text, not an entire mixed document. Keep existing HOWTO command context, EARS requirements and project glossary rules. A project glossary takes precedence for project-specific meanings; use standard field terms and explain unfamiliar terms on first use.

1. Aim for at most 16 Korean eojeol per procedural sentence. This is a provisional threshold, not an official Korean standard. Count each inline code span, parenthetical expression, and number with its unit as one eojeol; count other whitespace-separated units individually.
2. Give one instruction per sentence. Split instructions joined by Korean connective endings. Simultaneous actions may need one sentence.
3. End a procedure with an action verb. Address the user with `-하세요` in Korean; distinguish reports from instructions. Keep each command, its directory, expected result and next decision together.
4. Put conditions and warnings before the instruction. Keep required conditions and objects explicit.
5. Do not place instructions in a note.
6. Before an irreversible command, state the risk level, the condition and the reason or consequence.
7. For descriptive writing, recommend one topic per paragraph, at most six sentences and an explicit actor when known. A 20-eojeol sentence is a pilot review threshold, not a limit. Prefer active voice when an actor is known; natural passive constructions remain useful. Revise Korean `에 의해` and double passives when appropriate.

Before Korean procedure text goes out, run `python3 '<absolute corthex skill directory>/scripts/style-check.py' --mode procedure -- '<file>'` (Windows: `py -3`). Resolve the script in the installed `corthex` skill, not the project. Quote every path as in the term-check instructions in SKILL.md, including paths with spaces or shell metacharacters. For a mixed document, check only its procedure text; do not apply the 16-eojeol threshold to its narrative. Save the selection as a UTF-8 file and pass its quoted path. The `-` input accepts UTF-8 bytes; a PowerShell 5.1 text pipe can replace Korean characters, so use a UTF-8 file there. For narrative text use `--mode narrative` as an optional review. The script checks for passive and long-paragraph candidates in either mode as advisory suggestions; it only warns and does not block sending. It reads plain text and common Markdown, not HTML; pipe-less tables and YAML frontmatter may produce extra warnings. It recognizes a limited set of number units and particles. Its connective and passive checks use heuristics, miss cases and can flag correct text; they do not analyze Korean morphology. Review every warning in context; never shorten away meaning to satisfy a number. Run the separate term check as well. Reassess thresholds after the pilot.

These independently written guidelines draw on [ASD-STE100 Issue 9](https://zenodo.org/records/23666006) and [Korean public language guidance](https://www.korean.go.kr/front/etcData/etcDataView.do?mn_id=&etc_seq=700&pageIndex=1). The English specification and its dictionary are not reproduced.

## Marking revised stage results

Compare the new version with the exact version the reviewer last saw and record the baseline. Preserve the separate approval check against the last approved version. Mark each substantive change where the reader encounters it.

- Put **Added** before new content and **Changed** immediately beside the revised sentence, cell, rule or figure. When useful, give the prior value there too. For a deletion, put **Removed** beside a short struck-through copy of the previous text where readers expect it. Label unapproved removals **Proposed removal** and retain their approval status.
- Use the document's language for the labels. Where the format supports it, use blue for additions and changes and red strikethrough for deletions. Keep text labels so the changes are legible without colour. Use any established completion styling only for completion.
- Annotate the human review view. Keep trace IDs, schema, machine-readable source fields and existing approval status intact. For example, retain the table ID and mark a changed constraint in its review row. Keep a change log as a summary when needed and mark the exact places in the document as well. For Notion review pages, see [Notion stage results](notion-database.md#revision-marks).
- Before reporting a new version, compare the rendered document and affected rows against the baseline. Check that every substantive addition, change and removal is marked at its own location. If a version has no substantive content change, report that with the compared versions. Do not pass a changed revision with missing marks.
- Keep markings through review. When the reader has reviewed that version and the next version is prepared, recompute the markings against the new comparison baseline. Retain the earlier release and its evidence.

## Reviewing against criteria

Agree on the criteria before the first look and keep them fixed for those rounds. The reviewer reads or uses the whole thing once, writes what they understood and where they got stuck, then opens the criteria and judges each one with a quotation or capture. If the first impression and the criteria disagree, report both and use the worse result. Stop at the agreed number of rounds. Correct wrong facts even after the last round.

## Consistent terms

Choose the term by meaning, not by mechanical substitution. A project glossary may define a different standard term. These are consistency choices within the same meaning, not claims that adjacent concepts are synonyms. This table is advisory and independent of the coined-word candidates detected by `term-check.py`; neither table is an exhaustive dictionary.

| Meaning | Preferred term | Avoid mixing with |
| --- | --- | --- |
| Assess evidence against criteria | 검증 | 체크, 확인 |
| Observe or establish a fact | 확인 | 체크 |
| Scheduled human decision point | 체크포인트 | 확인 지점 |
| Location in a filesystem | 경로 | 길 |
| Request for an answer | 질문 | 물음 |
| Version identifier | 버전 | 판 |
| Software component | 모듈 | 부품 |
| Named interface | API | 호출 통로 |
| Code repository | 저장소 | 보관소 |
| Source-code revision | 커밋 | 저장본 |
| Proposed code change | 풀 리퀘스트 | 병합 요청 |
| Code branch | 브랜치 | 분기 |
| Controlled software deployment | 배포 | 내보내기 |
| Reversal of a deployment | 롤백 | 되돌리기 |
| Automated execution | 워크플로 | 작업 흐름 |
| Execution outcome | 결과 | 성적 |
| Expected condition | 전제조건 | 미리 갖출 것 |
| Evidence of a result | 증거 | 흔적 |
| Software defect | 버그 | 오류 사항 |
| Database schema | 스키마 | 구조도 |
