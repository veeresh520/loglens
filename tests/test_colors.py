from loglens.colors import RESET, colorize


def test_colorize_known_level():
    assert colorize("boom", "ERROR") == "\033[31mboom" + RESET


def test_colorize_unknown_level():
    assert colorize("hi", "LOUD") == "hi"
