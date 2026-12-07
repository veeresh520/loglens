from pathlib import Path

import pytest

from loglens.parser import read_log_file

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "app.log"


@pytest.fixture
def entries():
    return list(read_log_file(SAMPLE))


@pytest.fixture
def sample_path():
    return str(SAMPLE)


JSON_SAMPLE = SAMPLE.parent / "app.jsonl"


@pytest.fixture
def json_path():
    return str(JSON_SAMPLE)
