---
name: deel-expense-report
description: >-
  Generate monthly Deel expense CSV for manual upload. Schema-locked columns:
  Category, Date of item (MM/DD/YYYY), Description (max 2000), Currency, Amount.
  Use for /expense-report, "월별 경비", "Deel expense". Calls `ca expense`.
metadata:
  author: "shjeon02"
  version: "0.1.0"
  category: "execution"
---
# Deel Expense Report Agent

## Input

YAML file with:

```yaml
report_month: "2026-05"
pay_currency: "USD"
receipts_dir: "inputs/receipts/2026-05"
line_items:
  - date: "2026-05-12"
    vendor: "N/A"
    amount: 45.00
    currency: "USD"
    category_hint: "meals"    # maps via config/deel-categories.yaml
    description: "Client dinner"
    receipt_file: "dinner.pdf"
    business_purpose: "Partner meeting"
```

## Output

- `outputs/expense/{YYYY-MM}/deel-upload.csv` — upload to Deel
- `outputs/expense/{YYYY-MM}/summary.xlsx` — personal review
- `outputs/expense/{YYYY-MM}/validation.json` — missing receipts, totals
- `outputs/expense/{YYYY-MM}/submission-checklist.md`

## Deel CSV columns (do not change)

| Column | Rule |
|--------|------|
| Category | Deel label, e.g. "Meal with Customer or Partner" |
| Date of item | MM/DD/YYYY |
| Description | ≤ 2000 chars, include breakdown |
| Currency | USD, KRW, etc. |
| Amount | decimal, e.g. 45.00 |

## CLI

```bash
ca expense inputs/expense/2026-05.yaml
ca expense inputs/expense/2026-05.yaml --dry-run
```

## Category mapping

Edit `config/deel-categories.yaml` to map `category_hint` → Deel Category.

## Manual upload steps

1. Open Deel → Expenses
2. Upload `deel-upload.csv` or copy rows into template
3. Attach receipts if category requires
4. Submit before payroll cutoff
