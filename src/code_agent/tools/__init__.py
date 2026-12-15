from code_agent.tools.base import Tool, ToolResult
from code_agent.tools.files import ListFile, ReadFile, WriteFile
from code_agent.tools.shell import RunShellTool

_ALL_TOOLS: list[Tool] = [
    ReadFile(),
    ListFile(),
    WriteFile(),
    RunShellTool(),
]

TOOLS: dict[str, Tool] = {tool.name: tool for tool in _ALL_TOOLS}


def schemas() -> list[dict]:
    """Constructs the list of tools to give to the LLM"""
    return [tool.schema() for tool in _ALL_TOOLS]


def execute(name: str, raw_input: dict) -> ToolResult:
    tool = TOOLS.get(name)
    if tool is None:
        return ToolResult(f"Unknown tool: '{name}'.", is_error=True)
    return tool.execute(raw_input)
