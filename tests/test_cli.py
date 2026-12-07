import io
import json

import pytest

from loglens.cli import main


def test_cli_text_output(sample_path, capsys):
    assert main([sample_path]) == 0
    assert "LogLens Report" in capsys.readouterr().out


def test_cli_json_output(sample_path, capsys):
    assert main([sample_path, "-f", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total"] == 19


def test_cli_missing_file(capsys):
    assert main(["does-not-exist.log"]) == 1
    assert "file not found" in capsys.readouterr().err


def test_cli_output_file(sample_path, tmp_path):
    out = tmp_path / "report.txt"
    assert main([sample_path, "-o", str(out)]) == 0
    assert "LogLens Report" in out.read_text()


def test_cli_level_filter(sample_path, capsys):
    assert main([sample_path, "-l", "warning", "-f", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total"] == 4


def test_cli_since_until(sample_path, capsys):
    args = [sample_path, "-f", "json", "--since", "2026-12-01 10:00", "--until", "2026-12-01 11:59"]
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["total"] == 6


def test_cli_until_includes_whole_day(sample_path, capsys):
    assert main([sample_path, "-f", "json", "--until", "2026-12-01"]) == 0
    assert json.loads(capsys.readouterr().out)["total"] == 19


def test_cli_invalid_date(sample_path, capsys):
    with pytest.raises(SystemExit) as exc:
        main([sample_path, "--since", "yesterday"])
    assert exc.value.code == 2
    assert "invalid date" in capsys.readouterr().err


def test_cli_reads_stdin(monkeypatch, capsys):
    data = "2026-12-01 09:00:01 INFO hi\n2026-12-01 09:00:02 ERROR bad\n"
    monkeypatch.setattr("sys.stdin", io.StringIO(data))
    assert main(["-", "-f", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["total"] == 2


def test_cli_top_limits_errors(sample_path, capsys):
    assert main([sample_path, "-f", "json", "--top", "1"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data["top_errors"]) == 1


def test_cli_min_level(sample_path, capsys):
    assert main([sample_path, "-f", "json", "--min-level", "error"]) == 0
    assert json.loads(capsys.readouterr().out)["total"] == 9


def test_cli_color_flag(sample_path, capsys):
    assert main([sample_path, "--color"]) == 0
    assert "\033[31m" in capsys.readouterr().out


def test_cli_reads_json_logs(json_path, capsys):
    assert main([json_path, "-f", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total"] == 7
    assert data["errors"] == 4


def test_cli_input_format_option(json_path, capsys):
    assert main([json_path, "-i", "json", "-f", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["total"] == 7
    assert main([json_path, "-i", "text", "-f", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["total"] == 0


def test_cli_stdin_json(monkeypatch, capsys):
    line = '{"timestamp": "2026-12-02T08:00:01", "level": "error", "message": "boom"}\n'
    monkeypatch.setattr("sys.stdin", io.StringIO(line))
    assert main(["-", "-i", "json", "-f", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["errors"] == 1
