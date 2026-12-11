from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, ClassVar

from pydantic import BaseModel, ValidationError


class ToolError(Exception):
    """Base class for tool-related errors."""


@dataclass
class ToolResult:
    """Represents the result of a tool execution."""

    content: str
    is_error: bool = False


class Tool(ABC):
    """Abstract base class for tools."""

    name: ClassVar[str]
    description: ClassVar[str]
    Args: ClassVar[BaseModel]

    @abstractmethod
    def run(self, args: Any) -> str:
        """Run the tool with the given input data."""

    def schema(self) -> dict:
        """Return the schema of the tool's arguments."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.Args.model_json_schema(),
        }

    def execute(self, raw_input: dict) -> ToolResult:
        """Execute the tool with the given arguments."""
        try:
            args = self.Args.model_validate(raw_input)
        except ValidationError as e:
            return ToolResult(
                f"Arguments invalides pour {self.name} :\n{e}", is_error=True
            )

        try:
            return ToolResult(self.run(args))
        except ToolError as e:
            return ToolResult(str(e), is_error=True)
