# Expense Report

Generate monthly Deel expense CSV from YAML input.

## Usage

```
/expense-report --month 2026-05
/expense-report --input inputs/expense/2026-05.yaml
/expense-report --dry-run
```

## Steps

1. Read `deel-expense-report` skill
2. Ensure input YAML exists (create from template if `--month` given)
3. Run from repo root:

```bash
ca expense inputs/expense/2026-05.yaml
```

4. Review `outputs/expense/2026-05/validation.json`
5. Upload `deel-upload.csv` to Deel manually
