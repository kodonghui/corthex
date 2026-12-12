# Delegation briefs from the example engagement

Three briefs the coordinator sent on 2025-09-09 and 12-10 (KST), in Korean as sent, with what came back. Client, staff, account and server details are removed; bot names are replaced by roles.

## 1. Recording environment on the server Windows machine (23:05)

> 목표: 서버 Windows에 Claude 데스크톱 앱과 1080p 녹화 환경을 준비함. 확인이 아니라 세팅까지 함.
> 실행: 세팅 Claude Opus 5.5 medium, 독립 검증 Codex gpt-6.2-sol max(세팅하지 않은 작업자)가 앱 실행과 10초 녹화를 검증
> 지킬 것: 로그인·비밀번호·인증 코드는 사용자가 직접 입력하므로 그 단계만 멈추고 접속할 곳과 할 일을 알림. 외부 발송 없음.
> 보고: 결과, 사용자가 직접 할 일, 촬영 가능 시점

Follow-ups in the same chat: 23:19 "세팅이 끝나면 12·13·14장 촬영까지 이어서", 23:26 and 23:27 on a provider's region check (see `corthex-ax-demo-recording`), 00:59 "연결은 이미 됨, 메일은 개인 계정끼리", 01:01 "Gemini만 우회".

What came back:

| Time | Report |
| --- | --- |
| 23:27 | setup done: resolution 1280×800 → 1920×1080, Pretendard and Noto Sans KR, OBS 33.0.3 profile 1080p30; no audio device, no GPU, no spreadsheet app; an activation watermark on screen |
| 00:1x | independent check: a 10.40 s 1920×1080 H.264 30 fps recording (312 frames) passed, but the stop script left OBS running and recorded its own terminal window |
| 00:20 | stop script rebuilt: start/stop/status with exit codes, no console window; 59.1 s self-test |
| 01:02 | independent re-verification passed: 47.90 s, 1,437 frames decoded, start/status/stop 0, double start 2, stop without OBS 4 |
| 02:56 | three demo videos passed the third QA round |

## 2. Task designs ④–⑫ (23:12)

> 목표: 과제 ④~⑫와 검수 확인서를 ①~③과 같은 네 칸(요구사항 정의 → 파이프라인 → 구성요소 → 시연·검사 시나리오)으로 설계하고, 과제마다 1920×1080 파이프라인 그림 한 장(corthex-diagram 문법, 덱 색)
> 맥락: 공유 폴더 「덕스 맥락」의 08 양식 분석, 10 과제별 기본 설계 ①~③, 11 미팅, 13 요구사항과 표현 방법, 14 피드백, 15 발표 콘티, 16 인수인계, 99 에이전트 설계 스터디
> 실행: 작성 Claude Opus high, 독립 검토 Codex gpt-6.2-sol max → 반영표
> 지킬 것: 근거 자료에 없는 값은 "가정"으로 표시, 실제 고객 이름·연락처·시리얼 대신 시연 건, 고객 질문은 장표가 아니라 별도 목록

What came back: four-column designs for ④–⑫ and the inspection report, 13 figures (`pipeline_01`–`pipeline_13`, SVG and PNG), 16 questions for the client in a separate file; 43 review findings, 40 applied, 3 partly.

## 3. Slides 4–end spec, then the deck (23:27)

> 목표: 4장~끝 장별 명세를 1~3장과 같은 틀(가. 대사 → 나. 화면 틀 → 다. 글자 배치 → 라. 색·글꼴 → 마. 움직임 → 바. 넣지 않는 것 → 사. 정할 것)로 쓰고, GPT 독립 검토를 반영한 뒤 GPT 작업자가 HTML 덱을 만들어 같은 아티팩트 링크로 올림
> 기준 샘플: 1·3장 명세와 HTML(디자인 기준)
> 실행: 명세 Claude Opus high, 검토 Codex gpt-6.2-sol max, 덱 GPT
> 지킬 것: 화면 글자에 인용부호·줄 번호·제작 경위·조작 안내를 넣지 않음, 실제 고객사·담당자 이름 없음, 모델 이름 없음

What came back: a 1,888-line spec (draft 1 at 00:41), 62 findings and 52 applied, a 34-slide deck at 00:52 with 188 captures at 1920, 1536 and 1366 widths and 0 console errors, 0 overflow, 0 banned phrases. Later changes from the user's voice decisions (01:15–01:21) were written as a section that overrides the earlier ones: an MCP slide added, a rollout slide removed, the open-decisions slide reduced to one blank, the package slide rebuilt around a file tree.
