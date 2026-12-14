from pathlib import Path

from pydantic import BaseModel, Field

from code_agent.tools.base import Tool, ToolError

WORKSPACE = Path.cwd().resolve()
MAX_CHARS = 20_000


def resolve_in_workspace(path: str) -> Path:
    """Converts path to absolute path"""
    resolved = (WORKSPACE / path).resolve()
    if not resolved.is_relative_to(WORKSPACE):
        raise ToolError(f"Access denied : '{path}' is not in working directory")
    return resolved


class ReadFileArgs(BaseModel):
    path: str = Field(description="File path relative to the working directory.")


class ReadFile(Tool):
    name = "read_file"
    description = (
        "Reads and returns the content of a file. "
        "To be used before modifying a file to check it's content."
    )
    Args = ReadFileArgs

    def run(self, args: ReadFileArgs) -> str:
        path = resolve_in_workspace(args.path)

        if not path.exists():
            raise ToolError(f"File not found : '{args.path}'.")
        if path.is_dir():
            raise ToolError(f"'{args.path}' is a folder not a file.")

        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raise ToolError(f"'{args.path}' isn't a text file.") from None

        if len(text) > MAX_CHARS:
            text = text[:MAX_CHARS] + f"\n\n[... cut, {len(text)} characters in total]"
        return text
