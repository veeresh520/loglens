# LogLens

Smart log analyzer: find errors, count warnings, detect repeated failures and generate reports.

> Work in progress.

## Usage

```bash
python -m loglens samples/app.log
python -m loglens samples/app.log -f markdown -o report.md
python -m loglens samples/app.log -l error --threshold 2
python -m loglens samples/app.log --csv errors.csv
python -m loglens samples/app.log --since 2026-12-01 --until "2026-12-01 10:59"
cat samples/app.log | python -m loglens -
python -m loglens samples/app.jsonl
```

| Flag | What it does |
|---|---|
| `-f`, `--format` | `text` (default), `json` or `markdown` |
| `-o`, `--output` | save the report to a file |
| `-l`, `--level` | only analyze one level, like `error` |
| `-t`, `--threshold` | repeats needed to flag a repeated failure |
| `--csv` | export all errors to a CSV file |
| `--since`, `--until` | only entries inside a date range |
| `-n`, `--top` | how many top errors to list (default 5) |
| `--min-level` | this level and anything more severe, like `warning` |
| `--color` | colored levels in the terminal |
| `-i`, `--input-format` | `auto` (default), `text` or `json` log lines |

## Log format

LogLens reads lines like this and skips everything else:

```
2026-12-01 09:10:44 ERROR Database connection failed: timeout after 30s
```

Supported levels: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.

## JSON logs

One JSON object per line works too:

```json
{"timestamp": "2026-12-02T08:10:22", "level": "error", "message": "Upstream timeout after 30s"}
```

`WARN` is read as `WARNING` and `FATAL` as `CRITICAL`.

## Example output

```
========================================
LogLens Report
========================================
Total entries : 19
Errors        : 9
Unique errors : 3
Warnings      : 4
Error rate    : 47.37%
First entry   : 2026-12-01 09:00:01
Last entry    : 2026-12-01 12:30:15

Levels:
  INFO      5
  WARNING   4
  ERROR     8
  DEBUG     1
  CRITICAL  1

Top errors:
     5x  Database connection failed: timeout after <n>s
     3x  Payment failed for order <n>
     1x  Out of memory, restarting worker

Repeated failures:
     5x  Database connection failed: timeout after <n>s
     3x  Payment failed for order <n>

Busiest hour : 2026-12-01 09:00
Error bursts : 1
```

## Running tests

```bash
pip install -r requirements.txt
python -m pytest
```

## Roadmap

- [ ] Support more log formats (JSON logs, syslog)
- [x] Read logs from stdin
- [x] Filter by date range
- [x] Colored terminal output
