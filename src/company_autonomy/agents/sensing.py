"""Tech sensing report agent (papers, GitHub, conferences)."""

from __future__ import annotations

from pathlib import Path

from company_autonomy.schemas.models import SensingInput, SensingOutput, SensingSignal
from company_autonomy.utils import ensure_dir, load_yaml, slugify

# Fixture signals for CI / --mode fixture
FIXTURE_SIGNALS: list[SensingSignal] = [
    SensingSignal(
        title="Slinky: Slurm-on-Kubernetes adoption rising",
        source_type="conference",
        summary="KubeCon NA 2025 sessions showed increased interest in running Slurm "
        "workloads natively on Kubernetes via Slinky operator patterns.",
        url="https://events.linuxfoundation.org/kubecon-cloudnativecon-north-america/",
        confidence="high",
    ),
    SensingSignal(
        title="Kueue + GPU sharing maturation",
        source_type="github",
        summary="Kubernetes-sigs/kueue releases added better GPU quota sharing "
        "and preemption policies for batch AI workloads.",
        url="https://github.com/kubernetes-sigs/kueue",
        confidence="high",
    ),
    SensingSignal(
        title="Multi-tenant GPU orchestration papers",
        source_type="paper",
        summary="Recent arXiv preprints explore time-slicing vs MIG for LLM inference "
        "clusters, emphasizing scheduling fairness metrics.",
        url="https://arxiv.org/list/cs.DC/recent",
        confidence="medium",
    ),
]


def _scope_list(sensing: SensingInput) -> list[str]:
    if isinstance(sensing.scope, list):
        return sensing.scope
    return sensing.scope.topics


def _generate_live_signals(sensing: SensingInput) -> list[SensingSignal]:
    """Live mode placeholder — returns fixture + topic-scoped stubs.

    In production, this would invoke web search / related-papers-scout.
    """
    signals = list(FIXTURE_SIGNALS)
    for comp in sensing.competitors:
        signals.append(
            SensingSignal(
                title=f"{comp}: product positioning watch",
                source_type="competitor",
                summary=f"Monitor {comp} releases and blog posts related to {sensing.topic}.",
                confidence="medium",
            )
        )
    for topic in _scope_list(sensing):
        signals.append(
            SensingSignal(
                title=f"Scope signal: {topic}",
                source_type="analysis",
                summary=f"Track developments in '{topic}' during {sensing.period}.",
                confidence="low",
            )
        )
    return signals


def run_tech_sensing(
    sensing_input: SensingInput,
    *,
    repo_root: Path,
    mode: str = "fixture",
    output_dir: Path | None = None,
    dry_run: bool = False,
) -> SensingOutput:
    slug = slugify(sensing_input.topic)
    out_base = output_dir or repo_root / "outputs" / "sensing" / f"{slug}-{sensing_input.period}"
    ensure_dir(out_base)

    if mode == "fixture":
        signals = FIXTURE_SIGNALS.copy()
    else:
        signals = _generate_live_signals(sensing_input)

    if sensing_input.depth == "brief":
        signals = signals[:3]
    elif sensing_input.depth == "deep":
        signals = _generate_live_signals(sensing_input)

    exec_summary = (
        f"{sensing_input.period} 기술 센싱: '{sensing_input.topic}' — "
        f"{len(signals)}개 신호 감지. "
        f"주요 초점: {', '.join(_scope_list(sensing_input) or ['general'])}."
    )

    report_path = out_base / f"{slug}-{sensing_input.period}-report.md"
    sources_path = out_base / f"{slug}-{sensing_input.period}-sources.md"

    report_lines = [
        f"# Tech Sensing Report: {sensing_input.topic}",
        f"**Period:** {sensing_input.period} | **Depth:** {sensing_input.depth} | **Mode:** {mode}",
        "",
        "## Executive Summary",
        exec_summary,
        "",
        "## Signals",
    ]
    for i, sig in enumerate(signals, 1):
        report_lines.extend(
            [
                f"### {i}. {sig.title}",
                f"- **Source:** {sig.source_type} | **Confidence:** {sig.confidence}",
                f"- {sig.summary}",
                f"- URL: {sig.url or 'N/A'}",
                "",
            ]
        )

    report_lines.extend(
        [
            "## Implications",
            "- GPU batch scheduling and Slurm-on-K8s convergence remain high-priority watch areas.",
            "- Evaluate Kueue policies before expanding multi-tenant GPU clusters.",
            "",
            "## Watchlist (next period)",
            "- Slinky operator GA milestones",
            "- Competitor GPU orchestration product launches",
        ]
    )

    source_lines = ["# Sources", ""]
    for sig in signals:
        source_lines.append(f"- [{sig.source_type}] {sig.title}: {sig.url or 'internal analysis'}")

    if not dry_run:
        report_path.write_text("\n".join(report_lines), encoding="utf-8")
        sources_path.write_text("\n".join(source_lines), encoding="utf-8")

    return SensingOutput(
        report_path=report_path,
        sources_path=sources_path,
        signals=signals,
        executive_summary=exec_summary,
    )


def load_sensing_input(path: Path) -> SensingInput:
    data = load_yaml(path)
    return SensingInput.model_validate(data)
