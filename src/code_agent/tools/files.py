from pathlib import Path

from pydantic import BaseModel, Field

from code_agent.tools import permissions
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


class ListFilesArgs(BaseModel):
    path: str = Field(description="Relative path to the folder we want to list files.")


class ListFile(Tool):
    name = "list_files"
    description = "List files in a folder"
    Args = ListFilesArgs

    def run(self, args: ListFilesArgs):
        path = resolve_in_workspace(args.path)

        if not path.is_dir():
            raise ToolError(f"'{args.path}' is not a directory.")

        entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name))
        lines = [
            f"{e.name}/" if e.is_dir() else e.name
            for e in entries
            if e.name not in {".git", ".venv", "__pycache__"}
        ]
        return "\n".join(lines) or "(empty directory)"


class WriteFileArgs(BaseModel):
    path: str = Field(
        description="Path of the file to create or overwrite, relative to the working directory."
    )
    content: str = Field(description="Full content of the file.")


class WriteFile(Tool):
    name = "write_file"
    description = (
        "Creates a new file, or completely overwrites an existing one, with the given content. "
        "Missing parent folders are created. "
        "Every write must be approved by the user."
    )
    Args = WriteFileArgs

    def run(self, args: WriteFileArgs) -> str:
        path = resolve_in_workspace(args.path)

        if path.is_dir():
            raise ToolError(f"'{args.path}' is a folder not a file.")

        old: str | None = None
        if path.exists():
            try:
                old = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                raise ToolError(
                    f"'{args.path}' isn't a text file, refusing to overwrite it."
                ) from None

        if old == args.content:
            return f"'{args.path}' already has this content, nothing to write."

        if not permissions.confirm_write(args.path, old, args.content):
            raise ToolError("The user refused this change.")

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(args.content, encoding="utf-8")
        return f"Wrote {len(args.content)} characters to '{args.path}'."
