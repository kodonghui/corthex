# Quote

## Method

- Days per item × a day rate. Show a published reference first, then the offered price, so the client sees the basis.
- Fold tool costs into the total instead of a separate line, unless the client pays a provider directly (AI subscriptions usually are paid by the client to the provider).
- State what is not included: the actual build, operation and maintenance, each with its own quote after stage 1.
- Revisions: the client may ask for a completion level instead of a count. Answer with a completion table: slide count range, which prototypes run, video length, the deadline for change requests.
- Payment in parts: for example 50% before start and 50% after delivery. Withholding changes the net amount; compute it.

## The first engagement's numbers

| Item | Value |
| --- | --- |
| Stage 1 days | 8: design 3, deck 1, prototypes 2, video 1, revisions 1 |
| Day rate | 337,500 KRW (2,700,000 ÷ 8) |
| Reference | the KOSA 2026 average daily rate for software engineers, 414,762 KRW, cited as a reference ("참고"), not as a basis ("근거") |
| Stage 1 price | 2,700,000 KRW before tax; the script and narration package (200,000 KRW) included at no charge after the scope discussion |
| Stage 2 | a common base plus per-task ranges, marked as an estimate made before seeing real data |
| Payment | stage 1 in two halves; stage 2 in three parts (start, mid demo, acceptance) |

The scope question of day two: the client had read 2,700,000 KRW as covering stage 2 as well. The third reply answered with all stages' prices, completion criteria in EARS form with a MoSCoW note, an accuracy target ("10건 중 9건 이상") and split payment. Put the whole-stage picture in the first quote next time.

## quote_calc.py

Input JSON:

```json
{
  "currency": "KRW",
  "day_rate": 337500,
  "reference_day_rate": 414762,
  "reference_label": "KOSA 2026 SW engineer average daily rate",
  "items": [
    {"name": "Requirements and basic design", "days": 3},
    {"name": "Presentation deck", "days": 1},
    {"name": "Demo packages and prototypes", "days": 2},
    {"name": "Demo videos", "days": 1},
    {"name": "Revisions", "days": 1}
  ],
  "tool_costs": 0,
  "round_to": 10000,
  "vat_rate": 0.10,
  "withholding_rate": 0.033,
  "deposit_share": 0.5
}
```

It prints the reference total, the offer, VAT, the amount withheld and the net, and the deposit and balance. Rounding is to `round_to` (the first engagement rounded to 10,000 KRW). Tool costs and rounding go into the offer, which is shared out over the items by their days, so the item amounts in the client's table add up to the total and no internal cost line appears; the JSON output keeps each item's `base` (days × day rate) for your own check.

Withholding rates are inputs, not facts this script asserts. As commonly described for Korean freelance income (checked against secondary sources on 2026-12-10, not against the National Tax Service): 3.3% for business income (3% income tax and 0.3% local tax) and 8.8% for other income (20% plus local tax on the amount after a 60% necessary-expense deduction). Confirm the current rate and which applies with the tax office or an accountant before quoting a net amount.
