# Tech Sensing

Generate tech trend sensing report.

## Usage

```
/tech-sensing --input inputs/sensing/topic.yaml
/tech-sensing --mode live
```

## Steps

1. Read `tech-sensing-report` skill
2. Run:

```bash
ca sensing inputs/sensing/topic.yaml --mode live
```

3. Review `outputs/sensing/{slug}-{period}-report.md`
