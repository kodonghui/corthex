#!/usr/bin/env python3
"""Quote calculator for an AX engagement.

    quote_calc.py ITEMS.json [--json]

Reads days per item and a day rate, prints the reference price, the offer, VAT,
withholding, the net and the payment parts. Tool costs and rounding are folded
into the offer, and the offer is shared out over the items by their days, so the
item amounts add up to the total the client sees. The deposit is rounded to the
whole currency unit, not to ``round_to``, so a 50/50 split stays 50/50. Python 3.8+, standard library only;
reads the given file and writes nothing. Rates are inputs: confirm current tax
rates with the tax office before quoting a net amount.
"""

import argparse
import json
import sys
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal


class QuoteError(ValueError):
    pass


def _dec(value, name):
    try:
        number = Decimal(str(value))
    except Exception:
        raise QuoteError("%s is not a number: %r" % (name, value)) from None
    if not number.is_finite():
        raise QuoteError("%s must be a finite number: %r" % (name, value))
    if number < 0:
        raise QuoteError("%s must not be negative" % name)
    return number


def _round(value, unit):
    if unit <= 0:
        return value.quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return (value / unit).quantize(Decimal(1), rounding=ROUND_HALF_UP) * unit


def calculate(spec):
    if not isinstance(spec, dict):
        raise QuoteError("the input must be a JSON object")
    items = spec.get("items")
    if not isinstance(items, list) or not items:
        raise QuoteError("items must be a non-empty list")
    day_rate = _dec(spec.get("day_rate"), "day_rate")
    reference_rate = spec.get("reference_day_rate")
    reference_rate = _dec(reference_rate, "reference_day_rate") if reference_rate is not None else None
    unit = _dec(spec.get("round_to", 0), "round_to")
    vat_rate = _dec(spec.get("vat_rate", "0.10"), "vat_rate")
    withholding_rate = _dec(spec.get("withholding_rate", 0), "withholding_rate")
    deposit_share = _dec(spec.get("deposit_share", "0.5"), "deposit_share")
    tool_costs = _dec(spec.get("tool_costs", 0), "tool_costs")
    if deposit_share > 1 or vat_rate > 1 or withholding_rate > 1:
        raise QuoteError("rates and shares are fractions between 0 and 1")

    rows = []
    days_total = Decimal(0)
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict) or not str(item.get("name", "")).strip():
            raise QuoteError("item %d needs a name" % index)
        days = _dec(item.get("days"), "days of item %d" % index)
        days_total += days
        rows.append({
            "name": str(item["name"]).strip(),
            "days": days,
            "reference": days * reference_rate if reference_rate is not None else None,
            "base": days * day_rate,
        })
    if days_total <= 0:
        raise QuoteError("the items must add up to more than zero days")
    reference_total = days_total * reference_rate if reference_rate is not None else None
    offer = _round(days_total * day_rate + tool_costs, unit)
    # Share the offer (tool costs and rounding included) over the items by days in whole currency
    # units, largest remainders first, so that no item goes below zero and the items add up exactly.
    whole = offer.to_integral_value(rounding=ROUND_HALF_UP)
    exact = [whole * row["days"] / days_total for row in rows]
    floors = [e.to_integral_value(rounding=ROUND_FLOOR) for e in exact]
    left = int(whole - sum(floors))
    order = sorted(range(len(rows)), key=lambda i: (-(exact[i] - floors[i]), i))
    for rank, index in enumerate(order):
        rows[index]["offer"] = floors[index] + (1 if rank < left else 0)
    if offer != whole:  # a fractional round_to only: the difference goes to the item with the most days
        max(rows, key=lambda row: (row["days"], row["offer"]))["offer"] += offer - whole
    vat = _round(offer * vat_rate, Decimal(1))
    withheld = _round(offer * withholding_rate, Decimal(1))
    deposit = _round(offer * deposit_share, Decimal(1))
    return {
        "currency": spec.get("currency", ""),
        "reference_label": spec.get("reference_label", ""),
        "rows": rows,
        "days_total": days_total,
        "reference_total": reference_total,
        "tool_costs": tool_costs,
        "offer": offer,
        "vat": vat,
        "offer_with_vat": offer + vat,
        "withholding_rate": withholding_rate,
        "withheld": withheld,
        "net": offer - withheld,
        "deposit": deposit,
        "balance": offer - deposit,
    }


def _fmt(value):
    if value is None:
        return "—"
    if value == value.to_integral_value():
        return "{:,}".format(int(value))
    return "{:,}".format(value.normalize())


def to_markdown(result):
    cur = result["currency"]
    lines = ["| Item | Days | Reference | Offer |", "| --- | ---: | ---: | ---: |"]
    for row in result["rows"]:
        lines.append("| %s | %s | %s | %s |" % (row["name"], _fmt(row["days"]), _fmt(row["reference"]), _fmt(row["offer"])))
    lines.append("| Total | %s | %s | %s |" % (_fmt(result["days_total"]), _fmt(result["reference_total"]), _fmt(result["offer"])))
    lines.append("")
    if result["reference_label"]:
        lines.append("- Reference: %s" % result["reference_label"])
    lines.append("- Offer before tax: %s %s; VAT %s; with VAT %s" % (_fmt(result["offer"]), cur, _fmt(result["vat"]), _fmt(result["offer_with_vat"])))
    lines.append("- Withholding %s%%: %s; net %s %s" % (_fmt(result["withholding_rate"] * 100), _fmt(result["withheld"]), _fmt(result["net"]), cur))
    lines.append("- Deposit %s, balance %s" % (_fmt(result["deposit"]), _fmt(result["balance"])))
    return "\n".join(lines)


def to_json(result):
    def plain(value):
        if isinstance(value, Decimal):
            return int(value) if value == value.to_integral_value() else float(value)
        if isinstance(value, list):
            return [plain(v) for v in value]
        if isinstance(value, dict):
            return {k: plain(v) for k, v in value.items()}
        return value
    return json.dumps(plain(result), ensure_ascii=False, indent=2)


def _utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("items", help="JSON file with day_rate and items")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        with open(args.items, encoding="utf-8") as handle:
            result = calculate(json.load(handle))
    except (OSError, json.JSONDecodeError, QuoteError) as error:
        print("quote_calc: %s" % error, file=sys.stderr)
        return 2
    print(to_json(result) if args.json else to_markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
