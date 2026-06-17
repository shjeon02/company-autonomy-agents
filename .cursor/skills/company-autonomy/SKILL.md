---
name: company-autonomy
description: >-
  Master orchestrator for internal company workflows: Deel expense reports,
  conference planning, and tech sensing reports. Thin wrapper over `ca` CLI.
  Use when running /expense-report, /conference-plan, /tech-sensing, or
  "company autonomy" workflows. Do NOT reimplement logic here — call CLI.
metadata:
  author: "shjeon02"
  version: "0.1.0"
  category: "execution"
---
# Company Autonomy — Master Orchestrator

Routes to domain agents via Python CLI (`ca`). CLI is source of truth.

## Prerequisites

```bash
pip install -e ".[dev]"
```

## Workflows

| Command | CLI | Input fixture |
|---------|-----|---------------|
| `/expense-report` | `ca expense` | `fixtures/expense/sample.yaml` |
| `/conference-plan` | `ca conference` | `fixtures/conference/sample.yaml` |
| `/tech-sensing` | `ca sensing` | `fixtures/sensing/sample.yaml` |

## Pipeline

```
Phase 1: Validate input YAML exists
Phase 2: Run `ca <workflow> <input.yaml>` from repo root
Phase 3: Read outputs/last-run.json manifest
Phase 4: (Optional) Post summary to Slack #효정-할일 (C0AA8NT4T8T)
```

## Usage

```bash
ca run expense inputs/expense/2026-05.yaml
ca run conference inputs/conference/kubecon.yaml
ca run sensing inputs/sensing/q2-gpu.yaml --mode live
```

## Sub-skills

- `deel-expense-report` — monthly Deel CSV
- `conference-planning` — event ROI
- `tech-sensing-report` — tech trend signals
