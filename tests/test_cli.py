import json

from loglens.cli import main


def test_cli_text_output(sample_path, capsys):
    assert main([sample_path]) == 0
    assert "LogLens Report" in capsys.readouterr().out


def test_cli_json_output(sample_path, capsys):
    assert main([sample_path, "-f", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total"] == 19
