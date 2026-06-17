# company-autonomy-agents

Internal company workflow agents for ThakiCloud personal ops:

- **Deel expense report** — monthly CSV for manual Deel upload
- **Conference planning** — go/no-go memo, cost estimate, checklist
- **Tech sensing report** — papers / GitHub / conference trend signals

Python CLI (`ca`) is the **source of truth**. Cursor skills are thin wrappers.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Expense report (Deel CSV)
ca expense fixtures/expense/sample.yaml

# Conference planning
ca conference fixtures/conference/sample.yaml

# Tech sensing (fixture mode for CI)
ca sensing fixtures/sensing/sample.yaml --mode fixture

# Tech sensing (live mode — web research stubs)
ca sensing fixtures/sensing/sample.yaml --mode live
```

## Deel CSV schema (schema-locked)

Columns from Deel app template:

| Column | Format | Example |
|--------|--------|---------|
| Category | Deel category label | Meal with Customer or Partner |
| Date of item | MM/DD/YYYY | 05/12/2026 |
| Description | max 2000 chars | Client dinner with partner |
| Currency | ISO 4217 | USD |
| Amount | decimal | 45.00 |

Template reference: `schemas/deel-import-template.csv`

## Input / Output

### Expense (`ca expense`)

- **Input:** YAML (`report_month`, `line_items[]`, optional `receipts_dir`)
- **Output:** `outputs/expense/{YYYY-MM}/deel-upload.csv`, `summary.xlsx`, `validation.json`, `submission-checklist.md`

### Conference (`ca conference`)

- **Input:** YAML (`event`, `goals`, `budget`, `constraints`)
- **Output:** `outputs/conference/{slug}/decision-memo.md`, `cost-estimate.xlsx`, `checklist.md`

### Tech sensing (`ca sensing`)

- **Input:** YAML (`topic`, `period`, `scope`, `sources`, `competitors`)
- **Output:** `outputs/sensing/{slug}-{period}-report.md`, `-sources.md`
- **Modes:** `--mode fixture` (CI) | `--mode live` (production)

## Security

- `inputs/` and `outputs/` are gitignored — only `fixtures/` is committed
- Copy `.env.example` → `.env` for optional Slack integration

## Development

```bash
pytest
ruff check src tests
```

## Cursor commands

- `/expense-report` — run expense agent
- `/conference-plan` — run conference agent
- `/tech-sensing` — run sensing agent
