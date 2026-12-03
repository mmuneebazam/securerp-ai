"""Command-line workflow runner.

Examples:
  python -m app.cli samples/customer_email.txt
  python -m app.cli samples/customer_email.txt --json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.factory import build_service
from app.models import QuoteStatus


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("email_file", type=Path)
    parser.add_argument("--json", action="store_true", help="Print the full JSON result")
    args = parser.parse_args()

    email_text = args.email_file.read_text(encoding="utf-8")
    result = build_service().process(email_text)
    if args.json:
        print(result.model_dump_json(indent=2))
    else:
        print(f"Status:   {result.status.value}")
        print(f"Mode:     {result.mode}")
        print(f"Customer: {result.customer.name if result.customer else 'Needs review'}")
        for line in result.lines:
            print(
                f"  {line.quantity:g} × {line.product_name} "
                f"@ {line.currency} {line.unit_price:,.2f} "
                f"= {line.currency} {line.subtotal:,.2f} "
                f"({line.confidence:.0%} match)"
            )
        for item in result.unmatched_items:
            print(f"  UNMATCHED: {item}")
        for warning in result.warnings:
            print(f"  NOTE: {warning}")
        print(f"Subtotal: {result.currency} {result.subtotal:,.2f}")
        if result.quotation_name:
            print(f"Draft:    {result.quotation_name} (ID {result.quotation_id})")
        if result.quotation_url:
            print(f"Open:     {result.quotation_url}")
    return 0 if result.status == QuoteStatus.DRAFT_CREATED else 2


if __name__ == "__main__":
    raise SystemExit(main())
