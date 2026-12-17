# NEXUS 스냅샷 0.4 API 계약

[English](nexus-snapshot-04.md)

`corthex-nexus` 0.9.0 허브는 15단계용 전송 형식을 추가합니다. [0.2·0.3 형식](../plugins/corthex-nexus/skills/corthex-hub/references/snapshot.md)을 확장하며, 프로젝트별 이전이 끝날 때까지 기존 형식도 지원합니다.

## 형식 협상

인증된 `GET /api/snapshots/{project}/held` 응답은 지원 형식을 문자열 배열 `formats`에 담습니다. `format`은 현재 보유한 리비전의 형식이지 지원 형식 목록이 아닙니다.

```json
{
  "project": "library-loans",
  "revision": 4,
  "default_commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "format": "corthex-hub/0.3",
  "formats": ["corthex-hub/0.2", "corthex-hub/0.3", "corthex-hub/0.4"]
}
```

| 프로젝트 | 지원 형식 | 전송 형식 |
| --- | --- | --- |
| 기존 13개 키 | 0.3 포함(0.4 포함 여부 무관) | 0.3 |
| 기존 13개 키 | 0.3 없음 | 0.2 |
| 새 15개 키 | 0.4 포함 | 0.4 |
| 새 15개 키 | 0.4 없음, 목록 없음 또는 잘못된 목록 | 전송 거절, POST 요청 없음. NEXUS 업데이트 필요 |

첫 전송에는 기존과 같이 해당 프로젝트에 대한 사용자 동의와 `--first`가 필요합니다. 인증된 보유 커밋 조회 API에서 프로젝트가 없으면 기존 `404` Problem Details의 `project_not_found` 오류 코드를 반환합니다. 새 키 프로젝트의 첫 전송을 지원하려면 이 오류의 확장 필드에도 `formats`가 있어야 합니다.

```json
{
  "type": "https://example.com/problems/project-not-found",
  "title": "Project not found",
  "status": 404,
  "detail": "No snapshot for this project",
  "instance": "/api/snapshots/library-loans/held",
  "code": "project_not_found",
  "traceId": "example",
  "formats": ["corthex-hub/0.2", "corthex-hub/0.3", "corthex-hub/0.4"]
}
```

이 필드가 없으면 `--first`를 지정해도 새 키 프로젝트는 보내지 않습니다. 옛 키 프로젝트의 첫 전송은 0.2를 유지합니다. 버전 문자열이나 시험 POST 요청으로 지원 여부를 추측하지 않습니다. `push --job`의 형식 협상도 같으며, 첫 전송이나 다른 브랜치의 보유 커밋 교체는 하지 않습니다. 서버가 보유한 동일 커밋이라도 더 최신 지원 형식이면 한 번 더 보내도록 허용합니다. 세션의 전송은 기존 커밋 선후 관계, 첫 전송 승인, 교체 및 아웃박스 규칙을 따릅니다. 드라이런은 서버에 연락하지 않습니다. 새 키 프로젝트는 명시적으로 `--format`을 지정해도 0.2·0.3으로 변환하지 않습니다.

옛 키 프로젝트는 기존 원본, 단계 표, 기록과 전송 데이터를 유지합니다. 프로젝트 설정, 가져온 기본 브랜치의 설정·저장소 단계 기록(없으면 기기 상태 기록), 구별되는 기본 원본 경로 순으로 형식을 확인합니다. 두 형식의 근거가 없는 미지정 프로젝트는 기존 형식을 유지하며 새 프로젝트 등록 시 새 키를 명시합니다. 이전 도중 서로 다른 형식이 확인되면 설정과 기록을 일치시킨 뒤 다시 시도하라는 오류를 반환합니다. 와이어프레임 통합 기록을 수정할 때에는 옛 화면 키 대신 `wireframe`을 명시합니다. 잘못되거나 중복된 기록 키는 조용히 덮어쓰지 않고 알립니다. 조회와 전송으로 프로젝트나 프로필을 고치지 않습니다.

## 단계 키

`schema`는 `corthex-hub/0.4`입니다. `stages`에 15개 항목을 모두 포함하고, 생략·기록 없음 상태에도 정수형 `order`(1~15)를 넣습니다. 표시 번호는 순서에서 결정하며 키 자체에 번호를 넣지 않습니다. 항목, 검사, 그림과 생략 목록의 구조화된 단계 참조는 새 키를 사용합니다.

| 순서 | 키 | 옛 키 |
| --- | --- | --- |
| 1 | `brief` | 없음. 이전 PRD의 기획서는 원본 파일이며 별도 승인이 아님 |
| 2 | `domain` | `01-domain` |
| 3 | `requirements` | `02-prd` |
| 4 | `user-flow` | `03-user-flow` |
| 5 | `service-flow` | 없음 |
| 6 | `wireframe` | `07-sitemap`, `08-screen-states` |
| 7 | `functional-spec` | `04-functional-spec` |
| 8 | `erd` | `05-erd` |
| 9 | `api` | `06-api` |
| 10 | `integration` | 없음 |
| 11 | `wbs` | `10-wbs` |
| 12 | `mockup` | `09-mockup` |
| 13 | `development` | `11-development` |
| 14 | `qa` | `12-qa` |
| 15 | `presentation` | `13-presentation` |

수신 검사에 쓸 [전체 0.4 예시](../tests/fixtures/hub04/current-0.4.json), 기준 [0.3 예시](../tests/fixtures/hub04/legacy-0.3.json), [0.2 예시](../tests/fixtures/hub04/legacy-0.2.json)를 제공합니다. 회귀 비교에서는 생성기 버전과 가상 커밋 ID만 정규화하며 승인과 원본 필드는 그대로 비교합니다.

기본 원본 경로와 순서는 [단계 계약](../plugins/corthex/skills/corthex/references/stage-contract.md)에 따릅니다. 허브 0.10.0부터 기획서 단계에서 목표(`goal`)와 성공 지표(`metric`)를 정의할 수 있습니다.

기본 접두어는 GOAL과 METRIC입니다. 기획서에 목표나 지표가 정의되어 있거나 프로젝트에서 두 종류 중 하나를 설정하면 `ids`에 해당 접두어가 들어갑니다. 지표 행에 적은 목표 ID로 연결을 만듭니다. 지표에 연결된 목표가 없으면 `missing-upstream` 경고가 표시될 수 있습니다. 수신 쪽에서는 0.4의 항목, 연결, ID 필드로 이 내용을 읽습니다. 허브 0.12.0부터 `api` 단계에서 서버 간 API(`internal_api`, IAPI)와 비동기 작업(`job`, JOB)을 정의할 수 있습니다. 프로젝트의 `ids`에 설정한 종류만 스냅샷 `ids`에 들어갑니다. 기존 항목·연결·검사 필드를 사용합니다.

## 스냅샷 필드

프로젝트·파트 식별자, 저장소, 기록 출처, 승인 전 질문 설정, 검사, 항목, 집계, 크기 제한 및 정제 규칙을 비롯한 0.3의 모든 필드를 유지합니다. 변경 사항은 다음과 같습니다.

| 필드 | 자료형과 의미 |
| --- | --- |
| `schema` | 문자열, 고정값 `corthex-hub/0.4` |
| `stages` | 객체, 새 키 15개. 기존 메타데이터와 상태 유지 |
| `stages.<key>.order` | 정수 1~15, 위 표의 순서 |
| `stages.wireframe.screens` | 선택 문자열, 화면 설계서 원본 상대 경로(다른 저장소 별칭 포함 가능) |
| `stages.wireframe.screen_source` | 객체, `source_state`, 선택적 `source`(`screens`와 같은 경로), `repo`, `default_source`, `skip`, `read`, `files`, `skipped`, `items`(화면 설계서 수). 단계의 기본 `source` 및 읽기 정보는 사이트맵에 해당하며, 단계의 `items`는 중복 없이 SCR ID 수를 집계 |
| 저장소 `checkpoints[].legacy` | 선택 문자열, 해당 새 키로 대응하는 이전 단계 키. 이전으로 보존한 승인에 붙임. 파트별 `stages.<key>.parts.<part>.checkpoints`에도 동일 |
| `pictures[].stage`, `items[].stage`, `checks[].stage`, `left_out[].stage` | 새 단계 키. 그림과 텍스트의 형식은 아래 참조 |

도서 대여 앱의 와이어프레임 단계 항목 예시입니다.

```json
{
  "name": "Wireframe",
  "order": 6,
  "truth": "source",
  "source": "docs/screens/sitemap.yaml",
  "source_state": "found",
  "read": true,
  "files": 1,
  "items": 1,
  "screens": "docs/screens/",
  "screen_source": {
    "source": "docs/screens/",
    "source_state": "found",
    "read": true,
    "files": 1,
    "items": 1
  },
  "state": "done",
  "checkpoints": [
    {"approved": "Navigation agreed", "by": "product owner", "date": "2026-01-05", "legacy": "07-sitemap"},
    {"approved": "Screen definitions agreed", "by": "product owner", "date": "2026-01-06", "legacy": "08-screen-states"}
  ],
  "checkpoint": "Screen definitions agreed",
  "checkpoint_date": "2026-01-06",
  "next": "Review the functional specification",
  "updated": "2026-01-06T10:00:00Z"
}
```

파트가 있는 프로젝트는 승인 및 진행 기록을 각 `parts.<part>`에 담습니다. 수신한 `legacy`, 승인 내용, 주체의 역할, 날짜, 선택적 `nexus` ID와 `where` 링크를 그대로 보존합니다. 파트가 없는 단계의 마지막 승인은 기존 편의 필드에도 담습니다. PRD 승인을 기획서 승인으로 복제하지 않습니다. 와이어프레임을 옛 승인만으로 완료 처리하려면 기존 두 화면 단계가 모두 통과해야 하며 사이트맵 승인만으로는 완료가 아닙니다. 서비스 흐름과 통합 명세에는 옛 승인이 없습니다. NEXUS의 15단계 화면에서 옛 형식의 서비스 흐름은 '이전 형식에는 없음'으로 표시하며 승인이나 생략으로 처리하지 않습니다. 0.2·0.3을 수신해 변환할 때 두 화면 원본과 기록 출처를 보존하고 충돌하는 기록을 임의로 합치지 않습니다. 옛 스냅샷에 별도 기획서 경로가 없으면 파일이나 승인을 만들어 내지 않습니다.

### 그림과 생략 목록

`domain`, `erd`, `wireframe`(사이트맵)은 0.2와 동일한 형식 1의 해석된 그림 `source`를 사용합니다. 각 항목은 `part`, `stage`, `commit`, `time`, `source`를 포함하며 **`key`가 없습니다**.

파일별 텍스트 항목은 0.3의 형태를 유지하며 다음과 같이 원본을 선택합니다.

| 단계 | 선택 파일 |
| --- | --- |
| `user-flow` | 원본 내 FL 항목을 정의하는 Markdown 파일과 전체 맵 `map.md`(파트 폴더 포함) |
| `service-flow` | 원본 내 서비스 흐름 Markdown 파일. FL·REQ·POL만 참조하며 새 ID를 정의하지 않음 |
| `wireframe` | 별도 `screens` 원본 내 SCR 화면 설계서를 정의하는 Markdown, HTML·HTM 와이어프레임 페이지 |
| `integration` | 원본 내 Markdown 파일(새 ID를 정의하지 않아도 됨) |
| `mockup` | 단계의 `page`에서 지정한 HTML·HTM 파일 |

```json
{
  "part": "",
  "stage": "integration",
  "key": "docs/integration/integration.md",
  "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "time": "2026-01-06T10:00:00Z",
  "source": {"text": "# Integration\n\n[Final cases in the functional spec](https://example.invalid/library-loans/docs/spec/spec.md#final-cases)\n"}
}
```

해석된 사이트맵과 파일별 화면 텍스트는 **같은 `wireframe` 단계**에 속합니다. 단계 이름만이 아니라 `key` 유무로 형식과 식별 기준을 구분합니다. `key`는 추적 ID가 아닌 저장소 상대 경로(최대 300자)입니다. 해석된 그림 한 건과 텍스트 파일 각각은 별도 항목입니다. 생략 목록 `left_out`에도 같은 구분을 적용합니다(선택적 `key`, 사유 `size` 또는 `other-repository`). 위 표는 `key`가 있는 그림에 포함할 원본을 정합니다. 기획서의 목표와 성공 지표는 항목으로 담습니다. 통합 명세는 기능 명세 원본의 확정 표를 링크하며, 확정 표의 `SPEC` 열은 기존 ID 참조이지 새 정의가 아닙니다. 수신 측에서 원본 경로는 표시할 수 있지만 파일 내용까지 받았다고 판단해서는 안 됩니다.

가져온 기본 커밋의 일반 Git blob에서 전문을 읽습니다. 번역본, 미추적 파일, 다른 저장소의 텍스트, 비밀 경로·비밀 파일명 원본은 포함하지 않습니다. 그림 하나의 전문은 최대 1,048,576자, 원본 파일은 1 MiB 이하입니다. 0.3과 같은 한도(압축된 JSON의 UTF-8 8,000,000바이트, 그림 1,000개, 생략 항목 1,000개, 추적 항목 3,000개, 검사 2,000개)를 적용합니다. 항목·검사 목록을 줄이기 전에 그림 단위로 제외하며 경고를 남깁니다. 기존 문자열 정제 규칙을 사용합니다. 수신된 HTML을 신뢰하는 애플리케이션 코드로 실행하지 않습니다.

## 페이지 및 배포 순서

허브 페이지의 JSON 스크립트 블록 형식은 `corthex-hub-page/0.3`입니다(기존 `projects`, `spaces`, `missing`, `origin`, `lang`, `generated_at` 유지). 새 프로젝트는 15단계, 이전하지 않은 스냅샷은 기존 13단계로 표시하고 이전 승인을 구분합니다. 새 템플릿은 기존 page/0.2도 읽습니다. NEXUS는 옛 전송 형식도 받고, 기존 승인 범위를 유지하면서 새 키로 대응해 보여 줘야 합니다. 이 계약을 처리할 수 있을 때만 0.4를 지원 목록에 추가합니다. 저장된 그림을 이전할 때 해석된 와이어프레임과 파일별 텍스트를 구분하고, 이전 단계 주소도 기존과 같이 열 수 있어야 합니다.

별도 정확한 바이트 기반 게시 계약인 `nexus.sources/1`, `nexus.publish/1`은 해당 서버 계약을 갱신할 때까지 옛 키 13개를 유지합니다. 이번 API 변경으로 그 다이제스트는 바뀌지 않습니다.

NEXUS를 먼저 배포하고 옛 0.2·0.3 및 새 0.4 입력을 검사한 뒤 허브를 출시합니다. 검사에 사용한 커밋으로 허브 템플릿·런타임을 고정합니다. 프로젝트 자동 이전, 배포, 운영 데이터베이스 변경은 이번 API 개편 범위에 포함되지 않습니다. 이전 커밋에서 해당 프로젝트의 Action 고정 커밋도 함께 갱신합니다. 옛 허브는 새 키를 이해하지 못할 수 있으므로 이전한 프로젝트를 0.9 미만 허브로 보내지 않습니다.
