# MSME Cash-Flow UPI Reconciler

AI-powered starter tool for Indian MSMEs to reconcile UPI transactions with invoices and estimate cash-flow gaps.

## Problem

Indian MSMEs struggle with fragmented UPI payments and manual invoice matching. Delayed visibility into collections leads to inaccurate working capital estimates, missed discrepancies, and cash-flow stress. Existing tools are often too complex or expensive for small businesses.

## Solution

This repository provides a practical, extensible Python starter that:

- Loads UPI transaction and invoice data from CSV
- Matches payments to invoices using amount, date proximity (±7 days), and optional reference numbers
- Flags unmatched, partial, or duplicate payments
- Calculates estimated short-term cash-flow gaps from pending receivables
- Outputs a clear reconciliation report

The matching logic is rule-based for reliability and easy understanding, with clear extension points for AI/ML models (fuzzy matching, embeddings, or LLM classification).

## Quick Start

```bash
# Clone and run (sample data included)
git clone https://github.com/ShihaiSuru/msme-cashflow-upi-reconciler-2026-12-19.git
cd msme-cashflow-upi-reconciler-2026-12-19
python reconciler.py --upi sample_data/upi_transactions.csv --invoices sample_data/invoices.csv
```

## Usage

```bash
python reconciler.py --upi <upi.csv> --invoices <invoices.csv> [--output report.json]
```

**Expected CSV columns:**

- UPI: `date,amount,reference,description,counterparty`
- Invoices: `invoice_id,date,amount,customer,reference,status`

## Features

- Exact and tolerance-based amount matching
- Configurable date window
- Partial payment detection
- Cash-flow gap estimation
- JSON and human-readable output
- Well-commented, production-ready starter structure

## Roadmap

- Real bank statement parsers (UPI / NEFT / IMPS)
- GST invoice PDF extraction
- Advanced AI matching (sentence transformers / LLMs)
- Web dashboard and alerts
- Integration with accounting tools (Tally, Zoho, etc.)

## Contributing

Contributions welcome. This is built to showcase practical MSME fintech tooling.

## License

MIT License
