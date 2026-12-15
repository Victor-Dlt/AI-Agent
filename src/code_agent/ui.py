"""Terminal styling helpers (ANSI escape codes)."""

import os
import sys

_ENABLED = sys.stdout.isatty() and "NO_COLOR" not in os.environ

RESET = "\x1b[0m"
BOLD = "\x1b[1m"
DIM = "\x1b[2m"
ITALIC = "\x1b[3m"
RED = "\x1b[31m"
GREEN = "\x1b[32m"
YELLOW = "\x1b[33m"
BLUE = "\x1b[34m"
MAGENTA = "\x1b[35m"
CYAN = "\x1b[36m"
GRAY = "\x1b[90m"
WHITE = "\x1b[97m"
BG_DARK = "\x1b[48;5;236m"

MAX_ARG_CHARS = 80


def style(text: str, *codes: str, prompt: bool = False) -> str:
    """Uses ansi code to style text."""
    if not _ENABLED or not codes:
        return text
    start, end = "".join(codes), RESET
    if prompt:
        start, end = f"\001{start}\002", f"\001{end}\002"
    return f"{start}{text}{end}"


def _short(value: object) -> str:
    text = str(value).replace("\n", "⏎ ")
    if len(text) > MAX_ARG_CHARS:
        text = text[: MAX_ARG_CHARS - 1] + "…"
    return text


def user_prompt(cwd: str) -> str:
    print()
    print(style(cwd, GRAY))
    return style("❯ ", BOLD, CYAN, prompt=True)


def agent_answer(text: str) -> None:
    print()
    print(f"{style('◆', BOLD, MAGENTA)} {text}")


# --- Tools -----------------------------------------------------------------


def tool_call(name: str, args: dict) -> None:
    """tool call ui."""
    if len(args) == 1:
        shown = _short(next(iter(args.values())))
    else:
        shown = "  ".join(f"{k}={_short(v)}" for k, v in args.items())
    print(f"  {style('▸', YELLOW)} {style(name, BOLD, YELLOW)}  {style(shown, GRAY)}")


def tool_result(content: str, is_error: bool) -> None:
    """display quick tool result info"""
    if is_error:
        first_line = content.strip().splitlines()[0] if content.strip() else "error"
        print(f"    {style('⎿', GRAY)} {style('✗ ' + _short(first_line), RED)}")
        return
    n = len(content.splitlines())
    print(f"    {style('⎿', GRAY)} {style(f'{n} line' + ('s' if n > 1 else ''), GRAY)}")


def confirm(question: str, detail: str) -> bool:
    print(f"    {style('?', BOLD, YELLOW)} {style(question, BOLD)}")
    print(f"      {style(f' {detail} ', BOLD, BG_DARK, WHITE)}")
    prompt = (
        "      "
        + style("Allow? ", YELLOW, prompt=True)
        + style("[y/N] ", GRAY, prompt=True)
    )
    answer = input(prompt).strip().lower()
    return answer in {"y", "yes", "o", "oui"}


def diff(lines: list[str]) -> None:
    """Print a unified diff with git-like colors."""
    if not lines:
        print(f"      {style('(no changes)', GRAY)}")
        return
    for line in lines:
        line = line.rstrip("\n")
        if line.startswith(("+++", "---")):
            colored = style(line, BOLD)
        elif line.startswith("@@"):
            colored = style(line, CYAN)
        elif line.startswith("+"):
            colored = style(line, GREEN)
        elif line.startswith("-"):
            colored = style(line, RED)
        else:
            colored = style(line, GRAY)
        print(f"      {colored}")
