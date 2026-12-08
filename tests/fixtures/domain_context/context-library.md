# Village library: domain design

Status: provisional context cards; decisions still open.

## 2. Event storming

### Timeline

| Lane | Events |
| --- | --- |
| Borrow | Book borrowed or Borrow refused → Loan returned |
| Reserve | Book reserved |
| Withdraw | Title withdrawn → Loan recalled → Member notified |
| Check | Copy counted → Unknown event |

## 3. Bounded contexts and packages

| Context | Type | Aggregates |
| --- | --- | --- |
| CTX-003 Directory | generic | |
| CTX-001 Lending | core | Loan, Reservation |
| CTX-002 Catalog | supporting | Title |
| CTX-004 Returns | core | |
| CTX-005 Inventory | supporting | Count |
| CTX-006 Holds | core | |
| CTX-007 Printing | generic | |

## 4. Context tables

### CTX-001 Lending

Purpose: lend books.

| Given by | Read model | Command | Aggregate | Events |
| --- | --- | --- | --- | --- |
| Member | Loan list | Borrow | Loan | Book borrowed, or Borrow refused |
| Member | not needed | Reserve | Reservation | Book reserved |
| Policy: when Title withdrawn (CTX-002), if a copy is lent, one transaction | | Recall | Loan | Loan recalled, Member notified |
| Policy: at closing time | | Close desk | Loan | Desk closed |
| Policy: when Missing event | | Audit | Loan | Audit recorded |
| Policy: an old unspecific note | | Check | Loan | Check recorded |
| Librarian | | Inspect | Loan | Inspected, or Skipped, Report made |

- Aggregate rules:
  - Loan: one active loan per copy (inferred). A returned copy cannot be recalled [sure] (team note).
  - Reservation: one reservation per member (workshop).
- External systems: none

### CTX-002 Catalog

| 주는 쪽 | 리드 모델 | 커맨드 | 애그리거트 | 이벤트 |
| --- | --- | --- | --- | --- |
| 사서 | 필요 없음 | Withdraw title | Title | Title withdrawn |
| 정책: Book reserved이면 (CTX-001), 조건: 재고 있음, 한 트랜잭션 | | Mark available | Title | Available marked, 또는 Unavailable marked |

- 애그리거트 규칙: Title: title has an identifier (team note).
- 외부 시스템: Book supplier

### CTX-003 Directory

Purpose: look up members.

### CTX-004 Returns

| Given by | Read model | Command | Aggregate | Events |
| --- | --- | --- | --- | --- |
| Member | | Return | | Loan returned |

### CTX-005 Inventory

| Given by | Read model | Command | Aggregate | Events |
| --- | --- | --- | --- | --- |
| Librarian | | Count | Count | Copy counted |

### CTX-006 Holds

| Given by | Read model | Command | Aggregate | Events |
| --- | --- | --- | --- | --- |
| Member | | Join | Queue | Joined |

Purpose: maintain waiting lists.

### CTX-007 Printing

Purpose: print notices.

### CTX-008 Removed branch

Purpose: old branch.

## 5. Dependencies

| From | To | Kind | Pattern | Why | Data |
| --- | --- | --- | --- | --- | --- |
| CTX-002 | CTX-001 | 이벤트(비동기) | published language | Recall unavailable titles | Title withdrawn |
| CTX-002 | Book supplier | 호출(동기) | anticorruption layer | Look up edition | Edition number |

## 6. Hotspots

| Hotspot | Context | State | Answer or next step |
| --- | --- | --- | --- |
| 1. How long can a loan last? | CTX-001, CTX-002 | open | Discuss |
| 2. Is a title unique? | CTX-002 | answered | Yes (team note) |
| 3. Count rules unknown | CTX-005 | open | Ask librarian |

## 7. Glossary

| ID | Term | Definition | Context | Status |
| --- | --- | --- | --- | --- |
| TERM-001 | Loan | A borrowed copy | CTX-001 | active |
| TERM-002 | Reservation | A request for a copy | CTX-001 | active |
| TERM-003 | Loan list | Active loans | CTX-001 | active |
| TERM-004 | Title | Catalog entry | CTX-002 | active |
| TERM-005 | Count | Physical inventory count | CTX-005 | active |
| TERM-006 | Member (lending) | Person who borrows | CTX-001 | active |
| TERM-007 | Member (directory) | Directory entry | CTX-003 | active |
| TERM-009 | Queue | Waiting list | CTX-006 | active |
| TERM-008 | Branch | A closed library building | CTX-008 | removed |

| ID | Status |
| --- | --- |
| CTX-008 | removed |

```markdown
Status: not a real status
## CTX-999 Example
- Aggregate rules: Loan: a fabricated rule.
```
