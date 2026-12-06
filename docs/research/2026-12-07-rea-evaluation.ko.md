# REA(Reverse Engineer Anything) 평가: 공부와 도구 분석에 쓸 수 있는가

[English](2026-12-07-rea-evaluation.md)

확인한 날: 2026-12-06 (UTC). 대상: `rea-agents` 7.0.0. 코드 변경 없음, 이 문서만 추가. [외부 스킬·도구 통합 결정표와 계획](../external-skills-plan.ko.md)의 한 행으로 썼습니다.

## 결론

- **결정: (c) 아이디어만 다시 만들기.** REA를 CORTHEX의 의존성으로 넣지 않고, 포크하지도 않습니다. 근거 기록 방식과 설치 프로그램 설계에서 배울 점을 CORTHEX 쪽에 다시 만듭니다.
- 공식 출처는 확인됐습니다. 저장소, npm 패키지, 도메인이 서로를 가리키고, npm 패키지에는 저장소의 릴리스 워크플로가 만들었다는 출처 증명(provenance)이 붙어 있습니다.
- 실제 설정은 하나도 바꾸지 않았습니다. 설치와 시험은 네트워크를 끊은 Docker 컨테이너와 가짜 홈 폴더 안에서만 했습니다.
- 시험한 대상(우리 JavaScript 소스, MIT 도구의 스크립트, 우리 로컬 화면)에서는 얻은 것이 적었습니다. 읽을 수 있는 소스에는 `grep`이 더 정확했고, 웹 도구는 CSS 값을 돌려주지 않았습니다.
- REA가 가장 강하다고 내세우는 네이티브 바이너리 디컴파일은 시험하지 않았습니다. 분석 엔진(Hopper, Ghidra, IDA, Kuna)이 이 컴퓨터에 없고, 유료 디컴파일러는 이번 작업 범위 밖입니다.

## 1. 공식 출처 확인

| 확인한 것 | 결과 | 근거 |
| --- | --- | --- |
| 저장소 | `github.com/morluto/rea`, MIT, 2026-04-14 생성, 홈페이지 필드 `https://rea.tools` | `gh api repos/morluto/rea` |
| 별 수 | 491,151 (전달받은 48만과 다름). 포크 118,573, 지켜보는 계정 1,825, 커밋 12,779, 열린 이슈 650, 열린 PR 628 | `gh api repos/morluto/rea`, `gh api graphql`, 커밋 목록의 `Link` 헤더 |
| 별을 누른 계정 표본 | 확인하지 못함. 목록 요청이 이 저장소와 대조군(`facebook/react`) 모두 404 | `gh api repos/<owner>/<repo>/stargazers` |
| LICENSE | MIT, `Copyright (c) 2026 morluto`. 이 파일을 건드린 커밋은 첫 커밋 `729d3e927c`(2026-04-14) 하나 | `gh api 'repos/morluto/rea/commits?path=LICENSE'` |
| npm 패키지 | `rea-agents` 최신 7.0.0(2026-11-30), 버전 37개, 첫 게시 2026-07-12, `repository`는 `git+https://github.com/morluto/rea.git`, 관리 계정 1개 | `https://registry.npmjs.org/rea-agents` |
| npm 게시자 | GitHub Actions 신뢰 게시자(OIDC). SLSA v1 출처 증명: `morluto/rea`의 `.github/workflows/release.yml`, 커밋 `fc6867c5…`, GitHub 호스팅 러너 | `https://registry.npmjs.org/-/npm/v1/attestations/rea-agents@7.0.0` |
| 태그와 커밋 | `rea-agents-7.0.0` 태그가 같은 커밋 `fc6867c514`를 가리킴 | `gh api repos/morluto/rea/tags` |
| 받은 파일 | 49,411,442바이트. SHA-512가 레지스트리의 `integrity`, 출처 증명의 대상 해시와 모두 같음 | `openssl dgst -sha512`, `sha512sum` |
| 도메인 | `rea.tools`는 Cloudflare가 응답. 첫 화면이 `github.com/morluto/rea`(3곳)와 npm `rea-agents`(1곳)로 연결. 저장소의 `website/wrangler.toml`이 `rea.tools`를 운영 도메인으로 지정 | `curl -sI https://rea.tools/`, `gh api …/website/wrangler.toml` |
| 내려받기 수 | 지난 한 달 1,359,047회, 지난 한 주 286,688회 | `https://api.npmjs.org/downloads/point/last-month/rea-agents` |

**가짜 저장소 경고.** README, 한국어 README, SECURITY.md에서 가짜·사칭을 직접 말하는 문장은 찾지 못했습니다. README에 있는 것은 공식 출처 세 곳을 적은 한 문장입니다: "Get REA only from this repository, rea.tools or the rea-agents npm package."

**이름이 비슷한 저장소.** 검색 결과 위쪽은 REA를 다루는 다른 계정의 저장소 셋입니다(별 5,394개, 4,602개, 1,143개). 하나씩 열어 보지는 않았습니다. 설치는 위 세 출처에서만 받으면 됩니다.

**별 수를 어떻게 읽을지.** 숫자는 GitHub API가 돌려준 값입니다. 생성 여덟 달 만의 49만이 자연스러운 증가인지는 이 확인으로 알 수 없습니다. 공식 여부의 근거로는 별 수가 아니라 출처 증명과 해시 대조를 썼습니다.

## 2. 설치가 받는 것과 바꾸는 것

설치 전에 패키지 파일을 풀어서 읽었고, 그다음 가짜 홈에서 실제로 실행해 차이를 봤습니다.

**받는 것**

- npm 패키지 하나. 풀면 225MB(`du`), 파일 11,130개(레지스트리 기록). 실행 의존성 44개가 패키지 안에 들어 있습니다(`bundleDependencies`).
- `package.json`의 수명주기 스크립트는 `prepack`과 `prepublishOnly`뿐입니다. 설치할 때 자동으로 도는 `preinstall`, `install`, `postinstall`은 없습니다.
- 선택 의존성 `frida` 17.23.2는 패키지에 들어 있지 않습니다. npm으로 설치하면 따로 받아 옵니다. 이번 시험은 받은 파일을 직접 풀어서 실행했으므로 `frida`를 받지 않았습니다.
- Node.js 22.23.4 이상, 24.22.1 이상 또는 26.12.1 이상이 필요합니다.
- 설치 프로그램은 Node.js, Ghidra, IDA 같은 다른 프로그램을 설치하지 않는다고 스킬 본문에 적혀 있습니다. Hopper만 따로 승인을 받은 뒤 설치할 수 있습니다(설치 안내서). Hopper는 상용 프로그램이라 이번 시험에서는 설치를 요청하지 않았고, 계획에도 들어 있지 않았습니다.

**바꾸는 것** (`rea setup --client claude_code --client codex --yes`, 가짜 홈)

| 경로 | 바뀐 내용 |
| --- | --- |
| `~/.claude.json` | `mcpServers.rea` 추가(절대 경로의 `node`와 `scripts/rea.mjs`, 인자 `mcp`). 기존 항목은 값이 그대로지만 줄바꿈이 다시 정렬됨 |
| `~/.codex/config.toml` | `[mcp_servers.rea]` 추가, `startup_timeout_sec = 30`, `tool_timeout_sec = 450` |
| `~/.claude/skills/reverse-engineer-anything/` | 스킬 파일 9개 |
| `~/.agents/skills/reverse-engineer-anything/` | 같은 스킬 파일 9개 |
| `~/.claude.json.rea.backup`, `~/.codex/config.toml.rea.backup` | 원본과 바이트가 같은 백업 |

- `--dry-run`은 계획만 출력했고 가짜 홈의 파일 해시가 그대로였습니다.
- `CLAUDE_CONFIG_DIR`이 설정돼 있으면 그 폴더의 `.claude.json`과 `skills`에 씁니다(설치 안내서).
- 등록은 사용자 단위입니다. 그 프로필을 쓰는 모든 프로젝트와 세션에 REA 도구가 보이게 됩니다.
- `install.sh`는 리눅스에서 `npm install --global --prefix "$HOME/.local"`로 설치한 뒤 터미널이 있으면 `rea setup`을 시작합니다.

**제거** (`rea uninstall`, 가짜 홈)

- 두 설정 파일의 등록과 스킬 폴더 두 곳의 파일이 지워졌습니다.
- `config.toml`은 원본과 바이트가 같아졌습니다. `.claude.json`은 내용은 원본과 같고 줄바꿈만 달랐습니다.
- 남은 것: `.rea.backup` 2개, `.rea.backup.<sha256>.recovery` 2개, 빈 `skills` 폴더 2개.

**이 컴퓨터에서 실제로 바꾼 것과 되돌린 것**

| 한 일 | 되돌림 |
| --- | --- |
| Claude, Codex, 다른 봇의 설정 파일 | 바꾸지 않음. 되돌릴 것 없음 |
| 세션 임시 폴더에 패키지, 시험 대상 복사본, 가짜 홈, 결과 파일(합계 약 0.5GB) | 삭제함 |
| Docker 이미지 `rea-trial:local`(333MB), `rea-trial-web:local`(1.48GB) 생성 | 삭제함 |
| `node:24.22.3-bookworm-slim` 내려받기 | 시험 전부터 목록에 있던 이미지와 ID가 같아 지우지 않음 |

## 3. 시험

모두 `--network none` 컨테이너에서 CLI로 실행했습니다. 명령이 전부 네트워크 없이 끝났으므로, 이 범위의 분석은 로컬에서 돈다는 README의 설명과 맞습니다. 컴퓨터는 16코어, 메모리 94GB입니다.

| 대상 | 명령 | 입력 | 시간 | 결과 |
| --- | --- | --- | --- | --- |
| 우리 NEXUS 서버 파일(이미지 `nexus-v3`에서 꺼냄, `node_modules` 제외) | `analyze-javascript-application` | 파일 213개, 5,156,011바이트, JavaScript 195개 | 158초 | 전체 근거 200,390,988바이트, 대화에 주는 요약 16,319바이트, 의미 그래프의 모르는 것 54,872건 |
| 같은 근거 | `inspect-analysis-view` | 위 200MB 파일 | 기본 힙에서는 실패, 힙 12GB에서 33~52초 | 한 쪽에 12KB 안팎 |
| 같은 근거, 경로 목록 | `javascript-routes` 뷰 | | 33초 | 후보 2건, 둘 다 테스트 파일. `src`에는 경로 템플릿이 44개 있음(`grep`) |
| 같은 대상 | `audit-release-exposure` | | 2.9초 | 점검 10개 중 `unknown` 7, `not_observed` 2, `not_assessed` 1 |
| MIT 도구 `haydenschmitty/floorplan`의 `skills/floorplan`(커밋 `94f81b46`) | `analyze-javascript-application --semantic-analysis structure-only` | 파일 39개, 2,675,189바이트 | 104초 | 근거 830,105바이트. 노드 117개(그 가운데 모듈 67, 에셋 37, 엔드포인트 8), 간선 166개(그 가운데 `imports` 113, `contains` 40, `calls` 9). 나머지 노드 5개와 간선 4개의 종류는 평가 기록에 없습니다 |
| 우리 음성 MCP 소스 | `analyze-javascript-application` | 파일 11개, 67,286바이트 | 11초 | 근거 15,147,689바이트. 모듈 노드 82개, `imports` 간선 109개 |
| 우리 로컬 시험 화면(헤드리스 Chromium, 루프백) | `inspect-web-page`, `capture-web-screenshot` | 화면 1개 | 0.6초, 0.2초 | DOM 노드 39개(이름과 속성 이름), 접근성 노드 17개, 스크립트 1개, PNG 1440×757. CSS 값 없음 |

첫 실행은 컨테이너에 `ps`가 없어서 실패했습니다. 오류에는 코드(`capability_unavailable`), 원인, 고치는 방법, 그때까지 모은 근거의 위치가 들어 있었습니다. `procps`를 넣은 뒤 통과했습니다.

**시험하지 않은 것.** 네이티브 디컴파일, Electron 앱과 ASAR, 안드로이드, Frida, 에이전트 세션에 MCP 서버를 붙인 사용. 남의 사이트와 앱에는 실행하지 않았습니다.

## 4. 공부용 평가

**무엇을 설명해 주는가.** REA가 직접 설명하지는 않습니다. 대상에서 뽑은 사실을 근거 기록(Evidence)으로 돌려주고, 설명은 에이전트가 합니다. 그래서 설명의 품질은 에이전트와 질문에 달려 있습니다.

**근거와 한계 표시.** 쓸 만합니다. 모든 결과에 아래 항목이 붙습니다.

- 대상의 SHA-256, 결과의 식별자와 부모 결과의 식별자
- `confidence`(예: `derived`, `high`, `medium`)와 `authority`(예: `shipped-artifact`, `static-relationship-inference`)
- `coverage`: 몇 개 중 몇 개를 봤는지, 잘렸는지, 다음 쪽이 있는지
- `limitations`와 `unknowns`: 예) "정적 경로는 실제 실행을 증명하지 않는다", "찾지 못한 것을 없는 것으로 읽지 말 것"

약점은 양입니다. 한계 문장 19개가 결과마다 통째로 반복돼서, 12KB 응답에서 실제 값은 한 줄이었습니다.

**읽을 수 있는 소스에는 맞지 않습니다.** NEXUS의 경로를 물었을 때 REA는 2건을 찾았고, 같은 폴더를 `grep`하면 44건입니다. NEXUS가 자체 라우터 표를 쓰기 때문입니다. REA의 스킬 본문도 소스 저장소 분석에는 REA를 쓰지 말라고 적고 있습니다. MIT 도구의 구조를 이해하는 일은 소스를 직접 읽는 편이 낫습니다.

**디자인 연구에는 쓸 수 없습니다.** 도구 목록 274개의 설명에 computed style, stylesheet, font, contrast라는 말이 한 번도 없고, 실제 실행 결과에도 글자 크기, 색, 여백 값이 없었습니다. 웹 도구가 주는 것은 DOM 구조, 접근성 트리, 스크립트, 네트워크 기록, 캡처와 캡처 사이의 픽셀 차이입니다. 공개 화면의 CSS를 측정하는 일은 `corthex-uxui`의 `page-check.js` 방식이 맞습니다.

**속도.** 작은 대상은 초 단위, 수 MB의 JavaScript는 2~3분입니다. 기본 설정으로 돌린 두 실행에서는 전체 근거가 원본의 39배(NEXUS)와 225배(음성 MCP)로 커져서, 큰 근거를 다시 읽는 데 30초 이상과 큰 힙이 필요했습니다. `--semantic-analysis structure-only`로 돌린 실행(Floorplan의 스킬 폴더)은 근거가 원본의 약 0.31배였습니다.

**비용.** REA 자체는 모델을 부르지 않습니다. REA 코드에서 모델 API 주소, API 키 이름, 원격 측정 라이브러리 이름을 찾지 못했습니다. 드는 것은 에이전트의 토큰입니다.

- 도구 정의 전체(이름, 설명, 입력 스키마. 출력 스키마 71,723바이트는 제외)가 412,392바이트입니다. REA가 쓰는 3바이트당 1토큰으로 어림하면 약 13.7만 토큰입니다. 도구 정의를 필요할 때만 읽는 클라이언트에서는 이보다 적게 듭니다 [추정].
- 결과 하나는 기본 32,768바이트(약 1.1만 토큰)로 제한되고, 넘으면 요약과 다음 조회 방법만 줍니다.
- 설정에서 도구 그룹(tool family)을 고르거나(`--tool-families`) 필요할 때만 불러오게(`--tool-catalog-profile hot-cold`) 할 수 있습니다. 시험하지는 않았습니다.
- 구독 모델로 에이전트 세션에 붙여 쓴 비용은 재지 않았습니다.

**위험**

| 위험 | 내용 |
| --- | --- |
| 전역 설정 | 설치가 사용자 단위로 등록합니다. 여러 봇이 프로필을 함께 쓰는 환경에서는 모든 세션에 도구 274개가 생깁니다 |
| 도구 범위 | 274개 중 42개가 파괴적일 수 있다고 표시돼 있습니다(`destructiveHint`). 기기에 앱을 설치·삭제하거나 프로세스에 붙는 도구가 들어 있습니다 |
| 대상 안의 지시문 | 분석 대상의 문자열이 에이전트에게 지시처럼 읽힐 수 있습니다. REA는 대상에서 온 내용을 표시하고 지시로 따르지 말라고 안내합니다 |
| 법과 약관 | 남의 프로그램을 리버스 엔지니어링하는 일은 약관이나 법으로 막혀 있을 수 있습니다. REA의 DISCLAIMER도 권한 확인을 사용자 책임으로 둡니다 |
| 상용 엔진 | Hopper, IDA, JEB는 각자의 사용권 계약을 따르는 상용 프로그램입니다. REA는 이들의 사용권을 주지 않습니다(REA의 THIRD_PARTY_NOTICES) |
| 변화 속도 | npm에 올라온 뒤 약 다섯 달 동안 37개 버전이 나왔고, 저장소 커밋은 여덟 달 동안 12,779개입니다. 쓸 때는 버전을 고정해야 합니다 |
| 디스크와 메모리 | 근거가 `~/.cache/rea`에 쌓입니다. 5MB 대상 하나에 200MB였습니다 |
| 인기 지표 | 별 수와 내려받기 수가 자연스러운 값인지는 확인하지 못했습니다 |

## 5. CORTHEX 어디에 넣을지

| 단계·스킬 | 넣을 것 | 넣지 않을 것 |
| --- | --- | --- |
| `corthex-study` | 주장마다 출처 종류, 확신도, 본 범위, 한계, 모르는 것을 적는 근거 기록 방식 | REA 실행 자체 |
| 12 QA(`corthex-build`) | 설치·제거 왕복 시험, 배포물 노출 점검, 화면 캡처 비교 | REA MCP 서버 |
| `corthex-uxui` 레퍼런스 측정 | 공개 화면의 글자·여백·색을 읽기 전용으로 측정하는 스크립트(새로 만듦) | REA의 웹 도구 |

핵심 플러그인 `corthex`는 스킬과 표준 라이브러리 Python 스크립트만 담는다는 규칙이 있습니다. Node.js와 225MB 패키지가 필요한 REA는 이 규칙과 맞지 않습니다.

## 6. 활용 아이디어

| # | 무엇을 | 어디에 | 난이도 |
| --- | --- | --- | --- |
| 1 | 레퍼런스 측정: 공개 화면의 글자 크기 단계, 줄 간격, 여백 단위, 색 수, 모서리 반경, 그림자를 읽기 전용으로 집계. 값만 세고 화면의 글, 그림, 코드는 가져오지 않음 | `corthex-uxui` 스크립트(`page-check.js` 옆) | 중 |
| 2 | 근거 기록 칸: 주장마다 출처 종류, 확신도, 본 범위(몇 개 중 몇 개) | `corthex-study` 구조 참고 문서 | 하 |
| 3 | 문서 끝에 "모르는 것" 절을 고정하고, 찾지 못함과 없음을 구분해서 쓰기 | `corthex-study` 작성 참고 문서 | 하 |
| 4 | 설치·제거 왕복 시험: 가짜 홈에서 설치, 차이 기록, 제거, 원본과 바이트 비교 | `corthex-memory`, `corthex-nexus` 테스트와 12 QA | 중 |
| 5 | 외부 도구 도입 전 확인 절차: 저장소·패키지·도메인 교차 확인, 출처 증명, 해시 대조, 수명주기 스크립트 | 공용 `corthex` 참고 문서, 외부 스킬·도구 결정표의 공통 칸 | 중 |
| 6 | 배포물 노출 점검: 소스 맵, 디버그 파일, 자격 증명 표지가 배포물에 들어갔는지 | 12 QA 릴리스 게이트 | 중 |
| 7 | 화면 캡처 두 장의 바뀐 픽셀 비율 계산 | `corthex-uxui` 또는 12 QA | 중~상 |
| 8 | 결과 크기 예산: 큰 결과는 파일로 남기고 요약과 다음 조회 방법만 전달 | `corthex-nexus` 허브, `corthex-memory` 세션 시작 문맥 | 하~중 |
| 9 | 대상에서 온 내용은 자료이지 지시가 아니라는 표시와 문구 | 공용 `corthex` 원칙, `corthex-memory` 회상, `corthex-uxui` 상호작용 점검 | 하 |
| 10 | 버전 비교에서 빠진 자료를 "변화 없음"으로 읽지 않기 | `corthex-build` 릴리스 비교 | 중 |
| 11 | 재구현 검증: 공부한 알고리즘을 다시 만들고 정해 둔 사례로 원본과 대조, 통과를 전체 동등으로 넓히지 않기 | `corthex-study` 실험 참고 문서 | 중 |
| 12 | 오류 출력 규격: 코드, 분류, 다시 시도해도 되는지, 고치는 방법 | `hub.py`와 메모리 스크립트 | 하 |
| 13 | 진단(읽기 전용)과 설정(계획, 승인, 적용, 백업)을 명령으로 나누기 | `corthex-memory` 명령 설계 점검 | 하 |
| 14 | 공개 사례 연구(공룡 게임 속도 규칙 등)를 리버스 엔지니어링 입문 스터디 주제로 | 개인 비공개 플러그인의 스터디 목록 | 하 |

가치가 큰 순서: 1, 2와 3, 4, 5, 6.

## 7. 결정표 한 줄

| 도구 | 결정 | 이유(라이선스 근거 포함) | 넣을 곳 | 가치 | 비용 | 위험 |
| --- | --- | --- | --- | --- | --- | --- |
| REA (`morluto/rea`, `rea-agents` 7.0.0) | (c) 아이디어만 다시 만들기 | MIT라서 쓰기, 고치기, 다시 배포하기 모두 허용됩니다(고지 유지 조건). 라이선스는 걸림돌이 아닙니다. 넣지 않는 이유는 적합성입니다: 스킬만 담는 핵심 플러그인 규칙과 맞지 않고, 설치가 전역 설정을 바꾸고, 시험한 대상에서 얻은 것이 적었습니다. 포크는 커밋 12,779개를 따라갈 이유가 없어 하지 않습니다 | 아이디어는 공용 `corthex`(`corthex-study`, `corthex-build`, `corthex-uxui`). REA를 직접 돌리는 방법은 필요해지면 개인 비공개 플러그인 | 아이디어 중, 직접 사용 하 | 아이디어마다 반나절 안팎 [추정] | 아이디어만 쓰면 하, 전역 설치하면 중 |

**반대 의견.** REA의 강점인 소스 없는 네이티브 바이너리와 Electron 앱은 시험하지 않았습니다. 공부 목표가 바이너리 리버스 엔지니어링 자체라면, 오픈소스 엔진인 Ghidra(Apache-2.0, REA의 THIRD_PARTY_NOTICES 기준)와 함께 컨테이너 안에서 버전을 고정해 직접 쓰는 (a)가 개인 용도로는 맞을 수 있습니다. 그때도 CORTHEX 플러그인의 의존성으로 넣지는 않습니다.

## 모르는 것

- 별을 누른 계정이 실제 사용자인지
- 네이티브 디컴파일 결과의 품질과 속도
- 에이전트 세션에 붙였을 때의 토큰 사용량과 설명 품질
- 이름이 비슷한 저장소 각각의 성격
- 도구 그룹 선택과 `hot-cold` 설정이 실제로 줄이는 토큰 양
