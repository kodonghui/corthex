# 조사: Floorplan(코드베이스 지도 플러그인) 실제 시험과 CORTHEX 활용

[English](2026-12-07-floorplan-study.md)

2026-12-07 01:43 요청: "floor plan이라는 것도 알아봐봐." 외부 스킬·도구 통합 결정표의 한 행으로 쓴다. 이 조사에서 코드는 바꾸지 않았다.

## 결론

**권고는 (c) 아이디어만 다시 만들기다.** 공용 CORTHEX에는 Floorplan 의존을 넣지 않는다. 코드 지도 자체가 필요할 때는 개인 용도로 (a) 마켓플레이스 설치를 선택 도구로 쓸 수 있다. (b) 비공개 포크는 하지 않는다.

- **라이선스(사실):** MIT다. 사용·복제·수정·배포를 허용하고, 조건은 저작권 고지와 허가 고지를 사본에 남기는 것 하나다. 네 선택지 모두 라이선스상 가능하므로 결정은 적합성으로 내렸다.
- **네트워크(관찰):** 스캔·빌드·워크시트 생성·최근 작업·갱신·계획의 여덟 실행을 네트워크가 없는 네임스페이스에서 돌렸고 모두 끝까지 실행됐다. 기록된 네트워크 시스템 호출에 인터넷 소켓과 `connect`는 0건이다. 지도 조회 스크립트(`query.mjs`)의 실행은 이 여덟에 들어 있지 않고, 이 문서에는 그 시스템 호출 기록이 없다. 코드가 스스로 요청을 보내는 외부 주소는 대기자 명단 하나이고, 사용자가 가입 버튼을 누를 때만 보낸다(이번 시험에서는 누르지 않았다). 그 밖에 코드에 적힌 외부 주소는 사용자가 누르면 브라우저가 여는 링크다(도움말 문서, 프로젝트의 GitHub 페이지, 미리 채운 GitHub 이슈 양식).
- **정확도(관찰):** corthex-nexus에서 API 계약의 operation 61개 중 40개(66%)를 엔드포인트로 찾았고, 틀리게 찾은 것은 0개였다. 화면은 0개를 찾았다. 건강 검사의 "로그인 없는 엔드포인트" 항목은 이 저장소에서 "검사하지 못함"으로 나왔다.
- **CORTHEX와의 관계(관찰):** Floorplan은 코드(파일, import, 요청과 엔드포인트의 연결)를 그리고, CORTHEX 허브와 NEXUS는 단계 문서와 추적 ID를 그린다. 겹치는 부분이 작다. CORTHEX에는 코드를 읽는 검사가 없고, Floorplan에는 추적 ID·계약·체크포인트가 없다.
- **가치가 큰 아이디어 5개:** ① 계약과 코드의 차이 검사(API 계약 ↔ 실제 라우터), ② NEXUS의 화면별 의존 보드(화면 → API → 테이블), ③ 호출자가 없는 API 검사, ④ 테스트가 없는 API 목록, ⑤ 릴리스 게이트의 1차 보안 점검 목록. 전체 21개는 [7절](#7-활용-아이디어)에 있다.
- **확인하지 않은 것:** 마켓플레이스 설치 흐름, `claude -p`·`codex exec`로 지도에 질문하기, Claude 앱 게시, 대기자 명단 서비스, 실제 비밀값이 있는 비공개 저장소, Windows·macOS. 자세한 목록은 [9절](#9-정리한-것과-확인하지-않은-것)에 있다.

### 조사 기준과 읽는 법

- 조사 대상은 `https://github.com/haydenschmitty/floorplan`의 커밋 `94f81b463b7617e06d873ac71323ce71644c8399`이다. 태그 `floorplan--v0.11.0`과 같은 커밋이다.
- 시험 대상은 공개 저장소 `kodonghui/corthex-nexus`의 커밋 `6032f01ad69942e0e00913dc37bc25bed50ed272`(2026-12-06 18:18 KST)이고, 이 작업공간 밖의 임시 폴더에 받은 사본에서 돌렸다. 가짜 비밀값을 심은 10개 파일짜리 시험용 앱도 따로 만들어 돌렸다.
- Floorplan 파일 경로는 `skills/floorplan/`을 기준으로 적는다. CORTHEX 파일 경로는 `plugins/`를 기준으로 적는다. 스킬 이름으로 시작하는 경로(`corthex-contract/…`, `corthex-screen/…`, `corthex-diagram/…`, `corthex-build/…`)는 `plugins/corthex/skills/`가 기준이고, 한 번 적은 파일은 그다음부터 파일 이름만 적는다.
- 숫자는 실행한 명령의 출력에서 옮겼다. 근거가 없는 판단은 [추정]으로 표시한다. 시각은 한국 표준시다.
- 플러그인을 이 세션에 설치하지 않고 Node 스크립트를 직접 실행했다(Node 22.23.4). 설치하면 스킬이 세션의 지시문으로 들어오므로, 읽기 전에는 설치하지 않는 쪽을 골랐다.

## 1. 라이선스와 저장소 상태

| 항목 | 확인한 내용 | 근거 |
| --- | --- | --- |
| 라이선스 | MIT. 저작권 표기는 2026년, 저장소 소유자 개인 1명이다(이 문서에는 이름을 옮기지 않는다) | `LICENSE`, `gh api repos/haydenschmitty/floorplan/license`가 MIT로 판정 |
| LICENSE 커밋 | `d50103f3cd959842cdc905d2df748d120c3b85db`, 2026-10-27 20:52 KST, 커밋 제목 "Floorplan 0.1.0". 이후 이 파일을 바꾼 커밋은 없다 | 받은 사본에서 `git log -- LICENSE` |
| 허용 범위 | "use, copy, modify, merge, publish, distribute, sublicense, and/or sell" | `LICENSE` 본문 |
| 조건 | 저작권 고지와 허가 고지를 "all copies or substantial portions"에 포함 | `LICENSE` 본문 |
| 함께 들어 있는 제3자 파일 | 레이아웃 엔진 elkjs 0.9.3(EPL-2.0), 글꼴 Inter·JetBrains Mono(SIL OFL 1.1). 각 라이선스 파일이 `assets/vendor/`에 같이 있다 | `assets/vendor/elkjs-LICENSE.md`, `assets/vendor/fonts/*-LICENSE.txt`, `docs/privacy-and-security.md` |
| 버전 | 0.11.0. 두 매니페스트가 같은 버전이다 | `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` |
| 저장소 활동 | 2026-10-27 생성, 마지막 push 2026-11-16, 커밋 253개, 별 7,683개, 포크 711개, 열린 이슈 110개. 약 3주 동안 minor 버전 11개 | 2026-12-07 `gh api repos/haydenschmitty/floorplan`, 받은 사본의 `git rev-list --count HEAD` |
| 파일 무결성 | `CHECKSUMS.txt`의 61개 파일이 모두 일치 | `sha256sum -c CHECKSUMS.txt` |
| 규모 | 스크립트 26개 파일, 11,849줄. 의존 패키지 없음 | `wc -l scripts/*.mjs scripts/lib/*.mjs assets/*.mjs` |

만든 지도 파일(`index.html`)에는 elkjs와 글꼴이 들어간다. 지도 파일을 남에게 줄 때 EPL-2.0과 OFL의 고지 의무가 따라오는지는 확인하지 않았다. [추정] 지도 파일을 외부에 배포하지 않는 한 문제가 되지 않는다.

## 2. 설치·실행 전 정적 확인

스크립트와 브라우저 쪽 코드에서 네트워크 호출과 외부 전송이 될 수 있는 곳을 모두 찾았다.

**요약:** 가져오는 모듈은 Node 내장 모듈뿐이다(`node:fs`, `node:path`, `node:url`, `node:crypto`, `node:child_process`, `node:http`). `https`, `net`, `tls`, `dgram`, `dns`는 쓰지 않는다. `eval`은 없고, `new Function`은 한 곳(`assets/serve.mjs:199`, 자기가 만든 `floorplan/query.mjs`를 읽는 용도)에 있다.

| 무엇 | 위치 | 내용 | 밖으로 나가는가 |
| --- | --- | --- | --- |
| 대기자 명단 전송 | `assets/serve.mjs:246`, `:274` | 코드가 스스로 요청을 보내는 유일한 외부 주소(Google Cloud Run의 대기자 명단 서비스). `POST /api/cloud/join`을 받으면 `fetch`로 이메일과 사용 범위(혼자/팀)를 보낸다 | **나간다.** 사용자가 지도에서 "Notify me"를 누를 때만 |
| 대기자 명단 카드 | `assets/ui/50-cloud.js:10` | 지도 서버로 연 지 120초 뒤에 구석에 카드를 띄운다. `FLOORPLAN_NO_PROMPTS=1`이면 끈다(`assets/serve.mjs:253`) | 카드만으로는 나가지 않는다 |
| Claude 계정 이메일 읽기 | `assets/serve.mjs:261` | "Use my Claude email"을 누르면 `claude auth status --json`을 실행해 이메일을 입력 칸에 채운다 | 누르기 전에는 실행하지 않는다 |
| 설정 파일 | `assets/serve.mjs:247`, `:250` | 가입·거절 답을 `~/.floorplan/settings.json`에 쓴다 | 로컬 파일 |
| 지도 서버 | `assets/serve.mjs:543`, `:659` | `http.createServer`, `127.0.0.1`에서만 듣는다. Host 검사와 무작위 토큰이 있다 | 루프백만 |
| 지도에 질문(Claude) | `assets/serve.mjs:332–342`, `:389` | `claude -p`를 읽기 전용 도구(`Read`, `Grep`, `Glob`, `Bash(node floorplan/query.mjs:*)`)와 빈 MCP 설정으로 실행한다. 질문은 4,000자로 자른다 | 사용자의 Claude 계정으로 질문과 읽은 파일이 간다 |
| 지도에 질문(Codex) | `assets/serve.mjs:358–363` | `codex exec --sandbox read-only --ephemeral` | 사용자의 ChatGPT 로그인으로 간다 |
| Git 실행 | `scripts/lib/common.mjs:145`, `:200`, `:220–222`; `scripts/recent.mjs:80–81`; `scripts/status.mjs:39–43`; `scripts/lib/claudemd.mjs:42–46`; `scripts/lib/health.mjs:1477` | `rev-parse`, `config --get remote.origin.url`, `ls-files`, `status`, `log`, `diff --name-only`, `check-ignore`. `fetch`·`push`·`ls-remote`는 없다 | 나가지 않는다(로컬 읽기) |
| 자기 스크립트 실행 | `scripts/refresh.mjs:39`, `:50`, `:67` | `node`로 자기 `build`·`plan`·`scan`을 실행 | 나가지 않는다 |
| 지도 열기 | `scripts/open.mjs:24`, `:42`, `:48`, `:72` | `floorplan/.cache/server.json`에 적힌 로컬 서버 주소로 `fetch`, 브라우저 실행, `serve.mjs`를 분리 실행 | 루프백만 |
| 브라우저의 요청 | `assets/viewer.html:1902` 등, `assets/ui/20-health.js:40`, `assets/ui/50-cloud.js:12`, `assets/ui/60-export.js:46` | 모두 같은 출처의 `/api/...` | 루프백만 |
| 개발자에게 알리기 | `assets/ui/20-health.js:16`, `:154`, `:159` | 사용자가 체크하면 미리 채운 GitHub 이슈 작성 화면을 새 창으로 연다. 내용은 검사 종류, 제목, 파일 확장자, 사용자의 메모다 | 사용자가 상자를 체크하고 버튼을 누르면 새 창이 그 양식을 열고, 내용은 그 주소에 실려 GitHub로 간다. 이슈로 공개되는 것은 GitHub에서 제출할 때다. 상자는 기본으로 꺼져 있다(`:149`) |
| 페이지 보안 정책 | `assets/page-safety.mjs:79`, `:82`, `:91–100` | `default-src 'none'`, 스크립트는 SHA-256 해시로만 허용. 내보낸 사본은 `connect-src 'none'`, 로컬 지도는 `connect-src 'self'` | 페이지가 외부에 연결하지 못한다 |

파일은 대상 저장소의 `floorplan/` 아래에만 쓴다. 이 폴더는 `*`를 적은 자체 `.gitignore`를 가진다. 예외는 두 가지다. `build.mjs --claude-md`를 줄 때만 `CLAUDE.local.md`에 안내 블록과 `.git/info/exclude` 한 줄을 넣고(`scripts/lib/claudemd.mjs:52–53`, `:89`), 대기자 명단에 답할 때만 `~/.floorplan/settings.json`을 쓴다. 훅과 MCP 서버는 없다(`docs/is-it-safe.md`의 설명과 저장소 구조가 일치).

**주의할 점 하나:** 로컬 지도의 `index.html`에는 저장소의 절대 경로와 Git 원격 주소가 들어간다. 지도의 내보내기(Export)로 만든 사본에서는 둘 다 뺀다(`assets/serve.mjs:66–67`). `build.mjs --artifact`로 만드는 `artifact.html`은 절대 경로만 빼고 원격 주소는 그대로 둔다(`scripts/build.mjs:649–652`). 로컬 지도 파일과 `artifact.html`을 그대로 남에게 보내면 안 된다.

## 3. 실제 실행과 네트워크 확인

### 방법

1. 각 스크립트를 `unshare -U -n`(네트워크 인터페이스가 루프백뿐인 새 네임스페이스) 안에서, `strace -f -qq -e trace=network`로 네트워크 시스템 호출을 기록하며 실행했다. 이 문서에 기록이 있는 것은 아래 표의 여덟 실행과 지도 서버 한 실행이고, 지도 조회 스크립트(`query.mjs`)의 실행은 기록이 없다. 이 네임스페이스에서 외부 연결이 실패하는 것은 먼저 확인했다(`connect`는 `ENETUNREACH`, 이름 풀이는 `EAI_AGAIN`).
2. 지도 서버(`serve.mjs`)는 루프백에서 들어야 하므로 네트워크가 있는 상태에서 `strace`만 붙여 실행했다. `FLOORPLAN_NO_PROMPTS=1`, `--no-open`, 존재하지 않는 `claude` 경로를 주어 AI 명령줄 도구가 실행되지 않게 했다.
3. 지도 페이지는 헤드리스 Chromium(Playwright 1.65.3)으로 열어 눌렀고, 브라우저의 요청 목록을 기록했다. 파일로 연 지도는 1번과 같은 네임스페이스 안에서 열었다.

### 결과

| 실행 | 네트워크 없이 끝까지 실행 | 기록된 호출 | 인터넷 소켓 | `connect` |
| --- | --- | --- | --- | --- |
| `scan.mjs` (corthex-nexus) | 예 | 55줄 | 0 | 0 |
| `build.mjs` 1회차 | 예 | 11줄 | 0 | 0 |
| `describe.mjs` | 예 | 0줄 | 0 | 0 |
| `recent.mjs` | 예 | 22줄 | 0 | 0 |
| `build.mjs` 2회차 | 예 | 13줄 | 0 | 0 |
| `refresh.mjs` | 예 | 90줄 | 0 | 0 |
| `plan.mjs` (blueprint) | 예 | 13줄 | 0 | 0 |
| `build.mjs` (blueprint) | 예 | 13줄 | 0 | 0 |
| `serve.mjs` (네트워크 있음) | 해당 없음 | 10줄 | 1개, `127.0.0.1:4391`에 `bind` | 0 |

- 스크립트 실행에서 기록된 호출은 모두 자식 프로세스(`git`, `node`)와 주고받는 `AF_UNIX` 소켓 쌍과 그 설정이다.
- 파일로 연 지도 페이지의 요청은 자기 `index.html` 하나뿐이었다. 지도 서버로 연 페이지의 요청은 모두 `127.0.0.1:4391`이었다(`/`, `/api/flows`, `/api/events`, `/api/health/dismissed`, `/api/cloud/prompt`).
- 서버는 `--stop`으로 멈췄고, 남은 프로세스는 없었다. `~/.floorplan`은 만들어지지 않았다.
- `floorplan/query.mjs`(지도 조회 스크립트)도 같은 네임스페이스에서 실행됐다. 이 실행은 위 표의 여덟 실행에 들어 있지 않고, 그 시스템 호출 기록은 이 문서에 없다.

### 한계

- `strace`는 실행된 경로만 본다. 실행하지 않은 분기(지도에 질문하기, blueprint 변경 요청, 대기자 명단 전송, Codex 경로)는 2절의 정적 확인에만 근거한다.
- 마켓플레이스로 설치한 플러그인 흐름은 실행하지 않았다. 설치본이 자동으로 갱신되는지, 버전을 고정할 수 있는지는 확인하지 않았다.
- 모델이 이름과 설명을 쓰는 단계는 스크립트 밖이다. 그 단계에서 읽은 내용은 다른 작업과 마찬가지로 모델 제공자에게 간다(아래 "모델 단계").
- 시험 대상은 공개 저장소와 가짜 비밀값을 심은 시험용 앱이다. 실제 비밀값이 있는 비공개 저장소에서는 돌리지 않았다.

### corthex-nexus 스캔·빌드 결과

| 항목 | 값 |
| --- | --- |
| 스캔 시간·메모리 | 4.56초, 최대 153 MB |
| 파일 | 616개: 코드 259, 에셋 176, 문서 111, 데이터 52, 설정 11, 기타 7. 기본으로는 코드만 지도에 올린다 |
| 언어 | JavaScript 196개 파일(6.3만 줄), HTML 25, Python 27, CSS 6, SQL 5 |
| import 연결 | 964개(풀지 못한 것 2개) |
| 엔드포인트 | 40개. 요청과 엔드포인트의 맞춤 212건(서버 테스트 181, 저장소 테스트 20, 브라우저 페이지 11) |
| 화면 | 0개 |
| 출력 | `index.html` 2.5 MB, `graph.json` 358 KB, 연결 1,146개(import 975, http 170, data 1) |
| 미배정 파일 | 0%(이 세션이 쓴 `architecture.json` 기준, 노드 25개) |

표의 두 곳은 같은 것을 세는데 수가 다르다: import 연결 964개와 출력의 import 975개, 요청과 엔드포인트의 맞춤 212건과 출력의 http 170개다. 앞의 값은 스캔 요약, 뒤의 값은 빌드한 그래프의 연결 수로 보인다 [추정]. 차이가 나는 이유는 조사에서 확인하지 않았고, 실행 출력이 남아 있지 않아 다시 확인하지 못했다.

**계약과의 비교:** `api/openapi.yaml`에는 operation이 61개 있다. Floorplan은 40개를 찾았고 틀린 것은 없었다. 놓친 21개는 메서드를 전개 구문으로 넣은 경로(`{ ...WRITE, path: … }`), 경로를 변수나 템플릿 문자열에 담은 경로, 직접 분기하는 `POST /mcp`다.

**틀리게 읽은 것:** 저장소 안의 `tools/hub_ref.py`를 외부 PyPI 패키지 `pypi:hub_ref`로 읽었다. 외부 호스트 목록에 테스트 문자열 속 가짜 호스트가 섞였다. 화면은 프레임워크 라우터가 없는 순수 JavaScript 앱이라 찾지 못했다. `query.mjs path`로 브라우저 작업대에서 저장소 계층까지의 경로를 물었을 때 연결을 찾지 못했다.

**갱신:** 파일 하나에 export를 추가하고 다른 하나의 이름을 바꾼 뒤 `refresh.mjs`를 돌리니 "1 moved/renamed (descriptions carried over) · 2 edited, 1 with changed exports/routes … 1 flagged for review"와 다음 할 일 목록을 냈다. 시험 뒤 사본은 되돌렸다.

### 모델 단계: 어느 모델에 무엇을 보내는가

- **Floorplan이 모델 API를 직접 부르지 않는다.** API 키가 없다. 스킬의 지시문이 사용자가 쓰고 있는 Claude Code 또는 Codex 세션에게 일을 시킨다. 따라서 모델은 그 세션의 모델이고, 보내는 곳은 그 세션의 제공자(Anthropic 또는 OpenAI)다. 파일이 150개를 넘으면 워크시트를 병렬 서브에이전트에 나누라고 한다(`SKILL.md:103`).
- **모델이 쓰는 파일:** `architecture.json`(구조), `descriptions/*.json`(파일·엔드포인트의 이름과 설명), `recent-work.json`, blueprint에서는 `plan.json`이다. 스캔, 파싱, 배치, 건강 검사는 스크립트가 한다.
- **모델이 읽는 것:** 스캔 요약, `describe.mjs`가 만든 워크시트, 그리고 에이전트가 직접 여는 README·매니페스트·진입점 파일이다. 워크시트는 모델이 읽도록 스크립트가 만든 파일별 요약이다. 문서 주석, 정의, 사용처, 엔드포인트 코드 인용, 아주 짧은 파일 전체가 들어간다. 비밀로 보이는 값은 `«hidden»`으로 가리고 `.env`는 인용하지 않으며, 워크시트 하나의 인용은 최대 120줄이다. 에이전트가 직접 여는 파일에는 가림이 없다.
- **이번 시험:** 모델은 이 작업자 세션(Claude Fable 5.2)이었다. 워크시트는 21개, 199,741바이트였고 파일 259개와 엔드포인트 40개를 다뤘다. `architecture.json`과 설명 11개(로그인·키 부분의 파일 5개와 엔드포인트 6개)는 직접 썼다. 나머지 288개 가운데 239개는 스캔이 뽑은 문서 주석과 핸들러 이름으로 스크립트가 채웠고, 문서 주석이 없는 49개에는 자리 표시 문장을 넣었다. [추정] 워크시트를 모두 모델이 읽으면 입력만 약 5만 토큰이다(영어 텍스트 4바이트를 1토큰으로 가정).
- **지도에 질문하기**는 실행하지 않았다. 사용자의 요금제 사용량을 쓰기 때문이다. 코드로 본 내용은 2절의 표에 있다.

## 4. 브라우저에서 눌러 본 결과와 건강 검사

### 캡처

![corthex-nexus 지도의 첫 화면](2026-12-07-floorplan-study/01-map-overview.png)

| 캡처 | 무엇을 눌렀나 |
| --- | --- |
| [지도 첫 화면](2026-12-07-floorplan-study/01-map-overview.png) | 지도를 열었을 때. 오른쪽 패널에 파일 259개, 7.7만 줄, 엔드포인트 40개 |
| [확대](2026-12-07-floorplan-study/02-map-zoomed-in.png) | 확대 버튼으로 카드 안이 보일 때까지 확대 |
| [부분 안으로 들어가기](2026-12-07-floorplan-study/03-map-inside-a-part.png) | "Sign-in and keys" 카드를 열어 파일 5개와 쓰는 쪽·쓰이는 쪽을 봄 |
| [흐름 따라가기](2026-12-07-floorplan-study/04-flow-step.png) | Flows에서 "A snapshot becomes a picture"의 한 단계 |
| [건강 검사: corthex-nexus](2026-12-07-floorplan-study/05-health-nexus.png) | Health 패널 |
| [수정 요청문](2026-12-07-floorplan-study/06-health-fix-prompt.png) | "Fix with Claude"를 눌렀을 때 나오는 요청문 |
| [최근 작업](2026-12-07-floorplan-study/07-recent-work.png) | Recent work로 바뀐 카드 3개 강조 |
| [건강 검사: 시험용 앱](2026-12-07-floorplan-study/08-health-fixture.png) | 가짜 비밀값을 심은 앱의 Health 패널 |
| [blueprint 설계 검토](2026-12-07-floorplan-study/09-blueprint-design-review.png) | Review 패널 |
| [blueprint 화면 하나](2026-12-07-floorplan-study/10-blueprint-one-screen.png) | Screens에서 "Stage workbench" 화면의 의존 보드 |
| [blueprint 빌드 요청문](2026-12-07-floorplan-study/11-blueprint-build-prompt.png) | "Build this with Claude" |

캡처와 기록에 비밀값은 없다. 건강 검사 화면은 값이 아니라 종류와 위치만 보여 준다.

### 건강 검사가 corthex-nexus에서 찾은 것

![corthex-nexus의 건강 검사 패널](2026-12-07-floorplan-study/05-health-nexus.png)

| 검사 | 결과 |
| --- | --- |
| 종합 | 중요 0, 고칠 만함 0, 사소 1 |
| 사소 1건 | 1,000줄이 넘는 파일 3개: `server/src/layout.js` 1,248줄, `server/web/workbench.js` 1,102줄, `server/web/workshop.js` 1,022줄 |
| 엔드포인트 로그인 | **검사하지 못함.** "40 endpoints found, but set up in a way Floorplan can't check for a login yet" |
| 코드 속 비밀값 | 381개 파일을 읽어 0건. 이 저장소에는 비밀값 탐지기의 테스트 문자열이 있는데 오탐은 없었다 |
| Supabase·Firebase·Stripe | 해당 코드 없음 |

이 저장소에서 건강 검사가 말해 준 것은 큰 파일 3개뿐이다. 가장 궁금한 "로그인 없는 엔드포인트"는 직접 만든 라우터 구조 때문에 검사 대상에서 빠졌고, 화면은 그 사실을 숨기지 않고 "검사하지 못함"이라고 적는다.

### 건강 검사가 시험용 앱에서 찾은 것

무작위로 만든 가짜 비밀값 6개와, 비밀값처럼 보이지만 아닌 값 3개(bcrypt 해시, 40자 커밋 SHA, UUID)를 심었다.

| 심각도 | 찾은 것 | 위치 | 판정 |
| --- | --- | --- | --- |
| 중요 | 코드에 적힌 DB 비밀번호와 AWS 형식 키 | `server/db.js` 1–2행 | 맞음. 화면에는 "a password (18 characters)", "starts AKIA…, 20 characters" 같은 힌트만 나온다 |
| 중요 | 테스트 파일의 GitHub 형식 토큰 | `test/auth.test.js` 1행 | 찾기는 맞음. 테스트용 가짜 토큰을 "중요"로 올리므로 실제 저장소에서는 오탐 후보다 |
| 중요 | 브라우저로 나가는 비밀 환경 변수 `VITE_STRIPE_SECRET_KEY` | `.env` 3행 | 맞음(이름으로 판단) |
| 중요 | RLS가 없는 `orders` 테이블 | `supabase/migrations/001_init.sql` 1행 | 맞음 |
| 중요 | 로그인 없이 데이터를 바꾸는 엔드포인트 2개(`POST /api/orders`, `DELETE /api/users/:id`) | `server/index.js` 10, 12행 | 맞음. `requireAuth`가 붙은 경로와 공개 `GET /api/health`는 올리지 않았다 |
| 고칠 만함 | `profiles` 테이블의 모두 허용 정책 | 같은 SQL 4행 | 맞음 |
| 고칠 만함 | Git에 올라간 `.env` | `.env` 1–3행 | 맞음 |
| 사소 | CORS `origin: '*'` | `server/index.js` 6행 | 맞음 |
| 사소 | 쓰이지 않는 파일 | `web/unused.js` | 맞음 |

- **올리지 않은 것(맞음):** bcrypt 해시, 커밋 SHA, UUID, `"changeme"` 자리 표시 값.
- **유출 확인:** 심은 값 6개의 전체와 앞 8글자를 만들어진 모든 파일, 로그, 워크시트에서 찾았고 0건이었다. 워크시트에서는 `«hidden»`으로 가려졌다.
- **가림이 지나친 경우:** corthex-nexus의 워크시트에서 오류 코드 문자열 하나가 `«hidden»`으로 가려졌다(`params: { credential: '«hidden»' }`). 비밀값이 아닌 값이다.
- **가리지 않는 것:** 비밀값이 아닌 bcrypt 해시, SHA, UUID는 워크시트에 그대로 인용된다.

Floorplan의 문서는 이 검사를 "A check, not an audit"라고 적는다. 위 결과도 그 말과 같다. 흔한 프레임워크 구조에서는 잘 찾고, 직접 만든 구조에서는 "검사하지 못함"이 된다.

## 5. Blueprint: 02~04 단계 문서로 그려 본 결과

corthex-nexus의 영어 문서 `docs/02-prd`(요구사항 87개), `docs/03-user-flow`(흐름 14개), `docs/04-functional-spec`(명세 59행)을 읽고 `plan.json`을 썼다. 계획 파일 40개, 엔드포인트 42개, 화면 6개다. `plan.mjs`가 이를 검사해 "40 planned files · 42 endpoints · 32 calls to planned endpoints · 4 links to services and data"로 받았다.

![blueprint에서 화면 하나를 열었을 때](2026-12-07-floorplan-study/10-blueprint-one-screen.png)

| 그리는 것 | 놓치는 것 |
| --- | --- |
| 부분(웹, 서버, 데이터 등)과 그 안의 계획 파일 | 추적 ID. 요구사항·흐름·명세의 ID는 설명 문장 속 글자로만 남고 링크가 되지 않는다 |
| 계획 엔드포인트와 접근 범위(`public`, `signed-in`, `team`, `webhook`, `internal`, 누가 부르는지) | 우선순위와 상태(Must·Should, 보류) |
| 화면과 화면별 의존 보드(화면 → 컴포넌트 → 엔드포인트 → 데이터) | 명세의 예외와 인수 기준 |
| 화면이 부르는 엔드포인트 연결 | 데이터 모델(테이블, 컬럼) |
| 흐름(단계별 재생) | 응답과 오류 경우(예: 401, 403) |
| 설계 검토: 열린 질문, 아무도 부르지 않는 엔드포인트 | 화면 상태(로딩, 빈 화면, 오류, 권한) |
| 부분별 빌드 요청문 | 체크포인트와 승인 |

관찰한 문제는 세 가지다.

- **기술 스택과 파일 경로를 앞당겨 정한다.** 안내문이 흔한 스택을 고르라고 해서 "React website, Node.js server, Postgres database"와 파일 경로를 적어야 했다. 실제 NEXUS는 의존 패키지가 없는 Node, SQLite, 순수 JavaScript 페이지다. CORTHEX에서는 05·06·11 단계에서 정할 일이다.
- **설계 검토의 오탐:** "Nothing in the plan uses 11 endpoints"가 나왔다. 이 11개는 에이전트와 허브 플러그인이 부르는 엔드포인트라서, 부르는 쪽이 계획 밖에 있을 뿐이다.
- **접근 모델이 거칠다.** CORTHEX의 소유자·에이전트·커넥터 구분을 `signed-in`과 "누가" 칸의 글로 적어야 했다.

설계 검토는 중요 0, 고칠 만함 2(PRD의 열린 질문 2개를 옮긴 것), 사소 1(위 오탐)이었다.

## 6. CORTHEX 대응

| CORTHEX | 지금 하는 일(근거) | Floorplan에서 대응하는 것 | 겹치는 곳 | 가져올 것 | 우리에게 없는 것 |
| --- | --- | --- | --- | --- | --- |
| 05 ERD (TBL) | `db/schema.sql`에 테이블마다 TBL 주석, 마이그레이션, NEXUS가 ERD를 그림(`corthex/skills/corthex/references/stage-contract.md:24`, `:75`; `corthex-contract/references/05-erd.md:6`) | 데이터 모델 그림은 없다. SQL 파일은 코드 파일 카드로만 올라간다. 건강 검사가 Supabase 마이그레이션에서 RLS와 정책을 읽는다 | 거의 없다 | RLS 없는 테이블·모두 허용 정책 검사 | 스키마의 접근 규칙 검사(CORTHEX 문서에서 RLS 언급 0건, `grep`) |
| 06 API (API) | 계약 우선 OpenAPI, operation마다 보안 규칙과 `x-corthex` 추적 ID(`corthex-contract/references/06-api.md:15`, `:17`, `:82`) | 코드에서 엔드포인트 정의를 찾고, 요청하는 쪽 코드와 맞춘다. 로그인 없는 변경 엔드포인트 검사 | 엔드포인트 목록. 방향이 반대다(계약에서 출발 ↔ 코드에서 출발) | 계약과 코드의 차이 검사, 엔드포인트별 호출자 목록, 테스트의 요청과 엔드포인트 맞춤 | 코드를 읽는 검사 전부 |
| 07 사이트맵 (SCR) | `sitemap.yaml`. 구현 뒤 라우터 목록과 대조하라고 하지만 사람이 한다(`corthex-screen/references/07-sitemap.md:30`) | 라우터에서 화면을 찾아 화면별 의존 보드를 그린다(이번 시험에서는 0개) | 화면 목록 | 화면별 의존 보드, 라우터 대조 자동화 | 화면에서 API·데이터까지 한 번에 보는 그림 |
| corthex-diagram | Mermaid 우선, 한 가지 시각 문법과 검사 스크립트. "코드나 데이터의 그림은 코드나 데이터에서 그린다"(`corthex-diagram/SKILL.md:48`, `:53`, `:60`) | ELK 배치, 확대되는 대화형 HTML, 자체 문법(종류별 카드, 연결 종류) | 구조 그림. 매체가 다르다(문서 안의 정적 그림 ↔ 대화형 지도) | 스캔 결과를 구조 다이어그램의 입력으로 쓰기, 단계별 흐름 재생 | 확대 단계(앱 → 부분 → 파일), 선을 눌러 연결 내용을 보기 |
| corthex-hub의 추적 링크 | 단계 문서에서 ID를 읽어 중복(오류), 정의 없는 언급·위쪽 링크 없음(경고)을 검사하고 오프라인 페이지를 만든다. 비밀값과 이메일은 가린다(`corthex-nexus/skills/corthex-hub/scripts/hub.py:97–138`, `:1621–1657`; `assets/hub.html:6`) | 파일 간 import, 요청과 엔드포인트의 연결, 건강 검사. ID는 없다 | "그래프 + 검사 + 오프라인 HTML 한 장"이라는 구조. 비밀값 가림, 읽지 않은 것 알리기는 양쪽에 이미 있다 | 아래쪽 방향 검사(호출자 없는 API), 추적을 코드까지 잇기, 스냅샷 사이의 변경 보고 | 11 단계의 그림. 11 단계는 새 ID 없이 PR이 TASK와 SPEC을 적는 것이 전부다(`corthex-build/references/11-development.md:10`; `stage-contract.md:30`) |

정리하면 두 도구는 서로 다른 것을 그린다. Floorplan은 "코드가 지금 어떻게 생겼는가"를, CORTHEX는 "무엇을 만들기로 했고 어디까지 이어졌는가"를 그린다. 둘을 잇는 지점은 **계약(06)·사이트맵(07)과 코드의 차이**이고, 지금은 어느 쪽도 이 검사를 하지 않는다.

이미 CORTHEX에 있는 것은 다시 가져올 필요가 없다. 차이에 비밀값이 없는지와 `.env` 검사(`corthex-build/references/11-development.md:30–31`), 허브의 비밀값·이메일 가림, 읽지 않은 파일 수 알리기(`hub.py:1574`), 허브 페이지의 보안 정책이 그렇다.

## 7. 활용 아이디어

난이도는 하(문구나 작은 검사 추가), 중(스크립트나 화면 하나), 상(프레임워크별 분석이 필요)이다. 난이도와 "어디에"는 이 조사에서 본 범위에 근거한 [추정]이다.

### 공용 CORTHEX와 허브 검사로 다시 만들 것

| # | 무엇을 | 어느 단계·프로젝트 | 난이도 | 근거·메모 |
| --- | --- | --- | --- | --- |
| 1 | **계약과 코드의 차이 검사.** 제품 라우터가 내놓는 실제 경로 목록을 `api/openapi.yaml`의 operation과 비교 | 06·11·12. corthex-nexus(operation 61개)부터 | 중 | 정적 추출은 61개 중 40개였다. 정적 추출을 흉내 내지 말고 제품 라우터에게 목록을 받는 방식이 맞다 |
| 2 | 사이트맵과 라우터의 차이 검사 자동화 | 07·11·12 | 중 | `07-sitemap.md:30`의 수동 대조를 스크립트로 |
| 3 | **호출자가 없는 API 검사.** 화면·화면 상태·흐름 어디에서도 가리키지 않는 API 항목을 경고 | 06·08, 허브 검사 | 하 | 허브는 위쪽 링크만 본다. 에이전트·커넥터가 부르는 API는 호출 주체를 적어 제외해야 5절의 오탐을 피한다 |
| 4 | **테스트가 없는 API 목록.** 테스트 코드의 요청을 엔드포인트와 맞춰 API별 테스트 수를 냄 | 12 (TC ↔ API) | 중 | corthex-nexus에서 테스트 쪽 맞춤이 201건 나왔다 |
| 5 | 변경 operation에 자격 없이 요청을 보내 401·403을 확인하는 자동 테스트 | 06·12 | 중 | 정적 검사는 직접 만든 라우터에서 "검사하지 못함"이었다. 실제 요청이 더 확실하다 |
| 6 | **릴리스 게이트의 1차 보안 점검 목록.** 코드 속 키, Git에 올라간 `.env`, 브라우저로 나가는 비밀 환경 변수, CORS `*`, RLS 없는 테이블 | 12 | 하(목록) · 상(스캐너) | 11 단계의 기존 검사는 차이에 비밀값이 없는지와, AI 모델 API를 부르는 제품의 `.env`와 프런트엔드 변수까지다(6절). 그 밖의 제품의 `.env`와 브라우저로 나가는 변수, CORS, RLS는 다루지 않는다. Floorplan을 선택 도구로 쓰면 스캐너를 만들 필요가 없다 |
| 7 | 스키마의 접근 규칙 검사(RLS, 모두 허용 정책) | 05. Supabase를 쓰는 프로젝트 | 중 | CORTHEX 문서에 RLS 언급이 없다 |
| 8 | 큰 파일과 쓰이지 않는 파일 경고를 PR 리뷰 항목으로 | 11 | 하 | corthex-nexus에서 1,000줄 넘는 파일 3개 |

### NEXUS 화면으로 만들 것

| # | 무엇을 | 어느 단계·프로젝트 | 난이도 | 근거·메모 |
| --- | --- | --- | --- | --- |
| 9 | **화면별 의존 보드.** 화면 하나를 고르면 그 화면이 부르는 API와 그 API가 쓰는 테이블을 한 보드에 | 07·08 보기 | 중 | 데이터는 추적 링크에 이미 있다. corthex-nexus 서버의 그림 모듈은 DDD 보드, ERD, 항목 표, 사용자 흐름, 사이트맵, 화면 상태, 목업이고(시험 사본의 `server/src` 파일 이름 기준), 화면에서 API와 테이블을 잇는 보드는 없다 |
| 10 | 흐름 재생. 흐름 하나를 화면 → API → 테이블 순서로 강조하며 넘기기 | 03 보기 | 중 | Floorplan의 Flows |
| 11 | 확대 단계(프로젝트 → 단계 → 항목)와 "쓰는 쪽 / 쓰이는 쪽" 두 열 | 전체 보기 | 중~상 | 부분 안으로 들어가는 화면 |
| 12 | 최근 변경 강조. 지난 스냅샷과 달라진 항목에 표시를 붙이고 요청 문장을 함께 보여 줌 | 허브·NEXUS | 중 | `hub.py`에서 이전 스냅샷과 비교하는 코드는 찾지 못했다(`grep` 기준) |
| 13 | 페이지 스크립트를 해시로만 허용 | 허브 페이지 | 중 | 허브 페이지는 지금 `'unsafe-inline'`을 쓴다. 페이지 템플릿 변경이므로 제품 저장소 PR과 함께 가야 한다 |
| 14 | 열린 질문을 그림 위 카드로. PRD의 미결 항목을 설계 검토 목록으로 | 02 | 하~중 | NEXUS에는 핀과 스레드가 이미 있다 |

### 에이전트 작업 방식으로 가져올 것

| # | 무엇을 | 어느 단계·프로젝트 | 난이도 | 근거·메모 |
| --- | --- | --- | --- | --- |
| 15 | 워크시트 방식. 큰 저장소를 모델에 넘길 때 스크립트가 만든 요약(정의, 사용처, 엔드포인트 코드, 비밀값 가림, 인용 상한)만 읽게 함 | 11 리뷰, 학습 문서, 인수인계 | 중 | 259개 파일이 워크시트 21개, 약 200 KB가 됐다 |
| 16 | 검사 결과마다 붙여 넣을 수정 요청문("계획 먼저, 승인 뒤 작은 단계") | 허브 검사 결과, 12의 버그 파일 | 하 | "Fix with Claude" |
| 17 | 승인된 명세·API·테이블·화면에서 작업별 구현 요청문 조립 | 10·11 | 중 | "Build this with Claude" |
| 18 | 구조 다이어그램을 스캔 결과에서 그림(폴더 사이의 import 수 → Mermaid) | corthex-diagram | 중 | "코드의 그림은 코드에서" 규칙의 코드 쪽 구현 |

### Floorplan을 그대로 쓰는 개인 용도

| # | 무엇을 | 어느 단계·프로젝트 | 난이도 | 근거·메모 |
| --- | --- | --- | --- | --- |
| 19 | 처음 보는 저장소 파악과 인수인계. 지도와 "Start here" 안내 | 11, 인수인계 | 하 | 공개 저장소나 이미 모델에 읽히고 있는 저장소에 한정 |
| 20 | 에이전트가 고치기 전에 영향 범위 조회(`query.mjs find`, `show`, `path`) | 11 | 하 | 네트워크 없이 실행됨. `path` 조회 한 번은 연결을 찾지 못했다 |
| 21 | 발표 자료에 지도 캡처와 흐름 재생 사용 | 13 | 하 | 지도의 내보내기(Export)로 만든 사본은 경로와 원격 주소를 뺀다 |

## 8. 결정표 한 줄

| 도구 | 결정 | 이유(라이선스 근거 포함) | 넣을 곳 | 가치 | 비용 | 위험 |
| --- | --- | --- | --- | --- | --- | --- |
| Floorplan 0.11.0 (`haydenschmitty/floorplan`, 커밋 `94f81b4`) | **(c) 아이디어만 다시 만들기.** 개인 용도는 (a)를 선택 도구로 허용. (b)는 하지 않음 | MIT(`LICENSE`, 커밋 `d50103f`, 2026-10-27)라 (a)·(b)·(c) 모두 허용되고 조건은 고지 유지뿐이다. (c)를 고른 이유는 적합성이다. ① 추적 ID·계약·체크포인트를 모른다. ② corthex-nexus에서 엔드포인트 61개 중 40개, 화면 0개, 로그인 검사 불가였다. ③ Node 스크립트라 공용 플러그인의 규칙(코어는 스킬만, 스크립트는 Python 표준 라이브러리)과 맞지 않는다. ④ 3주에 minor 11개이고 커밋 대부분을 저장소 주인의 계정 하나가 써서(GitHub 기여자 API가 주는 계정 22개의 커밋 249건 가운데 198건, 2026-12-06 UTC에 확인) 의존하면 변화를 따라가야 한다 | 공용 corthex: 06·07·12 단계의 검사와 허브 검사(아이디어 1~8). NEXUS: 화면별 의존 보드 등(9~14). 개인 플러그인: 선택 도구 안내(19~21) | 계약·사이트맵과 코드의 차이를 처음으로 검사하게 된다. NEXUS에 화면에서 데이터까지의 그림이 생긴다 | (c)는 아이디어마다 하~중. (a)는 설치 한 번과 `FLOORPLAN_NO_PROMPTS=1`. (b)는 Node 11,849줄을 따라가는 유지보수 | (a) 설치본의 자동 갱신 여부를 확인하지 않았다. 모델 단계에서 저장소 내용이 모델 제공자에게 간다. 로컬 지도 파일에 절대 경로와 원격 주소가 들어간다. (c) 정적 분석을 흉내 내면 같은 누락이 생긴다 |

**주요 반론:** (a)가 가장 싸다. 네트워크 없이 동작하고, 코드 지도가 오늘 생긴다. 다국어 스캐너를 다시 만드는 것은 가치가 없다. 이 반론은 맞다. 그래서 권고는 지도를 다시 만드는 것이 아니다. CORTHEX가 이미 가진 데이터(계약, 사이트맵, 추적 링크)로 할 수 있는 검사와 화면만 다시 만들고, 코드 지도가 필요할 때는 Floorplan을 개인 선택 도구로 쓰는 것이다.

**(a)로 쓸 때 지킬 것:** `FLOORPLAN_NO_PROMPTS=1`을 설정한다. 비공개 저장소에서는 모델 단계가 평소 세션과 같은 범위로 내용을 보낸다는 점을 알고 쓴다. 로컬 `index.html`과 `--artifact` 사본(`artifact.html`, 원격 주소가 남는다)은 공유하지 않고 지도의 내보내기(Export)로 만든 사본만 공유한다. 비공개 저장소에서는 상태 점검의 '개발자에게 알리기' 상자를 체크하지 않는다. 대기자 명단에는 가입하지 않는다.

## 9. 정리한 것과 확인하지 않은 것

### 지운 것

시험이 끝난 뒤 세션 임시 폴더에서 다음을 지웠다. 이 저장소와 시험 대상 저장소에는 `floorplan/` 출력물을 커밋하지 않았다.

| 지운 것 | 내용 |
| --- | --- |
| `fp-src/floorplan` | Floorplan 사본(18 MB) |
| `target/corthex-nexus` | 시험 대상 사본과 그 안의 `floorplan/` 출력 |
| `target/fixture-app` | 가짜 비밀값을 심은 시험용 앱과 출력 |
| `target/nexus-blueprint` | 02~04 단계 문서 사본과 blueprint 출력 |
| `logs` | `strace` 기록, 실행 출력, 심은 값 목록 |
| `shots` | 원본 캡처(3.7 MB). 줄인 11장만 이 문서 옆에 남겼다 |
| `myscripts` | 시험에 쓴 스크립트 |

지도 서버 프로세스는 남아 있지 않고, `~/.floorplan`은 만들어지지 않았다.

### 확인하지 않은 것

- 마켓플레이스 설치(`claude plugin marketplace add`, `claude plugin install`)와 Codex 설치, 설치본의 자동 갱신과 버전 고정.
- 지도에 질문하기와 blueprint 변경 요청(`claude -p`, `codex exec`). 코드로만 봤다.
- Claude 앱에 지도를 게시하는 경로.
- 대기자 명단 서비스의 동작. 접속하지 않았다.
- `elk.bundled.js`가 npm의 elkjs 0.9.3과 같은지. 해시가 Floorplan 문서에 적힌 값과 같다는 것만 확인했다.
- 실제 비밀값이 있는 비공개 저장소에서의 동작.
- Windows와 macOS.
- 한국어 문서로 blueprint를 그리는 경우. 영어 문서만 넣었다.
