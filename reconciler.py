#!/usr/bin/env python3
"""
MSME Cash-Flow UPI Reconciler
Starter tool for matching UPI transactions to invoices and estimating cash-flow gaps.
Designed for Indian MSME fintech use cases.
"""

import argparse
import csv
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional


def parse_date(date_str: str) -> Optional[datetime]:
    """Parse common date formats used in Indian business data."""
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(date_str.strip(), fmt)
        except ValueError:
            continue
    return None


def load_csv(path: str) -> List[Dict]:
    """Load CSV into list of dicts with basic cleaning."""
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cleaned = {k.strip(): v.strip() if v else "" for k, v in row.items()}
            rows.append(cleaned)
    return rows


def match_transactions(upi_rows: List[Dict], invoice_rows: List[Dict], date_window_days: int = 7) -> Dict:
    """
    Core matching logic.
    Matches UPI payments to open invoices by amount (exact or close) and date proximity.
    """
    matches = []
    unmatched_upi = []
    unmatched_invoices = list(invoice_rows)  # copy for tracking

    for upi in upi_rows:
        upi_date = parse_date(upi.get("date", ""))
        try:
            upi_amount = float(upi.get("amount", 0))
        except ValueError:
            upi_amount = 0.0

        best_match = None
        best_score = 0

        for inv in unmatched_invoices:
            inv_date = parse_date(inv.get("date", ""))
            try:
                inv_amount = float(inv.get("amount", 0))
            except ValueError:
                continue

            # Amount match (exact or within 1% tolerance for rounding)
            amount_diff = abs(upi_amount - inv_amount)
            amount_ok = amount_diff < 1.0 or (inv_amount > 0 and amount_diff / inv_amount < 0.01)

            # Date window
            date_ok = False
            if upi_date and inv_date:
                delta = abs((upi_date - inv_date).days)
                date_ok = delta <= date_window_days

            # Reference match bonus
            ref_match = (
                upi.get("reference", "").lower() in inv.get("reference", "").lower()
                or inv.get("invoice_id", "").lower() in upi.get("description", "").lower()
            )

            if amount_ok and date_ok:
                score = 100
                if ref_match:
                    score += 50
                if score > best_score:
                    best_score = score
                    best_match = inv

        if best_match:
            matches.append({
                "upi": upi,
                "invoice": best_match,
                "match_score": best_score,
                "status": "matched"
            })
            unmatched_invoices.remove(best_match)
        else:
            unmatched_upi.append(upi)

    # Estimate cash-flow gap from unmatched invoices (pending receivables)
    pending_amount = 0.0
    for inv in unmatched_invoices:
        try:
            pending_amount += float(inv.get("amount", 0))
        except ValueError:
            pass

    return {
        "matches": matches,
        "unmatched_upi": unmatched_upi,
        "unmatched_invoices": unmatched_invoices,
        "estimated_cashflow_gap": round(pending_amount, 2),
        "summary": {
            "total_upi": len(upi_rows),
            "total_invoices": len(invoice_rows),
            "matched_count": len(matches),
            "unmatched_upi_count": len(unmatched_upi),
            "unmatched_invoice_count": len(unmatched_invoices)
        }
    }


def main():
    parser = argparse.ArgumentParser(description="Reconcile UPI transactions with invoices for MSME cash-flow")
    parser.add_argument("--upi", required=True, help="Path to UPI transactions CSV")
    parser.add_argument("--invoices", required=True, help="Path to invoices CSV")
    parser.add_argument("--output", default=None, help="Optional JSON output path")
    parser.add_argument("--window", type=int, default=7, help="Date matching window in days")
    args = parser.parse_args()

    upi_data = load_csv(args.upi)
    invoice_data = load_csv(args.invoices)

    result = match_transactions(upi_data, invoice_data, args.window)

    # Human-readable summary
    print("=" * 60)
    print("MSME CASH-FLOW UPI RECONCILIATION REPORT")
    print("=" * 60)
    print(f"Matched transactions : {result['summary']['matched_count']}")
    print(f"Unmatched UPI         : {result['summary']['unmatched_upi_count']}")
    print(f"Unmatched invoices    : {result['summary']['unmatched_invoice_count']}")
    print(f"Estimated cash-flow gap (pending receivables): ₹{result['estimated_cashflow_gap']:,.2f}")
    print("=" * 60)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, default=str)
        print(f"Full report saved to: {args.output}")
    else:
        print("\nTip: Use --output report.json for detailed JSON export.")


if __name__ == "__main__":
    main()
