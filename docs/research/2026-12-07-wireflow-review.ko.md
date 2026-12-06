# wireflow-review 설계 분석과 CORTHEX 활용 아이디어

[English](2026-12-07-wireflow-review.md)

- **대상:** [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review) (제품 이름 "XU Wireflow Review", 스킬 v0.7.1)
- **확인한 때:** 2026-12-07 01:44~02:10 KST (서버 시계). 확인한 커밋: `094b1c6f12b0368d8e38e511cb66190bc9587eaf` (2026-11-30 12:01 KST, 기본 브랜치 `main`의 마지막 커밋).
- **성격:** 조사 보고서입니다. 이 저장소의 코드는 바꾸지 않았습니다. 이 후보를 어떻게 들일지의 결정과 PR 계획은 [외부 스킬·도구 통합 결정표와 계획](../external-skills-plan.ko.md)에 있습니다.

## 1. 결론 먼저

- **무엇인가.** AI 스킬입니다. AI가 기획 메모나 기존 화면을 "흐름 JSON" 한 파일로 옮기고, 그 파일에서 **누를 수 있는 회색 더미 화면 지도(와이어플로우)** 가 HTML 한 파일로 만들어집니다. 와이어플로우는 화면을 단순하게 그린 와이어프레임들을 이동 화살표로 이은 그림입니다.
- **무엇에 쓰나.** 디자인을 정하기 전에 뒤로 가기·취소·실패 후 재시도 같은 **놓치기 쉬운 경로**를 직접 눌러 확인합니다. 그리고 고칠 점을 **AI에게 그대로 붙여 넣을 프롬프트**로 복사합니다.
- **추천: (c) 아이디어만 우리 것으로 다시 만들기.** 저장소에 라이선스가 없어서 코드·화면·글꼴 파일을 복사하거나 포크해 배포할 권리가 없습니다(3장). 동작 방식은 충분히 단순해서 CORTHEX의 FL·SCR 원본에서 다시 만들 수 있고, 그렇게 해야 우리 추적 ID와 이어집니다.
- **넣을 곳.** 공용 `corthex`의 08단계(화면 상태 와이어프레임)와 12단계(TC 초안)에 먼저, 그다음 NEXUS(경로 겹쳐 보기, 핀 여러 개 → 개발 프롬프트). 개인 플러그인에는 넣을 것이 거의 없습니다.
- **가치가 큰 다섯 가지** (7장의 번호):
  1. 08단계 와이어프레임을 조작으로 이어서 누를 수 있게 만들기 (아이디어 1)
  2. 흐름 그래프 정적 검사: 끊긴 연결·도달 불가·출구 없음 (아이디어 2)
  3. NEXUS 핀 여러 개를 "개발 요청 프롬프트" 하나로 복사하고 상태를 두 단계로 나누기 (아이디어 9·10)
  4. 전환 목록에서 12단계 TC 초안 뽑기, 모바일 QA 비교 실험의 공통 분모로 쓰기 (아이디어 21·22)
  5. 화면마다 "기획 원문 / AI 추정" 표식과 미정 질문 붙이기 (아이디어 4)

## 2. 무엇을 어떻게 확인했나

이 장은 사실과 방법만 적습니다. 추정은 `[추정]`으로 표시합니다.

| 한 일 | 방법 | 결과 |
| --- | --- | --- |
| 저장소 상태 | `gh api repos/JeongK7998/wireflow-review` | 2026-11-21 생성, 마지막 push 2026-11-30, 별 30·포크 5, 기여자 1명, 커밋 14개, `license: null` |
| 복제 | 새 빈 폴더에 `git clone`. 저장소 안의 스크립트는 하나도 실행하지 않음 | 추적 파일 83개 |
| 읽은 것 | `.agents/skills/wireflow-review/`의 `SKILL.md`, `references/` 2개, `scripts/` 2개, `assets/`의 엔진·뷰어 일부, `release/`의 `HOW_TO_USE.md`·`APPLY.md`·README 2개, 예제 설명과 흐름 JSON, 루트 `scripts/` 3개 | 4장 |
| 스킬 ZIP | Python `zipfile`로 목록만 읽음 (압축을 풀어 실행하지 않음) | `wireflow-review-v0.7.1.zip`은 파일 38개, 풀면 약 1.96 MB. SHA-256이 `release/SHA256SUMS`와 같고, 38개 모두 저장소의 `.agents/skills/wireflow-review/`와 바이트까지 같음 |
| 예제 조작 | `release/example/pottery-booking.ko.html`을 서버의 `chrome-headless-shell`(Playwright 빌드 1255)로 열고, 직접 쓴 구동 스크립트로 실제 클릭·입력 이벤트를 보냄. 창 크기 1440×1000, 그리고 390×844 | 5장. 캡처 30장 |
| 외부 통신 | 브라우저의 모든 요청을 가로채 `file://` 밖은 차단하고 기록 | 모든 실행에서 외부 호스트 요청 0건, 페이지 오류 0건 |
| 호스팅된 데모 | `curl`로 상태만 확인 | `https://jeongk7998.github.io/wireflow-review/example/pottery-booking.ko.html`이 HTTP 200, 받은 크기 2,308,152바이트로 저장소의 예제 파일과 같음. 설치 없이 열어 볼 수 있는 주소 |
| 이 문서의 그림 | 그림 3장을 `corthex-diagram`의 `diagram-check.py`로 검사하고, Mermaid 12.3.0과 12.1.0으로 서버에서 그려서 봄. 두 버전은 그 스킬의 `targets.md`가 GitHub와 Notion의 버전으로 적은 것. 밝은 테마는 두 버전, 어두운 테마는 12.3.0. 영어 문서의 그림은 라벨만 다르며 같은 검사와 같은 렌더를 거쳤습니다 | 두 언어 모두 검사 지적 0건. 단어 중간에서 끊긴 글자 없음, 상자 글자 위를 지나는 선 없음. 다른 레인에서 들어오는 선이 레인 제목 위를 지나는 곳이 4곳(4.1 그림의 ②·③, 6장 그림의 ②·③)이고, 제목이 읽혀서 그대로 둠 |

하지 않은 것은 다음과 같습니다. 이 부분의 설명은 코드와 문서를 읽은 내용입니다.

- 저장소의 Node 스크립트 실행 (`wireflow.cjs`의 `check`·`build`·`serve`·`verify`)
- Codex CLI를 쓰는 "연결 미리보기"
- XState·Playwright 독립 검증
- 영문 예제와 Night Atlas 예제 조작
- 실제 휴대폰 터치

캡처와 로그는 저장소에 넣지 않고 저장소 밖의 조사 폴더에 두었습니다. 폴더의 위치는 비공개 기록에 적었습니다(폴더 안에는 `shots/` 30장, `logs/`에 조작 기록과 복사된 프롬프트 원문 2개, `driver/`에 구동 스크립트, `diagrams/`에 이 문서의 그림을 그려 본 결과 9장). 이 저장소가 공개 저장소라서, 라이선스가 없는 남의 화면을 올리지 않기 위해서입니다.

## 3. 라이선스 확인 결과

| 확인한 곳 | 결과 |
| --- | --- |
| 저장소 루트와 전체 추적 파일 | `LICENSE`·`COPYING`·`NOTICE` 없음 |
| GitHub API | `license: null`, `GET /repos/…/license`는 404 |
| 스킬 `SKILL.md` 머리말 | `license` 항목 없음 |
| 저장소 안의 라이선스 글 | 글꼴 4종(Inter, Patrick Hand, Gaegu, Noto Sans KR)의 OFL 고지뿐 |
| 제작자 자신의 글 | `release/README.ko.md` 84행: "스킬 코드와 홍보물의 공개 재배포 라이선스는 제작자가 정할 항목이다." |
| GitHub 릴리스 4개(v0.5.0~v0.5.4)의 설명 | 라이선스 언급 없음 |

뜻: GitHub 문서 「Licensing a repository」는 라이선스가 없으면 기본 저작권법이 적용되어 "no one may reproduce, distribute, or create derivative works from your work"라고 적습니다. GitHub 이용 약관 D.5는 공개 저장소를 GitHub 안에서 보고 포크하는 것까지만 허락합니다. 그래서 **코드·CSS·예제 JSON·그림·글꼴 파일을 우리 플러그인에 복사하거나, 고친 버전을 배포할 수 없습니다.** 포크는 GitHub 안에서는 가능하지만, 포크를 고쳐서 우리 플러그인으로 나눠 주는 것은 같은 문제에 걸립니다. 개인이 내려받아 자기 프로젝트에서 써 보는 것까지 허락되는지는 글로 정해진 것이 없습니다 `[추정: 제작자는 README에서 설치를 권하지만, 권리 범위는 정하지 않았습니다]`.

## 4. 설계 분석

### 4.1 전체 흐름

```mermaid
---
config:
  flowchart:
    wrappingWidth: 240
---
flowchart TB
  subgraph L1["① 만들기: AI 에이전트"]
    BRIEF@{ shape: doc, label: "기획 메모,<br/>기존 화면,<br/>라우트" }
    AGENT@{ shape: fr-rect, label: "에이전트가<br/>흐름 JSON<br/>작성" }
    FLOW@{ shape: cyl, label: "흐름 JSON<br/>(*.flow.json)" }
    CHECK@{ shape: rect, label: "check:<br/>끊긴 연결,<br/>도달 불가,<br/>출구 없음,<br/>경로 재생" }
    BUILD@{ shape: rect, label: "build:<br/>HTML 한<br/>파일로 묶기" }
    HTML@{ shape: doc, label: "단일 HTML<br/>뷰어<br/>(오프라인)" }
  end
  subgraph L2["② 검토: 사람, 브라우저"]
    WALK@{ shape: rect, label: "경로를 고르고<br/>더미 버튼을<br/>눌러 봄" }
    REQ@{ shape: rect, label: "화면 옆에<br/>수정 요청<br/>작성" }
    LS@{ shape: cyl, label: "브라우저<br/>localStorage<br/>(요청, 초안)" }
    COPY1@{ shape: rect, label: "대기 요청을<br/>채팅으로<br/>복사" }
    EDIT@{ shape: fr-rect, label: "에이전트가<br/>JSON 수정,<br/>요청 기록" }
  end
  subgraph L3["③ 개발 전달"]
    COPY2@{ shape: rect, label: "개발 요청<br/>프롬프트<br/>복사" }
    DEV@{ shape: fr-rect, label: "개발 채팅의<br/>AI가 실제<br/>코드 수정" }
    DONE@{ shape: stadium, label: "실제 앱에서<br/>확인" }
  end

  BRIEF e01@--> AGENT
  AGENT e02@==> FLOW
  FLOW e03@==> CHECK
  CHECK e15@-->|문제 목록| AGENT
  FLOW e04@==> BUILD
  BUILD e05@--> HTML
  HTML e06@--> WALK
  WALK e07@--> REQ
  REQ e08@==> LS
  LS e09@==> COPY1
  COPY1 e10@--> EDIT
  EDIT e11@==>|원문과<br/>반영 내용| FLOW
  WALK e12@-->|반영 완료<br/>항목 선택| COPY2
  COPY2 e13@--> DEV
  DEV e14@--> DONE
  %% legend: below

  classDef term fill:#e7f5ff,stroke:#1c7ed6,color:#212529
  classDef doc fill:#fff9db,stroke:#e67700,color:#212529
  classDef store fill:#e6fcf5,stroke:#0c8599,color:#212529
  classDef proc fill:#f8f9fa,stroke:#495057,color:#212529
  classDef llm fill:#fff0f6,stroke:#c2255c,stroke-width:2px,color:#212529
  classDef key stroke:#e03131,stroke-width:4px
  classDef write stroke:#e8590c,stroke-width:3px
  classDef read stroke:#1971c2,stroke-width:3px
  classDef pass stroke:#868e96,stroke-width:1.5px

  class DONE term
  class BRIEF,HTML doc
  class FLOW,LS store
  class CHECK,BUILD,WALK,REQ,COPY1,COPY2 proc
  class AGENT,EDIT,DEV llm
  class COPY1,COPY2 key
  class e02,e08,e11 write
  class e03,e04,e09 read
  class e01,e05,e06,e07,e10,e12,e13,e14,e15 pass
```

| 모양·선 | 뜻 |
| --- | --- |
| 문서 모양 | 글로 된 한 덩어리: 기획 메모, 만들어진 HTML |
| 원통 | 나중에 다시 읽는 저장소: 흐름 JSON, 브라우저 저장소 |
| 사각형 | 코드나 사람이 하는 한 가지 동작 (검사 포함) |
| 테두리 안에 선이 있는 사각형 | AI 모델이 하는 일 |
| 둥근 끝 | 흐름의 끝 |
| 굵은 빨간 테두리 | 이 도구의 핵심 두 단계: 프롬프트 복사 |
| 주황 굵은 선 / 파랑 굵은 선 / 회색 선 | 저장소에 쓰기 / 저장소에서 읽기 / 저장 없이 넘기기 |

그림 1. 흐름 JSON 한 파일이 원본이고, 사람이 한 요청은 두 번 프롬프트가 됩니다: 더미를 고치는 프롬프트와 실제 앱을 고치는 프롬프트. 독립 HTML 기준이며, 로컬 서버를 띄우는 "연결 미리보기"에서는 ②의 복사 단계 대신 서버가 Codex CLI에 수정을 맡깁니다(코드로 확인, 실행하지 않음).

### 4.2 입력으로 무엇을 읽나

- 사용자의 **기획 메모, 기존 화면, 앱의 라우트**. 없으면 짧은 기획을 달라고 하라고 `APPLY.md`가 에이전트에게 지시합니다.
- 에이전트가 이것을 읽고 **흐름 JSON을 손으로 씁니다.** 변환기가 따로 있는 것이 아니라, `SKILL.md`와 `references/flow-model.md`가 쓰는 규칙입니다.
- 이미지를 받으면 JSON의 `images`에 data URI로 넣고, 그림 위의 누를 영역은 백분율 좌표의 `hotspots`로 적습니다.
- 설치는 "저장소 주소 + 이 스킬을 내 프로젝트에 적용해줘" 두 줄을 채팅에 붙이는 방식입니다. 에이전트가 ZIP을 받아 프로젝트의 `.agents/skills/` 아래에 풉니다.

### 4.3 데이터 모델

```mermaid
flowchart LR
  %% grammar: structure
  FLOW["흐름<br/>id, title, goal, device,<br/>start, entries, stages, vars"]
  SCREEN["화면<br/>id, number, stage, origin,<br/>tone, end, brief,<br/>uxConditions, ui.blocks"]
  ACTION["조작<br/>id, label, to, kind,<br/>when, set, inc, validate"]
  SCEN["경로<br/>(scenarios)<br/>steps: 조작 →<br/>기대 화면,<br/>기대 변수"]
  PROP["개선안<br/>(proposals)<br/>finding, changes:<br/>조작 교체"]
  DEC["미정 질문<br/>(decisions)<br/>screen, question"]
  REVIEW["review"]
  RQ["요구사항<br/>(requirements)<br/>origin, expected,<br/>suggestedScreens"]
  AUDIT["브라우저 검사<br/>(audit)<br/>journeys, recovery,<br/>fixtures, explore,<br/>testMode"]
  CR["변경 요청<br/>(changeRequests)<br/>id, screen, action,<br/>text, applied"]
  FLOW --> SCREEN --> ACTION
  FLOW --> SCEN
  FLOW --> PROP
  FLOW --> DEC
  FLOW --> REVIEW
  REVIEW --> RQ
  REVIEW --> AUDIT
  REVIEW --> CR
```

그림 2. 흐름 JSON이 담는 것. 화살표는 "안에 들어 있다"는 뜻입니다. 화면·조작·개선안의 ID는 소문자·숫자·하이픈으로 된 고정 ID입니다.

| 묻는 것 | 이 도구의 답 (출처: `references/flow-model.md`, `assets/engine.js`) |
| --- | --- |
| 화면 | `screens[]`. 고정 `id`와 표시 번호 `number`(예: `02.03`), 기능 그룹 `stage`, 출처 `origin`(`source` 기획 원문 / `inferred` AI 추정), 분위기 `tone`(normal·success·error·pending), 끝 화면 `end`. 화면 안은 정해진 블록(`visual`, `rows`, `input`, `select`, `toggle` 등)만 씁니다 |
| 화면의 상태 | 두 가지가 섞여 있습니다. 빈 결과·실패는 **별도 화면**으로 그리고(`search-empty`, `payment-error`), 입력값·선택값은 **변수** `vars`로 들고 다닙니다. 조작은 `when`(보일 조건), `set`·`inc`(바뀔 값)를 가집니다 |
| 경로 | `scenarios[]`. 시작 화면, 초기값, 그리고 단계마다 "이 조작을 누르면 이 화면, 이 변수값"이라는 단언. 사람에게는 번호 화살표와 단계 안내로, 검사에는 재생 대본으로 쓰입니다 |
| 질문 | `decisions[]`. 화면에 붙는 미정 정책 질문. 검증 패널에서 "기획 확인 필요"로 셉니다 |
| 요구사항 | `review.requirements[]`. 관찰할 수 있는 동작 하나에 하나, `origin`으로 원문 요구와 AI 가정을 가릅니다. 목적지가 미정이면 후보 화면을 `suggestedScreens`에 둡니다 |
| 개선안 | `proposals[]`. **첫 더미는 고장 난 현재 흐름 그대로** 두고, 고친 연결을 개선안으로 따로 둡니다. 같은 경로를 개선안 전후로 돌려 비교합니다(`check --with ID`) |
| 변경 요청 | `review.changeRequests[]`. 필수는 `id`, `screen`, `text`(원문), `applied`(실제로 바뀐 내용) |

예제(도예 공방 예약, 한국어)의 흐름 JSON을 세어 본 값입니다.

- 화면 16개, 기능 그룹 5개, 변수 21개
- 조작 39개. 그중 3개는 일부러 목적지를 비워 두었습니다
- 시나리오 7개, 개선안 3개, 미정 질문 2개
- 브라우저 검사: 여정 1개(27단계), 복귀 검사 11개

이 예제의 화면 16개는 모두 `origin: inferred`이고 요구사항 목록은 비어 있습니다. 요구사항 목록은 Night Atlas 예제(화면 8개, 요구사항 7개)에서 쓰입니다.

### 4.4 검사는 세 겹

| 겹 | 어디서 도나 | 무엇을 보나 | 필요한 것 |
| --- | --- | --- | --- |
| 모델 검사 `check` | Node 명령 | 끊긴 연결(`missing-link`), 시작점에서 못 가는 화면(`unreachable`), 완료나 복귀로 못 나가는 화면(`no-exit`), 시나리오 실패(`scenario-failed`). 문제가 남으면 종료 코드 1 | Node.js 18 이상 |
| 페이지 안 검사 | 열어 둔 HTML 안의 스크립트 | 실제로 그려진 버튼을 눌러 여정·복귀·대표 상태를 확인하고, 조작별로 통과·문제·미검증·기획 확인 필요를 셉니다. `explore: true`면 상태를 최대 256개까지 훑습니다 | 브라우저만 |
| 독립 검증 `verify` | Node + Playwright + XState | 더미와 **따로 적은** 기획 기준 `*.plan.json`으로 상태 그래프를 만들고 실제 Chromium에서 대조. 최대 상태 256개, 전환 4,096개 | Node.js 20 이상, `playwright` 1.65.1, `xstate` 5.33.4 |

독립 검증 문서의 한 문장이 설계 의도를 잘 보여 줍니다: "구현에 맞춰 기대 동작을 자동 생성하면 구현과 기획의 차이를 찾기 어렵다." 그래서 기대 동작 파일을 더미와 분리합니다.

### 4.5 변경 요청이 재현 가능한 프롬프트가 되는 방법

요청 하나는 다음 순서로 상태가 바뀝니다. 괄호는 화면에 실제로 뜬 말입니다.

1. 화면 옆 **수정 요청**에 글을 쓰고 저장합니다 ("와이어플로우 반영 대기"). 글과 함께 저장되는 것이 있습니다.
   - 무작위 Request ID, 화면 ID와 번호
   - 화면 크기 (예: `390 × 844 CSS px`)
   - **그 순간의 상태값** (고른 수업·날짜·인원·검색어 등)
   - 출처 표식 (AI 추정 화면인지)
   - 검증 패널의 문제 항목에서 **AI 수정 요청에 담기**로 만든 요청이면 조작 ID, 재현 순서, 더미 검사 기준과 실제 결과
2. **대기 요청 채팅으로 복사**가 이것들을 프롬프트 한 덩어리로 만듭니다. 첫 줄이 에이전트에게 주는 지시입니다: 요청을 반영하고, 각 Request ID와 원문·반영 내용을 `review.changeRequests`에 적고, 같은 HTML을 다시 빌드하라.
3. 에이전트가 고정 ID로 JSON을 고치고 다시 빌드하면, 열려 있던 페이지가 스스로 새로 고쳐지고 그 요청이 "와이어플로우 반영 완료"가 됩니다. 뷰어는 같은 Request ID로 브라우저에 저장된 요청과 JSON의 기록을 맞춥니다. (이 3번은 문서와 `viewer.js`를 읽은 내용이고, 에이전트를 붙여 실행해 보지는 않았습니다. 더미 안의 개선안을 적용해 같은 상태가 되는 것은 눌러서 확인했습니다.)
4. 반영된 항목을 골라 **개발 요청 프롬프트 복사**를 누르면 두 번째 프롬프트가 나옵니다. 첫 줄은 "아래 변경을 실제 앱 코드에 적용하고 관련 동작을 테스트해 주세요."이고, 항목마다 원문과 "와이어플로우 반영 내용"이 붙습니다.
5. 사람이 개발 채팅에 보낸 뒤 **개발 채팅에 전달했어요**를 누르면 "개발 요청 전달 완료"가 됩니다. 실제 앱이 고쳐졌는지는 이 도구가 확인하지 않습니다.

실제로 복사된 개발 요청 프롬프트의 뼈대입니다(개선안 하나를 적용한 뒤 클립보드에서 읽음, 473자).

```text
아래 변경을 실제 앱 코드에 적용하고 관련 동작을 테스트해 주세요.
<흐름 제목> · 화면 수정 요청
흐름 파일: <흐름 JSON의 저장소 경로>
흐름 ID: <흐름 ID>

1. [02.03] <화면 제목> (<화면 ID>)
Request ID: <요청 ID>
조작 ID: <조작 ID>
수정 요청: <사람이 쓴 원문 또는 개선안 제목과 이유>
와이어플로우 반영 내용: <조작 이름> → <도착 화면 번호와 제목>
<바뀐 조작의 JSON: id, label, to, set>
```

"재현 가능"한 이유를 정리하면 네 가지입니다.

- **고정 ID.** 화면·조작·요청이 모두 ID를 가져서, 프롬프트가 "그 버튼"이 아니라 `search-empty`의 `clear`를 가리킵니다.
- **원문과 결과를 한 쌍으로.** 사람이 한 말과 더미에서 실제로 바뀐 내용이 같이 갑니다. 개발 쪽 AI는 말이 아니라 **확인된 결과**를 구현 범위로 받습니다.
- **상태와 순서 포함.** 문제에서 만든 요청에는 시작 화면부터의 클릭·입력 순서와 기대·실제가 들어 있습니다(예제에서 17단계).
- **원본 파일 경로.** 프롬프트가 흐름 JSON의 경로와 흐름 ID를 적어, 받은 쪽이 같은 원본을 엽니다.

약한 고리도 있습니다. 대기 요청은 브라우저 `localStorage`에만 있어서, 다른 기기나 다른 주소로 열면 보이지 않습니다(문서에 "Browser storage is scoped to the preview URL"). "개발 전달 완료"는 사람이 누르는 표시일 뿐입니다.

### 4.6 잘 만든 점과 약한 점

잘 만든 점

- **고장 난 현재 흐름을 먼저 보여 주고, 고친 안은 켜고 끄게** 합니다. 검토자가 문제를 직접 겪은 뒤 개선안을 같은 입력으로 다시 눌러 봅니다.
- **원문 요구 / AI 추정 / 미정 질문**을 화면·요구사항·프롬프트까지 끝까지 구분해서 들고 갑니다.
- 기본 글꼴이 손글씨체이고 화면이 회색 더미라서, **완성된 디자인으로 오해할 일이 적습니다** `[추정: 제작 의도는 문서에 적혀 있지 않습니다]`.
- 결과물이 **HTML 한 파일**이고 외부로 아무것도 보내지 않습니다(측정: 외부 요청 0건).
- 검증 패널이 "통과"만이 아니라 **미검증**을 따로 셉니다. 앞 단계에서 멈추면 뒤의 단언은 미검증으로 남습니다.
- 테스트 모드에서 일부러 넣은 오류를 검사가 잡는지 보여 줍니다(예제는 취소 팝업에 오류 2개).

약한 점과 위험

- **라이선스 없음**(3장), 만든 지 16일, 기여자 1명. v0.5.0에서 v0.7.1까지 4일 만에 올라갔고 GitHub 릴리스(v0.5.4까지)와 저장소 안 ZIP(v0.7.1)이 어긋나 있습니다.
- 흐름 JSON을 **AI가 손으로 씁니다.** 기획 문서와 JSON이 어긋나도 잡아 줄 연결이 없습니다. 요구사항 ID는 이 파일 안에서만 통합니다.
- 화면 상태가 "별도 화면"과 "변수"로 나뉘어 있고, **로딩·권한 없음·오래된 데이터** 같은 상태의 정해진 목록이 없습니다. API 응답과의 연결도 없습니다.
- 예제 HTML 하나가 2.3 MB입니다. ZIP 목록에서 글꼴 파일 4개가 합쳐 약 1.47 MB이므로, 이것을 파일 안에 넣는 것이 큰 몫입니다 `[추정: HTML 안의 비중은 따로 재지 않았습니다]`.
- 연결 미리보기는 **Codex CLI 전용**입니다(`codex exec`을 읽기 전용 샌드박스로 실행). Claude Code에서는 복사·붙여넣기 방식만 됩니다.
- 뷰어는 넓은 화면용입니다. 390px 창에서 가로 넘침은 없었지만, 전체 보기가 11%로 줄고 도구 버튼 높이가 29~30px라 손가락으로 누르기에 작습니다(측정).

## 5. 직접 눌러 본 결과

한국어 도예 공방 예약 예제, 헤드리스 Chromium, 실제 클릭·입력 이벤트. 사람 손이나 터치로 누른 것이 아니고, 화면에 창이 뜨지 않은 실행입니다. 캡처 번호는 `shots/` 폴더의 파일 이름 앞자리입니다.

| 해 본 것 | 기대 | 실제 | 캡처 |
| --- | --- | --- | --- |
| 처음 열기 | 전체 지도가 보임 | 화면 16개가 5개 그룹으로, 확대 20% | 00 |
| ⋯ 메뉴에서 경로 "처음 이용 · 예약 완료" 고르기 | 그 경로만 강조 | 누를 버튼에 테두리, 화살표에 1~7 번호와 버튼 이름 | 01, 02 |
| 첫 화면 → 설정 → **뒤로** | 첫 화면으로 | `welcome`으로 돌아옴 | 03 |
| 일정에서 28일·16:00·2명 고르고 다음, 필수 입력 없이 **확인** | 막힘 | 예약 정보 화면에 그대로 머묾 | 06 |
| 이름·이메일·메모·동의 입력 후 **뒤로**, 다시 앞으로 | 값 유지 | 일정(28일·16:00·2명)과 입력값 네 개가 그대로 | 07 |
| 결제 확인 팝업 열고 **닫기**(취소) | 예약 정보로, 값 유지 | 그대로. 팝업에 금액 76,000원(2명분)이 계산되어 나옴 | 08 |
| **결제 실패 재현**(하단 모의 입력) | 실패 화면 | 실패 화면에 같은 일정·인원·금액 | 09 |
| 실패 화면에서 **결제 다시 시도** | (예제가 일부러 끊어 둠) | 이동하지 않고 "연결이 끊겼어요" 안내, 하단에 "경로 확인 필요"와 **개선안 보기**, 미정 질문 한 줄 | 10 |
| 개선안 보기 → **개선안 적용** → 다시 시도 | 같은 예약으로 결제 확인에 복귀 | 결제 확인 팝업으로, 값 그대로. 결제하기 → 예약 완료 | 11, 12, 13 |
| 내 예약 → 상세 → 취소 팝업 → **닫기** | (일부러 끊어 둠) | 멈춤과 개선안 안내 | 14 |
| **흐름 검증** 패널 (아무것도 적용하기 전) | 요약과 항목 | "통과 20 · 문제 4 · 미검증 16 · 기획 확인 필요 4". 범위: 시나리오 4/7, 전체 여정 0/1, 화면 조작 78개 실행 중 74개 통과, 모델 연결 39/39 대조, 예외와 복귀 9/11 | 20 |
| 문제 항목 "결제 다시 시도" 누르기 | 경로와 재현 순서 | 캔버스에 16단계 경로가 번호로 그려지고, 패널에 기준·실제·재현 순서 17줄 | 21 |
| **기획 근거** 열기 (검색 결과 없음 화면) | 그 화면의 의도 | "AI가 보완한 화면" 표식, 기획 의도 한 문장, 조건과 분기 두 줄 | 22 |
| **수정 요청** 쓰고 저장 → 목록 → **대기 요청 채팅으로 복사** | 프롬프트 | 클립보드에 1,461자. 요청 2건, 각각 Request ID·화면 크기·상태값·출처 표식 포함 | 23, 24 |
| 개선안 적용 후 목록 → **개발 요청 프롬프트 복사** → **개발 채팅에 전달했어요** | 두 번째 프롬프트와 상태 변경 | 클립보드에 473자, 항목이 "개발 요청 전달 완료"로 | 25, 26, 27 |
| **흐름 JSON 저장** | 고친 JSON 내려받기 | `…-reviewed.json`: 적용한 개선안이 `changeRequests`에 기록되고 조작이 교체됨, 남은 개선안 2개 | - |
| 체험할 상황 "결제 실패 · 재시도" | 단계 안내 | "1/3단계 … ‘결제 실패 재현’ 누르기" | 28 |
| **테스트 모드** (검색 초기화 개선안 하나를 적용한 상태에서 켬) | 준비된 오류가 검출됨 | 문제 3건: 결제 다시 시도, 예약 취소하기, 예약 취소 닫기. "예약 취소하기"는 테스트 모드가 넣은 오류 | 29 |
| 기기 크기 태블릿 가로 | 프레임 변경 | 1024 × 768 프레임 | 30 |
| 390 × 844 창 | 읽을 수 있는지 | 가로 넘침 없음, 전체 보기 11%, 화면 선택 시 45% | 31, 32 |

눌러 보지 못한 것: 마우스 휠 확대·드래그 이동, 배치 편집(실험 기능), 글꼴 바꾸기, Escape로 팝업 닫기, 키보드만으로 이동, 연결 미리보기의 "와이어플로우에 반영".

## 6. CORTHEX와 대조

읽은 문서: `plugins/corthex/skills/`의 `corthex-define/references/03-user-flow.md`, `corthex-screen/SKILL.md`와 `references/07-sitemap.md`·`08-screen-states.md`·`09-mockup.md`·`nexus-work.md`(핀 부분), `corthex-build/references/12-qa.md`·`interaction-walk.md`, `corthex-uxui`의 `scripts/interaction-check.py` 머리말, `corthex/references/stage-contract.md` (0.18.0, 커밋 `cb9b1d1`).

| CORTHEX 단계 | 우리가 이미 가진 것 | 이 도구와 겹치는 곳 | 우리에게 없는 것 |
| --- | --- | --- | --- |
| 03 사용자 흐름 (FL) | 흐름마다 Mermaid 그림, 단계에 REQ·SCR ID. 검사: 모든 결정에 모든 가지, 실패 경로 | 그쪽의 `scenarios`가 우리 흐름, 실패·복귀를 꼭 그리라는 규칙이 같음 | 흐름이 **그림**이라 실행할 수 없음. "뒤로 가면 값이 남는가"를 적을 자리가 없음. 끊긴 연결·출구 없음은 사람이 눈으로 찾음(`diagram-check.py`는 문법만 봄) |
| 07 사이트맵 (SCR) | `sitemap.yaml`: 화면 트리, 경로, 접근 권한, 지나가는 흐름. 보드·목록·슬라이드 세 가지 보기 | 화면을 기능 그룹으로 모아 한 장에 보여 줌 | **한 흐름의 경로를 화면 지도 위에 겹쳐 보는 보기.** 우리 보드는 부모-자식 트리이고, 이동은 03의 그림에 따로 있음 |
| 08 화면 상태 | 화면 정의(상태 6종, 응답 → 상태, 조작의 결과와 실패, 영역별 동작)와 상태별 회색 와이어프레임 한 페이지 | 회색 더미 화면, 빈 결과·실패 상태, 화면별 기획 의도와 조건 | 와이어프레임이 **상태별 낱장**이라 조작으로 이어 눌러 볼 수 없음. 화면 사이에 값을 들고 다니지 못함. 현재 동작과 변경안을 켜고 끄며 비교하는 장치 없음 |
| 09 목업 | "목업은 누르는 것", 토큰, 후보 2개, `interaction-check.py`로 동작 측정 | 누를 수 있는 결과물을 링크로 건넴 | 겹침이 가장 적음. 이 도구는 09 **앞**의 일. 다만 AI 제안을 색으로 표시하는 `corthex.ai` 토큰은 그쪽의 "AI 추정" 표식과 같은 생각 |
| 12 QA (TC) | 03의 화살표 하나가 전환 하나, 전환마다 TC, 상태값 5종, 워크 보고 "N of M transitions" | 여정·복귀 검사, 미검증을 따로 세기, 조작·연결 커버리지 숫자 | TC를 **기계가 읽을 전환 목록에서 뽑지 못함**(Mermaid 화살표를 읽어 사람이나 에이전트가 씀). 워크 도구가 결함을 잡는지 확인하는 결함 주입 |
| NEXUS | 단계별 화면, 코멘트, 그림의 한 지점에 남기는 **핀**, 체크포인트, to-do. "한 그림의 열린 핀은 PR 하나로 함께 고친다"는 에이전트 규칙 | 핀이 그쪽의 화면별 수정 요청과 같은 자리 | 핀에 화면 ID·조작 ID·상태값·화면 크기가 자동으로 붙는지 `[추정: 붙지 않음. 핀의 저장 필드는 이 저장소 문서에 없어 제품 저장소 확인 필요]`. 핀 여러 개를 사람이 **개발 프롬프트 한 덩어리**로 복사하는 기능, "원본 반영 / 개발 전달" 두 단계 상태. hub의 핀 명령도 아직 없음(`nexus-work.md`: "once it has one") |

그쪽에 없고 우리에게 있는 것도 있습니다.

- 추적 ID 체계 (REQ → FL → SCR → TC)
- 상태 6종과 API 응답의 대응
- 접근 권한, 라우트와 셸, 디자인 토큰
- 만든 사람이 아닌 사람이 걷는 워크 규칙
- 체크포인트 승인 기록

### 어디에 넣나

| 넣을 곳 | 넣을 부분 | 저장소 규칙과의 관계 |
| --- | --- | --- |
| `corthex-screen` (08) | 화면 정의의 조작 표에서 프레임 사이 링크를 만들어 `wireframes.html`을 **눌러서 걷는 페이지**로. 흐름 하나를 골라 경로 강조. 화면마다 출처 표식과 미정 질문 | 스크립트는 Python 표준 라이브러리만이라는 규칙에 맞춰 생성기를 다시 써야 함. 그쪽의 Node·Playwright·XState는 핵심 플러그인에 넣을 수 없음 |
| `corthex-define` (03) | 흐름 그림에서 전환 목록을 읽어 끊긴 연결·도달 불가·출구 없음 검사. 여정마다 "입력 누락·실패·취소나 뒤로·재시도, 그리고 값 유지" 점검 한 줄 | `diagram-check.py`가 이미 Mermaid를 읽으므로 그 옆에 둘 수 있음 `[추정]` |
| `corthex-uxui` | 눌러서 걷는 와이어프레임 페이지 자체의 동작 기준(캔버스 확대·이동, 옆 패널, 프레임 크기 표시)은 이미 `references/interaction.md`의 2·3·6절(스크롤, 그림의 확대와 이동, 미리보기 프레임)에 있음. 새로 넣을 것은 "아직 디자인이 아님"을 보이는 더미 표현 규칙 정도 | 페이지 안 검사는 의존성 없는 JS 한 파일, 읽기만 한다는 규칙 유지 |
| `corthex-build` (12) | 전환 목록에서 TC 초안, 실패한 워크의 재현 순서를 BUG 파일 형식으로 | `test-plan.md` 형식은 hub가 읽으므로 형식을 바꾸지 않고 행만 채움 |
| NEXUS (제품 저장소) | 07 보기에 경로 겹치기, 핀에 맥락 자동 첨부, 핀 여러 개 → 프롬프트 복사, 두 단계 상태 | hub의 스냅샷 형식이나 페이지 틀이 바뀌면 제품 PR 연결과 호환성 검사가 필요 |
| 개인 플러그인 | Orca 작업 지시서를 같은 뼈대로 쓰는 개인 템플릿 정도 | 공용에 넣을 내용이 아님 |

```mermaid
---
config:
  flowchart:
    wrappingWidth: 240
---
flowchart TB
  subgraph S1["① 이미 있는 CORTHEX 원본"]
    FL@{ shape: doc, label: "03 사용자 흐름<br/>(FL, Mermaid)" }
    SM@{ shape: doc, label: "07 사이트맵<br/>(SCR, YAML)" }
    SD@{ shape: doc, label: "08 화면 정의<br/>(상태, 조작)" }
  end
  subgraph S2["② 새로 만들 것 (제안)"]
    GEN@{ shape: rect, label: "전환 목록<br/>추출<br/>(Python)" }
    TR@{ shape: cyl, label: "전환 목록<br/>(FL, SCR,<br/>조작, 도착)" }
    CHK@{ shape: rect, label: "그래프 검사:<br/>끊김,<br/>도달 불가,<br/>출구 없음" }
    RPT@{ shape: doc, label: "문제 목록" }
    WF@{ shape: rect, label: "눌러서 걷는<br/>와이어프레임" }
    TC@{ shape: rect, label: "TC 초안<br/>만들기" }
    PLAN@{ shape: doc, label: "12단계<br/>test-plan.md" }
  end
  subgraph S3["③ 사람의 검토"]
    PIN@{ shape: rect, label: "화면에 핀<br/>(ID, 상태값<br/>자동 첨부)" }
    PR@{ shape: rect, label: "묶어서 개발<br/>프롬프트<br/>복사" }
    CP@{ shape: stadium, label: "체크포인트" }
  end
  FL f01@--> GEN
  SM f02@--> GEN
  SD f03@--> GEN
  GEN f04@==> TR
  TR f05@==> CHK
  CHK f11@--> RPT
  TR f06@==> WF
  TR f07@==> TC
  TC f12@--> PLAN
  WF f08@--> PIN
  PIN f09@--> PR
  PR f10@--> CP
  %% legend: below

  classDef term fill:#e7f5ff,stroke:#1c7ed6,color:#212529
  classDef doc fill:#fff9db,stroke:#e67700,color:#212529
  classDef store fill:#e6fcf5,stroke:#0c8599,color:#212529
  classDef proc fill:#f8f9fa,stroke:#495057,color:#212529
  classDef key stroke:#e03131,stroke-width:4px
  classDef write stroke:#e8590c,stroke-width:3px
  classDef read stroke:#1971c2,stroke-width:3px
  classDef pass stroke:#868e96,stroke-width:1.5px

  class CP term
  class FL,SM,SD,RPT,PLAN doc
  class TR store
  class GEN,CHK,WF,TC,PIN,PR proc
  class WF,PR key
  class f04 write
  class f05,f06,f07 read
  class f01,f02,f03,f08,f09,f10,f11,f12 pass
```

| 모양·선 | 뜻 |
| --- | --- |
| 문서 모양 | 이미 있는 단계 원본, 그리고 만들어지는 문서 |
| 원통 | 새로 생기는 중간 자료(전환 목록) |
| 사각형 | 만들 동작 (검사 포함) |
| 둥근 끝 | 흐름의 끝 |
| 굵은 빨간 테두리 | 먼저 만들 두 가지 |
| 주황 굵은 선 / 파랑 굵은 선 / 회색 선 | 쓰기 / 읽기 / 넘기기 |

그림 3. 제안입니다(아직 없는 것). 그쪽처럼 AI가 흐름 JSON을 새로 쓰게 하지 않고, **이미 있는 FL·SCR·화면 정의에서 전환 목록을 뽑는** 것이 차이입니다. 그래야 원본이 하나로 남고 추적 ID가 이어집니다.

## 7. 활용 아이디어

난이도는 모두 `[추정]`입니다. 하: 문서·템플릿만 바꿈. 중: 스크립트 하나와 그 테스트. 상: 저장소 여러 개나 서버가 함께 바뀜.
진행 중인 제품 프로젝트들의 실제 화면은 이 작업에서 읽지 않았으므로, 프로젝트별 적용 지점은 `[추정]`입니다. 프로젝트 이름은 이 공개 문서에 적지 않고 성격으로만 적습니다.

### 가. CORTHEX 단계 검토

| # | 무엇을 | 어느 단계 | 난이도 | 넣을 곳 |
| --- | --- | --- | --- | --- |
| 1 | 08단계 와이어프레임 페이지의 상태별 프레임을 조작으로 이어서, 한 흐름을 처음부터 끝까지 눌러 걷게 하기 | 08 | 중 | 공용 `corthex-screen` |
| 2 | 흐름 그래프 정적 검사: 끊긴 연결, 시작에서 못 가는 화면, 완료나 복귀로 못 나가는 화면을 명령 하나로 | 03, 07 | 하~중 | 공용 `corthex-define` |
| 3 | 기능 변경 때 "현재 동작 먼저, 변경안은 켜고 끄기": 08단계의 kept·changed·dropped 표를 전후 비교로 눌러 보게 하기 | 08 (변경 절차) | 중 | 공용 `corthex-screen` |
| 4 | 화면·요구사항마다 "기획 원문 / AI 추정" 표식, 화면에 미정 질문 붙이기. 체크포인트 요청의 질문 목록을 여기서 뽑기 | 03, 08, 체크포인트 | 하 | 공용, NEXUS |
| 5 | 사이트맵 보드 위에 흐름 하나의 경로를 번호 화살표로 겹쳐 보기 | 07 | 중 | NEXUS |
| 6 | 여정마다 복귀 점검 한 줄: 입력 누락, 실패, 취소나 뒤로, 재시도, 그리고 "값이 남는가" | 03, 12 | 하 | 공용 (문서만) |
| 7 | 요구사항별 집계를 통과·문제·미검증·기획 확인 필요 네 값으로 hub 요약에 | 12, hub | 중 | `corthex-nexus` hub |
| 8 | 결함 주입: 일부러 깨뜨린 사본에서 워크 도구와 테스터가 결함을 잡는지 먼저 확인 | 12 | 중 | 공용 `corthex-build` |

### 나. 변경 요청과 프롬프트

| # | 무엇을 | 어느 단계 | 난이도 | 넣을 곳 |
| --- | --- | --- | --- | --- |
| 9 | 핀을 남길 때 화면 ID, 조작 ID, 화면 크기, 그 순간 상태값을 자동으로 함께 저장 | 08, 09 검토 | 중 | NEXUS |
| 10 | 고른 핀 여러 개를 개발 프롬프트 한 덩어리로 복사. 상태를 "원본에 반영됨"과 "개발에 전달됨" 둘로 나누기 | 09 → 11 | 중 | NEXUS, hub |
| 11 | Orca 작업 지시서를 같은 뼈대(원본 파일, ID, 원문, 확인된 결과)로 쓰는 템플릿 | 전 단계 | 하 | 개인 플러그인 |
| 12 | BUG 파일의 Steps·Expected·Actual을 실패한 워크의 재현 순서에서 자동으로 채우기 | 12 | 하~중 | 공용 `corthex-build` |

### 다. 프로젝트별 기획 검토

| # | 무엇을 | 어느 단계 | 난이도 | 넣을 곳 |
| --- | --- | --- | --- | --- |
| 13 | 릴리스를 앞둔 제품 프로젝트: 주요 여정 두세 개를 걷는 와이어프레임으로 펴서 실패 후 복귀와 값 유지를 릴리스 전에 다시 점검 `[추정]` | 08, 12 | 중 | 그 프로젝트 저장소 |
| 14 | 첫 사용 경로가 중요한 제품 프로젝트: 첫 사용 경로와 빈 상태(아무 데이터도 없을 때)를 한 장에서 눌러 보기 `[추정]` | 03, 08 | 중 | 그 프로젝트 저장소 |
| 15 | 역할이 여러 개인 제품 프로젝트: 역할이 다르면 같은 화면에서 갈 수 있는 경로가 어떻게 달라지는지 경로를 바꿔 가며 비교 `[추정]` | 07, 08 | 중 | 그 프로젝트 저장소 |
| 16 | NEXUS 자체: 프로젝트 → 단계 → 항목 → 핀으로 가는 이동과 "새 탭 주소"를 와이어플로우로 그려 뒤로 가기 누락 찾기 | 07, 08 | 중 | 제품 저장소 |
| 17 | 회사 업무 시스템의 업무 흐름: 올림 → 반려 → 다시 올림 같은 상태 전환에서 입력값이 남는지 확인. 개발자가 아닌 동료에게 HTML 한 파일로 공유(외부 전송 없음) | 03 | 하 (그 도구를 그대로 써 볼 때) | 저장소 밖 |
| 18 | 교육 과정 최종 프로젝트: 팀 회의에서 기획 메모를 걷는 흐름으로 바꿔 합의하고, 미정 질문 목록을 다음 회의 안건으로 | 02, 03 | 하 | 저장소 밖 |

### 라. 발표와 데모

| # | 무엇을 | 어느 단계 | 난이도 | 넣을 곳 |
| --- | --- | --- | --- | --- |
| 19 | 발표용 클릭 데모: 13단계 장면 표(SCENE)의 순서를 경로로 삼아 번호 화살표를 따라 시연. 실제 앱이 불안할 때의 예비 데모 | 13 | 하~중 | 공용 `corthex-present` |
| 20 | 경로를 헤드리스 브라우저로 재생하며 녹화해 시연 영상 초안 만들기 | 13 | 중 | 공용 `corthex-uxui` (영상) |

### 마. QA와 TC

| # | 무엇을 | 어느 단계 | 난이도 | 넣을 곳 |
| --- | --- | --- | --- | --- |
| 21 | 전환 목록에서 TC 초안 뽑기: 전환 하나에 한 줄(From, Steps, Expected), 복귀 케이스 포함 | 12 | 중 | 공용 `corthex-build` |
| 22 | 모바일 QA 비교 실험과 연결: 같은 전환 목록에서 뽑은 TC를 비교하는 도구 모두에 똑같이 주고, 전환 커버리지 "N of M"을 같은 분모로 비교 | 12 | 중 | 실험 저장소 |
| 23 | 더미와 실제 앱 대조: 기획 기대 동작을 구현과 따로 적어 두고 같은 기대를 와이어프레임과 실제 앱 양쪽에 돌려 차이 표 만들기 | 11, 12 | 상 | 공용, 제품 저장소 |
| 24 | 기기 프레임 전환(워치·휴대폰·태블릿·직접 입력)을 08 와이어프레임에. "가장 좁은 폭과 가장 넓은 폭" 규칙과 묶기 | 08 | 하 | 공용 `corthex-screen` |
| 25 | 그림 위 누를 영역(핫스폿): 도면이나 지도를 쓰는 화면의 기획 검토 | 08 | 중 | 공용 `corthex-screen` |

## 8. 결정표 한 줄

| 항목 | 추천 | 이유 | 넣을 곳 | 가치 | 비용 | 위험 |
| --- | --- | --- | --- | --- | --- | --- |
| JeongK7998/wireflow-review (v0.7.1, 커밋 `094b1c6`, 2026-12-07 확인) | **(c) 아이디어만 우리 것으로 다시 만들기** | 라이선스 파일 없음, API도 `null`, 제작자 글에도 "제작자가 정할 항목"으로 미정 → 복사·포크 배포 불가. Node·Playwright·XState·Codex CLI 의존이 핵심 플러그인 규칙(Python 표준 라이브러리만)과 맞지 않음. 자체 ID 체계라 REQ·FL·SCR·TC 추적과 이어지지 않음 | 공용 `corthex` 08·03·12 먼저, 그다음 NEXUS. 개인 플러그인은 템플릿 하나 | 큼: 08과 09 사이의 "눌러 보는 검토"와 12의 TC 초안이 지금 비어 있음 | 중 `[추정]`: 첫 조각(걷는 와이어프레임 + 그래프 검사)은 스크립트 하나와 테스트. NEXUS 쪽은 제품 저장소 작업이 따로 | 다시 만들 때 그쪽 코드·CSS·예제·문구를 베끼지 않도록 이 보고서의 동작 설명만 보고 작업. 09 목업과 일이 겹쳐 도구가 둘이 될 위험. NEXUS 핀과 기능 중복 |

다른 선택지를 고르지 않은 이유

- (a) 그대로 의존: 라이선스가 정해지기 전에는 플러그인에 넣어 나눠 줄 수 없고, 16일 된 1인 저장소라 형식이 계속 바뀝니다. 다만 **개인이 발표 데모나 회의용으로 한 번 써 보는 것**은 설치만 하면 되어 가장 빠릅니다. 권리 범위가 글로 정해져 있지 않다는 점은 남습니다.
- (b) 포크: GitHub 안에서 포크는 되지만 고친 버전을 배포할 권리가 없어 (a)와 같은 벽입니다.
- (d) 안 씀: 우리에게 아예 없는 것이 네 가지라 버리기 아깝습니다. 조작으로 이어진 와이어프레임, 현재 흐름과 개선안을 켜고 끄는 비교, 요청을 프롬프트로 묶어 건네는 두 단계 전달, 결함 주입입니다. 나머지(회색 더미, 한 파일, 미검증 따로 세기, 출처 구분)는 우리 규칙에 이미 있거나 글 규칙으로 있습니다.

가장 강한 반론: 다시 만들면 며칠이 들고, 그 사이 그쪽은 계속 좋아집니다. 제작자가 MIT나 Apache-2.0 같은 라이선스를 붙이면 뷰어를 그대로 쓰고 변환기만 만드는 편이 쌉니다. 제작자에게 라이선스를 묻는 일은 외부 이슈 등록이라 이번 작업에서는 하지 않았고, 사용자가 정할 일입니다.

## 9. 확인하지 못한 것

- 저장소의 Node 명령과 연결 미리보기, 독립 검증은 실행하지 않았습니다. 설명은 코드와 문서를 읽은 것입니다.
- NEXUS 핀이 지금 어떤 필드를 저장하는지는 이 저장소 문서만으로는 알 수 없습니다. 제품 저장소(`corthex-nexus`)에서 확인해야 합니다.
- 진행 중인 제품 프로젝트 세 개, 회사 업무 시스템, 교육 과정 프로젝트의 실제 화면과 문서는 읽지 않았습니다.
- 사람 손, 터치, 실제 휴대폰으로는 눌러 보지 않았습니다. 호스팅된 데모 주소가 열리는 것만 확인했습니다.
- 라이선스에 대한 판단은 GitHub 문서와 약관의 문장을 그대로 읽은 것이고, 법률 자문이 아닙니다.
- 이 문서의 그림은 서버에서 Mermaid 12.3.0과 12.1.0으로 그려 본 것입니다. GitHub와 Notion이 실제로 그린 모습은 보지 않았습니다.

## 10. 근거

- 대상 저장소: `README.ko.md`, `release/README.ko.md`(84행 라이선스 문장, 검증 기록), `release/HOW_TO_USE.md`, `release/APPLY.md`, `release/SHA256SUMS`, `.agents/skills/wireflow-review/SKILL.md`, `references/flow-model.md`, `references/independent-verification.md`, `scripts/wireflow.cjs`, `scripts/live-preview.cjs`, `assets/engine.js`(271~329행 검사), `assets/viewer.js`(1276~1296행 요청 저장, 1530~1575행 프롬프트 조립), `verification/package.json`, `release/example/pottery-booking.ko.flow.json`, `scripts/package-wireflow.py`
- GitHub 문서: [Licensing a repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository), [GitHub Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service) D.5 (2026-12-07 읽음)
- 명령: `gh api repos/JeongK7998/wireflow-review`, `gh api repos/JeongK7998/wireflow-review/license`(404), `gh api repos/JeongK7998/wireflow-review/releases`, `git clone`, `git log`, Python `zipfile`·`hashlib`, 구동 스크립트 `walk1`~`walk4`(Node 22 + `playwright-core` 1.63.0, 실행 파일은 `chrome-headless-shell` 빌드 1255)
- 그림 확인: `diagram-check.py`, `cdn.jsdelivr.net`에서 받은 `mermaid@12.3.0`과 `mermaid@12.1.0`의 `dist/mermaid.min.js`, 직접 쓴 렌더 스크립트와 겹침 측정 스크립트(같은 브라우저, `file://` 밖 요청 0건)
- 이 저장소: 6장 첫머리에 적은 스킬 문서들
