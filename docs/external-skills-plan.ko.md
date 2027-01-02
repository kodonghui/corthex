# 외부 스킬·도구 통합 결정표와 계획

[English](external-skills-plan.md)

밖에서 모은 스킬과 도구 33개를 CORTHEX에 어떻게 들일지 정한 표와, 그 결정에서 나온 PR 계획이에요. 2026-12-19에 네 행을 더했어요(2.7절). 조사 기록이고, 코드 변경은 이 문서가 적은 PR에서 해요.

- **확인한 날:** 2026-12-06 (UTC, 한국 시간으로 2026-12-07 새벽). 라이선스는 저장소마다 LICENSE 파일을 GitHub API로 읽어서 확인했고, 표에 확인한 커밋을 적었어요.
- **결정 권한:** 도구별 결정은 사용자가 이 조사에 맡겼어요(조율 세션이 전한 지시, 한국 시간 2026-12-07 01:49). 그래서 결정 칸은 추천이 아니라 결정이에요. 측정이나 다른 조사를 기다리는 행은 그렇게 적었어요.
- **하지 않은 것:** 2026-12-06에 이 문서를 쓴 조사에서는 어떤 후보도 설치하지 않았고 후보의 스크립트를 실행하지 않았어요. 2026-12-19 전까지 실제로 돌려 본 것은 별도 조사 셋뿐이에요: wireflow-review의 예제 HTML 한 파일(외부 통신을 막은 헤드리스 브라우저), Floorplan의 스크립트(임시 폴더의 사본에서, 여덟 실행은 네트워크가 없는 네임스페이스에서, 지도 서버 한 실행은 네트워크가 있는 상태에서 네트워크 호출을 기록하며), REA(네트워크를 끊은 컨테이너와 가짜 홈 폴더). 사용자의 실제 설정은 바꾸지 않았고 유료 가입도 하지 않았어요.
- **2026-12-19에 돌린 것:** `corthex-uxui` 시험이 3.4절의 해당 행에 적은 도구 가운데 일부를 임시 폴더에 설치해 돌렸어요(어느 것을 어떻게 했는지는 그 행에 있어요). 네트워크를 끄고 첫 실행을 한 것은 Impeccable뿐이에요(3.4절).
- **고친 내용:** 처음 쓴 뒤에 별도 조사 셋(wireflow-review, Floorplan, REA)의 결과(2.7절, 3.1절, 3.4절, 4.3~4.5절), 출처 확인 규칙(3절), 새 PR 후보의 진행 상태(6절)를 더했어요. 2026-12-19에는 `corthex-uxui` 시험 결과(1절, 2.7절, 3.1절, 3.4절)를 더했어요.
- **표기:** [추정]이 없는 문장은 원문이나 명령 출력에서 확인한 것이에요. 법 조항의 풀이는 [해석]으로 표시했고 법률 자문이 아니에요.

> **대체 결정 (2026-12-09 KST, core 0.25.0):** 아래 2026-12-06 발표·영상 도구 결정은 영상 제작에 대해서는 새 [영상 스킬](../plugins/corthex/skills/corthex-video/SKILL.md)이 대체합니다. 콘티·장면 문서 합의 후 생성 이미지·촬영·실제 화면 녹화를 바탕으로 제작하고, 코드는 승인된 원본 위의 글자·숫자·자막·타이밍 합성 및 승인받은 정보 도식에만 씁니다. HyperFrames는 합성 선택지이며 기본 장면 생성 도구가 아닙니다. 발표 전체와 덱 형식 선택은 [발표 스킬](../plugins/corthex/skills/corthex-present/SKILL.md), 화면 구현·UI 모션은 `corthex-uxui`의 역할입니다. 아래 표는 당시 판단을 기록한 것입니다.

> 핵심 0.52.0에서는 [영상 제작 경로](../plugins/corthex/skills/corthex-video/SKILL.md)와 공통 시각표를 사용합니다. Blender 3D, 생성 모델, 촬영·녹화, 모션그래픽, 혼합 경로를 다루고, 필요한 곳에 Python 검사와 설치된 Blender 또는 FFmpeg를 씁니다. 외부 편집 도구는 약관과 권한에 따라 선택해서 쓸 수 있습니다.

## 1. 결론

- **포크해서 합치기(b)는 하나도 없어요.** 핵심 플러그인은 스킬 문서와 Python 표준 라이브러리 스크립트만 담기 때문에 Node로 만든 도구를 합칠 수 없어요. 포크는 원본을 계속 따라가야 하는 비용도 만들어요. 후보들에서 필요한 것은 규칙과 절차였고, 그것은 우리 문장으로 다시 쓰면 돼요.
- **그대로 의존(a):** Hallmark의 검사 도구(고정 커밋, 보조 검사), Stageshow, Astryx와 Montage(제품의 npm 의존), HyperFrames, Remotion(회사 규모 조건), agent-device, mobile-agent-testers, mobile-mcp(측정 뒤), agent-desktop(이미 반영), OpenMontage(따로 설치하는 도구로만). 결정은 (c)이지만 개인 기기에 따로 설치해 쓰는 것은 (a)로 허용한 행이 다섯이에요: grill-me, emilkowalski/skills, Impeccable, diagram-design, Floorplan.
- **우리 것으로 다시 만들기(c):** grill-me의 질문 방법, emilkowalski/skills의 네 가지, Impeccable의 검사 보고 방식, Taste Skill의 검사 방식과 취향 축, Huashu Design의 자산 규칙, 도식 후보 네 개의 형식과 아이디어, 영상 프롬프트 목록의 장면 패턴, wireflow-review의 아이디어(흐름 그래프 검사, 눌러 걷는 와이어프레임, TC 초안), Floorplan의 아이디어(계약과 코드의 차이 검사, 화면별 의존 보드, 호출자나 테스트가 없는 API 찾기), REA의 아이디어(근거 기록 방식, 출처 확인 절차, 설치·제거 왕복 시험), beautifului.dev의 AI 제품 부품(제품에 복사), Google DESIGN.md의 프로젝트 규칙 파일 형식(CLI 보류).
- **넣지 않기(d):** UI UX Pro Max, Open Design, React Bits(하네스에는), html-video, openmotion, phone-harness, mcpfs(보류), HotGaze(설치는 당분간 넣지 않고 참고용 목록), 21st.dev(설치는 넣지 않고 찾아보기용 목록).
- **다른 작업이 정해요:** auto-ontology(연구 담당), create-formal-verification-skill(형식 검증 작업).
- **라이선스 게이트에 걸린 것:** LICENSE 파일이 어디에도 없는 저장소 둘(excalidraw-diagram-skill, wireflow-review)은 코드와 문장을 복사하지 않아요. AGPL-3.0인 OpenMontage는 코드를 섞지 않아요. React Bits와 Remotion은 상용 조건이 붙어 있어서 3.2절에 원문을 옮겼어요.
- **설치하거나 실행하기 전에 출처를 확인해요.** REA 평가에서 나온 절차를 게이트의 다섯째 규칙으로 넣었어요(3절). 결정표의 공통 칸으로는 넣지 않았고, 이유와 반론은 3.4절에 있어요.
- **새 PR 후보는 여덟이에요**(6절). 1(0단계·01단계의 질문 방법), 2(13단계의 발표·영상 경로), 4(개인 플러그인의 외부 도구 목록)는 PR 초안이 열렸어요. 3(화면 최악 조건 검사)은 디자인 09단계 PR 뒤로 미룬 계획이에요. 5(흐름 전환 목록과 그래프 검사), 6(외부 도구를 들이기 전의 출처 확인 절차), 7(스터디 문서의 근거 기록 칸과 '모르는 것' 절), 8(계약과 코드의 차이 검사)은 별도 조사 셋에서 나온 새 후보이고 아직 맡기지 않았어요. 형식 검증 PR은 따로 진행 중이에요.

## 2. 결정표

결정 기호는 넷이에요.

| 기호 | 뜻 |
|---|---|
| a | 그대로 의존. 플러그인 마켓플레이스나 npm으로 설치하고, 우리 저장소에 사본을 두지 않음 |
| b | 포크해서 합치기. 비공개 저장소에서만 |
| c | 우리 것으로 다시 만들기. 규칙·절차·형식을 우리 문장과 우리 스크립트로 다시 씀 |
| d | 넣지 않기 |

'넣을 곳'의 공용 corthex는 이 저장소의 공용 플러그인이고, 개인 비공개 플러그인은 사용자 한 사람의 기기·계정 규칙을 담는 별도 비공개 플러그인이에요. 단계는 CORTHEX의 0~13단계(0은 시작 대화)와 스킬 이름(uxui, diagram, study)이에요. 'PR 링크' 칸에는 그 행이 가리키는 PR 가운데 열려 있는 것만 적었어요(2026-12-06 UTC에 GitHub에서 확인). 비어 있으면 그 행의 PR이 아직 열리지 않았거나 PR이 없다는 뜻이에요. 형식 검증 행에는 그 PR의 시범 PR과 시범에서 나온 버그 이슈도 적었어요. 비공개 저장소의 PR과 이슈는 이름만 적고 링크는 달지 않았어요.

### 2.1 디자인

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | a + c | AI가 만든 티를 찾는 검사(sloplint)는 Node 스크립트라서, Python 표준 라이브러리만 쓰는 핵심 플러그인에 넣을 수 없어요. 고정 커밋으로 받아 보조 검사로만 돌리고, 한국어 화면에 맞는 규칙은 우리 검사에 다시 만들어요. | 공용 corthex (corthex-uxui 도구 표, corthex-screen 09) | 09, uxui | 높음. 시안 13개에 같은 검사를 돌린 결과가 이미 있어요. | 무료. Node와 Chromium이 필요해요. 8개 폭을 렌더링해서 검사 시간이 늘어요. | 한국어 문장 속 영문 약어를 대문자 남용으로 잘못 잡아요(Hallmark 시안 두 개에서 5건씩). Hallmark 고유 형식(서명, 토큰 표기)을 강제하면 다른 방법론이 불리해요. | 디자인 09단계 PR에 포함 | [Propose source-checked mockups, blind design comparison and front-end handoff](https://github.com/kodonghui/corthex/pull/241) [추정] |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | c (+ a 개인) | 스킬 21개 가운데 우리에게 없는 것은 넷이에요. 시안을 실제 크기로 바꿔 보기(prototype), 승인된 취향만 규칙으로 올리기(learn-taste), 최악 자료 주입(break-ui), 레이아웃 이동 재현(fix-layout-shift)이에요. 곡선과 시간 규칙은 corthex-uxui와 겹치거나 부딪혀서 우리 기준을 유지해요. | 공용 corthex (규칙을 우리 문장으로 다시 씀), 개인 비공개 플러그인 (apple-design 같은 스킬의 선택 설치 목록) | 08, 09, 11, 12, uxui | 높음. 평가 시안에서 200% 확대 시 깨짐 38곳과 1,000개 목록 문제를 찾았어요. | 무료. | 투표 한 번을 전체 규칙으로 일반화할 수 있어요(learn-taste). 시안 수 기본값(3~5개)과 선택 뒤 시안 삭제는 우리 기록 규칙과 부딪혀요. | 디자인 09단계 PR에 포함, 새 PR 후보 3 (화면 최악 조건 검사, 계획으로 둠), 새 PR 후보 4 (개인 플러그인 도구 목록) | [Propose source-checked mockups, blind design comparison and front-end handoff](https://github.com/kodonghui/corthex/pull/241) [추정], 개인 비공개 플러그인 PR |
| [benjitaylor/skills (Stageshow)](https://github.com/benjitaylor/skills) | a (등재됨) + c | corthex-uxui 도구 표에 선택 도구로 이미 있어요. 촬영 스크립트(film.mjs)는 Stageshow 전용 요소만 찍어서 일반 화면에는 못 써요. 같은 방식을 Python으로 다시 쓴 '촬영 후 자기 검토' 도구가 디자인 비교 작업에서 만들어지는 중이에요. | 공용 corthex (corthex-uxui) | 09, 13, uxui | 중간. | 무료. React 18 이상, Node, 로컬 Chrome이 필요해요. `skills` CLI는 끄지 않으면 익명 사용 통계를 보내요. | 스킬 설명이 모든 가짜 UI 요청에 켜지게 쓰여 있어서 09단계 목업과 섞일 수 있어요. | 디자인 09단계 PR에 포함 | [Propose source-checked mockups, blind design comparison and front-end handoff](https://github.com/kodonghui/corthex/pull/241) [추정] |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | d | 업종·스타일·색·글꼴을 표에서 골라 주는 추천 도구예요. 우리 09단계는 프로젝트 토큰과 08 화면 정의가 먼저라서 추천 표가 기준을 대신할 수 없어요. 비교 시안 하나를 만드는 중이라 그 결과만 받아요. | 넣지 않음 (비교 시안은 디자인 비교 작업에 있음) | 09 | 낮음. | 무료. | 추천 표의 항목 수가 품질 근거처럼 보일 수 있어요. | 없음 |  |
| [Leonxlnx/taste-skill (Taste Skill)](https://github.com/Leonxlnx/taste-skill) | c (일부), 설치는 d | 현재 버전(2.5.1)은 회사 소개 웹사이트만 만드는 스킬이에요. '한 화면에 한 섹션', 히어로, 반복 연출은 자료가 많은 업무 화면과 부딪혀요. 검사 방식 넷(예외를 이유와 함께 기록, 한 줄 판정, 겹침·빈 영역 검사, 5초 넘는 움직임의 일시정지 검사), 사진 출처 규칙, 이전 버전의 취향 축 3개를 우리 문장으로 다시 써요. 자세한 내용은 4절에 있어요. | 공용 corthex (corthex-uxui 검사 보고, corthex-screen 09의 취향 기록) | 09, 12, uxui | 중간. | 무료. Node 22 이상과 Chrome 계열 브라우저가 필요해요. 저장소 파일이 1,665개예요. | 스킬 frontmatter에 Stop 훅이 있어서 설치하면 작업을 끝낼 때마다 게이트 스크립트가 돌아요. 스킬 설명이 모든 랜딩 페이지 요청에 켜지게 쓰여 있어요. 묶여 있는 사진의 권리가 스킬 라이선스와 달라요. | 디자인 09단계 PR에 포함, 새 PR 후보 3 (화면 최악 조건 검사, 계획으로 둠) | [Propose source-checked mockups, blind design comparison and front-end handoff](https://github.com/kodonghui/corthex/pull/241) [추정] |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | c (+ a 개인) | 검사 결과를 규칙별 근거와 함께 남기고, 새로 생긴 지적만 막고, 오래된 예외를 찾아내는 방식이 우리 검사에 없어요. 그 방식만 우리 검사 보고에 다시 만들어요. 스킬 전체를 넣으면 corthex-uxui와 역할이 겹쳐요. | 공용 corthex (corthex-uxui 검사 보고), 개인 비공개 플러그인 (선택 설치 목록) | 09, 12, uxui | 높음. Hallmark 검토가 참고 목록 8개 가운데 첫째로 꼽았어요. | 무료. | 브라우저 확장 부분에 MPL-2.0 파일과 OFL 글꼴이 있어요. 그 부분을 복사하면 조건이 달라져요. | 디자인 09단계 PR에 포함, 새 PR 후보 4 (개인 플러그인 도구 목록) | [Propose source-checked mockups, blind design comparison and front-end handoff](https://github.com/kodonghui/corthex/pull/241) [추정], 개인 비공개 플러그인 PR |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) | d | 스킬이 아니라 협업 디자인 작업 공간(앱)이에요. 하네스는 자체 서비스나 앱을 더하지 않아요. 필요하면 사용자가 따로 쓰는 도구로 남겨요. | 넣지 않음 | 09 | 낮음. | 로컬 사용은 무료. README에 유료 클라우드 요금제 안내(첫 달 8달러)가 있어요. | 클라우드 경로를 쓰면 자료가 기기 밖으로 나가요. | 없음 |  |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | c | 자산(로고·사진)의 출처와 라이선스를 먼저 확인하는 규칙과, 디자인 방향 후보를 실제로 렌더링해 비교하는 절차만 가져와요. 스킬 본문이 중국어라서 그대로 넣으면 '스킬 글은 영어' 규칙에 어긋나요. | 공용 corthex (corthex-screen 09) | 09, 13 | 중간. | 무료. 핵심 경로는 로컬에서 돌고, 클라우드 기능은 선택이에요(README). | 사진을 외부 사이트에서 받아 와요. 사진마다 조건이 달라요. | 디자인 09단계 PR에 포함 | [Propose source-checked mockups, blind design comparison and front-end handoff](https://github.com/kodonghui/corthex/pull/241) [추정] |
| [React Bits (DavidHDev/react-bits)](https://github.com/DavidHDev/react-bits) | d (제품에서만 a) | 라이선스가 컴포넌트 자체의 재배포를 금지해요. 공개 플러그인에 코드나 포팅한 버전을 넣을 수 없어요. 제품 화면에 필요한 컴포넌트를 그 프로젝트에 설치해 쓰는 것은 허용돼요. | 넣지 않음 (제품 프로젝트가 직접 의존) | 11 | 낮음. 업무 화면에는 장식 동작이 거의 필요 없어요 [추정]. | 무료판. Pro는 유료(한 번 결제, README)이고 조건은 확인하지 않았어요. | 번들이나 포팅한 버전으로 재배포하면 조건 위반이에요. | 없음 |  |
| [meta/astryx](https://github.com/meta/astryx) | a | 컴포넌트 150개 이상과 테마를 가진 디자인 시스템이에요. 하네스의 기본 바탕(IBM Carbon)은 바꾸지 않고, 09단계에서 비교할 방법론 후보로만 둬요. 비교 시안이 이미 있어요. | 공용 corthex (corthex-screen 09의 방법론 후보), 제품 프로젝트의 npm 의존 | 09, 11 | 중간. | 무료. React 19 이상이 필요해요. | 베타라서 API가 바뀔 수 있어요. 미리 컴파일된 CSS의 색 값 때문에 sloplint 막는 등급 지적이 478건 나왔고, 오탐인지 확인이 필요해요. | 디자인 09단계 PR에 포함 | [Propose source-checked mockups, blind design comparison and front-end handoff](https://github.com/kodonghui/corthex/pull/241) [추정] |
| [원티드 Montage (wanteddev/montage-web)](https://github.com/wanteddev/montage-web) | a | 한국어 서비스에서 쓰는 디자인 시스템이라서 한글 글꼴과 줄바꿈 기준을 볼 수 있어요. 방법론 후보로만 둬요. | 공용 corthex (corthex-screen 09의 방법론 후보), 제품 프로젝트의 npm 의존 | 09, 11 | 중간. | 무료. | 시안은 테마 패키지 4.4.0의 토큰만 썼어요. 컴포넌트 패키지는 검증하지 않았어요. | 디자인 09단계 PR에 포함 | [Propose source-checked mockups, blind design comparison and front-end handoff](https://github.com/kodonghui/corthex/pull/241) [추정] |

### 2.2 도식

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | c (+ a 개인) | 54가지 유형 목록과 유형마다의 그리는 절차를 corthex-diagram의 형식 표에 합쳐요. 우리 도식은 Mermaid 우선, 한 가지 시각 문법, diagram-check 검사가 기준이에요. HTML과 SVG 한 파일로 그리는 방식 전체를 넣으면 기준이 둘이 돼요. | 공용 corthex (corthex-diagram), 개인 비공개 플러그인 (선택 설치 목록) | diagram | 중간 이상 [추정]. 도식 새 형식 PR은 열려 있고(5절), 그 내용과 도식 조사의 결과는 이 행에 반영하지 않았어요. | 무료. | 브랜드 로고는 각 회사의 상표예요. 로고 파일을 우리 저장소에 복사하지 않아요. | 도식 새 형식 PR에 포함, 새 PR 후보 4 (개인 플러그인 도구 목록) | [corthex-diagram에 노선도·층 쌓기·쓰기·읽기 행렬 형식 추가](https://github.com/kodonghui/corthex/pull/246) [추정], 개인 비공개 플러그인 PR |
| [caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram) | c (설치는 d) | '기술 스택을 로고 타일로 그리는 형식'만 형식 표에 넣어요. 스킬은 공식 로고를 네트워크에서 받아 오고, 그린 뒤 공개 갤러리에 올릴지 한 번 물어요. 요청이 없으면 아무것도 기기 밖으로 내보내지 않는 하네스 규칙과 방향이 달라요. | 공용 corthex (corthex-diagram, 형식만) | diagram | 중간. | 무료. | 공식 로고는 각 회사의 상표예요. 공개 갤러리에 올리면 그림, 제목, 기술 스택이 공개돼요. | 도식 새 형식 PR에 포함 | [corthex-diagram에 노선도·층 쌓기·쓰기·읽기 행렬 형식 추가](https://github.com/kodonghui/corthex/pull/246) [추정] |
| [Cocoon-AI/architecture-diagram-generator](https://github.com/Cocoon-AI/architecture-diagram-generator) | c (형식만) | 어두운 테마 HTML 한 파일에 복사·PNG·PDF 버튼을 넣는 방식이에요. 형식 후보로만 비교하고 설치하지 않아요. 마지막 커밋이 2026-05-13이에요. | 공용 corthex (corthex-diagram, 형식만) | diagram | 낮음. | 무료. Claude 앱에 zip을 올려 쓰는 방식이에요. | 낮음. | 도식 새 형식 PR에 포함 | [corthex-diagram에 노선도·층 쌓기·쓰기·읽기 행렬 형식 추가](https://github.com/kodonghui/corthex/pull/246) [추정] |
| [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill) | c (아이디어만) | LICENSE 파일이 없어서 코드와 문장을 복사할 수 없어요. '모양이 개념을 닮게 그린다'는 생각과, 렌더링해서 스스로 확인하는 절차만 참고해요. 확인 절차는 우리 diagram-check가 이미 해요. | 공용 corthex (corthex-diagram, 아이디어만) | diagram | 낮음. | 무료. | 라이선스가 없으면 저작권이 저자에게 그대로 있어요. 복사와 포크 배포가 안 돼요. | 도식 새 형식 PR에 포함 | [corthex-diagram에 노선도·층 쌓기·쓰기·읽기 행렬 형식 추가](https://github.com/kodonghui/corthex/pull/246) [추정] |

### 2.3 발표·영상

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | a (등재됨) | corthex-uxui 도구 표의 첫 선택이에요. 13단계 문서에는 연결이 없어서 발표 경로에서 찾기 어려워요. 슬라이드 스킬과 발표 영상 경로를 13단계에 이어요. | 공용 corthex (corthex-present, corthex-uxui), 개인 비공개 플러그인 (설치 목록) | 13, uxui | 높음. | 로컬 렌더링은 무료. Node.js 22.19 이상과 FFmpeg가 필요해요. Studio 앱의 Pro 요금제는 월 25달러(선택, README). | 카탈로그 블록 일부에 GSAP(표준 라이선스, OSI 오픈소스 아님)와 출처를 확인 중인 그림이 있어요. 자주 배포돼서 버전 고정이 필요해요. | 새 PR 후보 2 (발표·영상 경로), 새 PR 후보 4 (개인 플러그인 도구 목록) | [13단계 발표에 인터랙티브 HTML 발표와 영상 경로 추가](https://github.com/kodonghui/corthex/pull/245), 개인 비공개 플러그인 PR |
| [Remotion (remotion-dev/remotion)](https://github.com/remotion-dev/remotion) | a (조건부, 등재됨) | 개인과 직원 3명 이하 영리 조직은 무료이고, 그보다 큰 영리 조직은 회사 라이선스를 사야 해요. 하네스는 코드를 넣지 않고 조건만 안내해요(이미 도구 표에 있음). React 팀이거나 데이터로 영상을 많이 만들 때만 골라요. | 공용 corthex (corthex-uxui 도구 표의 조건 문구) | 13, uxui | 낮음. 지금 첫 선택은 HyperFrames예요. | 조건에 따라 유료. 가격 페이지는 확인하지 않았어요. | 5.0에서 라이선스가 바뀐다고 LICENSE.md가 예고해요. 외주 고객사가 직원 4명 이상 영리 조직이면 고객사 쪽 라이선스가 필요할 수 있어요 [추정: FAQ 미확인]. | 새 PR 후보 2 (발표·영상 경로) | [13단계 발표에 인터랙티브 HTML 발표와 영상 경로 추가](https://github.com/kodonghui/corthex/pull/245) |
| [nexu-io/html-video](https://github.com/nexu-io/html-video) | d | 여러 렌더링 엔진 위의 상위 계층을 내세우지만, 지금 구현된 엔진은 HyperFrames 하나예요(README). 우리는 HyperFrames를 직접 쓰기 때문에 계층이 하나 더 필요하지 않아요. | 넣지 않음 | 13 | 낮음. | 무료. 배경 음악과 내레이션 생성은 외부 서비스(선택)예요. | 낮음. | 없음 |  |
| [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) | c (패턴만) | 영상 프롬프트 703개를 모은 목록이에요. 목록은 MIT지만 프롬프트와 영상은 각 제작자의 것이라고 README가 밝혀요. 프롬프트를 옮기지 않고, 장면 구성 패턴만 분석해서 우리 장면 문법에 우리 문장으로 보태요. | 공용 corthex (corthex-uxui의 video.md) | 13, uxui | 중간. | 무료. | 프롬프트 문장을 그대로 넣으면 제작자의 저작권을 침해해요. | 새 PR 후보 2 (발표·영상 경로) | [13단계 발표에 인터랙티브 HTML 발표와 영상 경로 추가](https://github.com/kodonghui/corthex/pull/245) |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | a (별도 도구로만), 하네스에는 d | AGPL-3.0이에요. 코드를 고쳐 합치거나 포크를 배포하면 전체를 같은 라이선스로 공개해야 해요. Apache-2.0인 하네스에 넣을 수 없어요. 따로 설치해 실행하는 도구로만 쓰고, 기법이 필요하면 코드를 보지 않고 우리 문장으로 다시 써요. | 공용 corthex (13단계 도구 표에 따로 설치하는 도구로 이름, 라이선스, 조건만). 개인 비공개 플러그인 (선택 도구 목록 한 줄, 별도 폴더에서 실행) | 13 | 중간 [추정]. 조사·대본·소재·편집을 한 번에 돌리는 파이프라인이에요. | 무료 경로가 있어요(Piper 내레이션, 무료 소재). 생성 모델 API는 유료(선택)예요. Python, Node, FFmpeg를 설치해요. | 공개 의무 범위는 아래 3.3. 소재 사이트(Pexels, Pixabay, Unsplash 등)마다 이용 조건이 따로 있어요. | 새 PR 후보 2 (발표·영상 경로), 새 PR 후보 4 (개인 플러그인 도구 목록) | [13단계 발표에 인터랙티브 HTML 발표와 영상 경로 추가](https://github.com/kodonghui/corthex/pull/245), 개인 비공개 플러그인 PR |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | d | 기본 연결이 그 회사의 클라우드 MCP(OAuth 로그인)예요. 참고 영상과 브랜드 자료가 기기 밖으로 나가요. 로컬 실행은 README가 보관된 예전 방식이라고 적어요. Motion.md(샷 순서·시간·전환을 적는 형식)는 우리 장면 표와 역할이 같아요. | 넣지 않음 | 13 | 낮음. | 도구는 무료. 생성 모델 키는 사용자가 부담해요. | 외부 전송. 다른 사람의 영상을 다시 만드는 용도라서 원본 영상의 저작권 문제가 생길 수 있어요. | 없음 |  |

### 2.4 모바일 QA

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [callstack/agent-device](https://github.com/callstack/agent-device) | a | 화면 읽기와 누르기를 CLI와 MCP로 주는 기기 계층이에요. 개인 서버의 Android 에뮬레이터에서 0.21.46이 동작했고 열기·화면 읽기·누르기가 각각 2~5초 걸렸어요. 2017년형 맥(Xcode 15.2)의 iOS 시뮬레이터에서는 실행기 빌드가 실패했어요. 다른 방식과의 비교 측정이 진행 중이라 도구 순서는 측정 뒤에 정해요. | 공용 corthex (corthex-build의 device-agents.md 도구 순서), 개인 비공개 플러그인 (기기 정책) | 12 | 높음 [추정: 비교 측정 전]. | 무료. Node.js 22.12 이상이 필요해요. | 구형 맥에서는 iOS를 쓸 수 없어요. 자주 배포돼요. | 비교 측정 후 후속 PR (6절) |  |
| [pierridotite/mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) | a (등재됨) | GitHub 공개 러너에서 페르소나별 탐색 테스트를 돌려요. 12단계 문서에 탐색 테스트의 선택지로 이미 있어요. 공개 저장소와 구독 토큰 시크릿이 필요해서, 제품 코드와 고객 자료를 넣지 않는 조건이 붙어요. | 공용 corthex (corthex-build의 12-qa.md) | 12 | 중간. | 공개 저장소의 러너는 무료. 모델 비용은 구독이나 API로 내요(README: 기기 하나에 약 0.15~0.55달러). | 공개 저장소에 앱 빌드가 올라가요. 찾은 것의 다수가 오탐일 수 있어요(우리 12단계 문서의 시범 실행에서 71%). | 이미 등재됨. 새 PR 없음 |  |
| [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) | a 후보 (측정 중) | 접근성 스냅숏과 좌표 누르기를 MCP로 줘요. 같은 데모 앱과 같은 테스트 케이스로 비교 측정에 넣었고 결과가 아직 없어요. 핵심 플러그인은 MCP 서버를 담지 않으니, 넣더라도 사용자가 설치한 도구로만 적어요. | 공용 corthex (corthex-build의 device-agents.md, 측정 결과에 따라) | 12 | 정하지 못함. 측정 결과가 필요해요. | 로컬 사용은 무료. 클라우드 기기는 별도 유료 서비스예요. | 측정 결과가 없어요. | 비교 측정 후 후속 PR (6절) |  |
| [phone-harness/mcp](https://github.com/phone-harness/mcp) | d (유료, 참고만) | 그 회사의 클라우드 기기를 빌려 쓰는 유료 서비스의 연결기예요. 구독 한도 안에서만 시험한다는 사용자 결정과 맞지 않아요. | 넣지 않음 | 12 | 낮음. | 유료. README: 클라우드 Android 에뮬레이터는 무료로 시작한 뒤 기기 1분에 5센트, 클라우드 iPhone은 월 80달러(eSIM 포함 100달러), 연간 결제는 20% 할인. iPhone 예약에는 기기당 20달러 보증금(환불 가능). | 결제가 생기고, 화면과 조작이 외부 서비스로 나가요. | 없음 |  |

### 2.5 기획·시작 대화

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [mattpocock/skills (grill-me)](https://github.com/mattpocock/skills) | c (+ a 개인) | 계획을 질문으로 끝까지 캐묻는 스킬이에요. grill-me 파일은 'grilling 스킬을 불러라' 한 줄이고, 방법은 grilling 스킬(1,899바이트)에 있어요. 방법이 짧아서 의존하는 것보다 다시 쓰는 것이 싸요. 그대로 쓰면 세 가지를 고쳐야 해요. 파일을 남기지 않아서 사용자의 말이 기록되지 않아요. '네'가 추천안의 승인이 되게 질문을 쓰라고 해요. 사실 확인을 하위 에이전트에 맡기라고 하는데 핵심 플러그인은 에이전트를 담지 않아요. 그래서 0단계 참조 문서에 '묻는 방법'으로 다시 써요. 구체안은 4.2절에 있어요. | 공용 corthex (corthex 스킬의 시작 대화 참조 문서, corthex-discover 01), 개인 비공개 플러그인 (CORTHEX 밖의 일에 쓰는 선택 설치 목록) | 0 (시작 대화), 01 | 높음. 0단계에는 지금 AI가 무엇을 어떤 순서로 물을지 정한 방법이 없어요. | 무료. | 질문이 많아지면 사용자가 '네'로 넘기는 수동적 승인이 늘 수 있어요(원본 문서도 실패 유형으로 적어요). 음성 대화에서는 한 번에 여러 질문을 듣고 답하기 어려워요. | 새 PR 후보 1 (질문 방법), 새 PR 후보 4 (개인 플러그인 도구 목록) | [시작 대화와 도메인 발견 단계의 질문 방법 추가](https://github.com/kodonghui/corthex/pull/243), 개인 비공개 플러그인 PR |

### 2.6 기타

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [openai/mcpfs](https://github.com/openai/mcpfs) | d (보류) | README가 개발자 데모이고 운영용이 아니라고 밝혀요. Rust 빌드와 Linux FUSE가 필요해요. MCP 도구를 셸 명령으로 바꾸는 생각은 토큰 절약 연구와 이어지지만, 지금 넣을 근거가 없어요. 운영용으로 바뀌거나 토큰 절감을 측정하면 다시 봐요. | 넣지 않음 | 해당 없음 | 낮음(지금). | 무료. Rust와 OpenSSL 헤더로 직접 빌드해요. | 마운트하는 순간 서버의 목록을 처리해요. README가 신뢰하는 MCP 서버에만 쓰라고 적어요. | 없음 |  |
| [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) | a (끝남) | 공용 하네스의 컴퓨터·웹 조작 참조 문서에 이미 있고, 개인 비공개 플러그인 0.2.1에 기기별 규칙으로 병합됐어요. 더 할 일이 없어요. | 공용 corthex (computer-and-web.md), 개인 비공개 플러그인 (기기별 규칙) | 11, 12 | 반영 끝. | 무료. npm으로 설치해요. | 낮음. | 없음 |  |
| [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) | 연구 담당에게 | 메모리·온톨로지 연구 담당이 조사 중이고 보고서를 쓰는 단계예요. 이 표에서는 결정하지 않아요. | 연구 결과에 따름 | 해당 없음 (메모리 연구) | 연구 결과에 따름. | 확인하지 않았어요. | 확인하지 않았어요. | 없음 |  |
| [cursor/plugins (create-formal-verification-skill)](https://github.com/cursor/plugins) | 형식 검증 작업에서 결정 | 별도 작업자가 형식 검증 안내를 초안 PR로 열었어요(6절). 결정은 그 PR에서 내리고, 이 표에는 라이선스만 적어요. | 형식 검증 작업의 결정에 따름 | 형식 검증 작업의 결정에 따름 | 형식 검증 작업의 결정에 따름. | 확인하지 않았어요. | 확인하지 않았어요. | 형식 검증 PR (별도 진행) | [개발·QA 단계에 선택적 형식 검증 안내 추가](https://github.com/kodonghui/corthex/pull/242), 개인 비공개 저장소의 시범 PR, 그 시범에서 나온 버그 이슈 |

### 2.7 별도 조사와 2026-12-19 시험으로 정한 추가 후보

2026-12-19 시험에서 네트워크를 연 채 돌린 DESIGN.md CLI, Hallmark, Stageshow, HotGaze의 결과는 네트워크를 끊고 다시 돌려 확인할 때까지 잠정 결과예요(3.4절).

| 후보 | 결정 | 이유 | 넣을 곳 | 단계 | 가치 | 비용 | 위험 | 어느 PR에 넣나 | PR 링크 |
|---|---|---|---|---|---|---|---|---|---|
| [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review) | c | 누를 수 있는 회색 와이어프레임 지도로 기획의 놓치기 쉬운 경로(뒤로 가기, 취소, 실패 뒤 재시도)를 검토하고, 고칠 점을 프롬프트로 복사하는 스킬이에요. LICENSE가 없고 Node, Playwright, XState, Codex CLI에 기대서 핵심 플러그인에 넣을 수 없어요. 자체 ID 체계라 우리 추적 ID(REQ, FL, SCR, TC)와 이어지지 않아요. 그래서 아이디어만 우리 원본(03단계 흐름, 07단계 사이트맵, 08단계 화면 정의)에서 다시 만들어요. 자세한 내용은 [조사 보고서](research/2026-12-07-wireflow-review.ko.md)와 4.3절에 있어요. | 공용 corthex (corthex-define 03, corthex-screen 08, corthex-build 12), 그다음 NEXUS 제품 저장소 | 03, 07, 08, 12 | 높음. 08단계와 09단계 사이의 '눌러 보는 검토'와 12단계의 TC 초안이 지금 비어 있어요. 가치가 큰 다섯은 08단계 와이어프레임을 눌러 이어 보기, 흐름 그래프 정적 검사(끊긴 연결, 도달 불가, 출구 없음), NEXUS 핀 여러 개를 개발 요청 프롬프트 하나로, 전환 목록에서 12단계 TC 초안 뽑기, 화면마다 '기획 원문 / AI 추정' 표식과 미정 질문이에요. | 무료. 다시 만드는 비용은 중간 [추정]. 첫 조각(전환 목록 추출과 그래프 검사)은 Python 스크립트 하나와 테스트예요. NEXUS 쪽은 제품 저장소 작업이 따로예요. | LICENSE 파일이 없어서 코드, CSS, 예제, 문구를 옮기면 안 돼요. 다시 만들 때는 조사 보고서의 동작 설명만 보고 작업해요. 09단계 목업과 일이 겹쳐 도구가 둘이 될 수 있고, NEXUS 핀과 기능이 겹쳐요. 2026-11-21에 만들어진 1인 저장소라 형식이 계속 바뀌어요. | 새 PR 후보 5 (흐름 전환 목록과 그래프 검사). 나머지는 계획 (6절 '계획으로 둘 것') |  |
| [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) | c (+ a 개인) | 코드에서 파일, import, 요청과 엔드포인트의 연결을 읽어 대화형 지도 한 장으로 그리는 플러그인이에요(0.11.0). 별도 조사가 네트워크 없는 환경에서 여덟 번 돌렸고 인터넷 소켓과 `connect`는 0건이었어요(지도 조회 스크립트 `query.mjs`의 실행은 이 수에 들어 있지 않아요). corthex-nexus에서는 API 계약의 operation 61개 중 40개를 엔드포인트로 찾았고(틀리게 찾은 것 0개), 화면은 0개였고, 로그인 없는 엔드포인트 검사는 '검사하지 못함'이었어요. 우리 추적 ID, 계약, 체크포인트를 모르고 Node 스크립트라서 공용 플러그인에는 넣지 않아요. 계약, 사이트맵, 추적 링크처럼 우리가 이미 가진 자료로 할 수 있는 검사와 화면만 다시 만들어요. 코드 지도 자체가 필요하면 개인 기기에서 선택 도구로 써요. 포크는 하지 않아요. 자세한 내용은 [조사 보고서](research/2026-12-07-floorplan-study.ko.md)와 4.4절에 있어요. | 공용 corthex (corthex-contract 06, corthex-build 12), 이 저장소의 hub, NEXUS 제품 저장소. 개인 비공개 플러그인에는 선택 도구 한 줄 | 06, 07, 08, 11, 12 | 높음. 계약(06)·사이트맵(07)과 실제 코드의 차이를 검사하는 곳이 지금 어디에도 없어요(조사 보고서). 가치가 큰 다섯은 계약과 코드의 차이 검사, NEXUS의 화면별 의존 보드(화면에서 API, 테이블까지), 호출자가 없는 API 검사, 테스트가 없는 API 목록, 릴리스 게이트의 1차 보안 점검 목록이에요. | 무료. 다시 만드는 비용은 아이디어마다 낮음에서 중간 [추정, 조사 보고서]. 개인 기기에서 쓰는 비용은 설치 한 번과 환경 변수 `FLOORPLAN_NO_PROMPTS=1`이에요. | 약 3주 동안 minor 버전이 11개 나왔고 커밋 대부분을 저장소 주인의 계정 하나가 썼어요(GitHub 기여자 API가 주는 계정 22개의 커밋 249건 가운데 198건, 2026-12-06 UTC 확인). 그래서 의존하면 변화를 따라가야 해요. 마켓플레이스 설치본의 자동 갱신과 버전 고정은 확인하지 않았어요. 이름과 설명을 쓰는 단계에서 저장소 내용이 그 세션의 모델 제공자에게 가요. 로컬 지도 파일에는 저장소의 절대 경로와 Git 원격 주소가 들어가고, `--artifact` 사본(`artifact.html`)에도 원격 주소는 남아요. 코드가 스스로 요청을 보내는 외부 주소는 대기자 명단 하나이고 'Notify me'를 누를 때만 보내요(스킬 폴더의 `assets/serve.mjs` 246행, 274행). 상태 점검의 '개발자에게 알리기' 상자를 체크하면 검사 종류, 지적 제목, 파일 확장자, 메모를 미리 채운 GitHub 이슈 양식이 열려요(`assets/ui/20-health.js`의 16행, 154행, 159행. 상자는 기본으로 꺼져 있어요, 149행). 정적 분석을 흉내 내서 다시 만들면 같은 누락(61개 중 21개)이 생겨요. | 새 PR 후보 8 (계약과 코드의 차이 검사), 새 PR 후보 4 (개인 플러그인 도구 목록). 나머지는 계획 (6절 '계획으로 둘 것') | 개인 비공개 플러그인 PR |
| [morluto/rea (REA)](https://github.com/morluto/rea) | c | JavaScript 앱, 웹 화면, 네이티브 바이너리 같은 대상을 분석해 근거 기록으로 돌려주는 도구예요(npm 패키지 `rea-agents` 7.0.0, 도구 274개). 별도 평가가 공식 출처를 확인했어요: 저장소, npm 패키지, 도메인이 서로를 가리키고, npm 패키지에 저장소의 릴리스 워크플로가 만들었다는 출처 증명이 있고, 받은 파일의 SHA-512가 같아요. 넣지 않는 이유는 적합성이에요. Node.js와 풀면 225MB인 패키지가 필요해서, 스킬과 Python 표준 라이브러리 스크립트만 담는 핵심 플러그인 규칙과 맞지 않아요. 설치(`rea setup`)가 사용자 단위의 전역 설정을 바꿔요. 시험한 대상에서는 얻은 것이 적었어요: NEXUS 서버의 경로를 2건 찾았는데 같은 폴더를 `grep`하면 44건이고, 웹 도구는 CSS 값을 주지 않았어요. 그래서 근거 기록 방식과 설치 프로그램 설계에서 배울 점만 다시 만들어요. 자세한 내용은 [평가 문서](research/2026-12-07-rea-evaluation.ko.md)와 4.5절에 있어요. | 공용 corthex (corthex-study, corthex-build 12, corthex-uxui). REA를 직접 돌리는 방법은 필요해지면 개인 비공개 플러그인에 | 12, study, uxui | 아이디어는 중간, 직접 사용은 낮음(평가 문서). 가치가 큰 다섯은 corthex-uxui의 레퍼런스 측정 스크립트, corthex-study의 근거 기록 칸과 '모르는 것' 절, 설치·제거 왕복 시험, 외부 도구를 들이기 전의 출처 확인 절차, 배포물 노출 점검이에요. | 무료. 다시 만드는 비용은 아이디어마다 반나절 안팎 [추정, 평가 문서]. 직접 쓰면 에이전트의 토큰이 들어요: 도구 정의 전체가 412,392바이트로 약 13.7만 토큰이에요 [추정, 평가 문서]. | 전역으로 설치하면 그 프로필을 쓰는 모든 세션에 도구 274개가 생기고, 그중 42개는 파괴적일 수 있다고 표시돼 있어요. 분석 대상의 문자열이 에이전트에게 지시처럼 읽힐 수 있어요. 남의 프로그램을 리버스 엔지니어링하는 일은 약관이나 법으로 막혀 있을 수 있어요. 약 다섯 달 동안 37개 버전이 나와서 쓸 때는 버전을 고정해야 해요. 강점으로 내세우는 네이티브 바이너리 디컴파일은 시험하지 않았어요. | 새 PR 후보 6 (출처 확인 절차), 새 PR 후보 7 (스터디 문서의 근거 기록). 나머지는 계획 (6절 '계획으로 둘 것') |  |
| [beautifului.dev](https://www.beautifului.dev) | c (+ 제품에 복사) | shadcn/ui에 없는 AI 제품 부품이에요: 승인 카드, 에이전트 질문, 생각 중 표시, 흘러나오는 글, 작업 계획, 도구 칩. corthex-uxui의 부품 표와 상태는 우리 말로 새로 썼어요. 제품은 사이트에서 부품 코드를 MIT 고지와 함께 복사하고, 쓰기 전에 복사한 줄을 모두 읽어요. 사이트에 버전이 없으니 페이지 주소, 복사한 날짜, 복사한 파일마다의 SHA-256을 함께 적고, 그 사본으로만 빌드해요. | 공용 corthex (corthex-uxui `components.md`), 코드는 제품에서만 | 09, 11, uxui | 중간. 2026-12-19 시험에서 이 승인 카드로 만든 버전은 블라인드 검토 6개 중 4위였고, 카드 구조는 흔하지 않다는 평을 받았지만 '만료'를 '대기'와 같은 색으로 둬서 감점됐어요. | 무료, 계정 없음. React와 Tailwind. | 패키지·레지스트리·버전이 없어서 복사한 코드가 어느 커밋인지 정해지지 않고 사이트가 바뀔 수 있어요. 다른 사람이 만든 레지스트리는 비공식이에요. | corthex 0.36.0 (corthex-uxui, #280) | [feat(uxui): rules file, AI product parts and blind comparison](https://github.com/kodonghui/corthex/pull/280) |
| [Google DESIGN.md](https://github.com/google-labs-code/design.md) | c (CLI 보류) | 프로젝트 규칙 파일이에요. 앞쪽에 토큰을, 뒤에 각 토큰의 이유를 글로 적어요. corthex-uxui는 디자인 계약이 없는 프로젝트에서 작업이 세션을 넘으면 이 형식으로 초안을 제안하고, 사용자가 승인한 규칙을 더해요. CLI(`@google/design.md`)는 검사·비교·내보내기를 하고, 네트워크를 끊은 실행(3.4절)을 마친 뒤 프로젝트가 승인할 때만 그 프로젝트의 개발 의존으로 둬요. | 공용 corthex (corthex-uxui 2·4단계), 제품 프로젝트의 개발 의존 | 09, uxui | 높음. 사용자가 승인한 수정을 다음 세션으로 넘겨요. | 무료. CLI는 Node가 필요해요. | 형식이 알파예요. 시험에서 '대기'와 '만료'를 한 색으로 둔 파일도 검사를 통과해서, 상태색의 뜻은 글로 적어요. | corthex 0.36.0 (corthex-uxui, #280) | [feat(uxui): rules file, AI product parts and blind comparison](https://github.com/kodonghui/corthex/pull/280) |
| [HotGaze](https://github.com/suryakosaraju/hotgaze) | d (설치, 당분간), 참고용 목록 | 스크린샷에서 시선이 어디에 머무는지 영역별로 추정해요. README는 로컬에서 돈다고 해요. 참고용 선택 도구로만 두고 통과나 순위 판단에는 쓰지 않으며, 설치는 네트워크를 끊은 실행(3.4절)을 마친 뒤에 정해요. | 공용 corthex (corthex-uxui 도구 표) | uxui | 낮음. 시험에서 승인 카드에 대한 점유율이 블라인드 순위와 맞지 않았어요. | 무료. Python. | 알파예요. 큰 영역을 높게 치는 휴리스틱이에요. | corthex 0.36.0 (corthex-uxui, #280) | [feat(uxui): rules file, AI product parts and blind comparison](https://github.com/kodonghui/corthex/pull/280) |
| [21st.dev](https://21st.dev) | d (설치), 찾아보기용 목록 | 커뮤니티 React 부품을 검색하는 라이브러리예요. corthex-uxui는 남이 부품을 어떻게 만들었는지 볼 때 사용자 승인을 받고 브라우저에서만 찾아보게 하고, CLI와 MCP 서버는 설치하지 않아요. | 공용 corthex (corthex-uxui 도구 표, 찾아보기만) | uxui | 낮음~중간. | 검색은 무료예요. 설치하려면 계정(OAuth 로그인)과 전역 CLI가 필요하고, 무료 요금제는 하루 두 개까지 설치해요. | 검색어가 그 서비스로 가요. 부품마다 작성자 라이선스가 달라요. | corthex 0.36.0 (corthex-uxui, #280) | [feat(uxui): rules file, AI product parts and blind comparison](https://github.com/kodonghui/corthex/pull/280) |

## 3. 라이선스 게이트

게이트의 규칙은 다섯이에요.

1. MIT와 Apache-2.0은 복사할 수 있어요. 복사하면 저작권 고지와 라이선스 사본을 함께 두고, Apache-2.0은 NOTICE와 변경 표시도 지켜요. 이 저장소에서는 루트의 `NOTICE`에 적고, 플러그인 폴더마다 있는 같은 내용의 `NOTICE` 사본도 함께 고쳐요(테스트가 루트와 같은지 비교해요). 스킬에 출처 문서가 있으면 거기에도 적어요. 지금 출처 문서가 있는 스킬은 corthex-uxui 하나예요.
2. 라이선스가 없거나 불분명하면 포크(b)와 코드·문장 복사를 하지 않아요. 아이디어만 참고해서 다시 만들어요(c).
3. 상용 조건이 붙은 것은 조건 원문을 그대로 옮기고, 코드를 우리 저장소에 넣지 않아요.
4. 포크는 비공개 저장소에서만 해요. 이번 결정에는 포크가 없어요.
5. 설치하거나 실행하기 전에 출처를 확인해요. 저장소, 패키지, 공식 사이트가 서로를 가리키는지, 패키지의 출처 증명이나 체크섬이 맞는지, 설치가 무엇을 바꾸는지(설치할 때 도는 스크립트, 전역 설정)를 보고, 첫 실행은 네트워크를 끊은 격리 환경에서 해요. 결과는 3.4절에 적어요. 이 규칙은 REA 평가에서 나왔어요.

### 3.1 후보별 라이선스

확인한 날은 2026-12-06 (UTC)이고, 2026-12-19의 네 행만 그날 확인했어요. beautifului.dev와 21st.dev는 저장소가 없어서 커밋 대신 라이선스를 어디서 확인했는지 적었어요. 커밋은 그때 기본 브랜치의 맨 위 커밋이고, 날짜는 그 커밋의 날짜예요. 저작권자가 실명으로 적힌 개인이면 이름을 이 문서에 옮기지 않고 '개인 1명'으로 적었어요. 저작권자가 저장소 주인의 GitHub 계정 이름으로만 적혀 있으면(Taste Skill, Huashu Design, stack-diagram, awesome-opus5-5-videos, REA) 개인을 가리킬 수 있는 이름이라 옮기지 않고 '저장소 주인의 계정'으로 적었어요(같은 이름은 저장소 주소에 남아 있어요). 저작권자가 회사나 단체이면 고지 그대로 적었어요. 정확한 고지 문구는 각 행의 라이선스 파일 링크에 있어요.

'지킬 조건' 칸의 두 표현은 아래 뜻이에요.

- **MIT 고지 유지:** 복사하면 저작권 고지와 허가문을 함께 둬요. 출처 링크만으로는 대신할 수 없어요.
- **Apache-2.0 조건:** 배포하면 LICENSE 사본을 함께 두고, 바꾼 파일에 변경 사실을 표시하고, NOTICE가 있으면 그 고지를 유지해요. 상표 사용 권리는 주지 않아요.

| 후보 | 라이선스 (LICENSE 파일에서 확인) | 확인한 커밋 · 커밋 날짜 · 파일 | 지킬 조건 | 서드파티 자산 |
|---|---|---|---|---|
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | MIT. Copyright (c) 2026 Hallmark contributors | [`04977e1`](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92) · 2026-11-11 · [라이선스 파일](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/LICENSE) | MIT 고지 유지. | 테마 참고 이미지가 있어요. 시안은 색과 표면만 참고했고 레이아웃과 문구는 복사하지 않았어요. |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT. 저작권 표기는 2026년, 개인 1명 | [`f2a50de`](https://github.com/emilkowalski/skills/tree/f2a50de0df80919bea4a498af1c7d2b38bce5ebf) · 2026-12-02 · [라이선스 파일](https://github.com/emilkowalski/skills/blob/f2a50de0df80919bea4a498af1c7d2b38bce5ebf/LICENSE) | MIT 고지 유지. Apache-2.0인 우리 문서에 원문을 상당 부분 옮기면 MIT 고지를 따로 보존해요. | 저자가 참조한 WWDC 영상·이미지·글꼴의 권리는 MIT로 넘어오지 않아요. SF Pro 글꼴은 Apple 약관상 웹 배포가 안 돼요. |
| [benjitaylor/skills (Stageshow)](https://github.com/benjitaylor/skills) | 저장소 루트에 LICENSE 없음. `stageshow/LICENSE`는 MIT, 저작권 표기는 2026년, 개인 1명 | [`299140f`](https://github.com/benjitaylor/skills/tree/299140fafd08df55a9c234e610c3f64af3f45531) · 2026-11-05 · [라이선스 파일](https://github.com/benjitaylor/skills/blob/299140fafd08df55a9c234e610c3f64af3f45531/stageshow/LICENSE) | MIT 고지 유지. `stageshow/NOTICE.md`가 MIT 대상이 아닌 것을 따로 적어요. | 앱 아이콘, 브랜드 SVG(SVGL MIT, payment-icons Apache-2.0, Cryptocurrency Icons CC0, 일부 공식 자산), 사진 2장(CC0)은 각자의 조건을 따라요. 제품 이름과 상표 권리는 주지 않아요. |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | MIT. Copyright (c) 2024 Next Level Builder | [`10c9400`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/10c940056cce709c05df020b40e7113d62b3a30e) · 2026-12-06 · [라이선스 파일](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/10c940056cce709c05df020b40e7113d62b3a30e/LICENSE) | MIT 고지 유지. | 글꼴 조합은 Google Fonts 링크로 안내해요. 글꼴 파일을 받아 쓰면 글꼴마다 라이선스를 확인해요. |
| [Leonxlnx/taste-skill (Taste Skill)](https://github.com/Leonxlnx/taste-skill) | MIT. 저작권 표기는 2026년, 저장소 주인의 계정 | [`952435f`](https://github.com/Leonxlnx/taste-skill/tree/952435f63acece7d2fcb4b4d3c1786c1c43603e0) · 2026-11-26 · [라이선스 파일](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/LICENSE) | MIT 고지 유지. | Unsplash와 Wikimedia Commons 사진을 쓰고 일부를 WebP로 묶어 둬요(CHANGELOG 2.5.0). 예시 페이지의 사진은 CC BY-SA·CC BY·퍼블릭 도메인이에요(examples/v2/CREDITS.md). 글꼴은 Google Fonts 조합, 브랜드 아이콘은 외부 로고 모음에서 가져와요. |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0. 저작권 표기는 2025년, 개인 1명. NOTICE.md 있음 | [`2c8eadf`](https://github.com/pbakaus/impeccable/tree/2c8eadfe116fd49e53ac8bc7e0b90495758335e5) · 2026-12-06 · [라이선스 파일](https://github.com/pbakaus/impeccable/blob/2c8eadfe116fd49e53ac8bc7e0b90495758335e5/LICENSE) | Apache-2.0 조건. | NOTICE.md: iOS·Android 참조 문서는 MIT 저작물에서 정리한 것, 확장의 글꼴 2종은 SIL OFL 1.1, 확장의 동의 창 규칙은 MPL-2.0이에요. |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) | Apache-2.0. Copyright 2026 Open Design contributors | [`de4359c`](https://github.com/nexu-io/open-design/tree/de4359c6ee6b4f36f9585b7d6c146e26ccb7f2bf) · 2026-12-03 · [라이선스 파일](https://github.com/nexu-io/open-design/blob/de4359c6ee6b4f36f9585b7d6c146e26ccb7f2bf/LICENSE) | Apache-2.0 조건. | 디자인 템플릿과 디자인 시스템이 번들로 들어 있어요. 개별 자산의 출처는 확인하지 않았어요. |
| [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) | MIT. 저작권 표기는 2026년, 저장소 주인의 계정. 기본 브랜치 master | [`40db379`](https://github.com/alchaincyf/huashu-design/tree/40db3790f842e0cba5898127e7f5b18c558b31aa) · 2026-12-05 · [라이선스 파일](https://github.com/alchaincyf/huashu-design/blob/40db3790f842e0cba5898127e7f5b18c558b31aa/LICENSE) | MIT 고지 유지. | README: 실제 사진을 Wikimedia·Met·Unsplash에서 가져와요. 사용자가 준 로고와 화면 캡처를 읽어요. |
| [React Bits (DavidHDev/react-bits)](https://github.com/DavidHDev/react-bits) | MIT + Commons Clause License Condition v1.0. 저작권 표기는 2026년, 개인 1명. GitHub 표시는 '판별 못 함' | [`5427a69`](https://github.com/DavidHDev/react-bits/tree/5427a690fb5f489113f83cbfbde0f29e7f345e0c) · 2026-12-03 · [라이선스 파일](https://github.com/DavidHDev/react-bits/blob/5427a690fb5f489113f83cbfbde0f29e7f345e0c/LICENSE.md) | 조건 원문은 아래 3.2에 인용. 제품의 일부로 쓰는 것은 되고, 컴포넌트만 따로 팔거나 다시 배포하는 것은 안 돼요. | 도구(Background Studio 등)와 소리 라이브러리에도 같은 제한이 걸려요. |
| [meta/astryx](https://github.com/meta/astryx) | MIT. Copyright (c) 2026 Meta Platforms, Inc. | [`d08346f`](https://github.com/meta/astryx/tree/d08346fa909c0a5b6e677eda431c725301a4b9b7) · 2026-12-06 · [라이선스 파일](https://github.com/meta/astryx/blob/d08346fa909c0a5b6e677eda431c725301a4b9b7/LICENSE) | MIT 고지 유지. | 시안은 Pretendard(SIL OFL 1.1)를 넣었어요. Astryx 자체의 글꼴·아이콘 조건은 확인하지 않았어요. |
| [원티드 Montage (wanteddev/montage-web)](https://github.com/wanteddev/montage-web) | MIT. Copyright (c) 2026 Wanted Lab, Inc. (파일 이름은 LICENSE.md) | [`f36c49f`](https://github.com/wanteddev/montage-web/tree/f36c49f9601c4c7bcf046a7bf6ba40cb87233c5a) · 2026-11-27 · [라이선스 파일](https://github.com/wanteddev/montage-web/blob/f36c49f9601c4c7bcf046a7bf6ba40cb87233c5a/LICENSE.md) | MIT 고지 유지. | 아이콘과 Lottie 패키지가 따로 있어요. 시안은 Pretendard(SIL OFL 1.1)를 넣었어요. |
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | MIT. 저작권 표기는 2025년, 개인 1명. THIRD_PARTY_LICENSES.md 있음 | [`d493a68`](https://github.com/cathrynlavery/diagram-design/tree/d493a68c765801dc4dd656f023d30534df41f51a) · 2026-12-05 · [라이선스 파일](https://github.com/cathrynlavery/diagram-design/blob/d493a68c765801dc4dd656f023d30534df41f51a/LICENSE) | MIT 고지 유지. | Tabler Icons(MIT), Simple Icons(CC0), log-z/logos(MIT), Devicon(MIT) 아이콘이 들어 있어요. 로고에는 Instrument Serif(OFL) 글자 윤곽이 쓰였어요. |
| [caru-ini/stack-diagram](https://github.com/caru-ini/stack-diagram) | MIT. 저작권 표기는 2026년, 저장소 주인의 계정 | [`1b37594`](https://github.com/caru-ini/stack-diagram/tree/1b375941783ff0b1503b91afa079cdf59a966523) · 2026-11-24 · [라이선스 파일](https://github.com/caru-ini/stack-diagram/blob/1b375941783ff0b1503b91afa079cdf59a966523/LICENSE) | MIT 고지 유지. | 로고는 svgl, devicon, gilbarbara/logos나 각 브랜드 저장소에서 실행할 때 받아 와요(README). 그림 파일에 글꼴과 로고가 들어가요. |
| [Cocoon-AI/architecture-diagram-generator](https://github.com/Cocoon-AI/architecture-diagram-generator) | MIT. Copyright (c) 2025 Cocoon AI | [`4b9087d`](https://github.com/Cocoon-AI/architecture-diagram-generator/tree/4b9087d55268c79a935105439dbcd37b630fc3f3) · 2026-05-13 · [라이선스 파일](https://github.com/Cocoon-AI/architecture-diagram-generator/blob/4b9087d55268c79a935105439dbcd37b630fc3f3/LICENSE) | MIT 고지 유지. | 확인한 범위에서 별도 자산 고지는 없어요. |
| [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill) | LICENSE 파일 없음. 저장소 전체 파일 9개(폴더 하나까지 항목 10개)를 확인했고 README에도 라이선스 언급이 없어요 | [`8646fcc`](https://github.com/coleam00/excalidraw-diagram-skill/tree/8646fcc9f74f38539c6cdb4c969723336a96ddcd) · 2026-03-01 · LICENSE 파일 없음 | 복사·수정·배포 허가가 없어요. 아이디어만 참고해요. | 해당 없음. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0. Copyright 2026 HeyGen, Inc. CREDITS.md 있음 | [`8e8333e`](https://github.com/heygen-com/hyperframes/tree/8e8333e8b9a30104a4af0efac7178f1766ef3eff) · 2026-12-06 · [라이선스 파일](https://github.com/heygen-com/hyperframes/blob/8e8333e8b9a30104a4af0efac7178f1766ef3eff/LICENSE) | Apache-2.0 조건. | CREDITS.md: mediabunny(MPL-2.0), 음성 인식 모델(CC-BY-4.0), three.js(MIT), GSAP 표준 라이선스, 글꼴 3종(SIL OFL 1.1), HDR 1개(CC0), 출처 확인 중인 그림 6개. |
| [Remotion (remotion-dev/remotion)](https://github.com/remotion-dev/remotion) | Remotion License(자체 라이선스): Free License와 Company License. Copyright © 2026 Remotion. GitHub 표시는 '판별 못 함' | [`e23559c`](https://github.com/remotion-dev/remotion/tree/e23559c407c47c3bd79fc147e2ff16d621fad9fb) · 2026-12-05 · [라이선스 파일](https://github.com/remotion-dev/remotion/blob/e23559c407c47c3bd79fc147e2ff16d621fad9fb/LICENSE.md) | 조건 원문은 아래 3.2에 인용. Remotion 코드를 복사하거나 고쳐서 파생 제품을 팔거나 다시 라이선스할 수 없어요. | 확인하지 않았어요. |
| [nexu-io/html-video](https://github.com/nexu-io/html-video) | Apache-2.0. 저작권자 줄은 양식 그대로 비어 있어요 | [`ae9a8cd`](https://github.com/nexu-io/html-video/tree/ae9a8cd3a7ec07daaf36d91e5f8ae020f971b631) · 2026-11-17 · [라이선스 파일](https://github.com/nexu-io/html-video/blob/ae9a8cd3a7ec07daaf36d91e5f8ae020f971b631/LICENSE) | Apache-2.0 조건. | 템플릿 21개(README는 라이선스가 깨끗하다고 적음, 개별 확인 안 함). |
| [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) | MIT. 저작권 표기는 2026년, 저장소 주인의 계정 (목록 자체에만 해당) | [`92aee2f`](https://github.com/yihui-dev/awesome-opus5-5-videos/tree/92aee2f586ac0715cb3cbcb6384834f98a33383d) · 2026-10-13 · [라이선스 파일](https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/LICENSE) | MIT 고지 유지. 프롬프트와 영상에는 MIT가 적용되지 않아요. | README Credits: 모든 영상과 프롬프트는 각 제작자의 것이에요. 미리보기 영상은 목록용으로 따로 올려 둔 짧은 클립이에요. |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | AGPL-3.0. LICENSE는 GNU AGPL v3 전문이고 README도 같은 표기 | [`ba0f204`](https://github.com/OpenMontageInc/OpenMontage/tree/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745) · 2026-12-01 · [라이선스 파일](https://github.com/OpenMontageInc/OpenMontage/blob/ba0f204eabf9e9e7ecbc7ad2f14a0c4988e39745/LICENSE) | 포크와 코드 복사를 하지 않아요. 수정한 버전을 네트워크로 제공하면 소스를 내놓아야 해요. 조건 원문은 아래 3.3에 인용. | Remotion(회사 규모 조건)과 HyperFrames를 렌더링에 써요. 무료 소재는 Archive.org, NASA, Wikimedia Commons, Pexels, Unsplash, Pixabay에서 받아 와요(README). |
| [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | Apache-2.0. 저작권자 줄은 양식 그대로 비어 있어요 | [`c6e3fec`](https://github.com/nexu-io/openmotion/tree/c6e3feca2e6c2bd4a8f940d43b9792cc0c9eaa43) · 2026-12-04 · [라이선스 파일](https://github.com/nexu-io/openmotion/blob/c6e3feca2e6c2bd4a8f940d43b9792cc0c9eaa43/LICENSE) | Apache-2.0 조건. | Motion.md 안내서 300개 이상과 템플릿이 있어요(README). 참고한 영상의 권리는 각 원작자에게 있어요. |
| [callstack/agent-device](https://github.com/callstack/agent-device) | MIT. Copyright (c) 2026 Callstack. THIRD_PARTY_NOTICES.md 있음 | [`202d135`](https://github.com/callstack/agent-device/tree/202d135063638f128e23cebb018da527110cd6c6) · 2026-12-06 · [라이선스 파일](https://github.com/callstack/agent-device/blob/202d135063638f128e23cebb018da527110cd6c6/LICENSE) | MIT 고지 유지. | THIRD_PARTY_NOTICES.md: Maestro 시험 자료와 TalkBack 이식 코드(Apache-2.0), idb에서 가져온 코드(MIT), jpeg-js(BSD). npm 패키지에 고지 파일이 들어가요. |
| [pierridotite/mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) | MIT. 저작권 표기는 2026년, 개인 1명. NOTICE 있음 | [`67d5d60`](https://github.com/pierridotite/mobile-agent-testers/tree/67d5d60fd38543943592c2d45bb9b15c45afb416) · 2026-12-06 · [라이선스 파일](https://github.com/pierridotite/mobile-agent-testers/blob/67d5d60fd38543943592c2d45bb9b15c45afb416/LICENSE) | MIT 고지 유지. NOTICE는 제품·논문·발표에 쓰면 저장소 링크를 부탁해요(의무 아님). | 데모 앱과 페르소나 정의가 들어 있어요. |
| [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) | Apache-2.0. 저작권자 줄은 양식 그대로 비어 있어요 | [`d1e9469`](https://github.com/mobile-next/mobile-mcp/tree/d1e946953e533dfa047932b2b1b998fe944323e7) · 2026-11-30 · [라이선스 파일](https://github.com/mobile-next/mobile-mcp/blob/d1e946953e533dfa047932b2b1b998fe944323e7/LICENSE) | Apache-2.0 조건. | 확인한 범위에서 별도 자산 고지는 없어요. |
| [phone-harness/mcp](https://github.com/phone-harness/mcp) | MIT. 저작권 표기는 2026년, 개인 1명 (연결기 코드에만 해당) | [`88eb1cb`](https://github.com/phone-harness/mcp/tree/88eb1cb46bf0f9dcff3e4b031e9b05f2d2b2f49e) · 2026-11-30 · [라이선스 파일](https://github.com/phone-harness/mcp/blob/88eb1cb46bf0f9dcff3e4b031e9b05f2d2b2f49e/LICENSE) | MIT 고지 유지. 서비스 이용 약관은 별도예요(확인 안 함). | 해당 없음. |
| [mattpocock/skills (grill-me)](https://github.com/mattpocock/skills) | MIT. 저작권 표기는 2026년, 개인 1명 | [`c31e169`](https://github.com/mattpocock/skills/tree/c31e1691f9d22911b0819d8bf8e4624fdf190a9f) · 2026-12-06 · [라이선스 파일](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/LICENSE) | MIT 고지 유지. 문장을 옮기지 않고 방법만 다시 쓰고, 출처를 참조 문서에 적어요. | 해당 없음. 설명 문서는 저자의 교육 사이트 용어집으로 링크해요. |
| [openai/mcpfs](https://github.com/openai/mcpfs) | Apache-2.0. NOTICE: Copyright 2026, OpenAI | [`48b359f`](https://github.com/openai/mcpfs/tree/48b359f59fb58b7d679594d42dadaa205fd2e62c) · 2026-12-01 · [라이선스 파일](https://github.com/openai/mcpfs/blob/48b359f59fb58b7d679594d42dadaa205fd2e62c/LICENSE) | Apache-2.0 조건. | 해당 없음. |
| [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) | Apache-2.0. 저작권자 줄은 양식 그대로 비어 있어요 | [`0cb38a8`](https://github.com/vercel-labs/agent-desktop/tree/0cb38a8aa9f52837420cd891da51698d7fea81e4) · 2026-12-05 · [라이선스 파일](https://github.com/vercel-labs/agent-desktop/blob/0cb38a8aa9f52837420cd891da51698d7fea81e4/LICENSE) | Apache-2.0 조건. | 해당 없음. |
| [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology) | Apache-2.0. Copyright (c) 2026, NVIDIA CORPORATION & AFFILIATES. THIRD_PARTY_NOTICES.md 있음 | [`63383ad`](https://github.com/NVIDIA/auto-ontology/tree/63383ad84f660c3e5ca8bf85d6df22cc46c7312e) · 2026-12-06 · [라이선스 파일](https://github.com/NVIDIA/auto-ontology/blob/63383ad84f660c3e5ca8bf85d6df22cc46c7312e/LICENSE) | Apache-2.0 조건. | THIRD_PARTY_NOTICES.md가 있어요(내용은 연구 담당이 확인). |
| [cursor/plugins (create-formal-verification-skill)](https://github.com/cursor/plugins) | 저장소 루트에 LICENSE 없음(README는 MIT라고 적음). 스킬이 있는 `pstack/LICENSE`는 MIT, 저작권 표기는 2026년, 개인 1명 | [`ab87fbc`](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053) · 2026-12-05 · [라이선스 파일](https://github.com/cursor/plugins/blob/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack/LICENSE) | MIT 고지 유지. | `third_party/` 아래 플러그인들은 각자의 LICENSE를 따로 가져요. |
| [JeongK7998/wireflow-review](https://github.com/JeongK7998/wireflow-review) | LICENSE 파일 없음. 추적 파일 83개에 LICENSE, COPYING, NOTICE가 없어요. GitHub API의 `license`가 `null`이고 라이선스 조회는 404예요. 제작자의 `release/README.ko.md` 84행은 공개 재배포 라이선스를 '제작자가 정할 항목'이라고 적어요 | [`094b1c6`](https://github.com/JeongK7998/wireflow-review/tree/094b1c6f12b0368d8e38e511cb66190bc9587eaf) · 2026-11-30 · LICENSE 파일 없음 | 복사·수정·배포 허가가 없어요. 제작자가 라이선스를 정하기 전에는 아이디어만 참고해요. 제작자에게 묻는 일(외부 이슈 등록)은 하지 않았고 사용자가 정할 일이에요. | 글꼴 4종(Gaegu, Inter, Noto Sans KR, Patrick Hand)이 OFL 고지와 함께 들어 있어요. 예제 화면의 캡처는 이 공개 저장소에 넣지 않았어요. |
| [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) | MIT. 저작권 표기는 2026년, 개인 1명. LICENSE는 커밋 `d50103f`(2026-10-27)에 들어온 뒤 바뀌지 않았어요(조사 보고서) | [`94f81b4`](https://github.com/haydenschmitty/floorplan/tree/94f81b463b7617e06d873ac71323ce71644c8399) · 2026-11-16 · [라이선스 파일](https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/LICENSE) | MIT 고지 유지. 코드를 옮기지 않고 아이디어만 다시 만들어요. | 레이아웃 엔진 elkjs 0.9.3(EPL-2.0)과 글꼴 Inter, JetBrains Mono(SIL OFL 1.1)가 각자의 라이선스 파일과 함께 `assets/vendor/`에 들어 있고, 만든 지도 파일에도 들어가요. 지도 파일을 남에게 줄 때 고지 의무가 따라오는지는 확인하지 않았어요(조사 보고서). |
| [morluto/rea (REA)](https://github.com/morluto/rea) | MIT. 저작권 표기는 2026년, 저장소 주인의 계정. THIRD_PARTY_NOTICES.md 있음. LICENSE를 건드린 커밋은 첫 커밋 `729d3e9`(2026-04-14) 하나예요. 평가한 버전은 태그 `rea-agents-7.0.0`(커밋 `fc6867c`)이에요(평가 문서) | [`67bc13b`](https://github.com/morluto/rea/tree/67bc13b79f9e3899bb3adcb9aa27a8d6bb835aeb) · 2026-12-06 · [라이선스 파일](https://github.com/morluto/rea/blob/67bc13b79f9e3899bb3adcb9aa27a8d6bb835aeb/LICENSE) | MIT 고지 유지. 코드를 옮기지 않고 아이디어만 다시 만들어요. | `third_party/` 아래 두 패키지(evmole, pwndbg)가 각자의 LICENSE를 가져요. 내용은 확인하지 않았어요. 함께 쓰는 분석 엔진 Hopper, IDA, JEB는 각자의 사용권 계약을 따르는 상용 프로그램이고 REA가 그 사용권을 주지 않아요(평가 문서가 읽은 THIRD_PARTY_NOTICES). |
| [Google DESIGN.md (google-labs-code/design.md)](https://github.com/google-labs-code/design.md) | Apache-2.0 (2026-12-19 확인) | [`326ec86`](https://github.com/google-labs-code/design.md/tree/326ec860e51fce0241ce4d750df0fe880a374759) · 2026-12-09 · [라이선스 파일](https://github.com/google-labs-code/design.md/blob/326ec860e51fce0241ce4d750df0fe880a374759/LICENSE) | Apache-2.0 조건. | 확인하지 않았어요. |
| [HotGaze (suryakosaraju/hotgaze)](https://github.com/suryakosaraju/hotgaze) | MIT. 저작권 표기는 2026년, 개인 1명 (2026-12-19 확인) | [`a018fac`](https://github.com/suryakosaraju/hotgaze/tree/a018facf07fbe6f26b589c2df5d66dfbbba93676) · 2026-08-20 · [라이선스 파일](https://github.com/suryakosaraju/hotgaze/blob/a018facf07fbe6f26b589c2df5d66dfbbba93676/LICENSE) | MIT 고지 유지. | `LICENSES-THIRD-PARTY.md`에 numpy(BSD-3-Clause), OpenCV(Apache-2.0), Pillow(HPND) 같은 의존 패키지가 있어요. 선택 모델 층은 설치하지 않았어요. |
| [beautifului.dev](https://www.beautifului.dev) | MIT. 저작권 표기는 2026년, 개인 1명이고 복사한 코드에 함께 있어요. 저장소는 없어요 (2026-12-19 확인) | 저장소와 버전이 없어요. 페이지 주소, 복사한 날짜, 복사한 파일마다의 SHA-256이 커밋을 대신해요 | MIT 고지 유지. | 확인하지 않았어요. |
| [21st.dev](https://21st.dev) | 부품마다 작성자 라이선스가 있어요. 서비스 약관은 읽지 않았어요 (2026-12-19 확인) | 해당 없음 | 쓰는 부품의 라이선스. | 해당 없음. |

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

### 3.4 설치하거나 실행하는 후보의 출처 확인

게이트의 다섯째 규칙을 적용한 기록이에요. 문서만 읽고 (c)나 (d)로 정한 후보는 설치도 실행도 하지 않아서 이 표에 없어요. 다른 작업에서 이미 받아서 돌렸거나 시안·측정에 쓴 도구는 마지막 행에 따로 적었어요.

| 후보 | 확인한 것 | 확인하지 않은 것 | 근거 |
|---|---|---|---|
| REA (`rea-agents` 7.0.0) | 저장소의 홈페이지 필드, npm 패키지의 `repository` 필드, 도메인 `rea.tools`의 첫 화면이 서로를 가리켜요. npm 패키지에 `morluto/rea`의 릴리스 워크플로가 만들었다는 SLSA v1 출처 증명이 있고, 태그 `rea-agents-7.0.0`이 그 커밋을 가리켜요. 받은 파일(49,411,442바이트)의 SHA-512가 레지스트리의 값, 출처 증명의 대상 해시와 같아요. `rea-agents` 패키지 자체의 `package.json`에는 설치할 때 자동으로 도는 스크립트(`preinstall`, `install`, `postinstall`)가 없어요. `rea setup`이 무엇을 바꾸는지는 가짜 홈에서 돌려서 봤어요 | npm으로 설치하는 경로(`npm install -g`, `install.sh`). 평가는 받은 파일을 직접 풀어서 실행했어요. npm으로 설치하면 따로 받아 오는 선택 의존성 `frida`와, 패키지 안에 든 실행 의존성 44개의 설치 스크립트. 별 수와 내려받기 수가 자연스러운 값인지. 이름이 비슷한 다른 저장소들의 성격 | [REA 평가 문서](research/2026-12-07-rea-evaluation.ko.md)의 1절, 2절 |
| Floorplan 0.11.0 | 태그 `floorplan--v0.11.0`이 조사한 커밋 `94f81b4`와 같아요. `CHECKSUMS.txt`의 61개 파일이 모두 일치해요. 의존 패키지, 훅, MCP 서버가 없어요. 스크립트 여덟 실행은 네트워크가 없는 네임스페이스에서 돌렸고 인터넷 소켓과 `connect`가 0건이었어요. 지도 서버(`serve.mjs`) 한 실행은 루프백에서 들어야 해서 네트워크가 있는 상태에서 돌렸고, `127.0.0.1`에 묶인 소켓 하나와 `connect` 0건이 기록됐어요 | 마켓플레이스 설치 흐름, 설치본의 자동 갱신과 버전 고정. 지도 조회 스크립트(`query.mjs`)도 같은 네임스페이스에서 돌렸지만 조사 보고서에는 그 실행의 시스템 호출 기록이 없어요. 실행하지 않은 분기(지도에 질문하기, blueprint 변경 요청, 대기자 명단 전송, Codex 경로)는 코드로만 봤어요. 함께 들어 있는 `elk.bundled.js`가 npm의 elkjs 0.9.3과 같은지 | [Floorplan 조사 보고서](research/2026-12-07-floorplan-study.ko.md)의 1절~3절, 9절 |
| wireflow-review | 설치하지 않았고 저장소의 스크립트를 실행하지 않았어요. 예제 HTML 한 파일만 외부 통신을 막은 헤드리스 브라우저에서 열었고 외부 호스트 요청이 0건이었어요 | 스크립트를 실행했을 때의 동작 | [wireflow-review 조사 보고서](research/2026-12-07-wireflow-review.ko.md) |
| 그 밖에 (a)가 들어간 행: Hallmark, emilkowalski/skills, Stageshow, Impeccable, React Bits(제품에서만), Astryx, Montage, diagram-design, HyperFrames, Remotion, OpenMontage, agent-device, mobile-agent-testers, mobile-mcp, agent-desktop, grill-me | 이 조사에서는 LICENSE 파일과 기본 브랜치의 맨 위 커밋만 읽었어요 | 저장소와 패키지의 교차 확인, 출처 증명, 체크섬, 설치가 바꾸는 것. 설치하는 PR이나 기기에서 설치하기 전에 확인해요. 이미 돌렸거나 시안·측정에 쓴 것은 아래 두 행에 있어요(Hallmark, Impeccable, Stageshow는 2026-12-19 시험에서도 돌렸어요) | 3.1절 |
| 2026-12-19 `corthex-uxui` 시험의 도구: Google DESIGN.md CLI 0.5.0, Impeccable 4.13.16, Hallmark 2.0.0(`04977e1`), taste-skill(`bada7b7`), HotGaze 0.1.1(`a018fac`), Stageshow(`299140f`), beautifului.dev의 승인 카드 | 각 도구 저장소의 라이선스는 3.1절에 있어요. Hallmark와 Stageshow는 3.1절 행에 적은 커밋의 클론으로 돌렸고, Google DESIGN.md CLI와 Impeccable은 npm 패키지로, HotGaze 0.1.1은 pip로 받았어요(Impeccable 4.13.16의 레지스트리 정보는 Apache-2.0이에요). taste-skill은 3.1절 행보다 나중 커밋인 `bada7b7`(2026-12-17)을 썼고, 시험 뒤 2026-12-19에 그 커밋의 LICENSE를 읽어 보니 같은 저작권자의 MIT 그대로였어요. beautifului.dev는 저장소가 없고, MIT 고지는 복사한 코드에 함께 있었어요. npm 패키지는 버전을 고정하고 `--ignore-scripts`를 붙여 작업 사본의 임시 폴더에 설치했고, 전역에는 설치하지 않았어요. HotGaze 0.1.1은 그 폴더의 가상 환경에 pip로 설치했어요. Hallmark와 Stageshow는 그 폴더의 클론에서 실행했고, taste-skill은 스킬 글로만 썼어요. beautifului.dev의 승인 카드 코드는 사이트에서 MIT 고지와 함께 시험 페이지 하나에 복사했고, 설치한 것은 없어요. Impeccable의 `detect`는 `IMPECCABLE_OFFLINE=1`과 `IMPECCABLE_NO_UPDATE_CHECK=1`을 켜고 네트워크가 없는 네임스페이스에서 실행했어요. 시험이 끝난 뒤 임시 폴더를 지웠어요 | 저장소와 패키지의 교차 확인, 출처 증명, 체크섬. beautifului.dev는 패키지와 버전이 없어서 복사한 코드가 어느 커밋인지 정해지지 않아요. pip가 HotGaze를 wheel로 설치했는지 소스에서 빌드했는지는 기록하지 않았어요. 다른 첫 실행은 네트워크가 있는 상태였고 시스템 호출 기록이 없어서 요청을 보냈는지는 알 수 없어요. 첫 실행은 네트워크를 끊고 하라는 게이트의 다섯째 규칙을 어긴 것이고, 이미 (a)로 정한 Hallmark와 Stageshow는 다시 쓰기 전에, 나머지는 설치 (a)로 정하기 전에 네트워크를 끊은 실행을 먼저 해야 해요 | `corthex-uxui`의 `references/sources.md` 3절 |
| 다른 작업에서 이미 받아서 돌렸거나 시안·측정에 쓴 도구: Hallmark의 검사 도구, agent-device, agent-desktop, mobile-mcp, Astryx, Montage, emilkowalski/skills, 그리고 (d)로 정한 UI UX Pro Max | 2절의 행에 적힌 사실뿐이에요. Hallmark의 검사는 시안 13개에 돌린 결과가 있고, agent-device 0.21.46은 Android 에뮬레이터에서 동작했고, agent-desktop은 개인 비공개 플러그인에 기기별 규칙으로 병합됐고, mobile-mcp는 같은 데모 앱과 테스트 케이스로 비교 측정에 들어가 있고, Astryx는 비교 시안이 이미 있고, Montage는 시안이 테마 패키지 4.4.0의 토큰을 썼고, emilkowalski/skills로는 평가 시안에서 깨짐을 찾은 기록이 있고, UI UX Pro Max는 디자인 비교 작업이 비교 시안 하나를 만드는 중이에요 | 그 작업들이 출처를 확인했는지. 다섯째 규칙은 이 문서에서 새로 정해서 그 실행들에는 적용되지 않았어요. 버전을 올리거나 다른 기기에 설치하기 전에 이 표에 한 줄을 채워요 | 2절 |

**결정표의 공통 칸으로 넣지 않은 이유 (결정).** 조율 세션이 '외부 도구 도입 전 출처 확인'을 2절 결정표의 공통 칸으로 넣을지 판단해 달라고 했고, 넣지 않기로 했어요.

- 출처 확인은 설치하거나 실행할 때만 뜻이 있어요. 2026-12-19의 네 행을 더하기 전 2절의 33행 가운데 14행은 (a)가 들어가지 않았고 이 문서의 조사와 별도 조사 셋에서 돌려 보지도 않았어요. 그 가운데 UI UX Pro Max는 다른 작업이 쓰고 있어서 위 표의 마지막 행에 적었고, 나머지 13행은 2절의 행에 실행한 기록이 없어서 칸을 '해당 없음'으로만 채우게 돼요. (a)가 들어가지 않은 16행 가운데 REA와 wireflow-review는 별도 조사에서 돌려 봤기 때문에 위 표에 행이 있어요.
- 2절 표는 이미 열이 열 개예요.
- 그래서 게이트 규칙 하나와 이 표로 넣었어요. (a)가 들어간 행은 설치하기 전에, 결정이 무엇이든 시험으로 돌려 보는 후보는 돌리기 전에 이 표에 한 줄이 생겨야 해요.
- **반론:** 공통 칸이면 새 후보를 적을 때마다 이 질문을 빠뜨릴 수 없어요. 따로 둔 표는 잊히기 쉽고, (c)로 정한 후보가 나중에 (a)로 바뀔 때 확인 없이 넘어갈 수 있어요. 새 PR 후보 6의 절차 문서가 확인 시점을 '처음 설치하거나 실행하기 전, 그리고 결정을 (a)로 바꾸기 전'으로 적어서 이 위험을 줄여요.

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

- 우리 취향 기록은 이 저장소의 `main`에 아직 없어요. 아래 내용은 비공개 디자인 비교 저장소에 있는 기록 스키마와 기록 파일을 2026-12-06에 읽은 것이에요. 디자인 09단계 초안 PR의 바뀐 파일 목록에도 취향 기록의 참조 문서와 스키마가 있지만 그 내용은 읽지 않았어요. 읽은 기록은 투표 한 번이 한 줄이에요. 날짜, 투표 ID, 화면, 고른 시안, 떨어진 시안, 이유, 태그, 투표자를 적어요. 사용자가 고른 것과 이유를 쌓고, 승인된 규칙만 디자인 정책에 반영해요. 읽은 시점에 기록 파일은 0줄이었어요.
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
- 01단계는 준비 단계에서 제품의 목적, 사용자, 바라는 것을 묻고, 정해지지 않은 것을 핫스팟으로 남겨요([01-domain.md](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-discover/references/01-domain.md)).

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

### 4.3 wireflow-review

별도 작업자가 설계를 분석하고 예제를 눌러 본 결과예요. 전체 내용은 [wireflow-review 설계 분석과 CORTHEX 활용 아이디어](research/2026-12-07-wireflow-review.ko.md)에 있어요.

- **무엇인가.** AI가 기획 메모나 기존 화면을 '흐름 JSON' 한 파일로 옮기면, 그 파일에서 누를 수 있는 회색 더미 화면 지도가 HTML 한 파일로 만들어져요. 디자인을 정하기 전에 뒤로 가기, 취소, 실패 뒤 재시도 같은 경로를 눌러서 확인하고, 고칠 점을 AI에게 붙여 넣을 프롬프트로 복사해요.
- **확인한 방법.** 커밋 `094b1c6`의 스킬 문서와 스크립트를 읽었어요. 한국어 예제 HTML 한 파일은 외부 통신을 막은 헤드리스 Chromium에서 열어 실제 클릭·입력 이벤트로 눌러 봤고, 외부 호스트 요청은 0건이었어요. 저장소의 Node 스크립트는 실행하지 않았어요.
- **결정: (c) 아이디어만 다시 만들기.** 이유는 셋이에요. LICENSE가 없어요(3.1절). Node, Playwright, XState, Codex CLI에 기대서 핵심 플러그인 규칙과 맞지 않아요. AI가 흐름 JSON을 새로 손으로 쓰는 구조라 우리 추적 ID(REQ, FL, SCR, TC)와 이어지지 않아요. 우리는 이미 있는 03단계 흐름, 07단계 사이트맵, 08단계 화면 정의에서 전환 목록을 뽑아서 원본을 하나로 유지해요.
- **고르지 않은 선택지.** 그대로 의존(a)은 라이선스가 정해지기 전에는 플러그인에 넣어 나눠 줄 수 없어요. 포크(b)는 고친 버전을 배포할 권리가 없어요. 넣지 않기(d)는 우리에게 없는 것을 버리게 돼요. 그 가운데 조작으로 이어진 와이어프레임과, 요청을 프롬프트로 모아 건네는 두 단계 전달은 6절의 계획에 넣었어요. 현재 흐름과 개선안을 켜고 끄는 비교와 결함 주입도 우리에게 없는 것이지만, 이번 계획에는 넣지 않고 보고서의 아이디어(3, 8)로 남겨 뒀어요.
- **가장 강한 반론.** 다시 만들면 며칠이 들고 그 사이 원본은 계속 좋아져요. 제작자가 MIT나 Apache-2.0 같은 라이선스를 붙이면 뷰어를 그대로 쓰고 변환기만 만드는 편이 싸요. 제작자에게 라이선스를 묻는 일은 외부 이슈 등록이라 하지 않았고, 사용자가 정할 일이에요.

가치가 큰 다섯 가지와 가는 곳이에요. 이 다섯 줄과 6절(새 PR 후보 5, '계획으로 둘 것')은 조사 보고서 7장의 아이디어 스물다섯 개 가운데 아홉 개(1, 2, 4, 5, 6, 9, 10, 21, 22)를 써요. 나머지 열여섯 개는 보고서에 남겨 두고 계획에 넣지 않았어요. 보고서가 개인 플러그인용으로 적은 작업 지시서 템플릿(11)도 그 열여섯에 들어 있어요.

| 아이디어 | 단계 | 넣을 곳 | 어디로 가나 |
|---|---|---|---|
| 08단계 와이어프레임을 조작으로 이어서 눌러 걷기 | 08 | 공용 corthex (corthex-screen) | 계획 (6절 '계획으로 둘 것') |
| 흐름 그래프 정적 검사: 끊긴 연결, 도달 불가, 출구 없음 | 03, 07 | 공용 corthex (corthex-define) | 새 PR 후보 5 |
| NEXUS 핀 여러 개를 개발 요청 프롬프트 하나로 복사하고 상태를 두 단계로 나누기 | 09에서 11로 넘어갈 때 | NEXUS 제품 저장소, hub | 계획 (6절 '계획으로 둘 것') |
| 전환 목록에서 12단계 TC 초안 뽑기 | 12 | 공용 corthex (corthex-build) | 계획 (6절 '계획으로 둘 것') |
| 화면마다 '기획 원문 / AI 추정' 표식과 미정 질문 붙이기 | 03, 08, 체크포인트 | 공용 corthex, NEXUS | 계획 (6절 '계획으로 둘 것') |

### 4.4 Floorplan

별도 작업자가 코드를 읽고 격리된 환경에서 실제로 돌려 본 결과예요. 전체 내용은 [Floorplan 실제 시험과 CORTHEX 활용](research/2026-12-07-floorplan-study.ko.md)에 있어요.

- **무엇인가.** 저장소를 스캔해서 파일, import, 요청과 엔드포인트의 연결을 확대되는 지도 HTML 한 장으로 그리는 Claude Code·Codex 플러그인이에요. 건강 검사(코드 속 비밀값, 로그인 없는 엔드포인트 등)와, 계획 문서에서 설계도를 그리는 blueprint 기능이 있어요. 모델 API를 직접 부르지 않고, 이름과 설명은 사용자가 쓰고 있는 세션의 모델이 써요.
- **확인한 방법.** 태그 `floorplan--v0.11.0`(커밋 `94f81b4`)의 스크립트를 읽어 네트워크 호출과 외부 전송이 될 수 있는 곳을 찾았어요. 그다음 플러그인으로 설치하지 않고 Node 스크립트를 네트워크가 없는 네임스페이스에서 직접 돌리면서 네트워크 시스템 호출을 기록했어요(`unshare -U -n`, `strace`). 기록이 남은 것은 조사 보고서 표의 여덟 실행이고, 지도 조회 스크립트(`query.mjs`)의 실행은 기록이 없어요. 지도 서버(`serve.mjs`)만은 루프백에서 들어야 해서 네트워크가 있는 상태에서 `strace`를 붙여 돌렸어요. 대상은 임시 폴더에 받은 공개 저장소 corthex-nexus의 사본과, 가짜 비밀값을 심은 시험용 앱이에요.
- **관찰.** 네임스페이스 안의 여덟 실행이 모두 네트워크 없이 끝났고 인터넷 소켓과 `connect`는 0건이었어요. 지도 조회 스크립트(`query.mjs`)의 실행은 이 여덟에 들어 있지 않고, 조사 보고서에는 그 시스템 호출 기록이 없어요. 네트워크가 있는 상태에서 돌린 지도 서버는 `127.0.0.1`에 묶인 소켓 하나만 만들었고 `connect`는 0건이었어요. 실행하지 않은 분기(지도에 질문하기, blueprint 변경 요청, 대기자 명단 전송, Codex 경로)는 코드로만 확인했어요. 코드가 스스로 요청을 보내는 외부 주소는 대기자 명단 하나이고 사용자가 지도에서 'Notify me'를 누를 때만 보내요. 그 밖에 코드에 적힌 외부 주소는 사용자가 누르면 브라우저가 여는 링크예요(도움말 문서, 프로젝트의 GitHub 페이지). 그 가운데 상태 점검의 '개발자에게 알리기'는 상자를 체크했을 때 검사 종류, 지적 제목, 파일 확장자, 사용자의 메모를 미리 채운 GitHub 이슈 양식을 열어요. 상자는 기본으로 꺼져 있어요(커밋 `94f81b4`의 코드를 이 문서를 쓰면서 다시 읽어 확인했고, 실행하지는 않았어요). corthex-nexus에서는 API 계약의 operation 61개 중 40개를 엔드포인트로 찾았고 틀리게 찾은 것은 0개였어요. 화면은 0개를 찾았고, 로그인 없는 엔드포인트 검사는 '검사하지 못함'으로 나왔어요.
- **결정: 공용 corthex와 NEXUS는 (c) 아이디어만 다시 만들기, 개인 기기에서는 (a) 선택 도구로 허용, 포크(b)는 하지 않음.** 라이선스가 MIT라서 넷 다 할 수 있고, 적합성으로 정했어요. Floorplan은 코드가 지금 어떻게 생겼는지를 그리고 CORTHEX는 무엇을 만들기로 했고 어디까지 이어졌는지를 그려서 겹치는 곳이 작아요. Floorplan은 우리 추적 ID, 계약, 체크포인트를 모르고, Node 스크립트라서 핵심 플러그인 규칙과 맞지 않아요. 약 3주 동안 minor 버전이 11개 나왔고 커밋 대부분을 저장소 주인의 계정 하나가 썼어요(GitHub 기여자 API가 주는 계정 22개의 커밋 249건 가운데 198건, 2026-12-06 UTC 확인). 그래서 의존하면 변화를 따라가야 해요.
- **개인 기기에서 쓸 때 지킬 것.** 환경 변수 `FLOORPLAN_NO_PROMPTS=1`을 설정해요. 대기자 명단에 가입하지 않아요. 로컬 지도 파일(`index.html`)에는 저장소의 절대 경로와 Git 원격 주소가 들어 있어서 공유하지 않고, 지도의 내보내기(Export)로 만든 사본만 공유해요. `build.mjs --artifact`로 만드는 `artifact.html`은 절대 경로만 빼고 원격 주소는 그대로 담으므로 공유하지 않아요. 비공개 저장소에서는 상태 점검의 '개발자에게 알리기' 상자를 체크하지 않아요. 비공개 저장소에서는 이름과 설명을 쓰는 단계가 평소 세션과 같은 범위로 내용을 모델 제공자에게 보낸다는 점을 알고 써요.
- **가장 강한 반론.** 그대로 쓰는 (a)가 가장 싸요. 네트워크 없이 동작하고 코드 지도가 오늘 생겨요. 여러 언어의 스캐너를 다시 만드는 것은 가치가 없어요. 그래서 다시 만드는 것은 지도가 아니에요. 우리가 이미 가진 자료(계약, 사이트맵, 추적 링크)로 할 수 있는 검사와 화면만 다시 만들어요.

가치가 큰 다섯 가지와 가는 곳이에요. 조사 보고서 7절의 아이디어 스물한 개 가운데 다섯 개(1, 3, 4, 6, 9)예요. Floorplan을 그대로 쓰는 개인 용도 세 개(19~21)는 새 PR 후보 4의 선택 도구 한 줄에 해당해요. 나머지 열세 개는 보고서에 남겨 두고 계획에 넣지 않았어요.

| 아이디어 | 단계 | 넣을 곳 | 어디로 가나 |
|---|---|---|---|
| 계약과 코드의 차이 검사: 제품 라우터가 내놓는 실제 경로 목록을 API 계약의 operation과 비교 | 06, 11, 12 | NEXUS 제품 저장소부터, 그다음 공용 corthex (corthex-contract 06, corthex-build 12) | 새 PR 후보 8 |
| NEXUS의 화면별 의존 보드: 화면 하나를 고르면 그 화면이 부르는 API와 그 API가 쓰는 테이블을 한 보드에 | 07, 08 | NEXUS 제품 저장소 | 계획 (6절 '계획으로 둘 것') |
| 호출자가 없는 API 검사: 화면, 화면 상태, 흐름 어디에서도 가리키지 않는 API 항목을 경고 | 06, 08 | 이 저장소의 hub | 계획 (6절 '계획으로 둘 것') |
| 테스트가 없는 API 목록 | 12 | 이 저장소의 hub, 공용 corthex (corthex-build 12) | 계획 (6절 '계획으로 둘 것') |
| 릴리스 게이트의 1차 보안 점검 목록: 코드 속 키, Git에 올라간 `.env`, 브라우저로 나가는 비밀 환경 변수, CORS `*`, RLS 없는 테이블 | 12 | 공용 corthex (corthex-build 12) | 계획 (6절 '계획으로 둘 것') |

### 4.5 REA

별도 작업자가 공식 출처를 확인하고 격리된 컨테이너에서 설치와 시험을 해 본 결과예요. 전체 내용은 [REA 평가: 공부와 도구 분석에 쓸 수 있는가](research/2026-12-07-rea-evaluation.ko.md)에 있어요.

- **무엇인가.** Reverse Engineer Anything의 줄임말이에요. JavaScript 앱, 웹 화면, 네이티브 바이너리 같은 대상에서 사실을 뽑아 근거 기록(Evidence)으로 돌려주는 MCP 서버와 명령줄 도구예요(npm 패키지 `rea-agents` 7.0.0, 도구 274개). 설명은 REA가 아니라 REA를 쓰는 에이전트가 해요.
- **공식 출처 (확인).** 저장소 `morluto/rea`, npm 패키지 `rea-agents`, 도메인 `rea.tools`가 서로를 가리켜요. npm 패키지에 저장소의 릴리스 워크플로가 만들었다는 출처 증명이 붙어 있고, 받은 파일의 SHA-512가 레지스트리의 값과 같아요. LICENSE는 MIT이고 첫 커밋 뒤로 바뀌지 않았어요. 별 수(GitHub API 값 491,151)가 자연스러운 증가인지는 알 수 없어서 공식 여부의 근거로 쓰지 않았어요.
- **설치가 바꾸는 것.** `rea setup`은 사용자 단위로 등록해요: `~/.claude.json`의 `mcpServers.rea`, `~/.codex/config.toml`의 `[mcp_servers.rea]`, 스킬 폴더 두 곳이에요. 그 프로필을 쓰는 모든 프로젝트와 세션에 도구가 보여요. 평가는 네트워크를 끊은 Docker 컨테이너와 가짜 홈 폴더에서만 했고 실제 설정은 바꾸지 않았어요.
- **시험 결과.** 읽을 수 있는 소스에는 맞지 않았어요. NEXUS 서버의 경로를 물었을 때 2건을 찾았는데 같은 폴더를 `grep`하면 44건이에요. 디자인 연구에도 쓸 수 없었어요. 웹 도구는 DOM 구조, 접근성 트리, 캡처를 주지만 글자 크기, 색, 여백 같은 CSS 값은 주지 않아요. 강점으로 내세우는 네이티브 바이너리 디컴파일은 분석 엔진이 그 컴퓨터에 없어서 시험하지 않았어요.
- **결정: (c) 아이디어만 다시 만들기.** MIT라서 라이선스는 걸림돌이 아니에요. 넣지 않는 이유는 적합성이에요. Node.js와 큰 패키지가 필요해서 스킬만 담는 핵심 플러그인 규칙과 맞지 않고, 설치가 전역 설정을 바꾸고, 시험한 대상에서 얻은 것이 적었어요. 포크는 커밋 12,779개를 따라갈 이유가 없어서 하지 않아요.
- **가장 강한 반론.** 시험하지 않은 네이티브 바이너리와 Electron 앱이 REA의 강점이에요. 공부 목표가 바이너리 리버스 엔지니어링 자체라면, 오픈소스 엔진인 Ghidra와 함께 컨테이너 안에서 버전을 고정해 직접 쓰는 (a)가 개인 용도로는 맞을 수 있어요. 그때도 CORTHEX 플러그인의 의존성으로 넣지는 않아요.

가치가 큰 다섯 가지와 가는 곳이에요. 평가 문서 6절의 아이디어 열네 개 가운데 여섯 개(1~6)이고, 2와 3은 한 줄로 묶었어요. 나머지 여덟 개(7~14)는 문서에 남겨 두고 계획에 넣지 않았어요.

| 아이디어 | 단계 | 넣을 곳 | 어디로 가나 |
|---|---|---|---|
| 레퍼런스 측정 스크립트: 사용자가 연 페이지 안에서 읽기만 하는 파일 하나로(`page-check.js`와 같은 방식), 공개 화면의 글자 크기 단계, 줄 간격, 여백 단위, 색 수를 집계 | 09, uxui | 공용 corthex (corthex-uxui) | 계획 (6절 '계획으로 둘 것') |
| 근거 기록 칸(출처 종류, 확신도, 본 범위)과 문서 끝의 '모르는 것' 절 | study | 공용 corthex (corthex-study) | 새 PR 후보 7 |
| 설치·제거 왕복 시험: 가짜 홈에서 설치, 차이 기록, 제거, 원본과 바이트 비교 | 12 | 이 저장소의 테스트(corthex-memory, corthex-nexus), 공용 corthex (corthex-build 12) | 계획 (6절 '계획으로 둘 것') |
| 외부 도구를 들이기 전의 출처 확인 절차 | 모든 단계 | 공용 corthex (corthex 스킬의 참조 문서), 이 문서의 3.4절 | 새 PR 후보 6 |
| 배포물 노출 점검: 소스 맵, 디버그 파일, 자격 증명 표지가 배포물에 들어갔는지 | 12 | 공용 corthex (corthex-build 12) | 계획 (6절 '계획으로 둘 것') |

## 5. 진행 중인 PR에 넣을 것

아래 후보는 기존 작업에 넣는 것이 원칙이에요. 이미 병합된 PR의 미반영 내용은 후속 계획으로 옮겨요.

| PR | 상태 (2026-12-06 확인) | 넣을 후보와 내용 |
|---|---|---|
| 디자인 09단계 PR | 초안으로 열려 있어요: [Propose source-checked mockups, blind design comparison and front-end handoff](https://github.com/kodonghui/corthex/pull/241). 이 PR이 이 표가 가리키는 디자인 09단계 PR이라는 것은 제목과 바뀐 파일로 판단했어요 [추정]. 오른쪽 칸의 내용이 그 PR에 실제로 들어갔는지는 확인하지 않았어요 | Hallmark: 검사 도구를 보고만 하는 보조 검사로 두고 재현된 결함만 막기. emilkowalski/skills: 실제 크기 시안 전환기, 승인된 취향만 규칙으로 올리기. Stageshow: 촬영 후 자기 검토 도구(Python으로 다시 씀). Impeccable: 규칙별 근거, 새 지적만 막기, 오래된 예외 찾기. Taste Skill: 예외 기록, 한 줄 판정, 취향 축 세 개, 사진 출처 규칙. Huashu Design: 자산의 출처와 라이선스를 먼저 확인하기. Astryx와 Montage: 방법론 후보 |
| 도식 새 형식 PR | 열려 있어요: [corthex-diagram에 노선도·층 쌓기·쓰기·읽기 행렬 형식 추가](https://github.com/kodonghui/corthex/pull/246). 이 PR이 이 표가 가리키는 도식 새 형식 PR이라는 것은 제목과 바뀐 파일로 판단했어요 [추정]. 오른쪽 칸의 내용이 그 PR에 실제로 들어갔는지는 확인하지 않았어요 | diagram-design: 유형 목록과 유형별 절차. stack-diagram: 로고 타일 형식. architecture-diagram-generator: 어두운 HTML 한 파일 형식. excalidraw-diagram-skill: 아이디어만 |
| 모바일 QA 기기 절차 PR | 2026-12-06 22:45:24 UTC에 병합: [Start mobile QA device pools on demand](https://github.com/kodonghui/corthex/pull/240), main 커밋 `fe298d7` | mobile-agent-testers는 기존 선택지로 남아요. 병합된 기기 안내에는 agent-device와 mobile-mcp가 아직 없어서 기존 결정은 6절의 후속 작업으로 옮겨요 |

이 PR들이 함께 고치는 파일과 합칠 때 할 일은 6절에 적었어요.

## 6. 새 PR 후보

후보 1~4는 가치가 큰 순서이고, 후보 5~8은 별도 조사 셋(wireflow-review, REA, Floorplan)의 결과를 받은 뒤에 더했어요. 형식 검증 PR은 별도 작업자가 만들었고 초안으로 열려 있어서([개발·QA 단계에 선택적 형식 검증 안내 추가](https://github.com/kodonghui/corthex/pull/242)) 여기에 넣지 않았어요. 그 PR의 시범은 개인 비공개 저장소의 초안 PR에서 했고, 시범에서 나온 버그는 같은 저장소의 이슈로 남았어요(링크는 달지 않았어요).

진행 상태는 조율 세션이 2026-12-07(한국 시간)에 전한 내용이고, 후보 1, 2, 4의 상태는 GitHub에서 PR을 직접 보고 적었어요(2026-12-06 UTC). 새 PR이 열리면 2절의 'PR 링크' 칸에 더해요.

| 후보 | 상태 |
|---|---|
| 1. 0단계·01단계의 질문 방법 | PR 초안이 열려 있어요: [시작 대화와 도메인 발견 단계의 질문 방법 추가](https://github.com/kodonghui/corthex/pull/243). 바뀐 파일 목록에 시작 대화 참조 문서와 01단계 참조 문서가 있어요. 내용은 읽지 않았어요 |
| 2. 13단계의 발표·영상 경로 | PR 초안이 열려 있어요: [13단계 발표에 인터랙티브 HTML 발표와 영상 경로 추가](https://github.com/kodonghui/corthex/pull/245). 바뀐 파일 목록에 13단계 발표 참조 문서와 영상 참조 문서가 있어요. 내용은 읽지 않았어요 |
| 3. 화면 최악 조건 검사 | 계획으로 둠. 디자인 09단계 PR이 합쳐진 뒤에 시작 |
| 4. 개인 플러그인의 외부 도구 목록 | PR 초안이 개인 비공개 플러그인에 열려 있어요(비공개 저장소라 링크는 달지 않았어요). 바뀐 파일 목록에 개인 설정 스킬의 외부 도구 참조 문서와 플러그인 목록 검사 파일이 있고, 차이에 완료 기준의 도구 일곱(Floorplan 포함)의 이름이 모두 나와요. 규칙은 Floorplan 항목만 읽었어요. 그 항목에는 4.4절의 여섯 가지 가운데 이름과 설명을 쓰는 단계가 내용을 모델 제공자에게 보낸다는 점이 없고, '유지보수자 1명'이라고 적혀 있어요(4.4절은 '커밋 대부분을 저장소 주인의 계정 하나가 썼어요'라고 적어요). 둘은 그 PR에서 맞출 일이에요 |
| 5. 흐름 전환 목록과 그래프 검사 | 새 후보. 아직 맡기지 않음 |
| 6. 외부 도구를 들이기 전의 출처 확인 절차 | 새 후보. 아직 맡기지 않음 |
| 7. 스터디 문서의 근거 기록 칸과 '모르는 것' 절 | 새 후보. 아직 맡기지 않음 |
| 8. 계약과 코드의 차이 검사 | 새 후보. 아직 맡기지 않음 |

**같은 파일을 고치는 PR (2026-12-06 UTC, #240 병합 전의 바뀐 파일 목록으로 확인).** 당시 열린 PR 여섯 개가 같은 파일 17개를 함께 고쳐요: 모바일 QA 기기 절차 PR, 디자인 09단계 PR, 형식 검증 PR, 새 PR 후보 1의 PR, 새 PR 후보 2의 PR, 도식 새 형식 PR이에요. 겹치는 파일은 핵심 플러그인의 두 매니페스트, 스킬 문서 11개(`metadata.version`), README 쌍, `docs/architecture` 쌍이에요. 이 17개 말고도 PR 둘이나 셋이 함께 고치는 파일이 있어요.

- 새 PR 후보 2의 PR과 디자인 09단계 PR: 13단계 발표 참조 문서, corthex-uxui의 점검 목록과 도구 표, 단계 계약 문서.
- 모바일 QA 기기 절차 PR과 형식 검증 PR: 12단계 QA 참조 문서.
- 디자인 09단계 PR과 형식 검증 PR: 11단계 개발 참조 문서와 `tests/test_delegation.py`.
- 형식 검증 PR과 새 PR 후보 1의 PR: NOTICE 파일 넷.
- 결정표에 없는 열린 PR [Recognize feature cycles and require independent screen tries](https://github.com/kodonghui/corthex/pull/238): README 쌍과 `docs/architecture` 쌍, 11단계 개발 참조 문서, 그리고 테스트 파일 셋(`tests/test_feature_cycle.py`는 새 PR 후보 1의 PR과, `tests/test_hub.py`는 디자인 09단계 PR과, `tests/test_stages.py`는 모바일 QA 기기 절차 PR과 겹쳐요).

비교한 것은 그때 열려 있던 다른 PR 열두 개예요. 나머지 다섯 개(메모리 플러그인 PR 하나와 의존성 갱신 PR 넷)는 이 일곱 개와 겹치는 파일이 없어요. 하나가 합쳐질 때마다 나머지는 `main`을 다시 받아 충돌을 풀고 버전을 다시 맞춰야 해요. 합치는 순서는 이 문서에서 정하지 않았어요. 이후 #240 병합으로 main의 핵심 버전은 이미 0.19.0이에요. 위 목록은 이전 비교 기록이고, 남은 PR은 이전 0.18.0 기준이 아니라 최신 main에 맞춰야 해요.

### 새 PR 후보 1. 0단계 시작 대화와 01단계에 질문 방법 넣기

- **저장소:** 공용 corthex
- **바뀌는 파일:** `plugins/corthex/skills/corthex/references/starting-conversation.md`(새 절 '묻는 방법'), `plugins/corthex/skills/corthex-discover/references/01-domain.md`(준비 단계와 핫스팟), 필요하면 `corthex/SKILL.md`의 안내 한 줄, 출처 표기, 두 매니페스트와 모든 스킬의 `metadata.version`, 버전을 적은 문서 쌍, 스킬 본문을 읽는 테스트
- **단계:** 0(시작 대화), 01
- **완료 기준:** 4.2절 표의 규칙 여덟 줄이 참조 문서에 있어요. 0단계의 '필수 항목 없음, 체크포인트 없음'이 그대로예요. 실제 시작 대화 한 번에 적용한 기록이 있어요: 라운드 수, 질문 수, 남은 열린 질문 수, 사용자가 추천과 다르게 답한 수. 저장소 검사 다섯 개가 통과해요.
- **예상 작업량 [추정]:** 반나절. 시범 대화는 따로예요.
- **반론:** 0단계의 장점은 형식 없이 말하는 것이에요. 질문 방법을 넣으면 대화가 심문처럼 되고, 사용자가 '네'로 넘기면 결정처럼 보이는 추천만 쌓여요.

### 새 PR 후보 2. 13단계 발표에 HTML 발표와 영상 경로 잇기

- **저장소:** 공용 corthex
- **바뀌는 파일:** `plugins/corthex/skills/corthex-present/references/13-presentation.md`(경로 선택 표), `corthex-present/SKILL.md`의 안내 한 줄, `plugins/corthex/skills/corthex-uxui/references/tools.md`·`video.md`·`sources.md`(확인 날짜와 라이선스·비용·외부 전송 칸), 버전과 문서 쌍. 초안 PR의 바뀐 파일 목록(2026-12-06 UTC)에는 이 밖에 corthex-uxui의 `checklist.md`, 단계 계약 문서, `project.example.json`, 새 테스트 `tests/test_presentation_paths.py`가 있어요
- **단계:** 13, uxui
- **완료 기준:** 13단계 문서에 세 경로(Marp 슬라이드, HTML 발표, 영상)와 고르는 기준이 있어요. 도구마다 라이선스, 비용, 자료가 기기 밖으로 나가는지가 확인 날짜와 함께 적혀 있어요. Remotion은 회사 규모 조건, OpenMontage는 '따로 설치하는 도구로만'이 적혀 있어요. 영상 프롬프트 목록에서 읽은 장면 패턴이 우리 문장으로 들어가 있고 옮겨 쓴 프롬프트가 없어요. 저장소 검사 다섯 개가 통과해요.
- **예상 작업량 [추정]:** 반나절에서 하루
- **반론:** 도구 표에 HyperFrames, Remotion, Stageshow가 이미 있어요. 발표 연구가 아직 진행 중이라, 끝나기 전에 쓰면 다시 고쳐야 해요. 이 후보의 PR은 공통 파일 17개 말고도 디자인 09단계 PR과 같은 파일 넷(13단계 발표 참조 문서, corthex-uxui의 점검 목록과 도구 표, 단계 계약 문서)을 고쳐서, 뒤에 합쳐지는 쪽이 충돌을 풀어야 해요.

### 새 PR 후보 3. 화면 최악 조건 검사

- **저장소:** 공용 corthex
- **바뀌는 파일:** `plugins/corthex/skills/corthex-uxui/scripts/page-check.js`와 `interaction-check.py`, `references/checklist.md`, `plugins/corthex/skills/corthex-screen/references/08-screen-states.md`, `plugins/corthex/skills/corthex-build/references/12-qa.md`, `tests/test_uxui.py`, 버전과 문서 쌍
- **단계:** 08, 09, 12, uxui
- **완료 기준:** 다음 조건의 검사나 절차가 있어요: 최악 자료 주입(긴 글, 빈 값, 1,000개 목록), 200% 확대, 레이아웃 이동 기록, 요소끼리 겹쳐 놓임, 빈 영역, 5초 넘는 움직임의 일시정지, 투명도 줄이기와 대비 높이기 설정. 검사마다 결함을 재현하는 시험 자료가 테스트에 있어요. `page-check.js`가 페이지를 읽기만 하는 규칙이 그대로예요. 세 운영체제 CI가 통과해요.
- **예상 작업량 [추정]:** 하루에서 이틀
- **반론:** 디자인 09단계 PR과 같은 파일(corthex-uxui의 점검 목록, 08단계 화면 정의 참조 문서)을 고쳐서 충돌해요. 그 PR이 합쳐진 뒤에 시작해야 해요. 점검 목록은 새 PR 후보 2의 PR도 고치고, 12단계 QA 참조 문서는 이미 병합된 모바일 QA 기기 절차 PR에 이어 아직 열려 있는 형식 검증 PR도 고쳐요. 시작할 때 남은 두 PR이 아직 열려 있으면 같은 충돌이 또 생겨요. 정적 검사로는 긴 목록의 성능 문제를 잡지 못하고, 검사 시간이 늘어요.
- **상태:** 계획으로 둬요. 디자인 09단계 PR이 합쳐진 뒤에 시작해요. 시작할 때 남은 두 PR이 아직 열려 있는지 다시 확인해요.

### 새 PR 후보 4. 개인 플러그인에 외부 도구 목록과 설치 규칙

- **저장소:** 개인 비공개 플러그인
- **바뀌는 파일:** 개인 설정 스킬의 새 참조 문서 한 개(외부 도구 목록), SKILL.md의 안내 한 줄, 매니페스트 버전과 `metadata.version`, 플러그인 목록 검사 파일
- **단계:** 해당 없음 (개인 규칙)
- **완료 기준:** 기기별 선택 설치 목록이 있어요(emilkowalski/skills의 apple-design 등, Impeccable, diagram-design, HyperFrames, grill-me와 grilling, OpenMontage, Floorplan). 규칙이 적혀 있어요: 프로젝트 안에만 설치, 고정 커밋, 사용 통계 끄기, AGPL 도구는 별도 폴더, 설치하기 전에 출처 확인(3절의 다섯째 규칙). Floorplan 줄에는 4.4절의 지킬 것 여섯 가지가 모두 적혀 있어요. 물어보고 결제하는 유료 경계가 적혀 있어요: HyperFrames Studio Pro, Open Design 클라우드, phone-harness, Remotion 회사 라이선스. 그 플러그인의 테스트가 통과해요.
- **예상 작업량 [추정]:** 두세 시간
- **반론:** 목록은 금방 낡아요. 그 플러그인에 열려 있는 PR이 있어서 버전 번호를 맞춰야 해요.

### 새 PR 후보 5. 흐름 전환 목록과 그래프 정적 검사

- **저장소:** 공용 corthex
- **바뀌는 파일:** `plugins/corthex/skills/corthex-define/scripts/`의 새 Python 스크립트 한 개(03단계 흐름의 Mermaid 그림에서 전환 목록을 뽑고 그래프를 검사), `plugins/corthex/skills/corthex-define/references/03-user-flow.md`(검사 단계, 여정마다 복귀 점검 한 줄), `corthex-define/SKILL.md`의 안내 한 줄, 새 테스트 파일, 버전과 문서 쌍
- **단계:** 03 (07단계 화면 ID와 대조)
- **완료 기준:** 스크립트가 흐름 파일에서 전환 목록(흐름 ID, 출발 단계, 도착 단계, 화살표의 글)을 출력해요. 끊긴 연결, 시작에서 닿지 못하는 단계, 끝으로 나가지 못하는 단계를 하나씩 재현하는 시험 자료에서 그 문제를 보고하고 종료 코드 1로 끝나요. 문제가 없는 흐름은 0으로 끝나요. 읽지 못하는 문법은 '검사하지 못함'으로 보고하고 그런 다이어그램의 수를 출력해요. 이때의 종료 코드는 0이 아니고, 문제를 찾았을 때의 코드와도 달라요. Python 3.8 표준 라이브러리만 쓰고 세 운영체제 CI가 통과해요. wireflow-review의 코드, 예제, 문구를 옮기지 않았어요.
- **예상 작업량 [추정]:** 하루
- **반론:** 03단계 흐름은 사람이 읽는 Mermaid 그림이라 쓰는 방식이 여러 가지예요. 스크립트가 읽지 못한 그림을 통과로 보이게 하면 검사가 없는 것보다 나빠요. Mermaid를 읽는 코드가 corthex-diagram의 검사 스크립트와 이 스크립트 둘로 늘어요. 스킬의 링크는 자기 폴더 안에 머물러야 해서 한 파일을 함께 쓸 수 없어요.
- **근거:** [wireflow-review 조사 보고서](research/2026-12-07-wireflow-review.ko.md)의 아이디어 2와 6. 03단계 문서에는 이미 '모든 흐름에 끝이 있다'는 검사 항목이 있고, 12단계는 03단계의 화살표 하나를 전환 하나로 세요.

### 새 PR 후보 6. 외부 도구를 들이기 전의 출처 확인 절차

- **저장소:** 공용 corthex
- **바뀌는 파일:** `plugins/corthex/skills/corthex/references/`의 새 참조 문서 한 개(파일 이름은 PR에서 정해요), `corthex/SKILL.md`의 안내 한 줄, 버전과 문서 쌍, 스킬 본문을 읽는 테스트
- **단계:** 모든 단계 (외부 도구를 설치하거나 실행하기 전)
- **완료 기준:** 참조 문서에 확인 순서가 있어요: 저장소·패키지·공식 사이트가 서로를 가리키는지, 패키지의 출처 증명이나 체크섬, LICENSE와 그 파일의 변경 기록, 설치할 때 자동으로 도는 스크립트, 설치가 바꾸는 것(전역 설정 포함), 네트워크를 끊은 격리 환경에서의 첫 실행, 버전 고정, 확인하지 못한 것을 적는 칸. 별 수나 내려받기 수를 공식 여부의 근거로 쓰지 않는다는 문장이 있어요. 확인 시점이 '처음 설치하거나 실행하기 전, 그리고 결정을 (a)로 바꾸기 전'으로 적혀 있어요. 이 문서(`docs/`의 문서 쌍) 3.4절에 그 참조 문서를 첫 기록의 절차로 가리키는 문장을 더해요. 스킬의 링크는 스킬 폴더 안에 머물러야 해서 참조 문서에서 이 문서로는 링크하지 않아요. 저장소 검사 다섯 개가 통과해요.
- **예상 작업량 [추정]:** 반나절
- **반론:** 절차가 길면 건너뛰게 돼요. 이 표에서 출처 증명까지 확인한 후보는 REA 하나라서, 다른 도구에서는 대부분의 칸이 '확인하지 못함'으로 남을 수 있어요. 공식 출처라는 것이 안전하다는 뜻도 아니에요.
- **근거:** [REA 평가 문서](research/2026-12-07-rea-evaluation.ko.md)의 1절, 2절과 아이디어 5. [Floorplan 조사 보고서](research/2026-12-07-floorplan-study.ko.md) 3절의 네트워크 없는 실행 방법.

### 새 PR 후보 7. 스터디 문서의 근거 기록 칸과 '모르는 것' 절

- **저장소:** 공용 corthex
- **바뀌는 파일:** `plugins/corthex/skills/corthex-study/references/structure.md`(근거 기록 칸), `plugins/corthex/skills/corthex-study/references/writing.md`('모르는 것' 절), 필요하면 `corthex-study/SKILL.md`의 안내 한 줄, 버전과 문서 쌍, 스킬 본문을 읽는 테스트
- **단계:** study
- **완료 기준:** 스터디 문서의 주장마다 출처 종류, 확신도, 본 범위(몇 개 중 몇 개)를 적는 방법이 구조 참조 문서에 있어요. 문서 끝에 '모르는 것' 절을 두고 '찾지 못함'과 '없음'을 구분해서 쓰는 규칙이 작성 참조 문서에 있어요. 같은 한계 문장을 결과마다 되풀이하지 않는다는 규칙이 있어요. 참조 문서 안에 짧은 예가 하나 있어요. 저장소 검사 다섯 개가 통과해요.
- **예상 작업량 [추정]:** 반나절
- **반론:** 칸이 늘면 문서가 길어지고, 고등학생도 읽을 수 있게 쓴다는 스킬의 목표와 부딪힐 수 있어요. 지금 원칙(사실, 관찰, 가설을 나눠 쓰기, [추정] 표시)과 겹치는 부분은 새로 쓰지 않고 가리켜야 해요.
- **근거:** [REA 평가 문서](research/2026-12-07-rea-evaluation.ko.md)의 4절(근거와 한계 표시)과 아이디어 2, 3. REA는 한계 문장 19개가 결과마다 통째로 되풀이돼서 12KB 응답에서 실제 값이 한 줄이었어요.

### 새 PR 후보 8. 계약과 코드의 차이 검사

- **저장소:** NEXUS 제품 저장소(`kodonghui/corthex-nexus`)부터. 공용 corthex의 문구는 그 뒤예요
- **바뀌는 파일:** 제품 저장소에서는 라우터가 등록한 경로 목록을 내놓는 방법과, 그 목록을 `api/openapi.yaml`의 operation과 비교하는 테스트. 공용 corthex에서는 `plugins/corthex/skills/corthex-contract/references/06-api.md`와 `plugins/corthex/skills/corthex-build/references/12-qa.md`의 계약 테스트 설명에 한 줄씩(모바일 QA 기기 절차 PR은 병합되었고, 형식 검증 PR도 같은 12단계 문서를 고쳐요), 그리고 버전(두 매니페스트와 모든 스킬의 `metadata.version`)과 문서 쌍
- **단계:** 06, 11, 12
- **완료 기준:** 제품 저장소의 테스트가 계약에만 있는 operation과 코드에만 있는 경로를 하나씩 이름으로 보고하고, 차이가 있으면 실패해요. 라우터 표를 거치지 않는 경로(조사 보고서가 본 `POST /mcp` 같은 직접 분기)는 예외 목록에 이유와 함께 적어요. 정적 추출을 흉내 내지 않고 제품의 라우터에게 목록을 받아요. 그 테스트가 제품 저장소의 CI에서 돌아요.
- **예상 작업량 [추정]:** 하루
- **반론:** 제품마다 라우터가 달라서 공용 스크립트로 만들기 어렵고, 첫 PR은 NEXUS 한 제품에만 쓸모가 있어요. 12단계 문서는 이미 계약 테스트를 저장소에 두라고 해서, 제품의 기존 테스트가 같은 차이를 이미 잡고 있을 수 있어요. 이 조사에서는 제품 저장소의 테스트를 읽지 않았어요.
- **근거:** [Floorplan 조사 보고서](research/2026-12-07-floorplan-study.ko.md)의 3절(계약의 operation 61개 중 40개를 찾았고, 놓친 21개의 이유)과 아이디어 1.

### 계획으로 둘 것

지금 PR로 만들지 않고 앞선 일이 끝난 뒤에 시작하는 것들이에요. 모바일 도구 비교는 후속 PR에서 기존 결정을 이어 가요. 측정이 끝나면 device-agents.md의 도구 순서를 정하고, agent-device를 반영하며 mobile-mcp는 측정 결과에 따라 판단해요. 이미 등재된 mobile-agent-testers는 새로 넣지 않아요.

| 계획 | 넣을 곳 | 기다리는 것 | 반론과 위험 |
|---|---|---|---|
| 모바일 QA 도구 순서 후속 PR | 공용 corthex (corthex-build의 device-agents.md) | 모바일 도구 비교 측정 완료 | agent-device는 기존 결정을 반영하고 mobile-mcp는 측정에 따라 판단해요. mobile-agent-testers는 이미 등재됐어요 |
| 화면 최악 조건 검사 (새 PR 후보 3) | 공용 corthex (corthex-uxui, 08, 12) | 디자인 09단계 PR이 합쳐지는 것. 같은 파일을 고쳐요 | 후보 3의 반론과 같아요 |
| 08단계 와이어프레임을 조작으로 이어서 눌러 걷기. 화면마다 '기획 원문 / AI 추정' 표식과 미정 질문 | 공용 corthex (corthex-screen 08) | 새 PR 후보 5의 전환 목록, 그리고 디자인 09단계 PR이 08단계와 09단계의 경계를 정하는 것 | 09단계 목업도 누르는 것이라 도구가 둘이 될 수 있어요. 08단계의 출력 템플릿은 hub가 읽어서, 형식을 바꾸면 hub와 테스트를 함께 고쳐야 해요 |
| 전환 목록에서 12단계 TC 초안 뽑기. 모바일 QA 비교 실험에서 같은 전환 목록을 공통 분모로 쓰기 | 공용 corthex (corthex-build 12) | 새 PR 후보 5. 병합된 기기 안내를 기준으로 형식 검증 PR과 조정 | `test-plan.md` 형식은 hub가 읽으므로 형식은 그대로 두고 행만 채워야 해요. 초안 TC가 검토 없이 계획에 남으면 커버리지 숫자만 커져요 |
| NEXUS 핀에 화면 ID, 조작 ID, 화면 크기, 그 순간의 상태값을 함께 저장하기. 핀 여러 개를 개발 요청 프롬프트 하나로 복사하기. 상태를 '원본에 반영됨'과 '개발에 전달됨'으로 나누기. 사이트맵 위에 흐름 하나의 경로를 겹쳐 보기 | NEXUS 제품 저장소, 이 저장소의 hub | 핀이 지금 저장하는 필드를 제품 저장소에서 확인하는 것. hub에는 아직 핀 명령이 없어요 | hub의 스냅샷 형식이나 페이지 템플릿이 바뀌면 제품 PR 연결과 호환성 검사가 필요해요 |
| hub의 아래쪽 방향 검사: 화면, 화면 상태, 흐름 어디에서도 가리키지 않는 API 항목을 경고하고, TC가 가리키지 않는 API를 목록으로 내기 | 이 저장소의 hub (corthex-nexus 플러그인) | 06단계 계약에 호출 주체(에이전트, 커넥터)를 적는 방법을 정하는 것 | 호출 주체를 적지 않으면 에이전트와 hub가 부르는 API가 오탐으로 나와요(Floorplan의 blueprint 시험에서 11건). hub의 스냅샷 형식이 바뀌면 제품 PR 연결과 호환성 검사가 필요해요. 테스트 코드의 요청을 엔드포인트와 맞추는 방식은 언어마다 분석이 달라서 뒤로 둬요 |
| NEXUS의 화면별 의존 보드: 화면 하나를 고르면 그 화면이 부르는 API와 그 API가 쓰는 테이블을 한 보드에 | NEXUS 제품 저장소 | 제품 저장소의 작업 순서를 정하는 것 | 자료는 추적 링크에 이미 있어요(조사 보고서). 추적 링크가 비어 있는 프로젝트에서는 빈 보드가 돼요 |
| 12단계 릴리스 게이트의 점검 목록: 1차 보안 점검(코드 속 키, Git에 올라간 `.env`, 브라우저로 나가는 비밀 환경 변수, CORS `*`, RLS 없는 테이블)과 배포물 노출 점검(소스 맵, 디버그 파일, 자격 증명 표지) | 공용 corthex (corthex-build 12) | 병합된 기기 안내를 기준으로 형식 검증 PR과 조정 | 목록만 있고 스캐너가 없으면 사람이 건너뛰어요. 스캐너를 만드는 것은 난이도가 높아요(조사 보고서). 목록을 통과했다는 것이 안전하다는 뜻은 아니에요. 코드 속 키는 11단계에 이미 있는 검사(차이에 비밀값이 없을 것)와 겹치므로, 목록은 그 검사를 가리키고 같은 검사를 하나 더 만들지 않아요 |
| 설치·제거 왕복 시험: 가짜 홈에서 설치하고, 차이를 기록하고, 제거한 뒤 원본과 바이트를 비교 | 이 저장소의 테스트(corthex-memory, corthex-nexus), 공용 corthex (corthex-build 12) | 우리 플러그인이 설정 파일에 무엇을 쓰는지 목록으로 만드는 것. 이 조사에서는 만들지 않았어요 | 12단계 문서의 문구는 위 릴리스 게이트 항목과 같은 파일이라 함께 가야 해요 |
| corthex-uxui의 레퍼런스 측정 스크립트: 공개 화면의 글자 크기 단계, 줄 간격, 여백 단위, 색 수, 모서리 반경, 그림자를 읽기 전용으로 집계 | 공용 corthex (corthex-uxui) | 디자인 09단계 PR이 합쳐지는 것(같은 스킬을 고쳐요) | 남의 화면을 측정하는 일이라, 값만 세고 화면의 글, 그림, 코드는 가져오지 않는다는 선을 지켜야 해요. 측정한 값을 그대로 따라 하면 베끼기가 돼요. 브라우저를 몰아서 여는 검사는 저장소 규칙상 로컬이나 스테이징 사본만 열 수 있어서, 이 스크립트는 `page-check.js`처럼 사용자가 연 페이지 안에서 읽기만 하는 JavaScript 한 파일이어야 해요 |

**후보에서 뺀 것.** 이 표를 등록부 문서로 유지하고 스킬의 외부 링크마다 등록부 행이 있는지 테스트로 확인하는 안은 뺐어요. 확인 날짜가 낡아도 '확인됨'으로 보이기 때문이에요. 남는 빈틈이 하나 있어요. 외부 링크의 라이선스와 확인한 날을 적는 출처 문서는 corthex-uxui에만 있고(`references/sources.md`), 외부 링크가 있는 다른 스킬에는 없어요. 이 빈틈을 메우는 일은 이 문서의 계획에 넣지 않았어요.

## 7. 확인한 것과 확인하지 못한 것

**확인한 것**

- 후보 33개 저장소의 LICENSE 파일(또는 없음), 기본 브랜치의 맨 위 커밋과 날짜를 GitHub API로 읽었어요. 2026-12-19에는 Google DESIGN.md와 HotGaze를 같은 방법으로 읽었고, 시험에 쓴 커밋의 taste-skill LICENSE도 읽었어요(3.4절). beautifului.dev의 라이선스는 복사한 코드에 함께 있었고, 21st.dev의 라이선스는 부품마다 그 페이지에 있어요(3.1절).
- README, NOTICE, CREDITS, 서드파티 고지 파일에서 자산 조건과 비용 안내를 읽었어요.
- Taste Skill은 SKILL.md(381줄), CHANGELOG, 예시의 CREDITS.md, 이전 버전의 SKILL.md를 읽었어요. grill-me는 스킬 파일 셋과 설명 문서 둘을 읽었어요.
- 우리 쪽은 이 저장소 `main`(커밋 `cb9b1d1`)의 스킬 문서와 검사 스크립트를 읽었어요.
- 디자인 후보는 비공개 디자인 비교 저장소의 조사 글 세 편(emilkowalski/skills, Hallmark, 디자인 스킬 비교)을 받아 썼어요.
- wireflow-review는 별도 작업자가 스킬 문서와 스크립트를 읽고 예제를 눌러 본 [조사 보고서](research/2026-12-07-wireflow-review.ko.md)를 받아 썼어요. 라이선스 사실 셋(GitHub API의 `license: null`, 라이선스 조회 404, 제작자 문서 84행의 문장)은 이 문서를 고치면서 GitHub API로 다시 확인했어요.
- Floorplan은 별도 작업자가 스크립트를 읽고 네트워크가 없는 네임스페이스에서 돌려 본 [조사 보고서](research/2026-12-07-floorplan-study.ko.md)를 받아 썼어요. 보고서의 캡처 11장은 이 문서를 고치면서 하나씩 열어 비밀값과 개인 경로가 없는지 봤어요. LICENSE의 첫머리와, 시험 대상 저장소가 공개 저장소라는 것은 GitHub API로 다시 확인했어요.
- REA는 별도 작업자가 공식 출처를 확인하고 네트워크를 끊은 컨테이너에서 설치와 시험을 해 본 [평가 문서](research/2026-12-07-rea-evaluation.ko.md)를 받아 썼어요. 그 문서의 숫자는 이 문서에서 다시 측정하지 않았어요.

**확인하지 못한 것**

- 이 문서를 쓴 조사에서는 어떤 후보도 설치하지 않았고 후보의 스크립트를 실행하지 않았어요. 실제로 돌려 본 것은 별도 조사 셋뿐이에요(wireflow-review의 예제 HTML 한 파일, Floorplan의 스크립트, REA의 명령줄 도구). Floorplan의 지도 서버는 네트워크가 있는 상태에서 돌렸고, wireflow-review의 예제는 브라우저의 외부 요청을 가로채 막은 상태에서 열었고, 나머지는 네트워크를 끊은 환경이었어요. 나머지 후보의 가치와 위험 칸은 문서를 읽고 판단한 것이에요.
- 모바일 QA 비교 측정, 발표 연구의 영상 도구 부분, auto-ontology 보고서는 진행 중이라 결과를 반영하지 못했어요. 그 결과가 나오면 해당 행을 고쳐요.
- 도식 새 형식은 PR이 열려 있어요(5절). 그 PR의 내용과 도식 조사의 결과는 읽지 않았고, 도식 후보 네 행은 그에 맞춰 고치지 않았어요.
- 형식 검증은 초안 PR이 열려 있어요(6절). 그 PR의 내용은 읽지 않았고 결정도 이 표에 옮기지 않았어요.
- Floorplan은 마켓플레이스 설치 흐름, 설치본의 자동 갱신과 버전 고정, 지도에 질문하는 기능, 실제 비밀값이 있는 비공개 저장소, Windows와 macOS에서 확인하지 않았어요. 지도 조회 스크립트(`query.mjs`)를 돌렸을 때의 네트워크 시스템 호출도 조사 보고서에 기록이 없어요.
- REA는 네이티브 디컴파일, Electron 앱, 안드로이드, 에이전트 세션에 MCP 서버를 붙인 사용을 시험하지 않았어요. npm으로 설치하는 경로와, 그때 따로 받아 오는 선택 의존성 `frida`도 확인하지 않았어요.
- (a)가 들어간 나머지 행의 출처 확인(3.4절)은 하지 않았어요. 다른 작업에서 이미 돌렸거나 시안·측정에 쓴 도구(Hallmark의 검사 도구, agent-device, agent-desktop, mobile-mcp, Astryx, Montage, emilkowalski/skills, UI UX Pro Max)의 출처 확인도 하지 않았어요.
- 새 PR 후보 8이 말하는 NEXUS 제품 저장소의 기존 테스트는 읽지 않았어요.
- wireflow-review 제작자에게 라이선스를 묻지 않았어요.
- 새 PR 후보 1과 2의 PR 초안은 제목과 바뀐 파일 목록만 봤어요. 후보 4의 PR 초안은 제목, 커밋, 바뀐 파일 목록, 차이에 도구 이름이 나오는지와 Floorplan 항목만 봤어요.
- 형식 검증 PR의 시범 PR과 시범에서 나온 버그 이슈는 제목과 상태(열림, 시범 PR은 초안)만 봤어요.
- Remotion의 가격 페이지와 자주 묻는 질문, React Bits Pro의 조건, phone-harness의 서비스 약관과 직접 설치 문서는 읽지 않았어요.
- npm 패키지의 라이선스 표기가 저장소와 같은지는 따로 확인하지 않았어요.
- Astryx 자체의 글꼴·아이콘 조건, Open Design과 html-video에 묶인 템플릿 하나하나의 출처는 확인하지 않았어요.
- 법 조항의 풀이는 원문을 읽은 것이고 법률 자문이 아니에요.

## 8. 근거 목록

**우리 저장소**

- [시작 대화 참조 문서](../plugins/corthex/skills/corthex/references/starting-conversation.md), [01단계 참조 문서](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-discover/references/01-domain.md)
- [corthex-uxui 도구 표](../plugins/corthex/skills/corthex-uxui/references/tools.md), [영상 제작 절차](../plugins/corthex/skills/corthex-video/references/workflow.md), [영상 합성 도구](../plugins/corthex/skills/corthex-video/references/compose.md), [영상 검사 목록](../plugins/corthex/skills/corthex-video/references/checklist.md), [덱 도구](../plugins/corthex/skills/corthex-present/references/deck-tools.md), [검사 목록](../plugins/corthex/skills/corthex-uxui/references/checklist.md), [페이지 검사 스크립트](../plugins/corthex/skills/corthex-uxui/scripts/page-check.js)
- [09단계 목업 참조 문서](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-screen/references/09-mockup.md), [08단계 화면 상태 참조 문서](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-screen/references/08-screen-states.md)
- [12단계 QA 참조 문서](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-build/references/12-qa.md), [기기 에이전트 참조 문서](../plugins/corthex/skills/corthex-build/references/device-agents.md)
- [도식 대상 참조 문서](../plugins/corthex/skills/corthex-diagram/references/targets.md), [13단계 발표 참조 문서](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-present/references/13-presentation.md), [컴퓨터와 웹 조작 참조 문서](../plugins/corthex/skills/corthex/references/computer-and-web.md)
- [corthex-study 구조 참조 문서](../plugins/corthex/skills/corthex-study/references/structure.md), [corthex-study 작성 참조 문서](../plugins/corthex/skills/corthex-study/references/writing.md), [06단계 API 참조 문서](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-contract/references/06-api.md)
- [NOTICE](../NOTICE)

**자세히 읽은 원문**

- Taste Skill: [SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/skills/taste-skill/SKILL.md), [CHANGELOG.md](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/CHANGELOG.md), [이전 버전 v1의 SKILL.md](https://github.com/Leonxlnx/taste-skill/blob/f6831c5df8ad546c2567535442f1691a823868e3/skills/taste-skill-v1/SKILL.md), [예시의 CREDITS.md](https://github.com/Leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/examples/v2/CREDITS.md)
- grill-me: [grilling 스킬](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/skills/productivity/grilling/SKILL.md), [grill-me 스킬](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/skills/productivity/grill-me/SKILL.md), [grill-me 설명 문서](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/docs/productivity/grill-me.md), [grilling 설명 문서](https://github.com/mattpocock/skills/blob/c31e1691f9d22911b0819d8bf8e4624fdf190a9f/docs/productivity/grilling.md)
- 고지 파일: [Stageshow NOTICE.md](https://github.com/benjitaylor/skills/blob/299140fafd08df55a9c234e610c3f64af3f45531/stageshow/NOTICE.md), [Impeccable NOTICE.md](https://github.com/pbakaus/impeccable/blob/2c8eadfe116fd49e53ac8bc7e0b90495758335e5/NOTICE.md), [HyperFrames CREDITS.md](https://github.com/heygen-com/hyperframes/blob/8e8333e8b9a30104a4af0efac7178f1766ef3eff/CREDITS.md), [diagram-design THIRD_PARTY_LICENSES.md](https://github.com/cathrynlavery/diagram-design/blob/d493a68c765801dc4dd656f023d30534df41f51a/THIRD_PARTY_LICENSES.md), [agent-device THIRD_PARTY_NOTICES.md](https://github.com/callstack/agent-device/blob/202d135063638f128e23cebb018da527110cd6c6/THIRD_PARTY_NOTICES.md)
- wireflow-review: [조사 보고서](research/2026-12-07-wireflow-review.ko.md), [제작자의 release/README.ko.md](https://github.com/JeongK7998/wireflow-review/blob/094b1c6f12b0368d8e38e511cb66190bc9587eaf/release/README.ko.md)(84행의 라이선스 문장)
- Floorplan: [조사 보고서](research/2026-12-07-floorplan-study.ko.md)
- REA: [평가 문서](research/2026-12-07-rea-evaluation.ko.md)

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
- [google-labs-code/design.md](https://github.com/google-labs-code/design.md/tree/326ec860e51fce0241ce4d750df0fe880a374759)
- [suryakosaraju/hotgaze](https://github.com/suryakosaraju/hotgaze/tree/a018facf07fbe6f26b589c2df5d66dfbbba93676)
- [beautifului.dev](https://www.beautifului.dev/), [21st.dev](https://21st.dev): 2026-12-19에 읽은 사이트
