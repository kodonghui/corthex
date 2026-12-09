# 다이어그램 연결선과 시스템 컨텍스트 다이어그램

[English](2026-12-09-diagram-routing.md)

조사 기록, 확인일 2026-12-09(KST). 엉킨 화살표를 따라가지 않아도 시스템의 입력과 출력, 발표 단계별 흐름을 파악할 수 있는 방법을 조사했다. 아래는 표준, 원 논문, 도구 공식 문서다.

| 자료 | 확인한 내용 | 한계 |
| --- | --- | --- |
| C4 모델, [System context diagram](https://c4model.com/diagrams/system-context), [Notation](https://c4model.com/diagrams/notation) | 대상 시스템 하나를 중심에 두고, 상호작용하는 사람과 외부 시스템을 주변에 배치한다. 각 요소의 이름과 관계의 방향, 레이블, 표기법을 명시한다. | C4는 특정 표기법을 강제하지 않는다. 좌우 열 배치, 직각 연결선, 역할 표시, 내부 단계를 요구하지 않는다. 엄밀한 C4 컨텍스트 다이어그램에는 내부 상세 구조를 넣지 않는다. |
| OMG, [UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/PDF), §18.1.4 및 부록 B.1 | 유스케이스의 대상 시스템을 이름이 있는 사각형으로 표시하고 여러 유스케이스를 그 안에 배치할 수 있다. 다이어그램 교환 형식은 모델 의미와 별도로 요소의 위치와 연결선 경유점을 기록한다. | 유스케이스 다이어그램은 데이터 흐름도가 아니다. 해당 조항은 직각 연결선을 의무화하지 않는다. |
| OMG, [BPMN 2.0.2](https://www.omg.org/spec/BPMN/2.0.2/PDF), §§7.5–7.6, 40–41쪽 | 순서 흐름은 왼쪽에서 오른쪽 또는 위에서 아래로 방향을 통일하고, 메시지 흐름이 함께 있으면 두 흐름에 직각 방향을 적용하도록 권장한다. | 배치 권장 사항이며 각 요소의 어느 면에도 연결할 수 있다. BPMN의 화살표 의미를 컨텍스트 다이어그램에 그대로 적용하지 않는다. |
| Purchase (1997), [Which aesthetic has the greatest effect on human understanding?](https://link.springer.com/chapter/10.1007/3-540-63938-1_67) (출판사 초록) | 추상 그래프 이해 실험에서 비교한 다섯 가지 요소 중 연결선 교차 감소의 영향이 가장 컸다. 굴절과 대칭의 영향은 더 작았다. | 직교 격자와 최소 각도는 통계적으로 유의한 효과를 보이지 않았다. 직각 연결선이 대각선보다 항상 좋다는 근거가 아니다. |
| Ware 외 (2002), [Cognitive Measurements of Graph Aesthetics](https://journals.sagepub.com/doi/10.1057/palgrave.ivs.9500013) (출판사 초록) | 스프링 레이아웃에서 최단 경로를 찾을 때 경로 길이, 연결선 방향의 연속성, 교차가 중요했다. 방향을 적게 바꿔도 읽을 수 있도록 설계할 근거가 된다. | 특정 과제와 레이아웃에 대한 실험으로, 시스템 컨텍스트 다이어그램을 직접 검증한 연구는 아니다. |
| Purchase 외 (2001), [Graph drawing aesthetics and the comprehension of UML class diagrams](https://courses.ischool.berkeley.edu/i247/f05/readings/Purchase_UML_OzIV01.pdf), §§1.8–1.9, 2 | 추상 그래프 연구의 일부 결과가 UML 이해 과제에는 그대로 적용되지 않았다. 연결선 모양뿐 아니라 분야별 모델의 의미도 중요하다. | 실험 A에서 직교성의 유의한 효과는 없었고 굴절 수가 적은 다이어그램은 대조군보다 성과가 좋지 않았다. 보편적인 최적 배치라고 단정할 수 없다. |
| Mermaid, [Flowcharts: styling line curves](https://mermaid.js.org/syntax/flowchart.html#styling-line-curves), [Layouts](https://mermaid.js.org/config/layouts.html) | 플로차트에서 `linear`, `step`, `stepBefore`, `stepAfter`를 지정할 수 있고 ELK 레이아웃도 지원한다. 개별 연결선 설정은 다이어그램 설정보다 우선한다. | `linear`는 정렬되지 않은 점을 대각선으로 연결할 수 있다. 모서리의 곡선이나 교차점의 점프 표시 등 최종 모양은 렌더러와 대상 버전에 따라 달라진다. 소스 설정만으로 결과를 보장할 수 없다. |
| Eclipse Layout Kernel, [ELK Layered](https://eclipse.dev/elk/reference/algorithms/org-eclipse-elk-layered.html), [Edge Routing](https://eclipse.dev/elk/reference/options/org-eclipse-elk-edgeRouting.html) | 계층형 레이아웃은 포트 제약을 지원하고 기본 연결선 유형은 직교다. ELK 자체에서는 `org.eclipse.elk.edgeRouting = ORTHOGONAL`로 지정한다. | 모든 Mermaid 환경에서 ELK 옵션 전체를 제공하는 것은 아니다. 교차 최소화가 교차 제거를 의미하지는 않는다. 실제 연결 경로를 확인해야 한다. |
| W3C, [WCAG 2.2, 1.4.1 및 1.4.3](https://www.w3.org/TR/WCAG22/#use-of-color) | 의미를 색으로만 전달하지 않는다. 일반 크기 텍스트의 명암비는 4.5:1 이상을 목표로 한다. | 명암비와 역할 텍스트 검사는 다이어그램의 접근성 전체를 검증하는 것은 아니다. |

## 다이어그램 표기 규칙 결정

- 연결선은 수평과 수직으로만 구성하고 모서리는 직각으로 그린다. 간격이나 곡선 다리로 교차를 숨기지 않는다. 복잡하면 관계를 생략하거나 글자를 줄이는 대신 여러 장으로 분리한다.
- 시스템 컨텍스트 다이어그램은 고정된 세 열로 구성한다. 왼쪽은 보내는 주체, 오른쪽은 받는 주체이며 각 행을 정렬한다. 양방향 교환은 화살표 두 개로 표시한다. 열 배치, 역할 스티커, 연결선 위 레이블은 이번에 정한 규칙이지 UML, BPMN, C4의 표준 준수 조건이 아니다.
- 주체와 단계의 역할은 기존 데이터 흐름의 연결선 의미와 구분한다. 사람은 파란색, AI는 주황색, 자동 처리와 시스템은 회색으로 표시하고 역할 이름을 항상 적는다. 강조·비강조 상태 모두에서 텍스트를 읽을 수 있어야 한다.
- 발표에서는 위치를 고정하고 설명 순서에 따라 방향이 있는 교환 하나와 그 참여 주체만 강조한다. 마지막에 전체 흐름을 보여 준다. 이는 발표를 위해 정한 규칙이며 위 그래프 연구에서 입증한 학습 효과는 아니다.
- 대상 환경에서 렌더링한 결과가 규칙을 충족할 때만 Mermaid를 사용한다. 컨텍스트 다이어그램과 단계별 발표 그림은 위치와 강조 상태를 고정할 수 있는 SVG로 작성한다. 소스 검사와 렌더링 결과의 기하 검사 후 실제 표시 크기로 PNG를 확인한다.

## 로컬 렌더링 검사

[우산 대여 컨텍스트 명세](../../plugins/corthex/skills/corthex-diagram/assets/context-umbrella.json)는 외부 주체 6개, 방향이 있는 교환 9개, 내부 기능 4개로 구성했다. `form-figure.py --steps`를 사용해 교환별 강조 단계 9장과 전체 그림 1장을 만들었다. 같은 주체와 교환을 Mermaid 11.17.2 기본 곡선 설정으로 렌더링한 비교 그림에서는 곡선 연결선 오류 9개가 검출됐다. 위치를 고정한 전체 그림과 10개 발표 단계를 Chromium 159.0.8154.6에서 1600×900으로 렌더링하고 브라우저에서 측정한 글자 영역으로 SVG를 검사했을 때 연결선 기하 오류는 없었다. 역할 스티커의 활성 상태 명암비는 5.08–6.05:1, 비강조 상태는 6.93–8.46:1이다. 흑백으로도 역할 이름을 읽을 수 있었다. 문법의 간단한 순서도는 Mermaid 11.17.2에서 직각 연결선과 RGB 역할 스티커로 별도 확인했으며, 게시할 환경에서도 렌더링 결과를 검사해야 한다.
