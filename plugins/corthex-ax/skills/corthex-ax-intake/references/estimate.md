# Quote

## Method

- Days per item × a day rate. Show a published reference first, then the offered price, so the client sees the basis.
- Fold tool costs into the total instead of a separate line, unless the client pays a provider directly (AI subscriptions usually are paid by the client to the provider).
- State what is not included: the actual build, operation and maintenance, each with its own quote after stage 1.
- Revisions: the client may ask for a completion level instead of a count. Answer with a completion table: slide count range, which prototypes run, video length, the deadline for change requests.
- Payment in parts: for example 50% before start and 50% after delivery. Withholding changes the net amount; compute it.

## Fictional quote example

| Item | Value |
| --- | --- |
| Stage 1 days | 10: design 3, deck 2, prototypes 2, video 2, revisions 1 |
| Day rate | 360,000 KRW (3,600,000 ÷ 10) |
| Reference | 480,000 KRW per day as an illustrative comparison rate |
| Stage 1 price | 3,600,000 KRW before tax. Quote the optional script and narration package separately at 180,000 KRW. |
| Stage 2 | Quote implementation separately once the customer confirms the requirements. |
| Payment | Stage 1: 30% at kickoff and 70% at acceptance. Stage 2: one invoice at acceptance under its own agreement. |

If the customer asks about hosting, confirm that the current quote covers a prototype and demonstration. List hosting and ongoing operations as optional work and ask the customer to confirm which options they want quoted.

## quote_calc.py

Input JSON:

```json
{
  "currency": "KRW",
  "day_rate": 360000,
  "reference_day_rate": 480000,
  "reference_label": "Illustrative comparison rate",
  "items": [
    {"name": "Requirements and basic design", "days": 3},
    {"name": "Presentation deck", "days": 2},
    {"name": "Demo packages and prototypes", "days": 2},
    {"name": "Demo videos", "days": 2},
    {"name": "Revisions", "days": 1}
  ],
  "tool_costs": 0,
  "round_to": 10000,
  "vat_rate": 0.10,
  "withholding_rate": 0.033,
  "deposit_share": 0.3
}
```

It prints the reference total, the offer, VAT, the amount withheld and the net, and the deposit and balance. Rounding is to `round_to`. Tool costs and rounding go into the offer, which is shared out over the items by their days, so the item amounts in the client's table add up to the total and no internal cost line appears; the JSON output keeps each item's `base` (days × day rate) for your own check.

Withholding rates are inputs, not facts this script asserts. As commonly described for Korean freelance income (checked against secondary sources on 2026-12-10, not against the National Tax Service): 3.3% for business income (3% income tax and 0.3% local tax) and 8.8% for other income (20% plus local tax on the amount after a 60% necessary-expense deduction). Confirm the current rate and which applies with the tax office or an accountant before quoting a net amount.
