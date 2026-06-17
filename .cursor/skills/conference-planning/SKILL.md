---
name: conference-planning
description: >-
  Plan meetup/conference attendance: go/no-go memo, cost estimate, checklist.
  Use for /conference-plan, "컨퍼런스 참석", "밋업 기획". Calls `ca conference`.
metadata:
  author: "shjeon02"
  version: "0.1.0"
  category: "execution"
---
# Conference Planning Agent

## Input

```yaml
event:
  name: "KubeCon Europe 2026"
  url: "https://..."
  dates_candidate: ["2026-03-17", "2026-03-20"]
  location: "Amsterdam, NL"
goals: [networking, learning]
budget:
  max_total_usd: 3500
  travel_from: "Seoul"
constraints:
  approval_needed: true
```

## Output

- `outputs/conference/{slug}/decision-memo.md` — go / no-go / conditional
- `outputs/conference/{slug}/cost-estimate.xlsx`
- `outputs/conference/{slug}/checklist.md`

## CLI

```bash
ca conference inputs/conference/kubecon.yaml
```

## Reused skills (optional enrichment)

- `gws-calendar` — check calendar conflicts
- `anthropic-docx` — convert memo to docx for sharing
