"""Terminal colors for LogLens output."""

RESET = "\033[0m"

LEVEL_COLORS = {
    "DEBUG": "\033[90m",
    "INFO": "\033[32m",
    "WARNING": "\033[33m",
    "ERROR": "\033[31m",
    "CRITICAL": "\033[1;31m",
}


def colorize(text, level):
    """Wrap text in the color for a log level."""
    color = LEVEL_COLORS.get(level)
    if not color:
        return text
    return f"{color}{text}{RESET}"
