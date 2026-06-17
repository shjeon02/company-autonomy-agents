"""Conference / meetup planning agent."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook

from company_autonomy.schemas.models import ConferenceInput, ConferenceOutput
from company_autonomy.utils import ensure_dir, load_yaml, slugify


def _estimate_costs(conf: ConferenceInput) -> dict[str, float]:
    """Fixture-based cost estimates (live mode would call travel APIs)."""
    days = max(len(conf.event.dates_candidate), 1)
    registration = 800.0
    flight = 1200.0 if conf.budget.travel_from != conf.event.location else 0.0
    hotel_per_night = 180.0
    hotel = hotel_per_night * max(days - 1, 1)
    meals = 60.0 * days
    local_transport = 40.0 * days
    return {
        "registration": registration,
        "flight": flight,
        "hotel": hotel,
        "meals": meals,
        "local_transport": local_transport,
    }


def _recommendation(total: float, budget_max: float) -> str:
    if total <= budget_max * 0.85:
        return "go"
    if total <= budget_max:
        return "conditional"
    return "no-go"


def run_conference_planning(
    conf_input: ConferenceInput,
    *,
    repo_root: Path,
    output_dir: Path | None = None,
    dry_run: bool = False,
) -> ConferenceOutput:
    slug = slugify(conf_input.event.name)
    out_base = output_dir or repo_root / "outputs" / "conference" / slug
    ensure_dir(out_base)

    costs = _estimate_costs(conf_input)
    total = sum(costs.values())
    rec = _recommendation(total, conf_input.budget.max_total_usd)

    memo_path = out_base / "decision-memo.md"
    xlsx_path = out_base / "cost-estimate.xlsx"
    checklist_path = out_base / "checklist.md"

    goals_text = ", ".join(conf_input.goals)
    memo = f"""# Conference Decision Memo: {conf_input.event.name}

## Recommendation: **{rec.upper()}**

## Event
- **Location:** {conf_input.event.location}
- **Dates:** {", ".join(conf_input.event.dates_candidate)}
- **URL:** {conf_input.event.url or "N/A"}

## Goals
{goals_text}

## Cost Estimate (USD)
| Item | Amount |
|------|--------|
"""
    for k, v in costs.items():
        memo += f"| {k.replace('_', ' ').title()} | ${v:,.2f} |\n"
    memo += f"| **Total** | **${total:,.2f}** |\n"
    memo += f"\n**Budget cap:** ${conf_input.budget.max_total_usd:,.2f}\n"

    checklist = f"""# Conference Checklist: {conf_input.event.name}

- [ ] Register for event
- [ ] Book flights from {conf_input.budget.travel_from}
- [ ] Book hotel near {conf_input.event.location}
- [ ] Request manager approval (budget: ${conf_input.budget.max_total_usd:,.2f})
- [ ] Block calendar for {", ".join(conf_input.event.dates_candidate)}
- [ ] Prepare business cards / demo materials
- [ ] Review session schedule 1 week before
"""

    if not dry_run:
        memo_path.write_text(memo, encoding="utf-8")
        checklist_path.write_text(checklist, encoding="utf-8")

        wb = Workbook()
        ws = wb.active
        ws.title = "Cost Estimate"
        ws.append(["Category", "USD"])
        for k, v in costs.items():
            ws.append([k.replace("_", " ").title(), v])
        ws.append(["Total", total])
        wb.save(xlsx_path)

    return ConferenceOutput(
        decision_memo_path=memo_path,
        cost_estimate_path=xlsx_path,
        checklist_path=checklist_path,
        recommendation=rec,  # type: ignore[arg-type]
        estimated_total_usd=total,
    )


def load_conference_input(path: Path) -> ConferenceInput:
    data = load_yaml(path)
    return ConferenceInput.model_validate(data)
