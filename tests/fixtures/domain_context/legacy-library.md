# Village library: domain design

Status: draft.

## 3. Bounded contexts and packages

| Context | Type | Aggregates |
| --- | --- | --- |
| CTX-001 Lending | core | Loan, Reservation |
| CTX-002 Catalog | supporting | Title |
| CTX-003 Directory | generic | |

## 4. Context tables

### CTX-001 Lending

Purpose: lend books.

| Given by | Read model | Command | Aggregate | Events |
| --- | --- | --- | --- | --- |
| Member | Loan list | Borrow | Loan | Book borrowed, or Borrow refused |
| Member | | Reserve | Reservation | Book reserved |
| Policy: when Title withdrawn (CTX-002, one transaction) | none | Recall | Loan | Loan recalled, Member notified |

- Aggregate rules: Loan: one active loan per copy (inferred). Reservation: one reservation per member (workshop).
- External systems: none

### CTX-002 Catalog

| Given by | Read model | Command | Aggregate | Events |
| --- | --- | --- | --- | --- |
| Librarian | | Withdraw title | Title | Title withdrawn |

- Aggregate rules: Title: title has an identifier.

### CTX-003 Directory

Purpose: look up members.

## 5. Dependencies

| From | To | Kind | Why | Data |
| --- | --- | --- | --- | --- |
| CTX-002 | CTX-001 | event (async) | Recall unavailable titles | Title withdrawn |

## 6. Hotspots

| Hotspot | Context | State | Answer or next step |
| --- | --- | --- | --- |
| 1. How long can a loan last? | CTX-001, CTX-002 | open | Discuss |

## 7. Glossary

| ID | Term | Definition | Context |
| --- | --- | --- | --- |
| TERM-001 | Loan | A borrowed copy | CTX-001 |
| TERM-002 | Reservation | A request for a copy | CTX-001 |
| TERM-003 | Loan list | Active loans | CTX-001 |
| TERM-004 | Title | Catalog entry | CTX-002 |
