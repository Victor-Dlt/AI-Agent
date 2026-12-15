import subprocess
from pathlib import Path

from pydantic import BaseModel, Field

from code_agent import ui
from code_agent.tools.base import Tool, ToolError

TIMEOUT = 30  # seconds
MAX_OUTPUT_CHARS = 10000


class RunShellArgs(BaseModel):
    command: str = Field(description="Shell command to run.")


class RunShellTool(Tool):
    name = "run_shell"
    description = (
        "Run a shell command from the project root and return its output. "
        "Use it to run tests, scripts, git or search commands. "
        "Prefer read_file and list_dir tools for simply reading or exploring files. "
        "Every command must be approved by the user."
    )
    Args = RunShellArgs

    def run(self, args: RunShellArgs) -> str:
        if not confirm(args.command):
            raise ToolError("The user refused to run this command.")
        try:
            proc = subprocess.run(
                args.command,
                shell=True,
                check=False,
                cwd=Path.cwd().resolve(),
                capture_output=True,
                text=True,
                timeout=TIMEOUT,
            )
        except subprocess.TimeoutExpired:
            raise ToolError(f"Command timed out after {TIMEOUT}s.") from None

        output = (proc.stdout + proc.stderr).strip() or "(no output)"
        if len(output) > MAX_OUTPUT_CHARS:
            output = (
                output[:MAX_OUTPUT_CHARS]
                + f"\n[... truncated, {len(output)} characters in total]"
            )
        return f"exit code: {proc.returncode}\n{output}"


def confirm(command: str) -> bool:
    return ui.confirm("Run this command?", f"$ {command}")
