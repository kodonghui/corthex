| ID | Case | From | Steps | Expected | Status |
| --- | --- | --- | --- | --- | --- |
| TC-001 | Just before expiry | SPEC-001, POL-001 | Accept at seven days minus one second | Membership created | not run |
| TC-002 | At expiry | SPEC-001, POL-001 | Accept at seven days | Refused; membership unchanged | not run |
| TC-003 | Just after expiry | SPEC-001, POL-001 | Accept at seven days plus one second | Refused; membership unchanged | not run |
