# Changelog

## 1.2.0

- Read JSON log lines, with WARN and FATAL aliases
- Auto-detect text or JSON for each line
- New --input-format option (auto, text, json)

## 1.1.0

- Filter by date range with --since and --until
- Read logs from stdin with -
- Choose how many top errors to show with --top
- Analyze a level and above with --min-level
- Show the first and last entry time in reports
- Colored levels with --color

## 1.0.0

- Parse log files with timestamps and levels
- Count errors and warnings, find top errors and repeated failures
- Detect error bursts and the busiest hour
- Text, JSON, Markdown and CSV reports
- Command-line interface with filters
