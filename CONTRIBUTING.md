# Contributing

## Git Rules

### Branch names

- `main`, `dev`, `issue/{ISSUE}[-{SUMMARY}]`

### Commit messages

```
[<TYPE>] <Summary>

- Detail bullet (Korean or English, wrap at 72 chars)
```

Types: `feat`, `enhance`, `refactor`, `docs`, `fix`, `style`, `test`, `chore`

Example:

```
[feat] Add Deel expense CSV generator

- Deel schema-locked columns (Category, Date, Description, Currency, Amount)
- Pydantic validation and pytest coverage
```

### PR title

`#<ISSUE> [<TYPE>] <Summary>` (English)

## Architecture decisions

- **1A** — Deel CSV schema locked from app template (`schemas/deel-import-template.csv`)
- **2A** — Python CLI = source of truth; Cursor skills are thin wrappers
- **3A** — `inputs/` / `outputs/` gitignored; fixtures only in repo
- **4A** — Sensing agent: `--mode fixture|live`

## Adding a new agent

1. Add Pydantic models in `src/company_autonomy/schemas/models.py`
2. Implement agent in `src/company_autonomy/agents/`
3. Register CLI command in `cli.py` and orchestrator
4. Add fixture + tests
5. Add Cursor skill under `.cursor/skills/`
