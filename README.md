# LogLens

Smart log analyzer: find errors, count warnings, detect repeated failures and generate reports.

> Work in progress.

## Usage

```bash
python -m loglens samples/app.log
python -m loglens samples/app.log -f markdown -o report.md
python -m loglens samples/app.log -l error --threshold 2
python -m loglens samples/app.log --csv errors.csv
```

| Flag | What it does |
|---|---|
| `-f`, `--format` | `text` (default), `json` or `markdown` |
| `-o`, `--output` | save the report to a file |
| `-l`, `--level` | only analyze one level, like `error` |
| `-t`, `--threshold` | repeats needed to flag a repeated failure |
| `--csv` | export all errors to a CSV file |

## Log format

LogLens reads lines like this and skips everything else:

```
2026-12-01 09:10:44 ERROR Database connection failed: timeout after 30s
```

Supported levels: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.
