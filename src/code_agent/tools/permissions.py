"""User approval for tool actions that change something."""

import difflib

from code_agent import ui


def confirm_command(command: str) -> bool:
    """Ask the user to approve a shell command."""
    return ui.confirm("Run this command?", f"$ {command}")


def confirm_write(path: str, old: str | None, new: str) -> bool:
    """Show the diff of a file change and ask the user to approve it.

    `old` is None when the file does not exist yet.
    """
    lines = list(
        difflib.unified_diff(
            (old or "").splitlines(keepends=True),
            new.splitlines(keepends=True),
            fromfile=f"a/{path}",
            tofile=f"b/{path}",
        )
    )
    ui.diff(lines)
    action = "Create this file?" if old is None else "Overwrite this file?"
    return ui.confirm(action, path)
