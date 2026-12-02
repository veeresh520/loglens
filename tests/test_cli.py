import json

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
