# 외부 스킬·도구 통합 결정표와 계획

[English](external-skills-plan.md)

밖에서 모은 스킬과 도구 33개를 CORTHEX에 어떻게 들일지 정한 표와, 그 결정에서 나온 PR 계획이에요. 조사 기록이고 코드는 바꾸지 않았어요.

- **확인한 날:** 2026-12-06 (UTC, 한국 시간으로 2026-12-07 새벽). 라이선스는 저장소마다 LICENSE 파일을 GitHub API로 읽어서 확인했고, 표에 확인한 커밋을 적었어요.
- **결정 권한:** 도구별 결정은 사용자가 이 조사에 맡겼어요(조율 세션이 전한 지시, 한국 시간 2026-12-07 01:49). 그래서 결정 칸은 추천이 아니라 결정이에요. 측정이나 다른 조사를 기다리는 행은 그렇게 적었어요.
- **하지 않은 것:** 어떤 후보도 설치하거나 실행하지 않았어요. 유료 가입도 하지 않았어요. 이 문서로 PR을 열지 않았어요.
- **표기:** [추정]이 없는 문장은 원문이나 명령 출력에서 확인한 것이에요. 법 조항의 풀이는 [해석]으로 표시했고 법률 자문이 아니에요.

## 1. 결론

- **포크해서 합치기(b)는 하나도 없어요.** 핵심 플러그인은 스킬 문서와 Python 표준 라이브러리 스크립트만 담기 때문에 Node로 만든 도구를 합칠 수 없어요. 포크는 원본을 계속 따라가야 하는 비용도 만들어요. 후보들에서 필요한 것은 규칙과 절차였고, 그것은 우리 문장으로 다시 쓰면 돼요.
- **그대로 의존(a):** Hallmark의 검사 도구(고정 커밋, 보조 검사), Stageshow, Astryx와 Montage(제품의 npm 의존), HyperFrames, Remotion(회사 규모 조건), agent-device, mobile-agent-testers, mobile-mcp(측정 뒤), agent-desktop(이미 반영), OpenMontage(따로 설치하는 도구로만).
- **우리 것으로 다시 만들기(c):** grill-me의 질문 방법, Emil Kowalski 스킬의 네 가지, Impeccable의 검사 보고 방식, Taste Skill의 검사 방식과 취향 축, Huashu Design의 자산 규칙, 도식 후보 네 개의 형식과 아이디어, 영상 프롬프트 목록의 장면 패턴.
- **넣지 않기(d):** UI UX Pro Max, Open Design, React Bits(하네스에는), html-video, openmotion, phone-harness, mcpfs(보류).
- **다른 작업이 정해요:** auto-ontology(연구 담당), create-formal-verification-skill(형식 검증 작업), wireflow-review·floorplan·REA(별도 분석 중, 행 자리만 둠).
- **라이선스 게이트에 걸린 것:** LICENSE 파일이 어디에도 없는 저장소 둘(excalidraw-diagram-skill, wireflow-review)은 코드와 문장을 복사하지 않아요. AGPL-3.0인 OpenMontage는 코드를 섞지 않아요. React Bits와 Remotion은 상용 조건이 붙어 있어서 3.2절에 원문을 옮겼어요.
- **새 PR 후보는 넷이에요**(6절). 가치가 큰 순서로: 0단계·01단계의 질문 방법, 13단계의 발표·영상 경로, 화면 최악 조건 검사, 개인 플러그인의 외부 도구 목록. 형식 검증 PR은 따로 진행 중이에요.

## 2. 결정표

결정 기호는 넷이에요.

| 기호 | 뜻 |
|---|---|
| a | 그대로 의존. 플러그인 마켓플레이스나 npm으로 설치하고, 우리 저장소에 사본을 두지 않음 |
| b | 포크해서 합치기. 비공개 저장소에서만 |
| c | 우리 것으로 다시 만들기. 규칙·절차·형식을 우리 문장과 우리 스크립트로 다시 씀 |
| d | 넣지 않기 |

'넣을 곳'의 공용 corthex는 이 저장소의 공용 플러그인이고, 개인 비공개 플러그인은 사용자 한 사람의 기기·계정 규칙을 담는 별도 비공개 플러그인이에요. 단계는 CORTHEX의 01~13단계와 스킬 이름(uxui, diagram)이에요. 'PR 링크' 칸은 PR이 열리면 채워요.

### 2.1 디자인

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | a + c | AI가 만든 티를 찾는 검사(sloplint)는 Node 스크립트라서, Python 표준 라이브러리만 쓰는 핵심 플러그인에 넣을 수 없어요. 고정 커밋으로 받아 보조 검사로만 돌리고, 한국어 화면에 맞는 규칙은 우리 검사에 다시 만들어요. | 공용 corthex (corthex-uxui 도구 표, corthex-screen 09) | 09, uxui | 높음. 시안 13개에 같은 검사를 돌린 결과가 이미 있어요. | 무료. Node와 Chromium이 필요해요. 8개 폭을 렌더링해서 검사 시간이 늘어요. | 한국어 문장 속 영문 약어를 대문자 남용으로 잘못 잡아요(Hallmark 시안 두 개에서 5건씩). Hallmark 고유 형식(서명, 토큰 표기)을 강제하면 다른 방법론이 불리해요. | 디자인 09단계 PR에 포함 |  |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | c (+ a 개인) | 스킬 21개 가운데 우리에게 없는 것은 넷이에요. 시안을 실제 크기로 바꿔 보기(prototype), 승인된 취향만 규칙으로 올리기(learn-taste), 최악 자료 주입(break-ui), 레이아웃 이동 재현(fix-layout-shift)이에요. 곡선과 시간 규칙은 corthex-uxui와 겹치거나 부딪혀서 우리 기준을 유지해요. | 공용 corthex (규칙을 우리 문장으로 다시 씀), 개인 비공개 플러그인 (apple-design 같은 스킬의 선택 설치 목록) | 08, 09, 11, 12, uxui | 높음. 평가 시안에서 200% 확대 시 깨짐 38곳과 1,000개 목록 문제를 찾았어요. | 무료. | 투표 한 번을 전체 규칙으로 일반화할 수 있어요(learn-taste). 시안 수 기본값(3~5개)과 선택 뒤 시안 삭제는 우리 기록 규칙과 부딪혀요. | 디자인 09단계 PR에 포함, 새 PR 후보 3 (화면 최악 조건 검사) |  |
| [benjitaylor/skills (Stageshow)](https://github.com/benjitaylor/skills) | a (등재됨) + c | corthex-uxui 도구 표에 선택 도구로 이미 있어요. 촬영 스크립트(film.mjs)는 Stageshow 전용 요소만 찍어서 일반 화면에는 못 써요. 같은 방식을 Python으로 다시 쓴 '촬영 후 자기 검토' 도구가 디자인 비교 작업에서 만들어지는 중이에요. | 공용 corthex (corthex-uxui) | 09, 13, uxui | 중간. | 무료. React 18 이상, Node, 로컬 Chrome이 필요해요. `skills` CLI는 끄지 않으면 익명 사용 통계를 보내요. | 스킬 설명이 모든 가짜 UI 요청에 켜지게 쓰여 있어서 09단계 목업과 섞일 수 있어요. | 디자인 09단계 PR에 포함 |  |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | d | 업종·스타일·색·글꼴을 표에서 골라 주는 추천 도구예요. 우리 09단계는 프로젝트 토큰과 08 화면 정의가 먼저라서 추천 표가 기준을 대신할 수 없어요. 비교 시안 하나를 만드는 중이라 그 결과만 받아요. | 넣지 않음 (비교 시안은 디자인 비교 작업에 있음) | 09 | 낮음. | 무료. | 추천 표의 항목 수가 품질 근거처럼 보일 수 있어요. | 없음 |  |
| [Leonxlnx/taste-skill (Taste Skill)](https://github.com/Leonxlnx/taste-skill) | c (일부), 설치는 d | 현재 버전(2.5.1)은 회사 소개 웹사이트만 만드는 스킬이에요. '한 화면에 한 섹션', 히어로, 반복 연출은 자료가 많은 업무 화면과 부딪혀요. 검사 방식 셋(예외를 이유와 함께 기록, 한 줄 판정, 겹침·빈 영역 검사)과 이전 버전의 취향 축 3개만 우리 문장으로 다시 써요. 자세한 내용은 4절에 있어요. | 공용 corthex (corthex-uxui 검사 보고, corthex-screen 09의 취향 기록) | 09, 12, uxui | 중간. | 무료. Node 22 이상과 Chrome 계열 브라우저가 필요해요. 저장소 파일이 1,665개예요. | 스킬 frontmatter에 Stop 훅이 있어서 설치하면 작업을 끝낼 때마다 게이트 스크립트가 돌아요. 스킬 설명이 모든 랜딩 페이지 요청에 켜지게 쓰여 있어요. 묶여 있는 사진의 권리가 스킬 라이선스와 달라요. | 디자인 09단계 PR에 포함, 새 PR 후보 3 (화면 최악 조건 검사) |  |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | c (+ a 개인) | 검사 결과를 규칙별 근거와 함께 남기고, 새로 생긴 지적만 막고, 오래된 예외를 찾아내는 방식이 우리 검사에 없어요. 그 방식만 우리 검사 보고에 다시 만들어요. 스킬 전체를 넣으면 corthex-uxui와 역할이 겹쳐요. | 공용 corthex (corthex-uxui 검사 보고), 개인 비공개 플러그인 (선택 설치 목록) | 09, 12, uxui | 높음. Hallmark 검토가 참고 목록 8개 가운데 첫째로 꼽았어요. | 무료. | 브라우저 확장 부분에 MPL-2.0 파일과 OFL 글꼴이 있어요. 그 부분을 복사하면 조건이 달라져요. | 디자인 09단계 PR에 포함 |  |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) | d | 스킬이 아니라 협업 디자인 작업 공간(앱)이에요. 하네스는 자체 서비스나 앱을 더하지 않아요. 필요하면 사용자가 따로 쓰는 도구로 남겨요. | 넣지 않음 | 09 | 낮음. | 로컬 사용은 무료. README에 유료 클라우드 요금제 안내(첫 달 8달러)가 있어요. | 클라우드 경로를 쓰면 자료가 기기 밖으로 나가요. | 없음 |  |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | c | 자산(로고·사진)의 출처와 라이선스를 먼저 확인하는 규칙과, 디자인 방향 후보를 실제로 렌더링해 비교하는 절차만 가져와요. 스킬 본문이 중국어라서 그대로 넣으면 '스킬 글은 영어' 규칙에 어긋나요. | 공용 corthex (corthex-screen 09) | 09, 13 | 중간. | 무료. 핵심 경로는 로컬에서 돌고, 클라우드 기능은 선택이에요(README). | 사진을 외부 사이트에서 받아 와요. 사진마다 조건이 달라요. | 디자인 09단계 PR에 포함 |  |
| [React Bits (DavidHDev/react-bits)](https://github.com/DavidHDev/react-bits) | d (제품에서만 a) | 라이선스가 컴포넌트 자체의 재배포를 금지해요. 공개 플러그인에 코드나 포팅한 버전을 넣을 수 없어요. 제품 화면에 필요한 컴포넌트를 그 프로젝트에 설치해 쓰는 것은 허용돼요. | 넣지 않음 (제품 프로젝트가 직접 의존) | 11 | 낮음. 업무 화면에는 장식 동작이 거의 필요 없어요 [추정]. | 무료판. Pro는 유료(한 번 결제, README)이고 조건은 확인하지 않았어요. | 번들이나 포팅한 버전으로 재배포하면 조건 위반이에요. | 없음 |  |
| [meta/astryx](https://github.com/meta/astryx) | a | 컴포넌트 150개 이상과 테마를 가진 디자인 시스템이에요. 하네스의 기본 바탕(IBM Carbon)은 바꾸지 않고, 09단계에서 비교할 방법론 후보로만 둬요. 비교 시안이 이미 있어요. | 공용 corthex (corthex-screen 09의 방법론 후보), 제품 프로젝트의 npm 의존 | 09, 11 | 중간. | 무료. React 19 이상이 필요해요. | 베타라서 API가 바뀔 수 있어요. 미리 컴파일된 CSS의 색 값 때문에 sloplint 막는 등급 지적이 478건 나왔고, 오탐인지 확인이 필요해요. | 디자인 09단계 PR에 포함 |  |
| [원티드 Montage (wanteddev/montage-web)](https://github.com/wanteddev/montage-web) | a | 한국어 서비스에서 쓰는 디자인 시스템이라서 한글 글꼴과 줄바꿈 기준을 볼 수 있어요. 방법론 후보로만 둬요. | 공용 corthex (corthex-screen 09의 방법론 후보), 제품 프로젝트의 npm 의존 | 09, 11 | 중간. | 무료. | 시안은 테마 패키지 4.4.0의 토큰만 썼어요. 컴포넌트 패키지는 검증하지 않았어요. | 디자인 09단계 PR에 포함 |  |

### 2.2 도식

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | c (+ a 개인) | 54가지 유형 목록과 유형마다의 그리는 절차를 corthex-diagram의 형식 표에 합쳐요. 우리 도식은 Mermaid 우선, 한 가지 시각 문법, diagram-check 검사가 기준이에요. HTML과 SVG 한 파일로 그리는 방식 전체를 넣으면 기준이 둘이 돼요. | 공용 corthex (corthex-diagram), 개인 비공개 플러그인 (선택 설치 목록) | diagram | 중간 이상 [추정]. 도식 조사가 아직 진행 중이에요. | 무료. | 브랜드 로고는 각 회사의 상표예요. 로고 파일을 우리 저장소에 복사하지 않아요. | 도식 새 형식 PR에 포함 |  |
| [caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram) | c (설치는 d) | '기술 스택을 로고 타일로 그리는 형식'만 형식 표에 넣어요. 스킬은 공식 로고를 네트워크에서 받아 오고, 그린 뒤 공개 갤러리에 올릴지 한 번 물어요. 요청이 없으면 아무것도 기기 밖으로 내보내지 않는 하네스 규칙과 방향이 달라요. | 공용 corthex (corthex-diagram, 형식만) | diagram | 중간. | 무료. | 공식 로고는 각 회사의 상표예요. 공개 갤러리에 올리면 그림, 제목, 기술 스택이 공개돼요. | 도식 새 형식 PR에 포함 |  |
| [Cocoon-AI/architecture-diagram-generator](https://github.com/Cocoon-AI/architecture-diagram-generator) | c (형식만) | 어두운 테마 HTML 한 파일에 복사·PNG·PDF 버튼을 넣는 방식이에요. 형식 후보로만 비교하고 설치하지 않아요. 마지막 커밋이 2026-05-13이에요. | 공용 corthex (corthex-diagram, 형식만) | diagram | 낮음. | 무료. Claude 앱에 zip을 올려 쓰는 방식이에요. | 낮음. | 도식 새 형식 PR에 포함 |  |
| [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill) | c (아이디어만) | LICENSE 파일이 없어서 코드와 문장을 복사할 수 없어요. '모양이 개념을 닮게 그린다'는 생각과, 렌더링해서 스스로 확인하는 절차만 참고해요. 확인 절차는 우리 diagram-check가 이미 해요. | 공용 corthex (corthex-diagram, 아이디어만) | diagram | 낮음. | 무료. | 라이선스가 없으면 저작권이 저자에게 그대로 있어요. 복사와 포크 배포가 안 돼요. | 도식 새 형식 PR에 포함 |  |

### 2.3 발표·영상

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | a (등재됨) | corthex-uxui 도구 표의 첫 선택이에요. 13단계 문서에는 연결이 없어서 발표 경로에서 찾기 어려워요. 슬라이드 스킬과 발표 영상 경로를 13단계에 이어요. | 공용 corthex (corthex-present, corthex-uxui), 개인 비공개 플러그인 (설치 목록) | 13, uxui | 높음. | 로컬 렌더링은 무료. Node.js 22.19 이상과 FFmpeg가 필요해요. Studio 앱의 Pro 요금제는 월 25달러(선택, README). | 카탈로그 블록 일부에 GSAP(표준 라이선스, OSI 오픈소스 아님)와 출처를 확인 중인 그림이 있어요. 자주 배포돼서 버전 고정이 필요해요. | 새 PR 후보 2 (발표·영상 경로), 새 PR 후보 4 (개인 플러그인 도구 목록) |  |
| [Remotion (remotion-dev/remotion)](https://github.com/remotion-dev/remotion) | a (조건부, 등재됨) | 개인과 직원 3명 이하 영리 조직은 무료이고, 그보다 큰 영리 조직은 회사 라이선스를 사야 해요. 하네스는 코드를 넣지 않고 조건만 안내해요(이미 도구 표에 있음). React 팀이거나 데이터로 영상을 많이 만들 때만 골라요. | 공용 corthex (corthex-uxui 도구 표의 조건 문구) | 13, uxui | 낮음. 지금 첫 선택은 HyperFrames예요. | 조건에 따라 유료. 가격 페이지는 확인하지 않았어요. | 5.0에서 라이선스가 바뀐다고 LICENSE.md가 예고해요. 외주 고객사가 직원 4명 이상 영리 조직이면 고객사 쪽 라이선스가 필요할 수 있어요 [추정: FAQ 미확인]. | 새 PR 후보 2 (발표·영상 경로) |  |
| [nexu-io/html-video](https://github.com/nexu-io/html-video) | d | 여러 렌더링 엔진 위의 상위 계층을 내세우지만, 지금 구현된 엔진은 HyperFrames 하나예요(README). 우리는 HyperFrames를 직접 쓰기 때문에 계층이 하나 더 필요하지 않아요. | 넣지 않음 | 13 | 낮음. | 무료. 배경 음악과 내레이션 생성은 외부 서비스(선택)예요. | 낮음. | 없음 |  |
| [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) | c (패턴만) | 영상 프롬프트 703개를 모은 목록이에요. 목록은 MIT지만 프롬프트와 영상은 각 제작자의 것이라고 README가 밝혀요. 프롬프트를 옮기지 않고, 장면 구성 패턴만 분석해서 우리 장면 문법에 우리 문장으로 보태요. | 공용 corthex (corthex-uxui의 video.md) | 13, uxui | 중간. | 무료. | 프롬프트 문장을 그대로 넣으면 제작자의 저작권을 침해해요. | 새 PR 후보 2 (발표·영상 경로) |  |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | a (별도 도구로만), 하네스에는 d | AGPL-3.0이에요. 코드를 고쳐 합치거나 포크를 배포하면 전체를 같은 라이선스로 공개해야 해요. Apache-2.0인 하네스에 넣을 수 없어요. 따로 설치해 실행하는 도구로만 쓰고, 기법이 필요하면 코드를 보지 않고 우리 문장으로 다시 써요. | 개인 비공개 플러그인 (선택 도구 목록 한 줄, 별도 폴더에서 실행) | 13 | 중간 [추정]. 조사·대본·소재·편집을 한 번에 돌리는 파이프라인이에요. | 무료 경로가 있어요(Piper 내레이션, 무료 소재). 생성 모델 API는 유료(선택)예요. Python, Node, FFmpeg를 설치해요. | 공개 의무 범위는 아래 3.3. 소재 사이트(Pexels, Pixabay, Unsplash 등)마다 이용 조건이 따로 있어요. | 새 PR 후보 4 (개인 플러그인 도구 목록) |  |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | d | 기본 연결이 그 회사의 클라우드 MCP(OAuth 로그인)예요. 참고 영상과 브랜드 자료가 기기 밖으로 나가요. 로컬 실행은 README가 보관된 예전 방식이라고 적어요. Motion.md(샷 순서·시간·전환을 적는 형식)는 우리 장면 표와 역할이 같아요. | 넣지 않음 | 13 | 낮음. | 도구는 무료. 생성 모델 키는 사용자가 부담해요. | 외부 전송. 다른 사람의 영상을 다시 만드는 용도라서 원본 영상의 저작권 문제가 생길 수 있어요. | 없음 |  |

### 2.4 모바일 QA

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [callstack/agent-device](https://github.com/callstack/agent-device) | a | 화면 읽기와 누르기를 CLI와 MCP로 주는 기기 계층이에요. 개인 서버의 Android 에뮬레이터에서 0.21.46이 동작했고 열기·화면 읽기·누르기가 각각 2~5초 걸렸어요. 2017년형 맥(Xcode 15.2)의 iOS 시뮬레이터에서는 실행기 빌드가 실패했어요. 다른 방식과의 비교 측정이 진행 중이라 도구 순서는 측정 뒤에 정해요. | 공용 corthex (corthex-build의 device-agents.md 도구 순서), 개인 비공개 플러그인 (기기 정책) | 12 | 높음 [추정: 비교 측정 전]. | 무료. Node.js 22.12 이상이 필요해요. | 구형 맥에서는 iOS를 쓸 수 없어요. 자주 배포돼요. | 모바일 QA 기기 절차 PR에 포함 |  |
| [pierridotite/mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) | a (등재됨) | GitHub 공개 러너에서 페르소나별 탐색 테스트를 돌려요. 12단계 문서에 탐색 테스트의 선택지로 이미 있어요. 공개 저장소와 구독 토큰 시크릿이 필요해서, 제품 코드와 고객 자료를 넣지 않는 조건이 붙어요. | 공용 corthex (corthex-build의 12-qa.md) | 12 | 중간. | 공개 저장소의 러너는 무료. 모델 비용은 구독이나 API로 내요(README: 기기 하나에 약 0.15~0.55달러). | 공개 저장소에 앱 빌드가 올라가요. 찾은 것의 다수가 오탐일 수 있어요(우리 12단계 문서의 시범 실행에서 71%). | 모바일 QA 기기 절차 PR에 포함 |  |
| [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) | a 후보 (측정 중) | 접근성 스냅숏과 좌표 누르기를 MCP로 줘요. 같은 데모 앱과 같은 테스트 케이스로 비교 측정에 넣었고 결과가 아직 없어요. 핵심 플러그인은 MCP 서버를 담지 않으니, 넣더라도 사용자가 설치한 도구로만 적어요. | 공용 corthex (corthex-build의 device-agents.md, 측정 결과에 따라) | 12 | 정하지 못함. 측정 결과가 필요해요. | 로컬 사용은 무료. 클라우드 기기는 별도 유료 서비스예요. | 측정 결과가 없어요. | 모바일 QA 기기 절차 PR에 포함 |  |
| [phone-harness/mcp](https://github.com/phone-harness/mcp) | d (유료, 참고만) | 그 회사의 클라우드 기기를 빌려 쓰는 유료 서비스의 연결기예요. 구독 한도 안에서만 시험한다는 사용자 결정과 맞지 않아요. | 넣지 않음 | 12 | 낮음. | 유료. README: 클라우드 Android 에뮬레이터는 무료로 시작한 뒤 기기 1분에 5센트, 클라우드 iPhone은 월 80달러(eSIM 포함 100달러), 연간 결제는 20% 할인. iPhone 예약에는 기기당 20달러 보증금(환불 가능). | 결제가 생기고, 화면과 조작이 외부 서비스로 나가요. | 없음 |  |

### 2.5 기획·시작 대화

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [mattpocock/skills (grill-me)](https://github.com/mattpocock/skills) | c (+ a 개인) | 계획을 질문으로 끝까지 캐묻는 스킬이에요. grill-me 파일은 'grilling 스킬을 불러라' 한 줄이고, 방법은 grilling 스킬(1,899바이트)에 있어요. 방법이 짧아서 의존하는 것보다 다시 쓰는 것이 싸요. 그대로 쓰면 세 가지를 고쳐야 해요. 파일을 남기지 않아서 사용자의 말이 기록되지 않아요. '네'가 추천안의 승인이 되게 질문을 쓰라고 해요. 사실 확인을 하위 에이전트에 맡기라고 하는데 핵심 플러그인은 에이전트를 담지 않아요. 그래서 0단계 참조 문서에 '묻는 방법'으로 다시 써요. 구체안은 4.2절에 있어요. | 공용 corthex (corthex 스킬의 시작 대화 참조 문서, corthex-discover 01), 개인 비공개 플러그인 (CORTHEX 밖의 일에 쓰는 선택 설치 목록) | 0 (시작 대화), 01 | 높음. 0단계에는 지금 AI가 무엇을 어떤 순서로 물을지 정한 방법이 없어요. | 무료. | 질문이 많아지면 사용자가 '네'로 넘기는 수동적 승인이 늘 수 있어요(원본 문서도 실패 유형으로 적어요). 음성 대화에서는 한 번에 여러 질문을 듣고 답하기 어려워요. | 새 PR 후보 1 (질문 방법), 새 PR 후보 4 (개인 플러그인 도구 목록) |  |

### 2.6 기타

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [openai/mcpfs](https://github.com/openai/mcpfs) | d (보류) | README가 개발자 데모이고 운영용이 아니라고 밝혀요. Rust 빌드와 Linux FUSE가 필요해요. MCP 도구를 셸 명령으로 바꾸는 생각은 토큰 절약 연구와 이어지지만, 지금 넣을 근거가 없어요. 운영용으로 바뀌거나 토큰 절감을 측정하면 다시 봐요. | 넣지 않음 | 해당 없음 | 낮음(지금). | 무료. Rust와 OpenSSL 헤더로 직접 빌드해요. | 마운트하는 순간 서버의 목록을 처리해요. README가 신뢰하는 MCP 서버에만 쓰라고 적어요. | 없음 |  |
| [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) | a (끝남) | 공용 하네스의 컴퓨터·웹 조작 참조 문서에 이미 있고, 개인 비공개 플러그인 0.2.1에 기기별 규칙으로 병합됐어요. 더 할 일이 없어요. | 공용 corthex (computer-and-web.md), 개인 비공개 플러그인 (기기별 규칙) | 11, 12 | 반영 끝. | 무료. npm으로 설치해요. | 낮음. | 없음 |  |
| [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) | 연구 담당에게 | 메모리·온톨로지 연구 담당이 조사 중이고 보고서를 쓰는 단계예요. 이 표에서는 결정하지 않아요. | 연구 결과에 따름 | 해당 없음 (메모리 연구) | 연구 결과에 따름. | 확인하지 않았어요. | 확인하지 않았어요. | 없음 |  |
| [cursor/plugins (create-formal-verification-skill)](https://github.com/cursor/plugins) | 형식 검증 작업에서 결정 | 별도 작업자가 형식 검증 안과 PR을 만드는 중이에요. 이 표에는 라이선스만 적어요. | 형식 검증 작업의 결정에 따름 | 형식 검증 작업의 결정에 따름 | 형식 검증 작업의 결정에 따름. | 확인하지 않았어요. | 확인하지 않았어요. | 형식 검증 PR (별도 진행) |  |

### 2.7 별도 분석 중인 추가 후보

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review) | 별도 분석 중 (행 자리) | 눌러 볼 수 있는 와이어프레임으로 제품 기획을 검토하는 스킬이에요(저장소 설명). 깊은 분석은 별도 작업자가 하는 중이라 결정과 활용 아이디어는 그 결과를 받아 채워요. | 분석 결과에 따름 | 분석 결과에 따름 (07~09로 보임 [추정]) | 분석 결과에 따름. | 확인하지 않았어요. | LICENSE 파일이 없어요. 라이선스가 정해지기 전에는 코드와 문장을 복사하거나 포크를 배포할 수 없어요. | 분석 결과에 따름 |  |
| [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) | 별도 분석 중 (행 자리) | 코드베이스가 어떻게 맞물리는지를 쉬운 말의 대화형 지도로 그려 주는 플러그인이에요(저장소 설명). 실제 시험과 분석은 별도 작업자가 하는 중이에요. | 분석 결과에 따름 | 분석 결과에 따름 | 분석 결과에 따름. | 확인하지 않았어요. | 확인하지 않았어요. | 분석 결과에 따름 |  |
| [morluto/rea (REA)](https://github.com/morluto/rea) | 별도 분석 중 (행 자리) | 앱의 동작부터 네이티브 바이너리까지 역공학하는 도구예요(저장소 설명). 평가는 별도 작업자가 하는 중이에요. | 분석 결과에 따름 | 분석 결과에 따름 | 분석 결과에 따름. | 확인하지 않았어요. | 확인하지 않았어요. | 분석 결과에 따름 |  |

## 3. 라이선스 게이트

게이트의 규칙은 넷이에요.

1. MIT와 Apache-2.0은 복사할 수 있어요. 복사하면 저작권 고지와 라이선스 사본을 함께 두고, Apache-2.0은 NOTICE와 변경 표시도 지켜요. 이 저장소에서는 루트의 `NOTICE`와 스킬의 출처 문서에 적어요.
2. 라이선스가 없거나 불분명하면 포크(b)와 코드·문장 복사를 하지 않아요. 아이디어만 참고해서 다시 만들어요(c).
3. 상용 조건이 붙은 것은 조건 원문을 그대로 옮기고, 코드를 우리 저장소에 넣지 않아요.
4. 포크는 비공개 저장소에서만 해요. 이번 결정에는 포크가 없어요.

### 3.1 후보별 라이선스

확인한 날은 모두 2026-12-06 (UTC)이에요. 커밋은 그때 기본 브랜치의 맨 위 커밋이고, 날짜는 그 커밋의 날짜예요.

'지킬 조건' 칸의 두 표현은 아래 뜻이에요.

- **MIT 고지 유지:** 복사하면 저작권 고지와 허가문을 함께 둬요. 출처 링크만으로는 대신할 수 없어요.
- **Apache-2.0 조건:** 배포하면 LICENSE 사본을 함께 두고, 바꾼 파일에 변경 사실을 표시하고, NOTICE가 있으면 그 고지를 유지해요. 상표 사용 권리는 주지 않아요.

| 후보 | 라이선스 (LICENSE 파일에서 확인) | 확인한 커밋 · 커밋 날짜 · 파일 | 지킬 조건 | 서드파티 자산 |
|---|---|---|---|---|
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | MIT. Copyright (c) 2026 Hallmark contributors | [`04977e1`](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92) · 2026-11-11 · [라이선스 파일](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/LICENSE) | MIT 고지 유지. | 테마 참고 이미지가 있어요. 시안은 색과 표면만 참고했고 레이아웃과 문구는 복사하지 않았어요. |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT. Copyright (c) 2026 Emil Kowalski | [`f2a50de`](https://github.com/emilkowalski/skills/tree/f2a50de0df80919bea4a498af1c7d2b38bce5ebf) · 2026-12-02 · [라이선스 파일](https://github.com/emilkowalski/skills/blob/f2a50de0df80919bea4a498af1c7d2b38bce5ebf/LICENSE) | MIT 고지 유지. Apache-2.0인 우리 문서에 원문을 상당 부분 옮기면 MIT 고지를 따로 보존해요. | 저자가 참조한 WWDC 영상·이미지·글꼴의 권리는 MIT로 넘어오지 않아요. SF Pro 글꼴은 Apple 약관상 웹 배포가 안 돼요. |
| [benjitaylor/skills (Stageshow)](https://github.com/benjitaylor/skills) | 저장소 루트에 LICENSE 없음. `stageshow/LICENSE`는 MIT, Copyright (c) 2026 Benji Taylor | [`299140f`](https://github.com/benjitaylor/skills/tree/299140fafd08df55a9c234e610c3f64af3f45531) · 2026-11-05 · [라이선스 파일](https://github.com/benjitaylor/skills/blob/299140fafd08df55a9c234e610c3f64af3f45531/stageshow/LICENSE) | MIT 고지 유지. `stageshow/NOTICE.md`가 MIT 대상이 아닌 것을 따로 적어요. | 앱 아이콘, 브랜드 SVG(SVGL MIT, payment-icons Apache-2.0, Cryptocurrency Icons CC0, 일부 공식 자산), 사진 2장(CC0)은 각자의 조건을 따라요. 제품 이름과 상표 권리는 주지 않아요. |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | MIT. Copyright (c) 2024 Next Level Builder | [`10c9400`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/10c940056cce709c05df020b40e7113d62b3a30e) · 2026-12-06 · [라이선스 파일](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/10c940056cce709c05df020b40e7113d62b3a30e/LICENSE) | MIT 고지 유지. | 글꼴 조합은 Google Fonts 링크로 안내해요. 글꼴 파일을 받아 쓰면 글꼴마다 라이선스를 확인해요. |
| [Leonxlnx/taste-skill (Taste Skill)](https://github.com/Leonxlnx/taste-skill) | MIT. Copyright (c) 2026 Leonxlnx | [`952435f`](https://github.com/Leonxlnx/taste-skill/tree/952435f63acece7d2fcb4b4d3c1786c1c43603e0) · 2026-11-26 · [라이선스 파일](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/LICENSE) | MIT 고지 유지. | Unsplash와 Wikimedia Commons 사진을 쓰고 일부를 WebP로 묶어 둬요(CHANGELOG 2.5.0). 예시 페이지의 사진은 CC BY-SA·CC BY·퍼블릭 도메인이에요(examples/v2/CREDITS.md). 글꼴은 Google Fonts 조합, 브랜드 아이콘은 외부 로고 모음에서 가져와요. |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0. Copyright 2025 Paul Bakaus. NOTICE.md 있음 | [`2c8eadf`](https://github.com/pbakaus/impeccable/tree/2c8eadfe116fd49e53ac8bc7e0b90495758335e5) · 2026-12-06 · [라이선스 파일](https://github.com/pbakaus/impeccable/blob/2c8eadfe116fd49e53ac8bc7e0b90495758335e5/LICENSE) | Apache-2.0 조건. | NOTICE.md: iOS·Android 참조 문서는 MIT 저작물에서 정리한 것, 확장의 글꼴 2종은 SIL OFL 1.1, 확장의 동의 창 규칙은 MPL-2.0이에요. |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) | Apache-2.0. Copyright 2026 Open Design contributors | [`de4359c`](https://github.com/nexu-io/open-design/tree/de4359c6ee6b4f36f9585b7d6c146e26ccb7f2bf) · 2026-12-03 · [라이선스 파일](https://github.com/nexu-io/open-design/blob/de4359c6ee6b4f36f9585b7d6c146e26ccb7f2bf/LICENSE) | Apache-2.0 조건. | 디자인 템플릿과 디자인 시스템이 번들로 들어 있어요. 개별 자산의 출처는 확인하지 않았어요. |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | MIT. Copyright (c) 2026 alchaincyf (花叔 · 花生). 기본 브랜치 master | [`40db379`](https://github.com/alchaincyf/huashu-design/tree/40db3790f842e0cba5898127e7f5b18c558b31aa) · 2026-12-05 · [라이선스 파일](https://github.com/alchaincyf/huashu-design/blob/40db3790f842e0cba5898127e7f5b18c558b31aa/LICENSE) | MIT 고지 유지. | README: 실제 사진을 Wikimedia·Met·Unsplash에서 가져와요. 사용자가 준 로고와 화면 캡처를 읽어요. |
| [React Bits (DavidHDev/react-bits)](https://github.com/DavidHDev/react-bits) | MIT + Commons Clause License Condition v1.0. Copyright (c) 2026 David Haz. GitHub 표시는 '판별 못 함' | [`5427a69`](https://github.com/DavidHDev/react-bits/tree/5427a690fb5f489113f83cbfbde0f29e7f345e0c) · 2026-12-03 · [라이선스 파일](https://github.com/DavidHDev/react-bits/blob/5427a690fb5f489113f83cbfbde0f29e7f345e0c/LICENSE.md) | 조건 원문은 아래 3.2에 인용. 제품의 일부로 쓰는 것은 되고, 컴포넌트만 따로 팔거나 다시 배포하는 것은 안 돼요. | 도구(Background Studio 등)와 소리 라이브러리에도 같은 제한이 걸려요. |
| [meta/astryx](https://github.com/meta/astryx) | MIT. Copyright (c) 2026 Meta Platforms, Inc. | [`d08346f`](https://github.com/meta/astryx/tree/d08346fa909c0a5b6e677eda431c725301a4b9b7) · 2026-12-06 · [라이선스 파일](https://github.com/meta/astryx/blob/d08346fa909c0a5b6e677eda431c725301a4b9b7/LICENSE) | MIT 고지 유지. | 시안은 Pretendard(SIL OFL 1.1)를 넣었어요. Astryx 자체의 글꼴·아이콘 조건은 확인하지 않았어요. |
| [원티드 Montage (wanteddev/montage-web)](https://github.com/wanteddev/montage-web) | MIT. Copyright (c) 2026 Wanted Lab, Inc. (파일 이름은 LICENSE.md) | [`f36c49f`](https://github.com/wanteddev/montage-web/tree/f36c49f9601c4c7bcf046a7bf6ba40cb87233c5a) · 2026-11-27 · [라이선스 파일](https://github.com/wanteddev/montage-web/blob/f36c49f9601c4c7bcf046a7bf6ba40cb87233c5a/LICENSE.md) | MIT 고지 유지. | 아이콘과 Lottie 패키지가 따로 있어요. 시안은 Pretendard(SIL OFL 1.1)를 넣었어요. |
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | MIT. Copyright (c) 2025 Cathryn Lavery. THIRD_PARTY_LICENSES.md 있음 | [`d493a68`](https://github.com/cathrynlavery/diagram-design/tree/d493a68c765801dc4dd656f023d30534df41f51a) · 2026-12-05 · [라이선스 파일](https://github.com/cathrynlavery/diagram-design/blob/d493a68c765801dc4dd656f023d30534df41f51a/LICENSE) | MIT 고지 유지. | Tabler Icons(MIT), Simple Icons(CC0), log-z/logos(MIT), Devicon(MIT) 아이콘이 들어 있어요. 로고에는 Instrument Serif(OFL) 글자 윤곽이 쓰였어요. |
| [caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram) | MIT. Copyright (c) 2026 caru-ini | [`1b37594`](https://github.com/caru-ini/stack-diagram/tree/1b375941783ff0b1503b91afa079cdf59a966523) · 2026-11-24 · [라이선스 파일](https://github.com/caru-ini/stack-diagram/blob/1b375941783ff0b1503b91afa079cdf59a966523/LICENSE) | MIT 고지 유지. | 로고는 svgl, devicon, gilbarbara/logos나 각 브랜드 저장소에서 실행할 때 받아 와요(README). 그림 파일에 글꼴과 로고가 들어가요. |
| [Cocoon-AI/architecture-diagram-generator](https://github.com/Cocoon-AI/architecture-diagram-generator) | MIT. Copyright (c) 2025 Cocoon AI | [`4b9087d`](https://github.com/Cocoon-AI/architecture-diagram-generator/tree/4b9087d55268c79a935105439dbcd37b630fc3f3) · 2026-05-13 · [라이선스 파일](https://github.com/Cocoon-AI/architecture-diagram-generator/blob/4b9087d55268c79a935105439dbcd37b630fc3f3/LICENSE) | MIT 고지 유지. | 확인한 범위에서 별도 자산 고지는 없어요. |
| [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill) | LICENSE 파일 없음. 저장소 전체 파일 10개를 확인했고 README에도 라이선스 언급이 없어요 | [`8646fcc`](https://github.com/coleam00/excalidraw-diagram-skill/tree/8646fcc9f74f38539c6cdb4c969723336a96ddcd) · 2026-03-01 · LICENSE 파일 없음 | 복사·수정·배포 허가가 없어요. 아이디어만 참고해요. | 해당 없음. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0. Copyright 2026 HeyGen, Inc. CREDITS.md 있음 | [`8e8333e`](https://github.com/heygen-com/hyperframes/tree/8e8333e8b9a30104a4af0efac7178f1766ef3eff) · 2026-12-06 · [라이선스 파일](https://github.com/heygen-com/hyperframes/blob/8e8333e8b9a30104a4af0efac7178f1766ef3eff/LICENSE) | Apache-2.0 조건. | CREDITS.md: mediabunny(MPL-2.0), 음성 인식 모델(CC-BY-4.0), three.js(MIT), GSAP 표준 라이선스, 글꼴 3종(SIL OFL 1.1), HDR 1개(CC0), 출처 확인 중인 그림 6개. |
| [Remotion (remotion-dev/remotion)](https://github.com/remotion-dev/remotion) | Remotion License(자체 라이선스): Free License와 Company License. Copyright © 2026 Remotion. GitHub 표시는 '판별 못 함' | [`e23559c`](https://github.com/remotion-dev/remotion/tree/e23559c407c47c3bd79fc147e2ff16d621fad9fb) · 2026-12-05 · [라이선스 파일](https://github.com/remotion-dev/remotion/blob/e23559c407c47c3bd79fc147e2ff16d621fad9fb/LICENSE.md) | 조건 원문은 아래 3.2에 인용. Remotion 코드를 복사하거나 고쳐서 파생 제품을 팔거나 다시 라이선스할 수 없어요. | 확인하지 않았어요. |
| [nexu-io/html-video](https://github.com/nexu-io/html-video) | Apache-2.0. 저작권자 줄은 양식 그대로 비어 있어요 | [`ae9a8cd`](https://github.com/nexu-io/html-video/tree/ae9a8cd3a7ec07daaf36d91e5f8ae020f971b631) · 2026-11-17 · [라이선스 파일](https://github.com/nexu-io/html-video/blob/ae9a8cd3a7ec07daaf36d91e5f8ae020f971b631/LICENSE) | Apache-2.0 조건. | 템플릿 21개(README는 라이선스가 깨끗하다고 적음, 개별 확인 안 함). |
| [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) | MIT. Copyright (c) 2026 yihui-dev (목록 자체에만 해당) | [`92aee2f`](https://github.com/yihui-dev/awesome-opus5-5-videos/tree/92aee2f586ac0715cb3cbcb6384834f98a33383d) · 2026-10-13 · [라이선스 파일](https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/LICENSE) | MIT 고지 유지. 프롬프트와 영상에는 MIT가 적용되지 않아요. | README Credits: 모든 영상과 프롬프트는 각 제작자의 것이에요. 미리보기 영상은 목록용으로 따로 올려 둔 짧은 클립이에요. |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | AGPL-3.0. LICENSE는 GNU AGPL v3 전문이고 README도 같은 표기 | [`ba0f204`](https://github.com/OpenMontageInc/OpenMontage/tree/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745) · 2026-12-01 · [라이선스 파일](https://github.com/OpenMontageInc/OpenMontage/blob/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745/LICENSE) | 포크와 코드 복사를 하지 않아요. 수정한 버전을 네트워크로 제공하면 소스를 내놓아야 해요. 조건 원문은 아래 3.3에 인용. | Remotion(회사 규모 조건)과 HyperFrames를 렌더링에 써요. 무료 소재는 Archive.org, NASA, Wikimedia Commons, Pexels, Unsplash, Pixabay에서 받아 와요(README). |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | Apache-2.0. 저작권자 줄은 양식 그대로 비어 있어요 | [`c6e3fec`](https://github.com/nexu-io/openmotion/tree/c6e3feca2e6c2bd4a8f940d43b9792cc0c9eaa43) · 2026-12-04 · [라이선스 파일](https://github.com/nexu-io/openmotion/blob/c6e3feca2e6c2bd4a8f940d43b9792cc0c9eaa43/LICENSE) | Apache-2.0 조건. | Motion.md 안내서 300개 이상과 템플릿이 있어요(README). 참고한 영상의 권리는 각 원작자에게 있어요. |
| [callstack/agent-device](https://github.com/callstack/agent-device) | MIT. Copyright (c) 2026 Callstack. THIRD_PARTY_NOTICES.md 있음 | [`202d135`](https://github.com/callstack/agent-device/tree/202d135063638f128e23cebb018da527110cd6c6) · 2026-12-06 · [라이선스 파일](https://github.com/callstack/agent-device/blob/202d135063638f128e23cebb018da527110cd6c6/LICENSE) | MIT 고지 유지. | THIRD_PARTY_NOTICES.md: Maestro 시험 자료와 TalkBack 이식 코드(Apache-2.0), idb에서 가져온 코드(MIT), jpeg-js(BSD). npm 패키지에 고지 파일이 들어가요. |
| [pierridotite/mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) | MIT. Copyright (c) 2026 Pierre Raffalli. NOTICE 있음 | [`67d5d60`](https://github.com/pierridotite/mobile-agent-testers/tree/67d5d60fd38543943592c2d45bb9b15c45afb416) · 2026-12-06 · [라이선스 파일](https://github.com/pierridotite/mobile-agent-testers/blob/67d5d60fd38543943592c2d45bb9b15c45afb416/LICENSE) | MIT 고지 유지. NOTICE는 제품·논문·발표에 쓰면 저장소 링크를 부탁해요(의무 아님). | 데모 앱과 페르소나 정의가 들어 있어요. |
| [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) | Apache-2.0. 저작권자 줄은 양식 그대로 비어 있어요 | [`d1e9469`](https://github.com/mobile-next/mobile-mcp/tree/d1e946953e533dfa047932b2b1b998fe944323e7) · 2026-11-30 · [라이선스 파일](https://github.com/mobile-next/mobile-mcp/blob/d1e946953e533dfa047932b2b1b998fe944323e7/LICENSE) | Apache-2.0 조건. | 확인한 범위에서 별도 자산 고지는 없어요. |
| [phone-harness/mcp](https://github.com/phone-harness/mcp) | MIT. Copyright (c) 2026 Shawn Pana (연결기 코드에만 해당) | [`88eb1cb`](https://github.com/phone-harness/mcp/tree/88eb1cb46bf0f9dcff3e4b031e9b05f2d2b2f49e) · 2026-11-30 · [라이선스 파일](https://github.com/phone-harness/mcp/blob/88eb1cb46bf0f9dcff3e4b031e9b05f2d2b2f49e/LICENSE) | MIT 고지 유지. 서비스 이용 약관은 별도예요(확인 안 함). | 해당 없음. |
| [mattpocock/skills (grill-me)](https://github.com/mattpocock/skills) | MIT. Copyright (c) 2026 Matt Pocock | [`c31e169`](https://github.com/mattpocock/skills/tree/c31e1691f9d22911b0819d8bf8e4624fdf190a9f) · 2026-12-06 · [라이선스 파일](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/LICENSE) | MIT 고지 유지. 문장을 옮기지 않고 방법만 다시 쓰고, 출처를 참조 문서에 적어요. | 해당 없음. 설명 문서는 저자의 교육 사이트 용어집으로 링크해요. |
| [openai/mcpfs](https://github.com/openai/mcpfs) | Apache-2.0. NOTICE: Copyright 2026, OpenAI | [`48b359f`](https://github.com/openai/mcpfs/tree/48b359f59fb58b7d679594d42dadaa205fd2e62c) · 2026-12-01 · [라이선스 파일](https://github.com/openai/mcpfs/blob/48b359f59fb58b7d679594d42dadaa205fd2e62c/LICENSE) | Apache-2.0 조건. | 해당 없음. |
| [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) | Apache-2.0. 저작권자 줄은 양식 그대로 비어 있어요 | [`0cb38a8`](https://github.com/vercel-labs/agent-desktop/tree/0cb38a8aa9f52837420cd891da51698d7fea81e4) · 2026-12-05 · [라이선스 파일](https://github.com/vercel-labs/agent-desktop/blob/0cb38a8aa9f52837420cd891da51698d7fea81e4/LICENSE) | Apache-2.0 조건. | 해당 없음. |
| [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) | Apache-2.0. Copyright (c) 2026, NVIDIA CORPORATION & AFFILIATES. THIRD_PARTY_NOTICES.md 있음 | [`63383ad`](https://github.com/NVIDIA/auto-ontology/tree/63383ad84f660c3e5ca8bf85d6df22cc46c7312e) · 2026-12-06 · [라이선스 파일](https://github.com/NVIDIA/auto-ontology/blob/63383ad84f660c3e5ca8bf85d6df22cc46c7312e/LICENSE) | Apache-2.0 조건. | THIRD_PARTY_NOTICES.md가 있어요(내용은 연구 담당이 확인). |
| [cursor/plugins (create-formal-verification-skill)](https://github.com/cursor/plugins) | 저장소 루트에 LICENSE 없음(README는 MIT라고 적음). 스킬이 있는 `pstack/LICENSE`는 MIT, Copyright (c) 2026 Lauren Tan | [`ab87fbc`](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053) · 2026-12-05 · [라이선스 파일](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/LICENSE) | MIT 고지 유지. | `third_party/` 아래 플러그인들은 각자의 LICENSE를 따로 가져요. |
| [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review) | LICENSE 파일 없음. 저장소 파일 83개의 목록과 README 두 개(영어·한국어)를 확인했고 라이선스 언급이 없어요 | [`094b1c6`](https://github.com/JeongK7998/wireflow-review/tree/094b1c6f12b0368d8e38e511cb66190bc9587eaf) · 2026-11-30 · LICENSE 파일 없음 | 복사·수정·배포 허가가 없어요. 저자가 라이선스를 밝히기 전에는 아이디어만 참고해요. | 글꼴 4종(Gaegu, Inter, Noto Sans KR, Patrick Hand)이 OFL 문서와 함께 들어 있어요. |
| [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) | MIT. Copyright (c) 2026 Hayden Smith | [`94f81b4`](https://github.com/haydenschmitty/floorplan/tree/94f81b463b7617e06d873ac71323ce71644c8399) · 2026-11-16 · [라이선스 파일](https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/LICENSE) | MIT 고지 유지. | 확인하지 않았어요. |
| [morluto/rea (REA)](https://github.com/morluto/rea) | MIT. Copyright (c) 2026 morluto. THIRD_PARTY_NOTICES.md 있음 | [`67bc13b`](https://github.com/morluto/rea/tree/67bc13b79f9e3899bb3adcb9aa27a8d6bb835aeb) · 2026-12-06 · [라이선스 파일](https://github.com/morluto/rea/blob/67bc13b79f9e3899bb3adcb9aa27a8d6bb835aeb/LICENSE) | MIT 고지 유지. | `third_party/` 아래 두 패키지(evmole, pwndbg)가 각자의 LICENSE를 가져요. 내용은 확인하지 않았어요. |

### 3.2 상용 조건의 원문

**React Bits** ([LICENSE.md](https://github.com/DavidHDev/react-bits/blob/5427a690fb5f489113f83cbfbde0f29e7f345e0c/LICENSE.md), "MIT + Commons Clause License Condition v1.0")

> You may use this Software, including for any commercial purpose, so long as you do not sell, sublicense, or redistribute the components themselves-whether alone, in a bundle, or as a ported version.

같은 제한이 도구와 소리 모음에도 걸려 있어요. 제품 화면에 컴포넌트를 넣어 쓰는 것은 허용되지만, 플러그인에 컴포넌트나 포팅한 버전을 담아 배포하는 것은 '번들이나 포팅한 버전으로 재배포'에 해당해요 [해석].

**Remotion** ([LICENSE.md](https://github.com/remotion-dev/remotion/blob/e23559c407c47c3bd79fc147e2ff16d621fad9fb/LICENSE.md), "Remotion License")

> You are eligible to use Remotion for free if you are: an individual; a for-profit organization with up to 3 employees; a non-profit or not-for-profit organization; evaluating whether Remotion is a good fit, and are not yet using it in a commercial way

> You are required to obtain a Company License to use Remotion if you are not within the group of entities eligible for a Free License.

> It is not allowed to copy or modify Remotion code for the purpose of selling, renting, licensing, relicensing, or sublicensing your own derivate of Remotion.

파일 첫머리에 "In Remotion 5.0, the license will slightly change."라고 적혀 있어요. 첫 인용문은 원문의 목록 네 줄을 한 줄로 이은 것이에요. 가격 페이지와 자주 묻는 질문 페이지는 읽지 않았어요. 다른 저장소(html-video)의 README는 Remotion이 '개발자 4명부터 유료'라고 적는데, LICENSE.md의 기준은 직원 3명 이하예요. 이 문서는 LICENSE.md를 따라요.

### 3.3 AGPL-3.0의 공개 의무 범위 (OpenMontage)

OpenMontage의 [LICENSE](https://github.com/OpenMontageInc/OpenMontage/blob/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745/LICENSE)는 GNU AGPL v3 전문이에요. 쓰는 방식에 따라 의무가 달라져요.

| 쓰는 방식 | 조항 원문 | 풀이 [해석] | 결정 |
|---|---|---|---|
| 고치지 않고 따로 설치해서 실행 | §2: "This License explicitly affirms your unlimited permission to run the unmodified Program. The output from running a covered work is covered by this License only if the output, given its content, constitutes a covered work." | 실행에는 조건이 없어요. 만든 영상은 프로그램 자체를 담지 않는 한 이 라이선스의 대상이 아니에요 | 허용. 별도 폴더에 설치하고 우리 저장소에 사본을 두지 않아요 |
| 코드나 파이프라인 파일을 우리 플러그인에 넣어 배포 | §5(c): "You must license the entire work, as a whole, under this License to anyone who comes into possession of a copy." | 합친 저작물 전체를 AGPL로 내놓아야 해요. Apache-2.0으로 배포하는 하네스와 맞지 않아요 | 하지 않아요 |
| 수정한 버전을 서버에서 돌려 다른 사람이 네트워크로 쓰게 함 | §13: "if you modify the Program, your modified version must prominently offer all users interacting with it remotely through a computer network (if your version supports such interaction) an opportunity to receive the Corresponding Source of your version" | 그 사용자들에게 수정한 버전의 소스를 받을 방법을 내놓아야 해요 | 하지 않아요 |
| 한 저장 매체에 우리 플러그인과 나란히 둠 | §5: "Inclusion of a covered work in an aggregate does not cause this License to apply to the other parts of the aggregate." | 합치지 않고 나란히 두는 것만으로는 우리 쪽에 라이선스가 번지지 않아요 | 허용. 그래도 폴더를 나눠요 |

기법이 필요하면 OpenMontage의 코드와 프롬프트 문장을 옮기지 않고, 공개된 설명에서 방법만 읽어 우리 문장으로 다시 써요.

## 4. 자세히 본 후보

### 4.1 Taste Skill, 그리고 'taste scale'

**'taste scale'이라는 도구가 따로 있나.** 그 이름의 도구는 찾지 못했어요.

- GitHub 저장소 검색에서 `"taste scale"`(정확히 일치)은 0건, `tastescale`은 0건이었어요. `taste-scale`은 느슨하게 53건이 잡혔고 위 8건을 읽었는데 그 이름의 디자인 도구는 없었어요.
- 웹 검색 두 번에서도 그 이름의 도구는 나오지 않았고, 가장 가까운 결과는 Taste Skill이었어요.
- Taste Skill의 이전 버전(v1)에는 취향을 1~10 척도로 정하는 다이얼 세 개가 있었어요. 2026-10-18 커밋(`f6831c5`)의 `skills/taste-skill-v1/SKILL.md` 원문이에요.

> DESIGN_VARIANCE: 8 (1=Perfect Symmetry, 10=Artsy Chaos)
> MOTION_INTENSITY: 6 (1=Static/No movement, 10=Cinematic/Magic Physics)
> VISUAL_DENSITY: 4 (1=Art Gallery/Airy, 10=Pilot Cockpit/Packed Data)

- v1 폴더는 2026-10-19 커밋(`825e306`, "Clean up the repo: one skill")에서 기본 브랜치에서 빠졌어요. 현재 버전(2.5.1)의 SKILL.md와 README에는 다이얼이 없어요.
- [추정] 사용자가 말한 'taste scale'은 Taste Skill 자체이거나 이 다이얼이에요. 다른 것을 가리킨 것이라면 이름이나 링크를 받아서 다시 찾아야 해요.

**현재 버전(2.5.1)이 무엇을 어떻게 지시하나.** 근거는 커밋 `952435f`의 `skills/taste-skill/SKILL.md`(스킬 이름 `design-taste-frontend`)와 CHANGELOG예요.

- 대상은 회사 소개 웹사이트예요. figma.com과 x.ai를 기준으로 삼아요. 2.1.0에 있던 앱 화면(대시보드·관리 화면) 경로는 2.5.0에서 빠졌어요.
- 가장 위의 규칙이 아홉 개예요. 그림 아래 설명 금지, 모든 시각물이 폭 1440·1024·768·390에서 그려질 것, 한 화면에 한 섹션, 좌우 가장자리 맞춤, 호버 동작의 수치(카드 2px, 사진 1.02~1.03배, 반복 2.5~4초), 실제 사진, 실제 아이콘, 큰 연출은 기술 업종에서만, 주소와 연락처 표기 제한이에요.
- 업종 여섯 가지(software, gaming, tech, product, service, place)가 페이지 구성과 허용되는 효과를 정해요.
- "Deal, never choose by taste."라고 적혀 있어요. 히어로 배치, 팔레트, 글꼴 조합, 연출을 모델이 고르지 않고 스크립트가 목록에서 뽑아요. 뽑은 것을 기록 파일에 남겨서 다음 페이지와 겹치지 않게 해요.
- 문구를 먼저 다 쓰고 문구 검사(copy-lint)를 돌려요.
- 마감 게이트(finish gate)가 있어요. 페이지를 만들기 전에 걸어 두고, 폭 1440과 390에서 검사를 돌리고, 320에서 넘침·겹침·누르는 영역을 봐요. 세 번까지 돌리고 마지막 줄이 `GATE: PASS` 같은 한 줄이에요. 잘못 잡힌 지적은 이유와 함께 예외 파일(`.taste-skill/waivers.json`)에 적고, 검사를 속여서 통과시키지 말라고 해요. 사용자가 그만하라고 하면 그 말을 적어서 닫아요(`--done "<what they said>"`).
- Claude Code에서는 스킬 frontmatter의 Stop 훅이 작업을 끝낼 때 게이트를 실행해요.

**corthex-uxui와 겹치는 곳과 부딪히는 곳.** 우리 쪽은 0.18.0의 `page-check.js`와 `checklist.md`를 기준으로 봤어요.

| 항목 | Taste Skill 2.5.1 | corthex-uxui 0.18.0 | 판단 |
|---|---|---|---|
| 보여 주기 전에 브라우저에서 측정 | 있음 | 있음 | 겹쳐요 |
| 측정하는 폭 | 1440, 1024, 820, 768, 390, 320 | 320, 390, 768, 1440 | 겹쳐요 |
| 누르는 영역 | 44px, 다른 대상이 8px 안에 있으면 실패 | 24×24px (WCAG 2.5.8) | 우리 기준은 표준의 하한이라 유지해요 |
| 대비, 대체 글, 필드 이름, 언어 표기 | 있음 | 있음 | 겹쳐요 |
| 움직임 줄이기 설정 | 모두 멈추고 숨은 내용이 없을 것 | 검사 있음 | 겹쳐요 |
| 5초 넘게 움직이는 것의 일시정지 | 자동 검사(`loop-pause`) | 검사 목록에 있고 자동 검사는 없음 | 자동 검사를 가져와요 |
| 요소끼리 겹쳐 놓임, 빈 영역 | 자동 검사(`collide`, `empty-area`: 35% 넘으면 경고, 50% 넘으면 실패) | 패널이 내용을 덮는 경우와 글자 간격을 넓혔을 때만 확인 | 가져와요 |
| 잘못 잡힌 지적의 예외 기록 | 이유와 함께 파일에 남김 | 없음 | 가져와요 |
| 판정 | 한 줄(`GATE: PASS` 등), 세 번까지 | 오류가 없으면 통과, 오류·경고·참고 수 | 한 줄 판정을 가져와요 |
| 한 화면에 한 섹션, 히어로 | 최우선 규칙 | 없음 | 부딪혀요. 자료가 많은 업무 화면에는 맞지 않아요 |
| 반복 연출과 호버 동작 | 모든 페이지에 한두 개 | 움직임에 이유가 있을 때만 | 부딪혀요 |
| Stop 훅 | frontmatter에 있음 | 핵심 플러그인은 훅을 담지 않음 | 부딪혀요. 휴대 가능한 frontmatter 필드도 아니에요 |
| 검사 도구 | 스킬의 Node 스크립트만, 브라우저 도구 금지 | 브라우저 안에서 도는 JS 파일 하나와 Python 스크립트 | 부딪혀요 |

**디자인 투표의 취향 기록과 겹치는 곳.** 겹치는 곳이 거의 없고 방향이 반대예요.

- 우리 취향 기록은 투표 한 번이 한 줄이에요. 날짜, 투표 ID, 화면, 고른 시안, 떨어진 시안, 이유, 태그, 투표자를 적어요. 사용자가 고른 것과 이유를 쌓고, 승인된 규칙만 디자인 정책에 반영해요. 아직 투표 기록은 한 줄도 없어요.
- Taste Skill 2.5.1에는 사용자의 선호를 적는 장치가 없어요. 기록 파일은 스크립트가 뽑은 팔레트와 배치를 적어서 반복을 막는 용도예요.
- 이전 버전의 다이얼 세 개가 취향을 숫자로 받는 유일한 장치였어요.

**가져올 것 (결정).** 모두 우리 문장으로 다시 쓰고 코드는 복사하지 않아요.

1. 예외 기록과 한 줄 판정을 corthex-uxui의 검사 보고에 넣어요. Impeccable에서 가져오는 '새 지적만 막기'와 함께 다루는 내용이라 디자인 09단계 PR에 넣어요.
2. 취향 축 세 개(대칭과 비대칭, 정적과 동적, 여유와 빽빽함)를 취향 기록의 태그로 써요. 시안 두 개를 만들 때 한 축만 다르게 하면 투표가 어느 축의 선호인지 읽을 수 있어요 [추정: 효과는 투표를 쌓아 봐야 알아요]. 디자인 09단계 PR의 취향 기록 절차에 넣어요.
3. 겹쳐 놓임, 빈 영역, 5초 넘는 움직임의 일시정지 검사를 새 PR 후보 3(화면 최악 조건 검사)의 범위에 넣어요.
4. 사진 출처 규칙(CC0, CC BY, CC BY-SA, 퍼블릭 도메인만 쓰고 NC·ND는 빼고, 출처는 한 줄로)은 Huashu Design의 자산 규칙과 함께 디자인 09단계 PR에 넣어요.
5. 가져오지 않는 것은 한 화면 한 섹션, 히어로, 연출 자산 번들, Stop 훅이에요. 설치도 하지 않아요. 공개 소개 페이지를 만들 일이 생기면 그 프로젝트 안에만 설치해서 쓰는 선택지로 남겨요.

### 4.2 grill-me와 0단계·01단계

**원본이 하는 일.** 근거는 커밋 `c31e169`의 `skills/productivity/grilling/SKILL.md`와 설명 문서(`docs/productivity/grill-me.md`, `grilling.md`)예요.

- 주제를 결정 나무(design tree)로 봐요. 결정마다 그 결정에 달린 다음 결정이 가지로 붙어요.
- 라운드로 물어요. 앞선 결정이 정해져서 지금 물을 수 있는 질문 전부(frontier)를 한 번에 묻고, 질문마다 번호와 추천 답을 붙여요. 다른 질문의 답에 기대는 질문은 다음 라운드로 넘겨요.
- 사실은 AI가 찾고 결정은 사용자가 해요. 환경에서 알 수 있는 것은 사용자에게 묻지 않아요.
- 물을 것이 없으면 끝나요. 사용자가 이해가 같다고 확인하기 전에는 실행하지 않아요.
- grill-me는 사용자가 직접 불러야만 실행되고 파일을 남기지 않아요. grill-me만 설치하면 동작하지 않고 grilling 스킬이 함께 있어야 해요.
- 설명 문서가 적은 한계는 셋이에요. 사용자가 "동의"만 되풀이하면 결정한 것이 없어요. 어떻게 보이고 느껴져야 하는지처럼 말로 답할 수 없는 질문은 시제품을 보고 답해야 해요. 한 번에 하나씩 묻는 쪽을 더 편하게 여기는 사람이 많아서 그렇게 바꾸는 설정을 둬요.

**지금 우리 0단계와 01단계.**

- 0단계(시작 대화)는 대화 전체를 글자 그대로 남기고 요약을 쓰는 규칙이 있어요([starting-conversation.md](../plugins/corthex/skills/corthex/references/starting-conversation.md)). AI가 무엇을 어떤 순서로 물을지는 정하지 않았어요. 필수 항목과 체크포인트가 없어요.
- 01단계는 준비 단계에서 제품의 목적, 사용자, 바라는 것을 묻고, 정해지지 않은 것을 핫스팟으로 남겨요([01-domain.md](../plugins/corthex/skills/corthex-discover/references/01-domain.md)).

**넣는 방법 (결정).** 원본의 방법을 0단계 참조 문서의 새 절 '묻는 방법'으로 다시 쓰고, 01단계는 그 절을 이름으로 가리켜요.

| 원본의 규칙 | 우리 규칙에 맞춘 모양 | 넣을 곳 |
|---|---|---|
| 결정 나무 | 요약의 안내 목록(제품과 사용자, 문제, 목표와 비목표, 첫 기능, 제약)을 나무의 첫 가지로 삼아요. 필수 항목은 여전히 없어요. 사용자가 건너뛴 가지는 열린 질문으로 남겨요 | 0단계 참조 문서 |
| 라운드 | 글로 하는 대화에서는 서로 기대지 않는 질문만 한 메시지에 번호를 붙여 물어요. 음성 대화에서는 한 번에 하나만 물어요 | 0단계 참조 문서 |
| 질문마다 추천 답 | 추천은 추천이라고 표시해요. 번호를 짚은 답만 그 질문의 결정으로 세요. "다 좋아요" 같은 짧은 답은 질문 하나에만 유효해요(체크포인트의 기존 규칙과 같아요) | 0단계 참조 문서 |
| 사실은 AI가 찾기 | 저장소, 문서, 공식 자료에서 알 수 있는 것은 묻지 않고 찾아서 요약의 '근거'에 출처와 함께 적어요. 하위 에이전트는 호스트에 있을 때만 써요 | 0단계 참조 문서 |
| 말로 답할 수 없는 질문 | 화면의 모양과 느낌 같은 질문은 0단계에서 캐묻지 않아요. 열린 질문에 '09 목업 시안에서 정함'처럼 정할 단계를 적어 넘겨요 | 0단계 참조 문서 |
| 끝내는 조건 | 물을 것이 없으면 AI가 그렇게 말하고 남은 열린 질문을 보여 줘요. 0단계의 끝은 지금처럼 사용자의 넘어가자는 말이에요 | 0단계 참조 문서 |
| 기록 | 원본은 남기지 않아요. 우리는 라운드 전체가 대화 기록에 그대로 남고, 요약의 '결정'에 사용자의 문장과 발화 위치를 인용해요 | 바꾸지 않음 (기존 규칙) |
| 01단계에서 쓰기 | 0단계가 없던 프로젝트의 준비 단계와 핫스팟 정리에 같은 방법을 써요. 핫스팟 하나가 질문 하나예요 | 01단계 참조 문서 |

용어집과 결정 기록을 함께 쓰는 변형(grill-with-docs)은 가져오지 않아요. 01단계의 용어 ID와 기록 스킬의 결정 ID가 이미 그 일을 해요.

CORTHEX 밖의 일(글, 사업 판단)에 원본을 쓰고 싶으면 개인 기기에 설치할 수 있어요. 설치 명령은 원본 README를 따르고, grilling 스킬도 함께 설치해요. 이 선택지는 새 PR 후보 4의 목록에 한 줄로 넣어요.

## 5. 진행 중인 PR에 넣을 것

아래 후보는 새 PR을 만들지 않고 이미 진행 중인 작업에 넣어요.

| PR | 상태 (2026-12-06 확인) | 넣을 후보와 내용 |
|---|---|---|
| 디자인 09단계 PR | 준비 중이고 아직 열리지 않았어요. 비공개 디자인 비교 저장소에서 시안과 조사가 진행 중이에요 | Hallmark: 검사 도구를 보고만 하는 보조 검사로 두고 재현된 결함만 막기. Emil Kowalski 스킬: 실제 크기 시안 전환기, 승인된 취향만 규칙으로 올리기. Stageshow: 촬영 후 자기 검토 도구(Python으로 다시 씀). Impeccable: 규칙별 근거, 새 지적만 막기, 오래된 예외 찾기. Taste Skill: 예외 기록, 한 줄 판정, 취향 축 세 개, 사진 출처 규칙. Huashu Design: 자산의 출처와 라이선스를 먼저 확인하기. Astryx와 Montage: 방법론 후보 |
| 도식 새 형식 PR | 조사 중이고 아직 열리지 않았어요. 조사 폴더에 견본만 있고 분석 글은 아직 없어요 | diagram-design: 유형 목록과 유형별 절차. stack-diagram: 로고 타일 형식. architecture-diagram-generator: 어두운 HTML 한 파일 형식. excalidraw-diagram-skill: 아이디어만 |
| 모바일 QA 기기 절차 PR | 열려 있어요: [Start mobile QA device pools on demand](https://github.com/kodonghui/corthex/pull/240) | agent-device: 비교 측정 뒤 도구 순서에 넣기. mobile-agent-testers: 이미 선택지로 있음. mobile-mcp: 측정 결과에 따라 |

## 6. 새 PR 후보

가치가 큰 순서예요. 형식 검증 PR은 별도 작업자가 만들고 있어서 여기에 넣지 않았어요.

### 새 PR 후보 1. 0단계 시작 대화와 01단계에 질문 방법 넣기

- **저장소:** 공용 corthex
- **바뀌는 파일:** `plugins/corthex/skills/corthex/references/starting-conversation.md`(새 절 '묻는 방법'), `plugins/corthex/skills/corthex-discover/references/01-domain.md`(준비 단계와 핫스팟), 필요하면 `corthex/SKILL.md`의 안내 한 줄, 출처 표기, 두 매니페스트와 모든 스킬의 `metadata.version`, 버전을 적은 문서 쌍, 스킬 본문을 읽는 테스트
- **단계:** 0(시작 대화), 01
- **완료 기준:** 4.2절 표의 규칙 여덟 줄이 참조 문서에 있어요. 0단계의 '필수 항목 없음, 체크포인트 없음'이 그대로예요. 실제 시작 대화 한 번에 적용한 기록이 있어요: 라운드 수, 질문 수, 남은 열린 질문 수, 사용자가 추천과 다르게 답한 수. 저장소 검사 다섯 개가 통과해요.
- **예상 작업량 [추정]:** 반나절. 시범 대화는 따로예요.
- **반론:** 0단계의 장점은 형식 없이 말하는 것이에요. 질문 방법을 넣으면 대화가 심문처럼 되고, 사용자가 '네'로 넘기면 결정처럼 보이는 추천만 쌓여요.

### 새 PR 후보 2. 13단계 발표에 HTML 발표와 영상 경로 잇기

- **저장소:** 공용 corthex
- **바뀌는 파일:** `plugins/corthex/skills/corthex-present/references/13-presentation.md`(경로 선택 표), `corthex-present/SKILL.md`의 안내 한 줄, `plugins/corthex/skills/corthex-uxui/references/tools.md`·`video.md`·`sources.md`(확인 날짜와 라이선스·비용·외부 전송 칸), 버전과 문서 쌍
- **단계:** 13, uxui
- **완료 기준:** 13단계 문서에 세 경로(Marp 슬라이드, HTML 발표, 영상)와 고르는 기준이 있어요. 도구마다 라이선스, 비용, 자료가 기기 밖으로 나가는지가 확인 날짜와 함께 적혀 있어요. Remotion은 회사 규모 조건, OpenMontage는 '따로 설치하는 도구로만'이 적혀 있어요. 영상 프롬프트 목록에서 읽은 장면 패턴이 우리 문장으로 들어가 있고 옮겨 쓴 프롬프트가 없어요. 저장소 검사 다섯 개가 통과해요.
- **예상 작업량 [추정]:** 반나절에서 하루
- **반론:** 도구 표에 HyperFrames, Remotion, Stageshow가 이미 있어요. 발표 연구가 아직 진행 중이라, 끝나기 전에 쓰면 다시 고쳐야 해요.

### 새 PR 후보 3. 화면 최악 조건 검사

- **저장소:** 공용 corthex
- **바뀌는 파일:** `plugins/corthex/skills/corthex-uxui/scripts/page-check.js`와 `interaction-check.py`, `references/checklist.md`, `plugins/corthex/skills/corthex-screen/references/08-screen-states.md`, `plugins/corthex/skills/corthex-build/references/12-qa.md`, `tests/test_uxui.py`, 버전과 문서 쌍
- **단계:** 08, 09, 12, uxui
- **완료 기준:** 다음 조건의 검사나 절차가 있어요: 최악 자료 주입(긴 글, 빈 값, 1,000개 목록), 200% 확대, 레이아웃 이동 기록, 요소끼리 겹쳐 놓임, 빈 영역, 5초 넘는 움직임의 일시정지, 투명도 줄이기와 대비 높이기 설정. 검사마다 결함을 재현하는 시험 자료가 테스트에 있어요. `page-check.js`가 페이지를 읽기만 하는 규칙이 그대로예요. 세 운영체제 CI가 통과해요.
- **예상 작업량 [추정]:** 하루에서 이틀
- **반론:** 디자인 09단계 PR과 같은 파일을 고쳐서 충돌해요. 그 PR이 합쳐진 뒤에 시작해야 해요. 정적 검사로는 긴 목록의 성능 문제를 잡지 못하고, 검사 시간이 늘어요.

### 새 PR 후보 4. 개인 플러그인에 외부 도구 목록과 설치 규칙

- **저장소:** 개인 비공개 플러그인
- **바뀌는 파일:** 개인 설정 스킬의 새 참조 문서 한 개(외부 도구 목록), SKILL.md의 안내 한 줄, 매니페스트 버전과 `metadata.version`, 플러그인 목록 검사 파일
- **단계:** 해당 없음 (개인 규칙)
- **완료 기준:** 기기별 선택 설치 목록이 있어요(apple-design 등 Emil Kowalski 스킬, Impeccable, diagram-design, HyperFrames, grill-me와 grilling, OpenMontage). 규칙이 적혀 있어요: 프로젝트 안에만 설치, 고정 커밋, 사용 통계 끄기, AGPL 도구는 별도 폴더. 물어보고 결제하는 유료 경계가 적혀 있어요: HyperFrames Studio Pro, Open Design 클라우드, phone-harness, Remotion 회사 라이선스. 그 플러그인의 테스트가 통과해요.
- **예상 작업량 [추정]:** 두세 시간
- **반론:** 목록은 금방 낡아요. 그 플러그인에 열려 있는 PR이 있어서 버전 번호를 맞춰야 해요.

**후보에서 뺀 것.** 이 표를 등록부 문서로 유지하고 스킬의 외부 링크마다 등록부 행이 있는지 테스트로 확인하는 안은 뺐어요. 확인 날짜가 낡아도 '확인됨'으로 보이고, 지금도 스킬마다 출처 문서가 그 일을 해요.

## 7. 확인한 것과 확인하지 못한 것

**확인한 것**

- 후보 33개 저장소의 LICENSE 파일(또는 없음), 기본 브랜치의 맨 위 커밋과 날짜를 GitHub API로 읽었어요.
- README, NOTICE, CREDITS, 서드파티 고지 파일에서 자산 조건과 비용 안내를 읽었어요.
- Taste Skill은 SKILL.md(381줄), CHANGELOG, 예시의 CREDITS.md, 이전 버전의 SKILL.md를 읽었어요. grill-me는 스킬 파일 셋과 설명 문서 둘을 읽었어요.
- 우리 쪽은 이 저장소 `main`(커밋 `cb9b1d1`)의 스킬 문서와 검사 스크립트를 읽었어요.
- 디자인 후보는 비공개 디자인 비교 저장소의 조사 글 세 편(Emil Kowalski 스킬, Hallmark, 디자인 스킬 비교)을 받아 썼어요.

**확인하지 못한 것**

- 어떤 후보도 설치하거나 실행하지 않았어요. 가치와 위험 칸은 문서를 읽고 판단한 것이에요.
- 도식 조사, 모바일 QA 비교 측정, 발표 연구의 영상 도구 부분, auto-ontology 보고서, 형식 검증 안은 진행 중이라 결과를 반영하지 못했어요. 그 결과가 나오면 해당 행을 고쳐요.
- wireflow-review, floorplan, REA는 라이선스와 맨 위 커밋만 확인했어요.
- Remotion의 가격 페이지와 자주 묻는 질문, React Bits Pro의 조건, phone-harness의 서비스 약관과 직접 설치 문서는 읽지 않았어요.
- npm 패키지의 라이선스 표기가 저장소와 같은지는 따로 확인하지 않았어요.
- Astryx 자체의 글꼴·아이콘 조건, Open Design과 html-video에 묶인 템플릿 하나하나의 출처는 확인하지 않았어요.
- 법 조항의 풀이는 원문을 읽은 것이고 법률 자문이 아니에요.

## 8. 근거 목록

**우리 저장소**

- [시작 대화 참조 문서](../plugins/corthex/skills/corthex/references/starting-conversation.md), [01단계 참조 문서](../plugins/corthex/skills/corthex-discover/references/01-domain.md)
- [corthex-uxui 도구 표](../plugins/corthex/skills/corthex-uxui/references/tools.md), [영상 참조 문서](../plugins/corthex/skills/corthex-uxui/references/video.md), [검사 목록](../plugins/corthex/skills/corthex-uxui/references/checklist.md), [페이지 검사 스크립트](../plugins/corthex/skills/corthex-uxui/scripts/page-check.js)
- [09단계 목업 참조 문서](../plugins/corthex/skills/corthex-screen/references/09-mockup.md), [08단계 화면 상태 참조 문서](../plugins/corthex/skills/corthex-screen/references/08-screen-states.md)
- [12단계 QA 참조 문서](../plugins/corthex/skills/corthex-build/references/12-qa.md), [기기 에이전트 참조 문서](../plugins/corthex/skills/corthex-build/references/device-agents.md)
- [도식 대상 참조 문서](../plugins/corthex/skills/corthex-diagram/references/targets.md), [13단계 발표 참조 문서](../plugins/corthex/skills/corthex-present/references/13-presentation.md), [컴퓨터와 웹 조작 참조 문서](../plugins/corthex/skills/corthex/references/computer-and-web.md)
- [NOTICE](../NOTICE)

**자세히 읽은 원문**

- Taste Skill: [SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/skills/taste-skill/SKILL.md), [CHANGELOG.md](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/CHANGELOG.md), [이전 버전 v1의 SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/f6831c5df8ad546c2567535442f1691a823868e3/skills/taste-skill-v1/SKILL.md), [예시의 CREDITS.md](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/examples/v2/CREDITS.md)
- grill-me: [grilling 스킬](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/skills/productivity/grilling/SKILL.md), [grill-me 스킬](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/skills/productivity/grill-me/SKILL.md), [grill-me 설명 문서](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/docs/productivity/grill-me.md), [grilling 설명 문서](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/docs/productivity/grilling.md)
- 고지 파일: [Stageshow NOTICE.md](https://github.com/benjitaylor/skills/blob/299140fafd08df55a9c234e610c3f64af3f45531/stageshow/NOTICE.md), [Impeccable NOTICE.md](https://github.com/pbakaus/impeccable/blob/2c8eadfe116fd49e53ac8bc7e0b90495758335e5/NOTICE.md), [HyperFrames CREDITS.md](https://github.com/heygen-com/hyperframes/blob/8e8333e8b9a30104a4af0efac7178f1766ef3eff/CREDITS.md), [diagram-design THIRD_PARTY_LICENSES.md](https://github.com/cathrynlavery/diagram-design/blob/d493a68c765801dc4dd656f023d30534df41f51a/THIRD_PARTY_LICENSES.md), [agent-device THIRD_PARTY_NOTICES.md](https://github.com/callstack/agent-device/blob/202d135063638f128e23cebb018da527110cd6c6/THIRD_PARTY_NOTICES.md)

**후보 저장소 (확인한 커밋)**

- [Nutlope/hallmark](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92)
- [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/f2a50de0df80919bea4a498af1c7d2b38bce5ebf)
- [benjitaylor/skills (Stageshow)](https://github.com/benjitaylor/skills/tree/299140fafd08df55a9c234e610c3f64af3f45531)
- [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/10c940056cce709c05df020b40e7113d62b3a30e)
- [Leonxlnx/taste-skill (Taste Skill)](https://github.com/Leonxlnx/taste-skill/tree/952435f63acece7d2fcb4b4d3c1786c1c43603e0)
- [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/2c8eadfe116fd49e53ac8bc7e0b90495758335e5)
- [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/de4359c6ee6b4f36f9585b7d6c146e26ccb7f2bf)
- [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design/tree/40db3790f842e0cba5898127e7f5b18c558b31aa)
- [React Bits (DavidHDev/react-bits)](https://github.com/DavidHDev/react-bits/tree/5427a690fb5f489113f83cbfbde0f29e7f345e0c)
- [meta/astryx](https://github.com/meta/astryx/tree/d08346fa909c0a5b6e677eda431c725301a4b9b7)
- [원티드 Montage (wanteddev/montage-web)](https://github.com/wanteddev/montage-web/tree/f36c49f9601c4c7bcf046a7bf6ba40cb87233c5a)
- [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design/tree/d493a68c765801dc4dd656f023d30534df41f51a)
- [caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram/tree/1b375941783ff0b1503b91afa079cdf59a966523)
- [Cocoon-AI/architecture-diagram-generator](https://github.com/Cocoon-AI/architecture-diagram-generator/tree/4b9087d55268c79a935105439dbcd37b630fc3f3)
- [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill/tree/8646fcc9f74f38539c6cdb4c969723336a96ddcd)
- [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/8e8333e8b9a30104a4af0efac7178f1766ef3eff)
- [Remotion (remotion-dev/remotion)](https://github.com/remotion-dev/remotion/tree/e23559c407c47c3bd79fc147e2ff16d621fad9fb)
- [nexu-io/html-video](https://github.com/nexu-io/html-video/tree/ae9a8cd3a7ec07daaf36d91e5f8ae020f971b631)
- [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos/tree/92aee2f586ac0715cb3cbcb6384834f98a33383d)
- [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745)
- [nexu-io/openmotion](https://github.com/nexu-io/openmotion/tree/c6e3feca2e6c2bd4a8f940d43b9792cc0c9eaa43)
- [callstack/agent-device](https://github.com/callstack/agent-device/tree/202d135063638f128e23cebb018da527110cd6c6)
- [pierridotite/mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers/tree/67d5d60fd38543943592c2d45bb9b15c45afb416)
- [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp/tree/d1e946953e533dfa047932b2b1b998fe944323e7)
- [phone-harness/mcp](https://github.com/phone-harness/mcp/tree/88eb1cb46bf0f9dcff3e4b031e9b05f2d2b2f49e)
- [mattpocock/skills (grill-me)](https://github.com/mattpocock/skills/tree/c31e1691f9d22911b0819d8bf8e4624fdf190a9f)
- [openai/mcpfs](https://github.com/openai/mcpfs/tree/48b359f59fb58b7d679594d42dadaa205fd2e62c)
- [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop/tree/0cb38a8aa9f52837420cd891da51698d7fea81e4)
- [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology/tree/63383ad84f660c3e5ca8bf85d6df22cc46c7312e)
- [cursor/plugins (create-formal-verification-skill)](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053)
- [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review/tree/094b1c6f12b0368d8e38e511cb66190bc9587eaf)
- [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan/tree/94f81b463b7617e06d873ac71323ce71644c8399)
- [morluto/rea (REA)](https://github.com/morluto/rea/tree/67bc13b79f9e3899bb3adcb9aa27a8d6bb835aeb)
