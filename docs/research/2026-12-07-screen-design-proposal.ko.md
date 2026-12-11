# 09단계 디자인 방향과 화면 인수인계 — 변경 제안 기록

[English](2026-12-07-screen-design-proposal.md)

날짜: 2026-12-07. 상태: **2026-12-07 사용자가 변경을 채택했으며, 릴리스나 개별 프로젝트의 최종 디자인 승인은 아니다.** [화면 입력 감사](2026-12-07-screen-input-audit.ko.md)의 후속 변경이다. 공개 기록에는 범용 절차, 공개 1차 자료와 파일럿 집계 관찰값만 담고 제품의 소스 데이터·비공개 조사 문서·시안 이미지는 넣지 않는다.

## 사용자 검토를 거쳐 채택된 결정

| 기존 규칙 | 추천하는 변경 결정 | 주요 반론과 보호 장치 |
| --- | --- | --- |
| 화면마다 시안 두 개 후 방향 선택 | 방향이 확정되지 않았다면 대표 화면/흐름에서 초기 시안 네 개: 서로 다른 방법론 세 개와 통제 비교용 한 개. 블라인드 후보 선정, 최대 세 최종 후보의 촬영 후 검토, 최종 투표, 체크포인트에서 확정. | 시안이 늘면 시간과 투표 피로가 늘어난다. 요청 없이는 초기 다섯 개로 제한하고 기존 기능의 확정 방향은 유지한다. 통제된 쌍은 한 축의 효과를 분리하며 시안을 무한히 늘리는 이유가 아니다. |
| 토큰과 확정 목업이 주 산출물 | 근거·범위·검사·결정 기록이 있는 프로젝트 정책서를 선택 산출물로 둔다. 투표는 추가 전용 기록으로 승인된 규칙과 분리하고 확인된 learn-taste 제안만 DESIGN.md·토큰·검사에 반영한다. | 기록이 계약과 중복되거나 한 사람의 취향에 과적합될 수 있다. 디자인 계약은 하나이며 증거만 연결한다. 일반화에는 별도 승인이 필요하다. |
| 09는 08을, 11은 04·05·06·08과 작업을 명시적으로 읽음 | 목업과 프론트엔드 구현 전에 실제 관련 01~08 소스를, 구현에서는 승인된 09와 10도 읽는다. 버전과 기대 항목 커버리지를 기록한다. | 입력·기록량만큼 시간과 컨텍스트 비용이 든다. 관련 항목과 공유 소스 전체를 읽되 무관한 기능 자료까지 로딩하지 않는다. 선언한 커버리지 검사기는 누락·오래된 증거를 찾지만 의미 검증이나 실제 읽기를 증명하지는 못한다. |
| 기존 수치·인터랙션 검사 | 모든 후보에 유지한다. 적용 요구사항에 어긋나는 것으로 재현된 Floor만 차단하는 AI 티 검사를 추가하고 최종 후보 최대 세 개와 확정 방향만 촬영 후 자기 검토한다. | 숫자는 의미·미감을 놓치고 탐지기는 방법론 편향이나 한국어 대문자 약어 오탐이 있으며 영상은 비용·프레임 누락 한계가 있다. 각 결과를 분리하고 독립적인 직접 사용 및 사용자 체크포인트를 유지한다. |
| Carbon+CORTHEX의 Plex Sans KR, 14px body-01, 16px 패널 모서리 | Carbon 파일·팔레트·테마·리졸버 유지. **신규** 프로젝트 층에 Pretendard 우선, 16px 루트의 본문 16px, 줄 간격 1.5~1.6, 자간 0, 박스/패널 8/12px 제안. 라이선스 있는 로컬 폰트 또는 실제 대체 폰트를 기록한다. | 별도의 층 유지 비용이 있고 한글에 적합한 시스템 전체가 더 저렴할 수도 있으며 토큰만으로 배치는 개선되지 않는다. 확정된 복사본을 자동 갱신하지 않고 한 축씩 비교한 투표가 쌓인 후에 바탕 교체를 별도 결정한다. |
| 스터디 지침 일부 반영 | 미선택 텍스트 대비, 표면 구분 효과, 접근 가능한 트리 키보드 조작, 화면/상태/API 수 분리, 한글 보조 글자 13px 기본 하한, 발표 중복 제거와 시연 백업을 추가한다. 주요/보조 버튼 목표, 화면 비평 양식, 증거 다섯 가지, 선택 도구 참고표도 추가한다. | 13px, 44/40px 같은 값은 디자인 기본값이지 새 WCAG 규정이 아니다. 접근성 예외, 프로젝트 계약, 자막과 독립적 사용자 증거를 유지하고 도구를 설치하지 않는다. |
| 모델 선택 미지정 | 복잡한 리서치·정책서에는 Opus 또는 사용이 허용된 Fable, 첫 시안과 반복 수정에는 Sonnet, 계약이 복잡하면 Opus, 독립 커버리지 검증이 있는 작은 작업에만 Haiku를 제안한다. | 화면 두 개 한 번의 실행은 신뢰성이나 취향 순위가 아니고 비용·구독 사용량도 미측정이다. 유료 모델 선택이나 설정 변경을 자동으로 하지 않는다. |

## 브랜치 변경 내용

- [09 목업 계약](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-screen/references/09-mockup.md), [입력과 커버리지](../../plugins/corthex/skills/corthex-screen/references/screen-inputs.md), [정책서 템플릿](../../plugins/corthex/skills/corthex-screen/references/design-policy.md), [취향 증거](../../plugins/corthex/skills/corthex-screen/references/taste-log.md), [검사 게이트와 모델 권고](../../plugins/corthex/skills/corthex-screen/references/design-review.md).
- [11 프론트엔드 인수인계](../../plugins/corthex/skills/corthex-build/references/front-end.md)와 사이트맵·화면 정의·WBS 규칙 정렬. `coverage-check.py`는 명시된 소스 인벤토리와 항목 결과를 오프라인에서 읽기 전용으로 대조한다. 일부 검사 통과가 누락된 필드·응답·라우트나 이전 09 버전을 덮지 못함을 테스트한다.
- [화면 조판·부품](../../plugins/corthex/skills/corthex-uxui/references/ui-terms.md), [트리·인터랙션 직접 사용](../../plugins/corthex/skills/corthex-uxui/references/interaction.md), [증거·비평](../../plugins/corthex/skills/corthex-uxui/references/checklist.md), [발표](https://github.com/kodonghui/corthex/blob/fc1401c0fb4c22201fe285a5005c4fc7d911b800/plugins/corthex/skills/corthex-present/references/13-presentation.md). 지원되는 Claude Code 세션의 공식 `/design` 명령 안내는 유지한다.
- 신규 프로젝트 CORTHEX 토큰 층, 테스트 픽스처, 두 코어 매니페스트 및 스킬 메타데이터에 이번 변경의 마이너 버전을 반영한다. 기본 단계 소스, 추적 ID 유형, 스냅샷 형식, 승인된 프로젝트 데이터는 변경하지 않는다. 릴리스 태그나 폰트 파일도 추가하지 않는다.

## 파일럿 한계와 공개 근거

화면 두 개에서 모델별 시안을 한 번 만든 경과 시간은 Haiku 10:22(집계 기준 상태 세 개 누락), Sonnet 14:52(집계 기준 상태·API 누락 없음), Opus 21:50(집계 기준 상태·API 누락 없음), Fable 35:16(집계 기준 API 한 개 누락)이었다. 부분 필드도 있었고, 로컬 전용 작업은 Opus 집계에서 제외했지만 Fable에서는 누락으로 계산했다. API 매핑은 실제 서버 연동 테스트가 아니다. 실행마다 테스트 커버리지는 동일하지 않았으며 같은 입력 제공이 모델의 실제 읽기를 보장하지 않았다. 구독 사용량 측정, 반복 실험, 완료된 투표, 독립적인 실제 사용성 결과는 주장하지 않는다. 모델 역할과 시안 수·투표 횟수 기준은 제안이다.

공개 근거: [KRDS 타이포그래피](https://www.krds.go.kr/html/site/style/style_03.html), [한글 조판 요구사항](https://www.w3.org/TR/klreq/), [Pretendard OFL 1.1](https://github.com/orioncactus/pretendard/blob/main/LICENSE), [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [트리 뷰 패턴](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/), [중복 원리](https://doi.org/10.1017/CBO9781139547369.015), [learn-taste와 prototype](https://github.com/emilkowalski/skills), [Hallmark](https://github.com/Nutlope/hallmark), [촬영 리허설](https://github.com/benjitaylor/skills/blob/main/stageshow/SKILL.md), [Claude Code 아티팩트 명령](https://code.claude.com/docs/en/artifacts#draft-a-design-canvas), [모델 선택](https://code.claude.com/docs/en/model-config). 선택 도구는 참고 자료일 뿐 설치하거나 번들로 포함하지 않는다.

## 롤백과 다음 검증

병합 전 브랜치의 회귀 테스트와 리뷰를 확인한다. 버전이 고정된 프로젝트의 복사본을 사용자 별도 승인 없이는 갱신하지 않는다. 다음 시안에서는 동일 계약·픽스처·디자인 축 비교를 반복하고 개별 커버리지와 관찰한 사용성을 보고해 추가 검사의 비용 대비 효과를 검토한다. CI 통과만으로 디자인 선호나 실제 사용자 사용성을 확인했다고 할 수 없다.
