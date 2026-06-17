"""Tests for company-autonomy-agents."""

import csv
from datetime import date
from pathlib import Path

import pytest
import yaml

from company_autonomy.agents.conference import load_conference_input, run_conference_planning
from company_autonomy.agents.expense import load_expense_input, run_expense_report
from company_autonomy.agents.sensing import load_sensing_input, run_tech_sensing
from company_autonomy.orchestrator import find_repo_root, run_workflow
from company_autonomy.schemas.models import DeelCsvRow, WorkflowType
from company_autonomy.utils import format_deel_date, write_deel_csv

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestDeelSchema:
    def test_csv_header_matches_template(self, tmp_path: Path):
        rows = [
            DeelCsvRow(
                category="Meal with Customer or Partner",
                date_of_item="05/12/2026",
                description="Client dinner",
                currency="USD",
                amount="45.00",
            )
        ]
        out = tmp_path / "test.csv"
        write_deel_csv(rows, out)
        with out.open(encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader)
        assert header == ["Category", "Date of item", "Description", "Currency", "Amount"]

    def test_description_max_2000(self):
        with pytest.raises(ValueError):
            DeelCsvRow(
                category="Other",
                date_of_item="01/01/2026",
                description="x" * 2001,
                currency="USD",
                amount="1.00",
            )

    def test_date_format(self):
        assert format_deel_date(date(2026, 5, 3)) == "05/03/2026"


class TestExpenseAgent:
    def test_load_fixture(self):
        inp = load_expense_input(REPO_ROOT / "fixtures/expense/sample.yaml")
        assert inp.report_month == "2026-05"
        assert len(inp.line_items) == 2

    def test_run_expense_report(self, tmp_path: Path):
        inp = load_expense_input(REPO_ROOT / "fixtures/expense/sample.yaml")
        inp.receipts_dir = "fixtures/receipts"
        out = run_expense_report(inp, repo_root=REPO_ROOT, output_dir=tmp_path / "expense")
        assert out.deel_csv_path.exists()
        assert out.validation.total_items == 2
        assert out.validation.deel_csv_ready is True

        with out.deel_csv_path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert rows[0]["Category"] == "Software/Cloud"
        assert rows[1]["Category"] == "Meal with Customer or Partner"
        assert rows[1]["Date of item"] == "05/12/2026"

    def test_missing_receipt_fails_validation(self, tmp_path: Path):
        inp = load_expense_input(REPO_ROOT / "fixtures/expense/sample.yaml")
        inp.receipts_dir = "fixtures/missing"
        out = run_expense_report(inp, repo_root=REPO_ROOT, output_dir=tmp_path / "expense")
        assert out.validation.deel_csv_ready is False
        assert len(out.validation.missing_receipts) > 0


class TestConferenceAgent:
    def test_run_conference(self, tmp_path: Path):
        inp = load_conference_input(REPO_ROOT / "fixtures/conference/sample.yaml")
        out = run_conference_planning(inp, repo_root=REPO_ROOT, output_dir=tmp_path / "conf")
        assert out.decision_memo_path.exists()
        assert out.estimated_total_usd > 0
        assert out.recommendation in ("go", "no-go", "conditional")


class TestSensingAgent:
    def test_fixture_mode(self, tmp_path: Path):
        inp = load_sensing_input(REPO_ROOT / "fixtures/sensing/sample.yaml")
        out = run_tech_sensing(inp, repo_root=REPO_ROOT, mode="fixture", output_dir=tmp_path / "s")
        assert len(out.signals) == 3
        assert out.report_path.exists()

    def test_live_mode_more_signals(self, tmp_path: Path):
        inp = load_sensing_input(REPO_ROOT / "fixtures/sensing/sample.yaml")
        out = run_tech_sensing(inp, repo_root=REPO_ROOT, mode="live", output_dir=tmp_path / "s")
        assert len(out.signals) > 3


class TestOrchestrator:
    def test_find_repo_root(self):
        root = find_repo_root(REPO_ROOT)
        assert (root / "schemas" / "deel-import-template.csv").exists()

    def test_run_expense_workflow(self, tmp_path: Path):
        inp = REPO_ROOT / "fixtures/expense/sample.yaml"
        data = yaml.safe_load(inp.read_text())
        data["receipts_dir"] = "fixtures/receipts"
        fixed = tmp_path / "expense.yaml"
        fixed.write_text(yaml.dump(data))
        result = run_workflow(
            WorkflowType.EXPENSE, fixed, repo_root=REPO_ROOT, dry_run=False
        )
        assert result.success
        assert result.workflow == WorkflowType.EXPENSE
