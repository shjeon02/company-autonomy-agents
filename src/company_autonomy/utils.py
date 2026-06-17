"""Shared utilities."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

import yaml

from company_autonomy.schemas.models import DeelCsvRow


def load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def format_deel_date(d: date) -> str:
    """Format date as MM/DD/YYYY for Deel CSV."""
    return d.strftime("%m/%d/%Y")


def write_deel_csv(rows: list[DeelCsvRow], path: Path) -> None:
    """Write Deel-import-ready CSV matching schema-locked template."""
    fieldnames = ["Category", "Date of item", "Description", "Currency", "Amount"]
    ensure_dir(path.parent)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "Category": row.category,
                    "Date of item": row.date_of_item,
                    "Description": row.description,
                    "Currency": row.currency,
                    "Amount": row.amount,
                }
            )


def slugify(text: str) -> str:
    return "".join(c if c.isalnum() else "-" for c in text.lower()).strip("-")[:60]
