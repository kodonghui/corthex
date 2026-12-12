# CORTHEX

[English](README.md)

CORTHEX는 한 사람이 AI와 함께 소프트웨어 프로젝트를 단계별로 진행하도록 돕는 Claude Code·Codex용 플러그인입니다. 기획서, 도메인 탐색과 요구사항부터 화면, 개발, QA, 마지막 발표까지 다룹니다.

따로 돌아가는 서비스를 더하지 않습니다. 설치와 갱신은 각 도구의 플러그인 마켓플레이스를 쓰고, 핵심 플러그인은 스킬만 담습니다. 그 위에 세 가지를 더합니다.

- **AI가 일하는 원칙**: 결과부터 말하기, 사실과 추측 나누기, 되돌릴 수 없는 일은 먼저 묻기, 기록 남기기, 분야의 표준 용어 지키기, 항목을 말로 설명하고 문서 제목으로 근거 링크 달기.
- **15단계 작업 흐름**: 모든 단계가 같은 여섯 칸(입력, 산출물, 사람 화면, 동기화, 사람 체크포인트, 추적 ID)을 채워서, 각 산출물을 앞 단계까지 거슬러 따라갈 수 있습니다. 기능 단위 반복에서는 시작 대화, 기획서, 도메인 탐색, 요구사항·정책을 한 번 하고, 사용자 흐름부터 발표까지는 기능마다 반복합니다.
- **프로필과 프로젝트 등록**: 같은 플러그인을 사람마다, 그리고 여러 프로젝트에 함께 쓸 수 있습니다.

선택해서 더하는 플러그인이 셋 있습니다. `corthex-memory`는 세션마다 처음에 원칙, 프로필, 현재 프로젝트 설정을 넣어 줍니다. `corthex-nexus`는 모든 프로젝트의 단계, 점검, 추적 링크를 한 페이지에 보여 줍니다. `corthex-ax`는 AX(AI 전환) 컨설팅 수행의 워크플로를 묶은 패키지입니다.

> 상태: 핵심 `corthex`는 0.28.0, `corthex-memory` 0.2.3은 프로젝트별 확인 목록을 반영한 C1 패키지이며 출시 결정과 알려진 한계는 MEMORY 작업·시험 계획에서 추적하고, `corthex-nexus`는 0.9.0, 한 건의 수행에서 묶은 `corthex-ax`는 0.2.1입니다. 단계 스킬은 실제 사용으로 채워 갑니다. 기억의 모델 정리·회상은 C2 작업이고, NEXUS에는 로컬 허브와 직접 배포하는 첫 서버가 있습니다.

설치부터 요구사항 하나를 검토하고 진행 기록을 남기기까지는 [첫 프로젝트](docs/first-project.ko.md)를 따라 해 보세요.

## 설치

### Claude Code

```bash
claude plugin marketplace add kodonghui/corthex
claude plugin install corthex@corthex
```

설치한 뒤 세션에서 하려는 일을 말하거나 `/corthex:corthex`를 실행하세요.

### Codex

```bash
codex plugin marketplace add kodonghui/corthex
codex plugin add corthex@corthex
```

### 선택: 세션 시작 문맥

`corthex-memory` 0.2.0은 세션 문맥과 로컬 대화 기록을 더합니다. 동의를 확인하고 등록한 프로젝트에서 켜야 기록을 시작합니다. 가리기를 거친 프롬프트·최종 답변·세션 종료 경계를 담으며, 도구 호출·도구 결과·파일은 기록 입력이 아닙니다. C1은 모델이나 네트워크를 호출하지 않습니다. 모델 정리·의미 검색·회상은 C2 작업입니다.

기능 주기에서는 세션 문맥이 로컬 Markdown PRD의 진행 중인 기능에서 형식을 검증한 키와 다음 작업에 명시된 단계를 보여 줍니다. 기능 이름이나 문서의 자유 서술문은 포함하지 않으며, 이름은 PRD에서 직접 확인합니다. 이 자료에서 단계를 확인할 수 없으면 확인 불가로 표시합니다.

기억 저장소는 `~/.corthex/corthex-memory/`, 또는 `CORTHEX_MEMORY_HOME`에 지정한 절대 경로입니다. 원문은 기본 100일 보관하며 `retention`으로 기간을 바꾸면 이후 세션 시작 작업자가 적용합니다. 저장소가 없으면 `on` 명령이 만들며 훅은 만들지 않습니다. 모델 키가 없어도 C1 기록은 동작합니다. 관리 스킬은 키의 존재 여부만 확인하고 대화에서 키를 묻지 않습니다.

기억 스킬에 기록 켜기·끄기, 상태 보기, 폴더나 글 종류 제외, 보관 기간 변경, 로컬 기억 전체 삭제, 저장소 정보 복구를 요청하세요. C1 명령은 `on`, `off`, `status`, `leave-out`, `retention`, `purge`, `repair`입니다. 확인이 필요한 작업은 제안을 보여 주고 사용자가 좋다고 한 뒤 확인 코드를 적용합니다. 전체 삭제에서 읽을 수 없는 정보는 확인 불가로 표시하고 정확한 폴더를 보여 줍니다. `off`는 기존 기억을 보존하고 보관 처리는 계속하며, 플러그인을 지워도 저장소는 남습니다. 확인한 `purge`는 그 로컬 폴더만 지우며 호스트 대화 기록과 바깥의 사본은 남습니다.

PATH에 Python 3.8 이상이 있어야 합니다(훅은 `python3`, `python`, Windows의 `py` 실행기를 차례로 찾습니다). Windows의 Claude Code에는 Git for Windows나 PowerShell 7도 필요합니다. 훅 진단은 안전한 메타데이터와 오류 코드를 남깁니다. 기록 잠금을 잡으면 훅 기한을 넘더라도 읽기·덧붙이기·표지를 마칠 때까지 유지합니다.

```bash
claude plugin install corthex-memory@corthex   # Claude Code, corthex도 함께 설치
codex plugin add corthex-memory@corthex        # Codex, corthex를 추가한 뒤
```

Codex에서는 `/hooks`에서 플러그인의 훅을 검토하고 신뢰해 주세요. 기록은 [기억 스킬](plugins/corthex-memory/skills/corthex-memory/SKILL.md)로 관리합니다. C1 0.2.0은 실제 호스트 QA와 출시 판단을 마쳤으며, 2026-11-04 결정으로 C1 한 주 시험은 생략했습니다. [출시 검증](docs/12-qa/runs/2026-11-04-memory-020-release.ko.md)을 참고하세요. 자세한 내용은 [세션 시작 문맥](docs/architecture.ko.md#세션-시작-문맥)에 있습니다.

### 선택: 프로젝트 허브

허브에서 결정을 기록할 때 NEXUS 밖에서 받은 사용자 답변의 원문과 출처, 시각을 외부 근거로 함께 보낼 수 있습니다. `--session SESSION`을 지정하거나 `CORTHEX_NEXUS_SESSION`을 설정하세요. 근거 시각은 초 또는 밀리초 단위 UTC를 받으며, 초 단위는 `.000Z`를 붙여 보냅니다.

`corthex-nexus`는 등록한 모든 프로젝트의 단계별 원본을 읽어 페이지 하나, `~/.corthex/hub/index.html`을 만듭니다. 프로젝트마다 15단계(이전하지 않은 프로젝트는 13단계), 추적 ID 점검 결과, 항목 사이의 링크가 보입니다. 단계마다 기록해 둔 진행 상태, 예를 들어 마지막 체크포인트도 함께 보입니다. 페이지는 오프라인에서도 열리고 네트워크에서 아무것도 불러오지 않습니다.

```bash
claude plugin install corthex-nexus@corthex   # Claude Code, corthex도 함께 설치
codex plugin add corthex-nexus@corthex        # Codex, corthex를 추가한 뒤
```

설치한 뒤 허브를 보여 달라고 하거나 `/corthex-nexus:corthex-hub`를 실행하세요. Python 3.8 이상이 필요합니다. 내 도메인의 NEXUS 서버로 프로젝트 스냅샷을 보낼 수도 있지만, 목록에 적어 둔 프로젝트만 보냅니다. 서버와 브라우저 화면은 별도 제품 저장소에 있습니다. Access·Tunnel 뒤의 Node/SQLite 실행부를 만들며 Worker 호환성도 유지합니다: [nexus/](https://github.com/kodonghui/corthex-nexus/blob/codex/nexus-0.2/nexus/README.ko.md). 자세한 내용은 [프로젝트 허브](docs/architecture.ko.md#프로젝트-허브)에 있습니다.

허용된 서버가 있으면 코어 진입·단계 스킬이 세션을 시작할 때, 단계 작업 단위를 시작하거나 끝낼 때(하루에 한 번), 체크포인트를 요청하거나 병합하기 전에, 요청이 답을 기다리는 동안 턴마다 할 일을 읽고, 사용자가 직접 요청한 일을 먼저 합니다. 허브로 맡음, 승인된 변경의 반영 PR, 체크포인트의 기록을 조율합니다. 인증 정보가 없어도 로컬 작업은 이어 갑니다. 첫 실제 스냅샷 보내기는 여전히 사용자 확인이 필요합니다. [NEXUS 작업 흐름](plugins/corthex/skills/corthex/references/nexus-work.md)을 따릅니다.

### 선택: AX 컨설팅 수행

`corthex-ax`는 AX 컨설팅 한 건을 첫 문의부터 회고까지 이어 갑니다. 접수, 견적과 회신, 고객 요구사항, 파이프라인 그림이 있는 과제 설계, 가상 데이터로 만든 데모 스킬 패키지, 발표 대사에서 시작하는 발표 자료, 대본과 음성, Windows 머신에서 찍는 데모 녹화, 납품과 회고입니다. 진입 스킬 `corthex-ax`가 단계 스킬 여덟 개로 안내하고, 가상 수행 예시에서 나온 규칙을 지킵니다. 고객 문서에는 고객이 말한 것만 쓰고, 단계 납품 메일은 그 단계의 결과로만 끝내며, 발표자가 자동·수동 공개를 바꿀 수 있게 하되 운영체제의 동작 줄이기 설정은 움직임만 없애고, 상태 보고는 원본을 다시 읽은 뒤에만 합니다. 단계 스킬마다 견적 계산, 덱 점검, 영상 점검, 납품 압축처럼 시험이 붙은 표준 라이브러리 Python 스크립트가 있습니다. 에이전트 다섯과 명령 넷(`/ax-start`, `/ax-status`, `/ax-handoff`, `/ax-deliver`)이 자주 하는 단계를 시작하고, `evals/`에는 가상 수행 예시의 실수가 재발 점검으로 들어 있습니다.

```bash
claude plugin install corthex-ax@corthex   # Claude Code, corthex도 함께 설치
codex plugin add corthex-ax@corthex        # Codex, corthex를 추가한 뒤
```

Codex는 스킬을 읽습니다. 플러그인의 에이전트와 명령을 Codex가 쓰는지는 확인하지 않았습니다. 가상의 이름과 금액으로 정리한 사례는 [examples/worked-case](plugins/corthex-ax/examples/worked-case/README.md)에 있습니다. 자세한 내용은 [AX 컨설팅 플러그인](docs/architecture.ko.md#ax-컨설팅-플러그인)에 있습니다.

## 스킬

핵심 플러그인은 스킬 12개를 담습니다. 단계 스킬은 그 단계의 일을 동사로 이름 짓고(`discover`, `define`, `contract`, `screen`, `build`, `present`), 단계 밖 제작 스킬은 만드는 것의 명사로 이름 짓습니다(`diagram`, `uxui`, `video`). 기록 스킬은 `record`, `study`이며 진입점은 `corthex`입니다.

| 스킬 | 단계 | 쓰는 때 |
| --- | --- | --- |
| `corthex` | 진입점 | 프로필 설정, 프로젝트 등록, 지금 어느 단계이고 다음은 무엇인지 볼 때, 승인된 작업을 바꿀 때: 기능 변경은 기획서부터 모든 단계를 다시 거치고, 빠지는 승인 항목은 하나씩 따로 묻습니다 |
| `corthex-discover` | domain | Miro 같은 보드에서 이벤트 스토밍을 단계별로 함께 하고, 컨텍스트·컨텍스트 지도·용어집을 담은 도메인 설계서로 정리할 때. 정리한 설계서의 DDD 보드는 NEXUS가 그립니다 |
| `corthex-define` | brief, requirements, user-flow, functional-spec, integration | 서비스 기획서, 요구사항, 정책 정의서, 유저 플로우, 기능 명세를 쓸 때 |
| `corthex-contract` | erd, api | DB 스키마와 API 계약을 명세에 맞출 때 |
| `corthex-screen` | wireframe, mockup | 사이트맵, 화면 상태, 앞 단계 산출물과 대조한 목업, 블라인드 디자인 비교와 승인된 디자인 토큰(IBM Carbon 토큰에서 시작) |
| `corthex-build` | wbs, development, qa | 작업 분해, 개발, QA. 브라우저·데스크톱·Android 화면을 점검하고 출시 게이트와 출시 후 확인을 거칩니다. 버그는 하나씩 Markdown 파일로 기록합니다 |
| `corthex-present` | presentation | 발표 전체의 주장·근거, 대본, SCENE 장면표, 형식 선택과 리허설. 덱 화면은 `corthex-uxui`, 영상·MP4는 `corthex-video`에 맡깁니다 |
| `corthex-record` | 상시 | 회의록, 결정 로그, 진행 기록, 회고 |
| `corthex-uxui` | 와이어프레임·목업·발표 또는 단독 | 웹·앱 화면, UI 모션과 승인된 덱 화면 구현, 줄바꿈·대비·터치 크기·인터랙션 검사 |
| `corthex-video` | 상시 또는 단독 | 영상·MP4 제작. 콘티와 장면 문서에 합의한 뒤 생성 이미지·촬영·실제 화면 녹화를 바탕으로 영상 제작, 편집, 출처가 있는 글자·숫자·자막·소리 합성과 재생 검사 |
| `corthex-study` | 상시 또는 단독 | 학습 질문 하나를 스터디 페이지와 기록으로 남길 때. 내 자료를 읽고, 1차 자료를 확인하고, 코드나 실험을 돌려 보고, 고등학생도 따라올 수 있게 씁니다 |
| `corthex-diagram` | 상시 또는 단독 | 흐름·구조·비교·변화를 수평·수직 연결선, 역할 스티커, 읽기 쉬운 레이블로 설명합니다. 실제 렌더링 결과가 통과하면 Mermaid를 사용합니다. 시스템 컨텍스트(왼쪽 입력, 오른쪽 출력), 발표의 단계별 강조, 개념 그림과 나머지 형식·단계별 그림은 위치를 고정한 SVG로 그립니다. 모든 렌더링 결과를 검사한 후 보여 줍니다 |
| `corthex-hub` | 전체, `corthex-nexus`에 있음 | 모든 프로젝트의 단계, 점검, 추적 링크를 한 페이지로 보고, 단계마다 진행 상태를 기록할 때 |

## 프로필과 프로젝트

- `~/.corthex/profile.json`: 호칭, 언어, 기록과 스터디 문서를 둘 곳, 먼저 물어볼 일. `corthex` 스킬이 만들기를 제안합니다. 비밀값은 넣지 않습니다. 기본은 모든 단계의 체크포인트에 사용자가 직접 답하는 것입니다. `checkpoints`에 직접 답할 단계와 나머지에 답할 위임받는 쪽을 적을 수 있으며, `ask_before`에 적은 일과 되돌릴 수 없는 일, 출시 여부 결정, 그리고 사용자가 직접 말로 맡기지 않은 병합과 배포는 계속 사용자에게 묻습니다.
- 제품 저장소의 `.corthex/project.json`: 단계마다 사람이 보는 곳(`human`), 텍스트 원본의 위치(`source`), 둘이 다를 때 어느 쪽을 따를지(`truth`).
- `~/.corthex/projects.json`: 한 기기에 있는 프로젝트 목록.
- `~/.corthex/hub/`: `corthex-nexus`를 설치했을 때 허브의 스냅샷, 기록한 진행 상태, 페이지.

Notion에 기록할 때는 프로젝트의 `records.location`이나 프로필의 `records.hub`가 기록 데이터베이스를 가리킵니다. 기록은 그 행으로 쓰고, 기록 안의 표는 인라인 데이터베이스로 둡니다. [기록 스킬](plugins/corthex/skills/corthex-record/SKILL.md)을 따릅니다.

에이전트가 기존 업무 기록에 [이벤트 필드](plugins/corthex/skills/corthex/references/stage-contract-events.md)를 추가합니다. 사용자가 양식을 따로 작성할 필요는 없습니다. 로컬에서 `trace-check.py`를 실행하면 JSONL로 내보낸 기록의 승인, 렌더링, 발행, 병합, 질문 처리 규칙을 점검할 수 있습니다. 미답변 질문을 대기 시간순으로 나열하고 규칙별 적용 건수와 통과율을 표시합니다.

설계와 각 형식의 위치는 [구조 설명](docs/architecture.ko.md)에 있습니다.

## 호환

- Claude Code는 `.claude-plugin/marketplace.json`과 각 플러그인의 `.claude-plugin/plugin.json`을 읽습니다.
- Codex와 다른 [Agent Plugins](https://agent-plugins.org) 클라이언트는 `.agents/plugins/marketplace.json`과 핵심 플러그인 루트의 `plugin.json`을 읽습니다. `corthex-memory`는 훅이 있어 그 대신 `.codex-plugin/plugin.json`을 두고, Claude Code와 Codex에서만 씁니다. `corthex-nexus`는 훅이 없어 루트 `plugin.json`을 둡니다.
- 스킬은 [Agent Skills](https://agentskills.io) 형식이라 두 도구가 함께 쓰고, 스킬 하나만 따로 쓸 수도 있습니다.
- 실제 브라우저나 데스크톱 앱이 필요한 일에는 직접 설치한 프로그램을 이 순서로 씁니다. 웹 페이지는 Aside로 하고 로그인·회원가입은 Aside Vault를 거치며, 그다음은 ego lite나 Playwright입니다. 데스크톱 앱은 agent-desktop으로 하고, 둘 다 할 수 없는 일에만 그 작업에 대해 사용자가 허락한 뒤 호스트의 컴퓨터 사용(computer use)을 씁니다. [컴퓨터·웹 참고 문서](plugins/corthex/skills/corthex/references/computer-and-web.md)를 보세요.
- `corthex-uxui`에는 검사 스크립트 두 개가 있습니다. `page-check.js`는 검사할 페이지 안에서 읽기만 하며, 브라우저 콘솔에 붙여 넣거나 Playwright 같은 브라우저 자동화 도구에 넘겨 씁니다. `interaction-check.py`는 페이지를 손으로 쓰듯 휠, Ctrl+휠, 끌기, Escape로 써 보고 페이지가 어떻게 반응했는지 알려 줍니다. 스크롤 체이닝, 본문을 덮는 사이드 패널, 스크롤하면 사라지는 닫기 버튼, 확대되지 않는 다이어그램, 읽기에 너무 작은 미리보기 프레임, 말줄임으로 잘린 글, 셸이 다른 경로를 찾습니다. Python 3.8 이상과 직접 설치한 Chromium 계열 브라우저가 필요하고, 알려 준 주소만 열며 브라우저가 다른 호스트에 닿지 못하게 합니다. 로컬이나 스테이징 사본에서만 돌리고 운영 서버에서는 돌리지 않습니다.
- `corthex-video`의 `media-check.py`는 읽기 전용이며 Python 3.8 이상과 FFmpeg가 필요합니다. 로컬 영상의 번쩍임, 음량, 크기, 길이, 프레임 속도 등을 검사합니다. 실제 재생의 화질·인물 일관성·글자 정확성과 소리는 직접 보고 듣습니다.
- 진입점 스킬 `corthex`에는 읽기 전용 검사 두 개가 있으며 Python 3.8 이상이 필요합니다. `term-check.py`는 용어를 찾고, `style-check.py`는 한국어 절차 문서에 경고를 제공합니다. 한국어 문서·기록·프롬프트·인계문을 내보내기 전에, `term-check.py`는 Markdown·HTML·일반 텍스트에서 분야의 표준 용어 대신 지어낸 우리말을 쓴 곳(예: `경로` 대신 `길`)을 찾아 줍니다.
- `corthex-diagram`에는 Python 3.8 이상에서 동작하는 읽기 전용 검사 스크립트 `diagram-check.py`가 있습니다. Mermaid 순서도의 도형, 데이터 흐름선, 분기, 범례, 한국어 줄바꿈, 글자 대비와 직선·직각 연결선 설정을 검사합니다. `%% grammar: structure`로 지정한 구조 그림도 문법·줄바꿈·대비·연결선 설정을 검사합니다. 렌더링된 SVG의 곡선, 대각선, 연결선끼리의 교차, 상자나 텍스트와의 교차도 검사합니다. 지원하지 않는 기하는 검사하지 않았다고 표시하며 `--require-check`를 쓰면 통과하지 못합니다. 실제 글자 영역 측정과 PNG 확인도 필요합니다. `concept-figure.py`는 JSON 명세에서 위치를 고정한 개념 그림을 그리고 알고리즘 이동을 검사합니다. `form-figure.py`는 시스템 컨텍스트, 노선도, 층 쌓기, 쓰기·읽기 행렬을 그리며 참조, 요소 수, 비공개 정보, 기하를 검사합니다. 컨텍스트 명세에 `--steps`를 지정하면 방향이 있는 교환 하나씩 강조한 SVG와 마지막 전체 그림을 만듭니다. `stepped-figure.py`는 구조 변화를 위치가 고정된 단계별 SVG 또는 시트로 그립니다. 세 생성기의 `--check`는 읽기 전용이며 SVG는 지정한 경로에만 씁니다.

## NEXUS와 함께 일하기

프로필에 내 NEXUS 서버가 있으면, 프로젝트 작업은 NEXUS에서 봅니다. DDD 보드·ERD·사이트맵은 그림으로, 나머지 단계는 목록으로 보면서 항목마다 이야기하고 체크포인트를 통과시킵니다. 새 프로젝트마다 진입 스킬이 NEXUS에 올릴지 한 번 묻고, 그러라고 하면 보낼 목록에 그 프로젝트를 넣습니다. 첫 스냅샷은 무엇을 보낼지 보여 드리고 그것도 그러라고 하실 때 보냅니다. 그 뒤로 단계 스킬은 문서만 담은 단계 초안을 병합해 보내고, 그 단계의 NEXUS 주소와 함께 체크포인트를 요청합니다. 이벤트 스토밍의 단계 진행은 지금도 Miro 보드에서 합니다. NEXUS는 컨텍스트에 ID가 생긴 뒤에야 DDD 보드를 그리고 아직 편집할 수 없기 때문입니다. 세 번째 확인 지점부터는 NEXUS에서 보드를 검토합니다. NEXUS 서버가 없으면 각 단계는 계약에 적힌 도구를 제안하고, NEXUS 이야기는 하지 않습니다.

NEXUS를 쓰도록 설정한 프로젝트에서는 핵심·단계 스킬이 설치된 허브를 통해 세션을 시작할 때, 단계 작업 단위를 시작하거나 끝낼 때(하루에 한 번), 체크포인트를 요청하거나 병합하기 전에, 요청이 답을 기다리는 동안 턴마다 할 일을 읽습니다. NEXUS 서버에 있어야 할 프로젝트인데 세션이 보낼 수 없으면, 무엇이 빠졌는지 한 줄로 한 번 알리고 하던 일을 이어 갑니다. 사용자가 지금 요청한 일을 먼저 하고, 이후 의견·불일치·반영·체크포인트를 처리합니다. 토큰이나 서버가 없어도 로컬 작업은 계속합니다. 점유와 열린 PR을 존중하고, 결정·반영·단계 기록은 기존 저장소의 PR 규칙을 따릅니다. 첫 실제 보내기는 별도 확인을 거칩니다. 체크포인트는 한 번에 한 단계씩, 열 줄 이내로 먼저 볼 것 하나와 함께 요청하고, 화면 단계는 눌러 볼 수 있는 것과 함께 요청합니다. 만들기를 시작할 때와 단계가 통과할 때마다 한 번씩 알리며, NEXUS 화면을 브라우저로 걸어 볼 때 사용자 자신의 누르기는 사용자에게 남깁니다. [NEXUS 작업 절차](plugins/corthex/skills/corthex/references/nexus-work.md).

현재 NEXUS 허브는 0.9.0이며 서버·화면·이주·되돌리기 안내는 [독립 제품 저장소](https://github.com/kodonghui/corthex-nexus/blob/codex/nexus-0.2/nexus/README.ko.md)에 있습니다. 먼저 서버를0.2 호환판으로 올린 뒤 허브를 갱신합니다. 그림이 없는 단계의 댓글과 허브의 `--asks`는 다시 디자인한 서버가 있어야 하며, 0.2 서버는 이 둘을 거절하고 나머지는 전처럼 받습니다. 0.4.0의 디자인 리비전 명령은 이전 서버와도 동작합니다. 이전 서버에서는 `todo`가 세션의 읽은 시각을 남기지 않고, 체크포인트 요청은 `look_first` 없이 우선 검토 대상을 본문 마지막 줄로 보내며, `remove`는 서버의 dry run 결과를 보여 주고, 결과마다 `server-older`가 붙습니다. 리비전 서버로 바꾸기 전에는 이 허브로 프로젝트를 삭제할 수 없고, 바꾼 뒤에는 사용자가 NEXUS에서 본인 로그인으로 삭제합니다. Node/SQLite 실행부는 Access·Tunnel 뒤에 두고 Worker/D1 호환 경로를 유지합니다. 이 README의 패키지 번호는 태그 발행이나 운영 전환을 뜻하지 않습니다.

단계 키 15개는 번호 없는 이름을 쓰며 [단계 계약](plugins/corthex/skills/corthex/references/stage-contract.md)의 순서를 따릅니다. 서비스 흐름에서 고객·직원·시스템이 하는 일과 인계를 정리합니다. 와이어프레임에서 사이트맵과 화면 설계서 초안을 만들고 API와 디자인 정책 기본안을 통합 명세에서 기능 명세 확정본과 함께 확정합니다. WBS 승인 뒤 목업과 개발을 병행할 수 있습니다. 기존 프로젝트는 명시적으로 이전할 때까지 13단계 기록과 0.2·0.3 스냅샷을 유지합니다. 새 키 프로젝트는 지원 형식 목록에 0.4를 포함한 서버에만 [스냅샷 0.4](docs/nexus-snapshot-04.ko.md)를 전송합니다.

기존 프로젝트는 `settings.py migrate-stages PROJECT` 또는 `hub.py migrate-records PROJECT`로 설정과 기록의 이전 결과를 미리 확인할 수 있습니다. 질문을 검토한 뒤 `--apply`로 적용하고, `--rollback BACKUP`으로 원본을 복구합니다. 푸시 워크플로의 고정 커밋과 스냅샷 점검은 [이전 절차](plugins/corthex/skills/corthex/references/project.md#stage-migration)를 따릅니다.

## 개발

브랜치, 커밋, PR, 릴리스 규칙은 [기여 안내](CONTRIBUTING.ko.md)에 있습니다.

```bash
python -m unittest discover -s tests -v
claude plugin validate --strict .
claude plugin validate --strict plugins/corthex
claude plugin validate --strict plugins/corthex-memory
claude plugin validate --strict plugins/corthex-nexus
claude plugin validate --strict plugins/corthex-ax
```

서울 서버의 `./dev`는 개발 환경을 분리하고 실수를 줄이며, 악성 코드를 완전히 격리하지는 않습니다. 설정이 같은 컨테이너는 재사용하므로 여러 `./dev run`을 동시에 실행할 수 있습니다. 설정 변경으로 재생성이 필요하면 실행 중인 명령을 끝내거나 `./dev down`을 실행한 뒤 다시 시도하세요.

- 컨테이너는 없던 최상위 설정이나 지침 경로(`.mcp.json`, `.envrc`, `CLAUDE.local.md`, `.agents/` 등)를 만들 수 있으니 호스트 도구를 시작하기 전에 확인하세요.
- 컨테이너가 추적되는 실행 파일과 실행 스크립트를 바꿀 수 있으니 호스트에서 실행하기 전에 `git diff`를 확인하세요.
- 작업공간 하위 폴더의 중첩 저장소에서는 호스트 Git을 실행하지 말고 작업공간 최상위에서 실행하세요.

## 라이선스

[Apache-2.0](LICENSE). 목업 단계가 복사하는 IBM Carbon 디자인 토큰의 출처도 밝힌 [NOTICE](NOTICE)를 함께 보세요.
