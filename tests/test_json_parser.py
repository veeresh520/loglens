from datetime import datetime

import pytest

from loglens import parser


def test_normalize_level_aliases():
    assert parser.normalize_level("warn") == "WARNING"
    assert parser.normalize_level("fatal") == "CRITICAL"
    assert parser.normalize_level("Error") == "ERROR"
