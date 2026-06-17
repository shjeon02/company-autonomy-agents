"""Deel monthly expense report agent."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook

from company_autonomy.schemas.models import (
    DeelCsvRow,
    ExpenseLineItem,
    ExpenseReportInput,
    ExpenseReportOutput,
    ExpenseValidationReport,
)
from company_autonomy.utils import ensure_dir, format_deel_date, load_yaml, write_deel_csv


def _resolve_category(category_hint: str, categories_path: Path) -> str:
    data = load_yaml(categories_path)
    mappings: dict[str, str] = data.get("mappings", {})
    key = category_hint.lower().replace(" ", "_").replace("/", "_")
    return mappings.get(key, category_hint if category_hint else mappings.get("other", "Other"))


def _build_description(item: ExpenseLineItem) -> str:
    parts = [item.description]
    if item.vendor and item.vendor not in ("N/A", ""):
        parts.append(f"Vendor: {item.vendor}")
    if item.business_purpose:
        parts.append(f"Purpose: {item.business_purpose}")
    text = " | ".join(parts)
    return text[:2000]


def _line_items_to_deel_rows(
    items: list[ExpenseLineItem], categories_path: Path
) -> list[DeelCsvRow]:
    rows: list[DeelCsvRow] = []
    for item in items:
        rows.append(
            DeelCsvRow(
                category=_resolve_category(item.category_hint, categories_path),
                date_of_item=format_deel_date(item.date),
                description=_build_description(item),
                currency=item.currency,
                amount=f"{item.amount:.2f}",
            )
        )
    return rows


def _validate(
    report_input: ExpenseReportInput,
    receipts_dir: Path | None,
    dry_run: bool,
) -> ExpenseValidationReport:
    missing: list[str] = []
    over_limit: list[str] = []
    totals: dict[str, float] = {}

    for item in report_input.line_items:
        totals[item.currency] = totals.get(item.currency, 0.0) + item.amount
        if item.receipt_file and receipts_dir:
            receipt_path = receipts_dir / item.receipt_file
            if not receipt_path.exists():
                missing.append(item.receipt_file)
        desc = _build_description(item)
        if len(desc) > 2000:
            over_limit.append(item.description[:50])

    csv_ready = len(missing) == 0 and len(over_limit) == 0 and len(report_input.line_items) > 0

    return ExpenseValidationReport(
        report_month=report_input.report_month,
        total_items=len(report_input.line_items),
        total_by_currency=totals,
        missing_receipts=missing,
        description_over_limit=over_limit,
        deel_csv_ready=csv_ready,
        dry_run=dry_run,
    )


def _write_summary_xlsx(items: list[ExpenseLineItem], path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append(["Date", "Category Hint", "Vendor", "Currency", "Amount", "Description"])
    for item in items:
        ws.append(
            [
                item.date.isoformat(),
                item.category_hint,
                item.vendor,
                item.currency,
                item.amount,
                item.description,
            ]
        )
    ensure_dir(path.parent)
    wb.save(path)


def _write_checklist(
    path: Path,
    report_month: str,
    validation: ExpenseValidationReport,
    csv_path: Path,
) -> None:
    lines = [
        f"# Deel Expense Submission Checklist — {report_month}",
        "",
        "## Pre-upload",
        f"- [ ] Review `{csv_path.name}` ({validation.total_items} items)",
        f"- [ ] Total by currency: {validation.total_by_currency}",
        "- [ ] Attach receipt bundle if required by category",
        "",
        "## Deel upload steps",
        "1. Open Deel → Contract → Expenses (or bulk import)",
        "2. Download template to verify columns match `schemas/deel-import-template.csv`",
        "3. Upload `deel-upload.csv`",
        "4. Fix any validation errors Deel reports",
        "5. Submit before payroll cutoff",
        "",
        "## Validation status",
        f"- CSV ready: **{validation.deel_csv_ready}**",
        f"- Missing receipts: {validation.missing_receipts or 'none'}",
        f"- Description over limit: {validation.description_over_limit or 'none'}",
    ]
    ensure_dir(path.parent)
    path.write_text("\n".join(lines), encoding="utf-8")


def run_expense_report(
    report_input: ExpenseReportInput,
    *,
    repo_root: Path,
    output_dir: Path | None = None,
    dry_run: bool = False,
) -> ExpenseReportOutput:
    """Generate Deel CSV, summary xlsx, validation, and checklist."""
    out_base = output_dir or repo_root / "outputs" / "expense" / report_input.report_month
    ensure_dir(out_base)

    receipts_dir: Path | None = None
    if report_input.receipts_dir:
        receipts_dir = repo_root / report_input.receipts_dir

    categories_path = repo_root / "config" / "deel-categories.yaml"
    validation = _validate(report_input, receipts_dir, dry_run)

    csv_path = out_base / "deel-upload.csv"
    xlsx_path = out_base / "summary.xlsx"
    validation_path = out_base / "validation.json"
    checklist_path = out_base / "submission-checklist.md"

    rows = _line_items_to_deel_rows(report_input.line_items, categories_path)

    if not dry_run:
        write_deel_csv(rows, csv_path)
        _write_summary_xlsx(report_input.line_items, xlsx_path)
        validation_path.write_text(validation.model_dump_json(indent=2), encoding="utf-8")
        _write_checklist(checklist_path, report_input.report_month, validation, csv_path)
    else:
        csv_path = out_base / "deel-upload.csv.dry-run"
        write_deel_csv(rows, csv_path)

    return ExpenseReportOutput(
        deel_csv_path=csv_path,
        summary_xlsx_path=xlsx_path,
        validation_path=validation_path,
        checklist_path=checklist_path,
        validation=validation,
    )


def load_expense_input(path: Path) -> ExpenseReportInput:
    data = load_yaml(path)
    return ExpenseReportInput.model_validate(data)
