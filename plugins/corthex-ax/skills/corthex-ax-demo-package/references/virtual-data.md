# Virtual demo data

## One case through every flow

All demo flows use one case so that a value read once goes all the way: the example engagement's case was a virtual bank's server replacement (case ID `SB-20261214-01`), from the distributor's quote through the sales quote, the purchase order, the kickoff mail, the delivery confirmation and the inspection report.

| File | Holds | Who may read it |
| --- | --- | --- |
| `공용/건초기정보.json` (case information) | case ID, customer, project, contract and order dates, contact roles, blanks to be asked (engineer, delivery place) | everyone on the case |
| `공용/제품정보표.csv` (product table) | maker, model, power, voltage, source | everyone |
| `원가_영업전용/영업건정보.json` (sales case) | supplier, cost basis, margin rule | sales and executives only |
| `inputs/Gmail/*.eml` | the incoming quote mail with its real attachment | imported into the demo inbox only |
| `검수사진/IMG_*.jpg` | generated inspection photos (12) | the engineer's account |

## Names and addresses

- Company, bank and person names are invented and checked against a deny list of the real client's names, staff and products (`seed_virtual_data.py --check --deny-list`). The check names the rule, file and line but never the matched text, and reports a file it cannot read (a broken download, an unknown kind) as a finding, so a clean result means every file was read; look at the flagged line yourself.
- Every address uses the reserved `.invalid` top-level domain (RFC 2606): `purchase@saebom.invalid`, `sales@hanbit-demo.invalid`. They can never deliver.
- Phone numbers use a fixed fake pattern (`010-0000-xxxx`). Account numbers and registration numbers are not invented at all: leave the cell blank or write "가상".
- Dates are fixed in the case file. Scripts never substitute today's date.

## Realistic, not real

- Files keep the client's real formats: the distributor quote in thousands of won with merged headers, the sales quote template with its formulas, the inspection form in the vendor's layout.
- Numbers add up. The first case: 3 items, source total 91,000,000 KRW; sales at a 20% margin 109,200,000 KRW, VAT included 120,120,000 KRW; purchase order 91,000,000 KRW, VAT included 100,100,000 KRW; payment 60 days against the template's 90.
- Leave one deliberate gap per flow that the demo shows being caught: a blank engineer and place (kickoff stops and asks), an unreadable serial number (inspection leaves the cell blank and marks it orange), the HMC power value missing from the product table (the total is marked "needs checking").
- Generated photos: record the prompt and SHA-256 of each image (`photo-generation.json`). Observations a person made from the photos are test fixtures only; the app must read the pixels itself.
