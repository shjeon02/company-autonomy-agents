"""Pydantic models for agent inputs and outputs."""

from __future__ import annotations

from datetime import date
from enum import Enum
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class DeelCsvRow(BaseModel):
    """One row in Deel expense CSV (schema-locked from Deel app template)."""

    category: str = Field(..., description="Deel category label")
    date_of_item: str = Field(..., description="MM/DD/YYYY")
    description: str = Field(..., max_length=2000)
    currency: str = Field(..., min_length=3, max_length=3)
    amount: str = Field(..., description="Decimal amount as string for CSV")

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, v: str) -> str:
        return v.upper()

    @field_validator("description")
    @classmethod
    def strip_description(cls, v: str) -> str:
        return v.strip()


class ExpenseLineItem(BaseModel):
    date: date
    vendor: str = "N/A"
    amount: float
    currency: str = "USD"
    category_hint: str = "other"
    description: str
    receipt_file: str | None = None
    business_purpose: str | None = None

    @field_validator("description")
    @classmethod
    def validate_description_length(cls, v: str) -> str:
        if len(v) > 2000:
            raise ValueError("Description must be at most 2000 characters")
        return v.strip()


class ExpenseReportInput(BaseModel):
    report_month: str = Field(..., pattern=r"^\d{4}-\d{2}$")
    pay_currency: str = "USD"
    receipts_dir: str | None = None
    line_items: list[ExpenseLineItem]


class ExpenseValidationReport(BaseModel):
    report_month: str
    total_items: int
    total_by_currency: dict[str, float]
    missing_receipts: list[str]
    description_over_limit: list[str]
    deel_csv_ready: bool
    dry_run: bool = False


class ExpenseReportOutput(BaseModel):
    deel_csv_path: Path
    summary_xlsx_path: Path
    validation_path: Path
    checklist_path: Path
    validation: ExpenseValidationReport


class ConferenceBudget(BaseModel):
    max_total_usd: float
    travel_from: str = "Seoul"


class ConferenceEvent(BaseModel):
    name: str
    url: str | None = None
    dates_candidate: list[str]
    location: str


class ConferenceInput(BaseModel):
    event: ConferenceEvent
    goals: list[str]
    budget: ConferenceBudget
    constraints: dict[str, object] = Field(default_factory=dict)


class ConferenceOutput(BaseModel):
    decision_memo_path: Path
    cost_estimate_path: Path
    checklist_path: Path
    recommendation: Literal["go", "no-go", "conditional"]
    estimated_total_usd: float


class SensingScope(BaseModel):
    topics: list[str] = Field(default_factory=list)


class SensingInput(BaseModel):
    topic: str
    period: str
    scope: SensingScope | list[str] = Field(default_factory=list)
    sources: dict[str, bool] = Field(
        default_factory=lambda: {"papers": True, "github": True, "conferences": True}
    )
    competitors: list[str] = Field(default_factory=list)
    output_language: str = "ko"
    depth: Literal["brief", "standard", "deep"] = "standard"


class SensingSignal(BaseModel):
    title: str
    source_type: str
    summary: str
    url: str | None = None
    confidence: Literal["high", "medium", "low"] = "medium"


class SensingOutput(BaseModel):
    report_path: Path
    sources_path: Path
    signals: list[SensingSignal]
    executive_summary: str


class WorkflowType(str, Enum):
    EXPENSE = "expense"
    CONFERENCE = "conference"
    SENSING = "sensing"


class OrchestratorResult(BaseModel):
    workflow: WorkflowType
    success: bool
    output_paths: list[str]
    message: str
