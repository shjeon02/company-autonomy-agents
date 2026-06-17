"""Master orchestrator — routes workflows and collects results."""

from __future__ import annotations

import json
from pathlib import Path

from company_autonomy.agents.conference import load_conference_input, run_conference_planning
from company_autonomy.agents.expense import load_expense_input, run_expense_report
from company_autonomy.agents.sensing import load_sensing_input, run_tech_sensing
from company_autonomy.schemas.models import OrchestratorResult, WorkflowType


def find_repo_root(start: Path | None = None) -> Path:
    current = (start or Path.cwd()).resolve()
    for parent in [current, *current.parents]:
        has_pyproject = (parent / "pyproject.toml").exists()
        has_deel_schema = (parent / "schemas" / "deel-import-template.csv").exists()
        if has_pyproject and has_deel_schema:
            return parent
    return current


def run_workflow(
    workflow: WorkflowType,
    input_path: Path,
    *,
    repo_root: Path | None = None,
    dry_run: bool = False,
    mode: str = "fixture",
) -> OrchestratorResult:
    root = repo_root or find_repo_root(input_path.parent)
    paths: list[str] = []

    if workflow == WorkflowType.EXPENSE:
        report_input = load_expense_input(input_path)
        result = run_expense_report(report_input, repo_root=root, dry_run=dry_run)
        paths = [
            str(result.deel_csv_path),
            str(result.summary_xlsx_path),
            str(result.validation_path),
            str(result.checklist_path),
        ]
        ok = result.validation.deel_csv_ready or dry_run
        v = result.validation
        msg = (
            f"Expense report {report_input.report_month}: "
            f"{v.total_items} items, ready={v.deel_csv_ready}"
        )

    elif workflow == WorkflowType.CONFERENCE:
        conf_input = load_conference_input(input_path)
        result = run_conference_planning(conf_input, repo_root=root, dry_run=dry_run)
        paths = [
            str(result.decision_memo_path),
            str(result.cost_estimate_path),
            str(result.checklist_path),
        ]
        ok = True
        msg = f"Conference plan: {result.recommendation} (${result.estimated_total_usd:,.2f})"

    elif workflow == WorkflowType.SENSING:
        sensing_input = load_sensing_input(input_path)
        result = run_tech_sensing(
            sensing_input, repo_root=root, mode=mode, dry_run=dry_run
        )
        paths = [str(result.report_path), str(result.sources_path)]
        ok = len(result.signals) > 0
        msg = f"Tech sensing: {len(result.signals)} signals — {result.executive_summary[:80]}..."

    else:
        raise ValueError(f"Unknown workflow: {workflow}")

    run_result = OrchestratorResult(workflow=workflow, success=ok, output_paths=paths, message=msg)

    if not dry_run:
        manifest = root / "outputs" / "last-run.json"
        manifest.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(run_result.model_dump(), indent=2, default=str)
        manifest.write_text(payload, encoding="utf-8")

    return run_result
