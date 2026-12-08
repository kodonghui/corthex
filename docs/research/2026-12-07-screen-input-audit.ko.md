# 감사: 목업과 프론트엔드 개발은 앞 단계 산출물을 읽는가?

[English](2026-12-07-screen-input-audit.md)

2026-12-07 00:56 요청: CORTHEX가 앞 단계 작업을 읽고 프론트엔드를 만드는지도 확인한다.

## 결론

**단계별 입력을 읽도록 지시하지만, 입력 목록이 불완전하다.** 09 목업은 앞 단계 01~08 중 08만 명시한다. 11 개발은 04·05·06·08 네 단계와 WBS를 명시한다. 기능별 사이클, 기존 화면 개편, QA에는 이를 보완하는 규칙이 있다. 그러나 일반적인 프로젝트 단위 사이클에서 새로운 화면을 만드는 에이전트가 관련 산출물 전체를 읽고 대조하도록 보장하지는 않는다. 특히 11 개발의 입력 목록에는 09에서 승인한 목업과 확정한 디자인 토큰이 없다.

감사 기준은 `main` 커밋 `cb9b1d15a2f804a8b44f3120e09f6e43009a6d1d`이다(조사 시 로컬 HEAD와 원격 main 일치). 코어 버전은 0.18.0이다. 스킬 지시문, 템플릿, 스크립트와 테스트를 정적으로 검토했다. 에이전트의 실제 준수율을 측정하거나 특정 제품의 화면 또는 별도 NEXUS 제품 저장소를 감사한 것은 아니다. 이 저장소의 MEMORY 파트는 `.corthex/project.json`에서 07~09를 명시적으로 생략한다. 따라서 MEMORY의 화면 부재가 아니라 범용 스킬의 계약을 지적한다. 이번 작업에서는 구현과 단계 계약을 수정하지 않는다.

### 근거를 읽는 방법

스킬 이름으로 시작하는 파일 경로(예: `corthex-screen/references/09-mockup.md:5`)의 기준 디렉터리는 `plugins/corthex/skills/`이다. 파일명만 적힌 문서는 해당 스킬의 `references/` 아래에 있다. 01은 `corthex-discover`, 02~04는 `corthex-define`, 05~06은 `corthex-contract`, 07~09 및 `design-tools.md`는 `corthex-screen`, 10~12 및 `interaction-walk.md`는 `corthex-build`, `feature-cycle.md`/`changes.md`는 `corthex`이다. 그 밖의 경로는 저장소 루트 기준이다. 줄 번호는 모두 감사 기준 커밋의 번호다.

- **명시:** 해당 단계의 Inputs 슬롯에 있어 읽기 의무가 적용된다.
- **부분:** 다른 규칙에서 일부 사용을 요구하거나 기능별 사이클, 개편, QA 등에 한정하여 읽는다. 해당 단계의 명시적 입력과 같지는 않다.
- **간접:** 다른 산출물을 경유해 정보가 전달되지만 이 단계에서 원본을 읽으라는 지시는 없다.

공통 절차는 “Read the inputs in the stage contract, with their trace IDs”라고 하고 누락된 입력이 있으면 진행 여부를 묻는다(`corthex-screen/SKILL.md:22–23`, `corthex-build/SKILL.md:22–23`). 두 스킬의 12행은 현재 단계의 절차 참조 문서만 읽으라고 한다. 절차 문서 로딩을 제한하는 것은 합리적이지만, 그러려면 현재 단계 Inputs에 읽어야 할 제품 문서가 지정되어 있어야 한다. 진입 스킬은 각 스킬로 안내하고, 중간 시작이나 단계 생략을 허용하되 누락된 입력을 명시하게 한다(`corthex/SKILL.md:62–78`). 공통 계약에서 Inputs는 실제로 읽는 앞 단계 출력과 추적 ID다(`corthex/references/stage-contract.md:3–12,37–44`).

기능별 사이클은 더 강하다. 03~13에서 해당 기능 입력과 공유 소스 전체를 읽는다. ERD·API·사이트맵·토큰과 공통 프레임은 공유 소스다(`corthex/references/feature-cycle.md:41–48`). 승인된 기능의 변경은 모든 단계의 승인 항목을 읽고 변경안 또는 변경 없음의 근거를 남긴다(`corthex/references/changes.md:18–26,28`). 공통 체크포인트는 누락된 기존 승인 항목을 열거하게 한다(화면·개발 스킬 모두 27행, `changes.md:41–47`). 중요한 보호 장치이지만, 일반적인 목업·개발 착수 전 여덟 종류의 입력을 대조한다는 근거는 아니다. 프로젝트 설정은 이미 소스/저장소 별칭, 단계 생략, 사람의 도구와 소스 중 무엇이 기준인지를 지원한다(`corthex/references/project.md:21,25–42,72–73`, 같은 폴더의 `stage-contract.md:64–69,97–103`). 기본 경로를 하드코딩하지 않고 이 설정을 사용한다.

## 09 · 목업

| 앞 단계 산출물 | 입력으로 읽으라고 하는가? 근거 | 현재 확인·대조하는 내용 | 누락과 개선안 |
| --- | --- | --- | --- |
| 01 도메인 설계 (CTX, TERM) | **간접/부분 규칙.** 제품 문서 입력에는 08만 있다(`corthex-screen/references/09-mockup.md:5,24`). 이후 모든 단계에 용어집 사용 의무가 있다(`corthex-discover/SKILL.md:36`). 사이트맵에 컨텍스트·용어가 연결된다(`07-sitemap.md:18`). | 원칙상 표준 용어 사용, 사이트맵의 컨텍스트·용어 연결. | 용어집의 정의·Avoid·Code name, 도메인 역할, 애그리게이트 규칙, 컨텍스트 간 구분의 직접 읽기 및 화면 라벨·액션 검사가 없다. S1. |
| 02 PRD (REQ) | **부분.** UX/UI 스킬은 요구사항·흐름·화면 정의에서 무엇을 만들지 정하라고 한다(`corthex-uxui/SKILL.md:30–34`, `corthex-screen/SKILL.md:37`에서 사용 지시). `09-mockup.md:5`에는 없다. | 디자인 레퍼런스에 있는 기능·화면·문구를 임의로 추가하지 않음, 제품 문구와 데이터, 기존 승인 항목 누락 확인. | 화면별 REQ 커버리지, 활성/보류 범위, 기기·너비·접근성 등 비기능 요구사항의 직접 추출과 대조가 없다. S2. |
| 03 사용자 흐름 (FL) | **부분.** 위 UX/UI 지시. `08-screen-states.md:59,112`는 흐름으로 목적을 작성하고 `07-sitemap.md:14–17`은 SCR ID를 흐름에 추가한다. | 클릭 가능한 목업, 08에 정의한 인터랙션 구현(`09-mockup.md:18,24,30`). | 각 정상/실패 전이, 진입·뒤로 가기·종료 및 역할을 원본 FL과 직접 대조하지 않는다. 개별 화면은 클릭 가능해도 흐름은 불완전할 수 있다. S2. |
| 04 기능 명세 (SPEC) | **간접.** 08의 입력(`08-screen-states.md:5`), 액션과 실패 결과(61–62,89행). 09 Inputs에는 없다. | 행동과 실패 결과를 08에서 목업으로 전달. 09에서 인터랙션 검사. | SPEC 전제조건·인수 기준·필수 입력·비즈니스 규칙·예외의 목업 충족 여부를 직접 비교하지 않는다. 08에서 빠지면 그대로 누락될 수 있다. S3. |
| 05 ERD (TBL) | **부분, 기능별 사이클 한정.** `feature-cycle.md:43–48`. 그 외 명시적 읽기 지시 없음. `09-mockup.md:19`는 프로젝트 문서에서 가장 긴 실제 값과 현실적 행 수를 가져오라고 하나 스키마를 지정하지 않는다. | 표본 데이터 길이·수량, 토큰·표시 검사, 앞 단계 06의 필드 제한. | 컬럼 길이·범위·널 허용·열거값·관계에 맞춘 안전한 테스트 데이터 및 저장 전용 데이터와 클라이언트 공개 필드의 구분이 없다. S3. |
| 06 API (API) | **부분, 기능별 사이클 한정/08 경유.** `feature-cycle.md:43–48`, `08-screen-states.md:25–40,87–88`, `corthex-contract/references/06-api.md:16,19,43`. | 08에서 응답→상태와 오류 메시지를 정하고 API에 응답 예시가 있음. 09의 1번 절차가 상태를 다룸. | 실제 요청/응답 필드, 필수·선택·널 허용, 유효성 제한, 오류 코드·메시지, 이름 있는 응답 예시를 직접 검토하지 않으며 목업에서 각각 재현할 의무도 없다. S3. |
| 07 사이트맵 (SCR) | **부분.** 기능별 사이클 공유 소스. `corthex-uxui/references/interaction.md:55–60,68`에서 사이트맵으로 라우트 목록을 정한다. `corthex-screen/references/07-sitemap.md:19–21,29–30`에 상태·공통 프레임·별도 주소와 구현 후 라우터 대조가 있다. 09 Inputs에는 없다. | 계획에 넣은 라우트의 공통 프레임과 양쪽 너비·상태의 인터랙션. | 생성 전 활성 화면, 별도 주소, 접근 규칙, 공통 프레임 예외, 제거된 라우트의 완전한 목록 작성과 라우트별 확정 목업 커버리지 검사가 없다. S4. |
| 08 화면 상태 (SCR#state) | **명시.** `09-mockup.md:5,24`, `08-screen-states.md:6,85–104`. | 모든 상태, 영역, 인터랙션. 후보의 상태와 너비(09의 16–19행), 실제 구현과 동일한 인터랙션 계획(30행), 확정 목업 링크를 화면 정의에 추가(28행). | 가장 강한 연계지만, 상태별 완전성(해당 없음 포함), 구체적 필드·액션 추적과 검토 가능한 커버리지 표가 없다. 계획에서 빠진 시나리오는 은폐될 수 있다. S4~S5. |

## 11 · 개발 (프론트엔드)

| 앞 단계 산출물 | 입력으로 읽으라고 하는가? 근거 | 현재 확인·대조하는 내용 | 누락과 개선안 |
| --- | --- | --- | --- |
| 01 도메인 설계 (CTX, TERM) | **간접/부분 규칙.** `corthex-build/references/11-development.md:5`에는 없음. 모든 이후 단계의 용어집 의무(`corthex-discover/SKILL.md:36`), SPEC·TBL 입력. | SPEC·API·TBL에 반영된 도메인 규칙과 이름. | 컨텍스트 경계·용어집/Avoid·UI 문구·컴포넌트/모델 이름·허용하지 않는 도메인 전이의 직접 대조가 없다. D1. |
| 02 PRD (REQ) | **간접/부분.** 11 Inputs에 없음. 인수 기준 테스트(`11-development.md:20,26,43`), 위 UX/UI 목적 지시. QA는 비기능 REQ를 명시한다(`corthex-build/references/12-qa.md:5,114`). | 변경한 SPEC의 인수 기준 테스트, 변경 절차는 승인 REQ를 보호함. | 프론트엔드 착수 전 REQ 범위·우선순위·기능 상태·비기능/브라우저/접근성 요구사항을 직접 읽어 테스트한다는 지시가 없다. 이 항목들은 SPEC 밖에 있을 수 있다. D1. |
| 03 사용자 흐름 (FL) | **부분, 특히 개편/QA.** 11 Inputs에는 없다. `11-development.md:19`에서 기존 화면 개편 시 `interaction-walk.md:7–8,15–28` 사용을 지시한다. 테스터에게 사용자 흐름의 작업을 주고 QA도 흐름을 읽는다(`12-qa.md:5,14,105`). | 유지 기능의 E2E 테스트, QA의 흐름 전이 테스트. | 신규 화면에 대한 FL 직접 읽기와 정상/실패 내비게이션·역할·진입/종료·링크의 E2E 검사가 명시되지 않는다. D1. |
| 04 기능 명세 (SPEC) | **명시.** `11-development.md:5,16,20,26`. | 계약 기반 구현, 변경한 인수 기준 테스트, 승인 범위 변경 시 기능 변경 절차, PR의 TASK/SPEC. | 각 UI 액션·전제조건·예외를 SPEC에 연결, 거절된 액션과 데이터 불변을 검증하고 포괄적 테스트 통과 대신 커버리지 증거를 남겨야 한다. D2. |
| 05 ERD (TBL) | **명시.** `11-development.md:5,16`. 06은 API 필드 제한을 컬럼과 맞춘다(`corthex-contract/references/06-api.md:16,81`). | 스키마 변경 전 05 수정, API 제약의 출처. | 프론트엔드 6번 절차에 API를 경유하는 필드 타입·범위·널/빈 값·길이·정밀도·관계·기본값의 구체적 대조가 없다. 저장 전용 데이터를 화면에 표시하거나 SQL을 클라이언트 인터페이스로 삼지 않는다. D2. |
| 06 API (API) | **명시.** `11-development.md:5,17,19,27–29,32`, `06-api.md:21,47–53`. | 모의 서버부터 실제 서버로 전환, 응답 스키마/오류 구조/코드, 변경한 API의 모든 응답 테스트, 제공(provided)/수용(accepted) 구분, 응답→상태. | 클라이언트 요청/응답 스키마와 제한 검사, 각 응답 및 관련 이름 있는 예시의 클라이언트 상태 검증, 유효성·오류 메시지, 모의/실제 서버 트래픽 대조를 명시해야 한다. 서버 테스트 통과만으로 충분하지 않다. D2. |
| 07 사이트맵 (SCR) | **부분.** 11 Inputs에는 없음. 기능별 사이클 공유 소스, 개편 시 `interaction-walk.md:3,15,19–28` 사용. `07-sitemap.md:30`은 구현 후 라우터 대조를 지시한다. | 인터랙션 계획의 라우트·공통 프레임, 라우터 목록 대조, 기존 주소 및 인터랙션 확인. | 신규 화면 PR에서도 사이트맵 읽기 및 활성/제거, 별도 URL, 접근 규칙, 공통 프레임, 라우터 커버리지를 명시해야 한다. QA까지 미루거나 개편에만 한정하지 않는다. D3. |
| 08 화면 상태 (SCR#state) | **명시.** `11-development.md:5,19,32`, `08-screen-states.md:5–6,25–40,85–95`. | 응답에 따른 표시, 영역의 인터랙션, 개편 시 기존 동작 유지. | 각 상태·매핑된 응답·영역의 커버리지를 캡처/테스트로 남기고, 승인된 09의 계획을 그대로 실행해 실제 너비와 라벨을 확인하는 지시가 없다. D3~D4. |

### 프론트엔드에 필요한 두 가지 추가 인수인계

| 산출물 | 기존 규칙 | 누락 |
| --- | --- | --- |
| 09 확정 목업과 디자인 토큰 | `09-mockup.md:6,8–9,28,30–31`: 확정 목업을 화면 정의에 링크, 개발 전 토큰 확정, 실제 구현에서 동일 계획 사용 의도. `06-api.md:21`은 프론트엔드는 백엔드 코드가 아니라 API 계약·화면 정의·**디자인 토큰**을 기준으로 하라고 명시한다. `corthex-uxui/SKILL.md:14`는 제품의 토큰/정의를 우선한다. | **11의 Inputs와 Steps/Checks에는 없다**(`11-development.md:5,19–34`). 후보/캡처가 아닌 승인된 인터랙티브 목업을 열고 확정 테마 토큰을 불러와 렌더·컴포넌트 배치·문구·공통 프레임을 대조하라는 지시가 없다. D4. |
| 10 WBS (TASK) | `10-wbs.md:5,8,14–23,28–30`: SPEC 단위 작업, 관련 API·화면·의존성·검증 가능한 완료 조건. 11은 TASK를 읽는다. NEXUS 대상 프로젝트의 개발 착수 전 계획 체크포인트(`corthex/references/nexus-work.md:145–151`). | 10도 승인된 09와 07을 명시적 입력으로 읽지 않는다. 예시는 백엔드 전용이다. 프론트엔드 작업에서 라우트/상태/승인된 디자인 연결, 렌더 검사, 소스 버전, 모의 API와의 협업 조건이 빠질 수 있다. D5. |

## 실제 검사가 보장하는 범위

| 검사 수단 | 근거 | 한계 |
| --- | --- | --- |
| 앞 단계 출력 템플릿 | `01-domain.md:207–212` (Term, Definition, Context, Code name, Avoid), `02-prd.md:48–75` (우선순위, 타입, 범위, 상태), `03-user-flow.md:12–23,33–45` (분기, REQ), `04-functional-spec.md:12–43,65–70` (전제조건, 예외, 인수 기준), `05-erd.md:14–26`, `06-api.md:14–21,39–51`, `07-sitemap.md:50–70`, `08-screen-states.md:107–134`. 각각 `corthex-{discover,define,contract,screen}/references/`에 있다. | 08 예시는 주문 품목·합계·상태를 API ID 하나에 연결하고 스키마 속성 경로는 없다. loading/error/permission만 예시로 제시하며 normal/empty/stale의 행이나 해당 없음 사유는 없다. 09가 요구하는 목업 링크도 08 템플릿에 없다. 09 템플릿은 토큰 JSON뿐이고 11 템플릿은 제공했으나 수용되지 않은 백엔드 PR 예시다. 화면 입력·커버리지 증거 양식이 없다. |
| 토큰·페이지 렌더 | `corthex-screen/scripts/tokens.py:619–658`은 색상 리터럴의 토큰 값 일치 검사. `corthex-uxui/scripts/page-check.js:1–17,412–487`은 글자·대비·필드 라벨·클릭 영역 측정. `corthex-uxui/references/checklist.md:9–47`은 렌더·인터랙션 검사. | 색상 값의 일치는 올바른 토큰 *이름* 사용이나 승인 디자인과의 일치를 보장하지 않는다. 읽기 쉬운 라벨도 도메인 용어·필드·요구사항·권한의 정확성을 보장하지 않는다. |
| 인터랙션·QA | `corthex-uxui/scripts/interaction-check.py:1339–1347,1350–1403,1511–1532`는 주어진 계획의 형태, 시나리오, 공통 프레임 검사. 도달하지 않은 곳은 측정 대상이 아님을 명시한다. `corthex-build/references/interaction-walk.md:15–28` 및 `12-qa.md:14–26,105–114`는 더 넓은 커버리지와 이후 테스트를 요구한다. | 스크립트가 앞 단계 소스 전체를 읽어서 계획의 완전성을 강제하지 않는다. 한 시나리오 통과·공통 프레임 일치·모의 응답 수신만으로 비즈니스 흐름 전체를 검증하지 못한다. 12의 보호 장치가 09·11의 착수 전 읽기 의무를 증명하지는 않는다. |
| 허브 | `plugins/corthex-nexus/skills/corthex-hub/references/reading.md:7–8,18–20,49–71,98–111`, `plugins/corthex-nexus/skills/corthex-hub/scripts/hub.py:49–51`. | 링크·존재 검사로 구조를 검증하나 의미는 검증하지 않는다. 09·11은 추적 ID 읽기 대상이 **아니다**. 0.3 스냅샷의 목업 HTML 전송은 경로·존재·크기 등만 검사하며 앞 단계와 내용 일치를 비교하지 않는다. 스냅샷의 성공은 읽기나 구현 커버리지의 증거가 아니다. |
| 플러그인 회귀 테스트 | `tests/test_stages.py:80–100,309–335,863–885`는 슬롯 존재, 공통 절차, 응답→상태, provided/accepted 구분, 리졸버 예시 검사. `tests/test_feature_cycle.py:67–95`는 공유 소스 지시 검사. `tests/test_hub.py:237–256,650–665`는 화면 정의와 09/11 미스캔 확인. `tests/test_uxui.py:514–517`은 가상 페이지의 공통 프레임 차이 검사. | 기존 규칙과 스크립트를 보호하지만 신규 목업/프론트엔드 작업마다 01~08 검토를 강제하지 않고, 생성된 UI가 승인된 비즈니스 산출물에 부합하는지를 테스트하지도 않는다. |

## 개선 초안 문장 및 검사 (미구현)

다음 PR에서 스킬에 직접 넣을 수 있도록 영어 문장으로 제시한다. 여섯 슬롯과 기존 ID 유형은 유지한다. 각 안은 지정 절에 추가하거나 교체하는 문장이지 제품 범위 변경의 승인이 아니다. 기존 동기화·기능별 사이클·승인 철회·개별 변경 승인 규칙도 유지한다.

### P0 · 공통 입력 증거 (I)

`corthex/references/stage-contract.md`의 여섯 슬롯 정의(12행) 뒤 추가:

> Read the actual earlier sources named in Inputs, not just their IDs, screenshots, summaries or a generated UI. Resolve each source through the project's stage settings, including the correct part, feature, repository alias, and source-of-truth direction. Record the file and section or item ID and the commit or dated export read, against the last applicable passed checkpoint. Distinguish skipped or inapplicable inputs with a reason from missing, stale, unapproved or contradictory ones; name the latter before relying on them, and ask whether to proceed without the affected input. Never invent a missing contract or silently change an approved item.

`corthex/SKILL.md`의 §4(78행)에 “For a stage, follow the input-evidence rule in the stage contract before generating its output.” 추가. 화면/개발 스킬 공통 절차(23행)에 “Record the input evidence before writing outputs, and refresh it when an input changes.” 추가. 단, `tests/test_stages.py:95–100`은 모든 단계 스킬의 공통 절차가 동일할 것을 요구하므로 짧은 문장을 모든 공통 절차에 적용하거나 공통 계약에만 넣고 참조한다. 일부 스킬만 바꾸지 않는다. “read only the file for the stage at hand”는 절차 참조 문서를 제한하는 것이지 제품의 앞 단계 소스를 제한하지 않는다는 점을 명시한다.

개별 화면마다 관계없는 기능의 문서 전체까지 로딩하도록 강제하지 않는다. 관련 파트/기능의 여덟 종류 산출물과 적용 항목을 읽고, 기능별 사이클이 요구하는 공유 소스는 전체를 읽는다. 중간 시작 또는 생략 단계의 기존 예외를 유지한다. 누락을 감수하고 진행하라는 허락은 누락된 산출물의 승인이나 커버리지 통과가 아니다.

### P0 · 09 단계 (S1~S5)

`corthex-screen/references/09-mockup.md`의 **Inputs**(5행)를 기존 브랜드·레퍼런스·토큰 입력을 유지하며 교체:

> The domain design and glossary (CTX, TERM), requirements (REQ), user flows (FL), functional spec (SPEC), schema (TBL), API contract (API), sitemap (SCR) and screen definitions (SCR states) for the work; brand assets, references the user likes, and the default token base.

**Steps**의 기존 1번·후보 생성 전에 다음 내용을 보강한다.

- **S1 (01).** “Read the context and glossary rows the screen and its data represent. Use the approved terms for visible copy and code names for models; compare the UI's actions, roles and distinctions between contexts with their domain rules. Respect the Avoid column.”
- **S2 (02~03).** “For each active screen, trace its purpose, roles and main and failure transitions to the active REQ and FL items. Write the screen coverage for each transition, including entry, back and exit; record out-of-scope or deferred items with their reason. Use the PRD's approved device, width and accessibility constraints, not the visual reference's.”
- **S3 (04~06).** “For each visible field and action, read its SPEC precondition, rule, exception and acceptance criterion, the API operation's request/response property paths, examples, constraints, security and error codes, and the relevant TBL columns and aggregate rules. Make synthetic examples shaped like permitted client data, with normal, longest, boundary, null/empty and realistic maximum or representative row counts as the contracts allow. Never expose storage-only fields or actual personal data. Map each applicable API response and named example to the state the mockup shows; report discrepancies and fix the owning source by the existing change procedure before treating them as approved.”
- **S4 (07~08).** “Start the mockup and interaction plan from the sitemap's active SCR IDs, paths, alternate addresses, roles and shared shell, including documented exceptions. Read every relevant screen definition's data, actions, all applicable states, response mapping, regions, widths and allowed presses. Give each a working scene or a reason it does not apply; verify that no removed route is revived. Read the screen definitions as in the current step 1, rather than inferring them from screenshots.”

**S5**를 **Checks**(33~39행)에 추가하고 **Output template**(토큰 JSON 뒤, 98행)을 보강한다.

> Each candidate in scope and the chosen mockup have coverage rows from the approved REQ, FL, SPEC, API response and SCR state, with glossary and displayed-field constraints resolved through CTX, TERM and TBL. Compare the rows against the input inventory, not just what the mockup contains. A missing field, action, transition, response or active route cannot be reported as passed; a not-applicable row cites its source and reason. Keep the chosen mockup's pressable link, frozen token resolver/modes, input revisions, and the plan and review evidence that stage 11 can reuse.

`corthex-screen/references/design-tools.md`(Figma 11~14행, Claude Design 20행)에 추가: “Give the design tool the approved input/coverage brief and contract-shaped synthetic examples, as well as the screen definitions and tokens. Before handing it over, compare the result with that brief; a screenshot or an export alone is not the approved interaction.” `08-screen-states.md`의 **Output template**(114~126행과 133행 뒤)에 데이터/액션별 API 속성 경로 및 SPEC, 여섯 상태 또는 명시적 해당 없음 사유, 09에서 채우는 선택적 확정 목업 링크 예시를 추가한다. 07 Inputs에 01 CTX/TERM(용어 연결 절차에 이미 필요), 08 Inputs에 FL(화면 목적 작성에 이미 필요)을 추가해 앞 단계 자체의 입력 목록을 절차와 일치시킨다. 이런 보조 개선이 09의 01~08 읽기를 대체하지는 않는다.

### P0 · 11 단계 (D1~D5)

`corthex-build/references/11-development.md`의 **Inputs**(5행) 교체:

> Tasks (TASK), the functional spec (SPEC), API contract (API), schema (TBL), and, for front-end work, the domain design and glossary (CTX, TERM), requirements (REQ), flows (FL), sitemap (SCR), screen definitions with their states, the chosen mockups linked from those definitions and frozen design tokens and resolver (stage 09), with the input and coverage evidence. Read the applicable earlier sources before implementation.

**Steps**의 6번(19행)을 확장한다. 모의 서버 먼저, 실제 서버 나중이라는 순서와 기존 개편 요구를 유지한다.

- **D1 (01~03).** “Before coding, read the relevant domain/glossary terms, requirements (their scope, priority and feature status) and flow steps for the TASK; map component/model names, UI copy, roles, required browser/device/accessibility constraints and main/failure transitions to the approved active items. Pin end-to-end assertions for each touched transition, including new screens.”
- **D2 (04~06).** “For each touched action and field, compare SPEC preconditions, exceptions and acceptance criteria with API request and response schemas, examples, limits and error codes and the corresponding TBL constraints where applicable: type, length, range, precision, nullability, enum, relation and default. Do not depend on columns the API does not expose or accept an undocumented response. Assert the client state and safe message for every applicable operation response and relevant named example on the mock server; verify the client against the real development or staging server, including the contract-shaped traffic, rather than counting server tests alone. Check that denied actions have the specified outcome and no prohibited data effects.”
- **D3 (07~08).** “Compare the sitemap's active routes and alternate addresses with the router, access rules and shared shell (including documented exceptions); cover every touched active route and all applicable states, actions and region behaviours in the screen definitions. Open every active sitemap route and alternate address to compare its shell and check that removed routes do not return as active routes. Record the routes and states not run, with reasons. Preserve and rerun kept behaviour tests on rework.”
- **D4 (09).** “Open the chosen interactive mockup from its approved link/export, read the frozen design tokens and resolver/modes, and use the shared frame and approved components in the implementation. If it is unavailable or not approved, do not substitute a candidate or capture as approved. Run the interaction plan from stage 09 on the built screen, adapting only selectors and addresses where needed and keeping expectations. Compare layout, real copy, data, responsive widths, states and token names/values with the chosen design; use corthex-uxui's page and interaction checks and token check, plus a fresh hand walk. Report differences and what was not measured; changes to approved work go through the owning stage first.”

**Checks**(24~34행)에 추가: “A front-end PR records the actual input versions, coverage for each touched TASK/SPEC/REQ/FL and API response/SCR state and sitemap route, and the approved 09 artifact and resolver used. Every applicable row has evidence on the PR commit or a named not-run/blocked reason; mock-only and real-server agreement are separate. Report any design/contract deviation, not a pass inferred from a screenshot or server-only test.” **Output template**(36~46행)에 기존 백엔드 예시와 함께 아래 증거 양식을 활용한 프론트엔드 예시를 추가한다. 화면이 없는 11 작업의 추가 프론트엔드 입력에는 해당 없음 사유를 남긴다.

**D5 (10):** `10-wbs.md`의 **Inputs**(5행)에 “the sitemap and approved mockup/tokens for screen tasks” 추가. **Steps**(2번 이후)에 “Every screen task names its REQ/FL/SPEC, touched SCR routes/states and API responses, approved 09 link/token revision, any shared-source dependency, and testable behaviour/visual acceptance conditions.” 추가. **Checks**, **Output template**에 기존 TASK ID와 컬럼을 유지한 프론트엔드 행을 추가하여 From/Touches에 연결을, Done when에 증거를 명시한다. 첫 작업 전 계획 체크포인트를 유지하되, 모의 서버로 개발하는 작업은 백엔드 구현을 기다리지 않아도 되며 계약 승인은 필요하다는 점을 명시한다.

### 증거 양식과 회귀 방지

09 검토 기록·11 프론트엔드 PR에 짧은 증거 표를 추가한다. 새 추적 ID 접두사나 단계 슬롯을 만들 필요는 없다. 다음은 예시이며 실제 발견 사항이 아니다.

| 사용한 소스 | 버전/체크포인트 | 대조한 항목 및 기대 결과 | 증거/결과 |
| --- | --- | --- | --- |
| 용어집, API 계약, 화면 정의 | 커밋 X | 주문 상태(TERM-001, API-002#200, SCR-002#normal): 승인된 라벨과 열거값 | 시나리오 링크/테스트 또는 미실행 사유 |
| 사이트맵, 흐름, 명세 | 커밋 X | 주문 상세 라우트(SCR-002, FL-002, SPEC-005): 로그인 역할, 미결제 상태에서만 취소 가능 | 성공·거절 시나리오/테스트 |
| 확정 디자인, 리졸버 | 승인된 내보내기 Y 및 커밋 X | 확정된 09와 동일한 공통 프레임·모드·너비 | 렌더 비교, 토큰·인터랙션 검사 보고서 |

- 각 산출물 종류를 기록하고 어떤 화면에서 사용하지 않는 종류는 사유를 남긴다. 추적 ID를 만들어 내지 않는다. 프로젝트의 실제 ID 유형/접두사, 파트와 기능을 유지한다. 커버리지 행은 새 ID 정의가 아니라 비교 결과다.
- 원본에서 기대 집합(활성 라우트, 관련 FL 전이, SPEC 조건·액션, 클라이언트 공개 속성 경로, API 응답/화면 상태 쌍)을 먼저 도출하고 기대 집합에서 빠진 항목과 근거 없이 추가된 항목을 비교한다. 입력 위치와 대조 증거를 남겨 독립적으로 검토한다. 제공된 시나리오만 통과하는 것으로 충분하지 않다. 기존 스크립트 및 프로젝트 테스트가 측정할 수 있는 것은 재사용하고 의미·용어·범위는 직접 검토한다. 반복 누락을 프로젝트 테스트로 방지할 수 없다면 명시적 입력 목록을 받는 소규모 읽기 전용 증거/커버리지 검사기를 고려한다. 새 훅, 서비스 또는 네트워크 요청은 추가하지 않는다.
- `tests/test_stages.py`에 09의 여덟 입력, 11 프론트엔드의 여덟 입력과 승인 09·TASK, Steps의 대조, Checks/템플릿의 증거 요구에 대한 회귀 테스트를 추가한다. 기존 여섯 슬롯·공통 절차·기능별 사이클·리졸버 테스트를 유지한다. 필수 필드/응답/라우트가 빠진 가상 화면과 승인된 토큰/목업 버전이 오래된 가상 화면을 대상으로 렌더·시나리오 검사가 통과하더라도 커버리지 검사/보고에서 미완료임을 증명한다. 화면 생략/백엔드 전용, 사용자 정의 접두사, 파트/기능 사례도 추가한다. 실제 의미의 검증은 문장에 키워드가 있는지 검색하는 테스트가 아니라 제품 픽스처 또는 사람의 검토가 필요하다.
- 기존 허브의 읽기 범위를 유지하고 보고서의 ID 언급을 새로운 정의로 처리하지 않는다. 초기에 증거를 검토 기록/PR에 넣으면 ID, 단계 슬롯 또는 스냅샷 스키마를 바꿀 필요가 없다. 구현이 단계 계약을 변경한다면 저장소 규칙에 따라 단계 참조 문서, 공통 계약(ID/슬롯 변경 시), 허브 단계 테이블과 테스트를 맞추고 `tests/test_hub.py`가 기존 템플릿을 읽을 수 있게 유지한다. 이 감사에서는 NEXUS 스냅샷·페이지 형식을 바꾸지 않는다.

## 권고

우선 09의 명시적 입력, 입력 증거, 커버리지 검사와 디자인 도구 인수인계, 회귀 테스트를 개선하고 다음으로 09→10→11 연결을 보강하여 프론트엔드 전체 연계를 다시 점검한다. 12의 독립 QA는 두 번째 방어 수단으로 유지한다. 목적은 절차 문서를 더 많이 읽히는 것이 아니라 **어느 승인된 제품 문서를 읽었으며, 그 문서가 생성된 프론트엔드의 어느 부분을 제약하고, 어떤 제약을 실제로 검증했는지** 보여줄 수 있게 하는 것이다.
