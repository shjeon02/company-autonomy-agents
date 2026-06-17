"""Company Autonomy CLI — source of truth for all agents."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Optional

import typer

from company_autonomy import __version__
from company_autonomy.orchestrator import find_repo_root, run_workflow
from company_autonomy.schemas.models import WorkflowType

app = typer.Typer(
    name="ca",
    help="Company autonomy agents: expense, conference, sensing",
    no_args_is_help=True,
)


class SensingMode(str, Enum):
    fixture = "fixture"
    live = "live"


@app.callback()
def main() -> None:
    """Internal company workflow automation."""


@app.command("version")
def version_cmd() -> None:
    """Print package version."""
    typer.echo(__version__)


@app.command("expense")
def expense_cmd(
    input_file: Path = typer.Argument(..., help="YAML input file", exists=True),
    dry_run: bool = typer.Option(False, "--dry-run", help="Validate only, minimal output"),
    repo_root: Optional[Path] = typer.Option(None, "--repo-root", help="Repository root"),
) -> None:
    """Generate Deel expense CSV and monthly summary."""
    root = repo_root or find_repo_root(input_file.parent)
    result = run_workflow(
        WorkflowType.EXPENSE, input_file, repo_root=root, dry_run=dry_run
    )
    typer.echo(result.message)
    for p in result.output_paths:
        typer.echo(f"  → {p}")
    if not result.success:
        raise typer.Exit(code=1)


@app.command("conference")
def conference_cmd(
    input_file: Path = typer.Argument(..., help="YAML input file", exists=True),
    dry_run: bool = typer.Option(False, "--dry-run"),
    repo_root: Optional[Path] = typer.Option(None, "--repo-root"),
) -> None:
    """Plan conference/meetup attendance."""
    root = repo_root or find_repo_root(input_file.parent)
    result = run_workflow(
        WorkflowType.CONFERENCE, input_file, repo_root=root, dry_run=dry_run
    )
    typer.echo(result.message)
    for p in result.output_paths:
        typer.echo(f"  → {p}")


@app.command("sensing")
def sensing_cmd(
    input_file: Path = typer.Argument(..., help="YAML input file", exists=True),
    mode: SensingMode = typer.Option(SensingMode.fixture, "--mode", help="fixture or live"),
    dry_run: bool = typer.Option(False, "--dry-run"),
    repo_root: Optional[Path] = typer.Option(None, "--repo-root"),
) -> None:
    """Generate tech sensing report."""
    root = repo_root or find_repo_root(input_file.parent)
    result = run_workflow(
        WorkflowType.SENSING,
        input_file,
        repo_root=root,
        dry_run=dry_run,
        mode=mode.value,
    )
    typer.echo(result.message)
    for p in result.output_paths:
        typer.echo(f"  → {p}")


@app.command("run")
def run_cmd(
    workflow: WorkflowType = typer.Argument(..., help="expense | conference | sensing"),
    input_file: Path = typer.Argument(..., help="YAML input", exists=True),
    dry_run: bool = typer.Option(False, "--dry-run"),
    mode: SensingMode = typer.Option(SensingMode.fixture, "--mode"),
    repo_root: Optional[Path] = typer.Option(None, "--repo-root"),
) -> None:
    """Run any workflow via orchestrator."""
    root = repo_root or find_repo_root(input_file.parent)
    result = run_workflow(
        workflow,
        input_file,
        repo_root=root,
        dry_run=dry_run,
        mode=mode.value,
    )
    typer.echo(result.message)
    for p in result.output_paths:
        typer.echo(f"  → {p}")
    if not result.success:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
