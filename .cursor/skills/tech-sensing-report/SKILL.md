---
name: tech-sensing-report
description: >-
  Generate tech trend sensing reports from papers, GitHub, and conferences.
  Use for /tech-sensing, "기술 센싱", "트렌드 리포트". Calls `ca sensing`.
  Supports --mode fixture (CI) and --mode live (production).
metadata:
  author: "shjeon02"
  version: "0.1.0"
  category: "execution"
---
# Tech Sensing Report Agent

## Input

```yaml
topic: "Slurm-on-K8s + GPU orchestration"
period: "2026-Q2"
scope:
  - "Kubernetes batch scheduling"
  - "GPU sharing"
sources:
  papers: true
  github: true
  conferences: true
competitors: ["Run:ai", "NVIDIA DGX Cloud"]
output_language: "ko"
depth: standard   # brief | standard | deep
```

## Output

- `outputs/sensing/{slug}-{period}-report.md` — Korean executive summary + signals
- `outputs/sensing/{slug}-{period}-sources.md` — source URLs

## CLI

```bash
ca sensing inputs/sensing/q2-gpu.yaml --mode fixture   # CI / offline
ca sensing inputs/sensing/q2-gpu.yaml --mode live       # production
```

## Modes

| Mode | Use |
|------|-----|
| `fixture` | Deterministic signals for tests |
| `live` | Web research + competitor watch stubs |

## Enrichment skills (live mode)

- `related-papers-scout` — arXiv papers
- `agency-trend-researcher` — trend analysis persona
- `anthropic-docx` — convert report to docx
